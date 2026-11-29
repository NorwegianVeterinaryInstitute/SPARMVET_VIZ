# @deps
# provides: flush_soon(), after_flush_then_flush(session, fn)
# consumes: shiny.reactive
# consumed_by: app/handlers/filter_and_audit_handlers.py, app/handlers/home_theater.py, app/modules/plot_issue_reporter.py
# doc: .claude/rules/ui_implementation_contract.md section 14 (reactive write discipline)
# @end_deps
"""app/modules/flush_now.py
Asks Shiny for one more reactive flush, from a callback that already runs at the end of a flush.

Why (found 2026-11-29, after the 2-second poll of the load gate was removed, D-0768): in py-shiny a message queued
outside a flush (an input update such as `ui.update_selectize`, or a write to a `reactive.Value` whose readers must
redraw) leaves only at the NEXT reactive flush. `Session._request_flush` calls `App._request_flush`, which does nothing
(`shiny/_app.py:431`), and `Session.on_flushed` callbacks run at the END of a flush (`shiny/session/_session.py:1149`,
after the outbound message was sent), so with no other activity no flush came. The poll supplied one by chance.

How: a task of its own waits for `reactive.lock()` (the lock of the flush that is running is released when it ends; a
task is used because awaiting the lock inside the callback would wait for itself) and then runs `reactive.flush()`.
The reactive environment is global and its flush calls the flush of every session, so one flush serves all sessions.
Requests made while a task is waiting are served by that one task.
"""
from __future__ import annotations

import asyncio
import logging

from shiny import reactive

_log = logging.getLogger(__name__)

_waiting = False        # a flush task exists and has not yet taken the lock (one flush serves every request before it)
_tasks: set = set()     # strong references: a task nobody holds can be collected before it runs


async def _flush_when_free() -> None:
    global _waiting
    async with reactive.lock():
        _waiting = False   # cleared after the lock is taken: a request from now on needs the next flush
        try:
            await reactive.flush()
        except Exception:
            _log.exception("the requested reactive flush failed")


def flush_soon() -> None:
    """Request one reactive flush as soon as the running one ends. Does nothing outside a running event loop."""
    global _waiting
    if _waiting:
        return
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return
    _waiting = True
    task = loop.create_task(_flush_when_free())
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)


def after_flush_then_flush(session, fn) -> None:
    """Run `fn` once at the end of the next flush of `session`, then request one more flush so that what `fn` queued goes out.

    `fn` may return False to say it queued and wrote nothing (an issue that was already reported): then no flush is
    requested, so a plot that is redrawn and reports the same issue again cannot keep the app flushing."""
    def run():
        wrote = True
        try:
            wrote = fn() is not False
        finally:
            if wrote:
                flush_soon()

    session.on_flushed(run, once=True)
