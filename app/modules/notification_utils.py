# @deps
# provides: make_notifier() factory — returns a _notify(msg, type, duration) callable that calls ui.notification_show and appends to a reactive log
# consumes: shiny.ui, datetime
# consumed_by: app/handlers/session_handlers.py, app/handlers/audit_stack.py, app/handlers/home_theater.py, app/handlers/filter_and_audit_handlers.py, app/handlers/export_handlers.py, app/handlers/data_import_handlers.py
# @end_deps
"""app/modules/notification_utils.py
Shared notification factory for user-facing alerts (UX-NOTIF-1).

make_notifier(notification_log) → _notify(msg, type, duration)

The returned callable:
  - calls ui.notification_show(msg, type=type, duration=duration)
  - appends {"ts": "HH:MM:SS", "msg": str(msg), "type": type} to
    notification_log (keeps last 20 entries)

If notification_log is None the factory falls back to a plain
notification_show wrapper — no crash, no log.
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
from functools import wraps

from shiny import ui


def make_notifier(notification_log=None, panel: str | None = None, part: str = ""):
    """Return a _notify callable bound to notification_log.

    Parameters
    ----------
    panel, part : str | None
        The result line this notifier writes (`app/modules/result_lines.py`): the notification gets that panel's fixed id, so the next result of the panel REPLACES the
        earlier one (idle -> action -> ONE result). With no panel the notification is a plain one (as before).
    notification_log : reactive.Value[list] | None
        Shared reactive list for the Alerts panel. When None, notifications
        are shown but not logged.

    Returns
    -------
    _notify(msg, type="message", duration=5)
        Drop-in replacement for ui.notification_show with identical call
        signature for the positional msg and keyword type/duration args.
    """

    from app.modules.result_lines import combine, result_id
    nid = result_id(panel, part) if panel else None
    held: list = []          # the messages of the action in progress (`_notify.action()`): shown as ONE line when it ends
    depth = [0]

    def _log(msg, type):
        if notification_log is None:
            return
        ts = datetime.now().strftime("%H:%M:%S")
        entry = {"ts": ts, "msg": str(msg), "type": type}
        current = notification_log.get()
        notification_log.set((current + [entry])[-20:])

    def _show(msg, type, duration):
        if nid:
            ui.notification_show(msg, type=type, duration=duration, id=nid)
        else:
            ui.notification_show(msg, type=type, duration=duration)

    def _notify(msg, type="message", duration=5):
        if depth[0] and nid:
            held.append((str(msg), type, duration))
        else:
            _show(msg, type, duration)
        _log(msg, type)

    @contextmanager
    def action():
        """One action of the panel, one result line: what the action says inside this block is shown together, as ONE line, when the block ends (also when it ends by an error
        or a return). Without a panel it changes nothing."""
        depth[0] += 1
        try:
            yield
        finally:
            depth[0] -= 1
            if depth[0] == 0 and held:
                lines, kind, duration = combine(list(held))
                held.clear()
                _show(lines[0] if len(lines) == 1 else ui.div(*[ui.div(line) for line in lines]), kind, duration)

    def as_one_result(fn):
        """Decorator: the whole call of `fn` is one action of the panel, so what it says is ONE result line."""
        @wraps(fn)
        def wrapper(*args, **kwargs):
            with action():
                return fn(*args, **kwargs)
        return wrapper

    _notify.action = action
    _notify.as_one_result = as_one_result
    return _notify
