"""app/tests/test_flush_now.py
`app/modules/flush_now.py`: a request for a flush runs `reactive.flush()` once, under the reactive lock, after the running
flush has ended; requests made while one is waiting are served together; no running loop means no error and no task.
"""
import asyncio

import pytest
from shiny import reactive

from app.modules import flush_now


def _count_flushes(monkeypatch):
    calls = []

    async def fake_flush():
        calls.append(reactive.lock().locked())   # the flush runs while the lock is held

    monkeypatch.setattr(flush_now.reactive, "flush", fake_flush)
    return calls


def test_flush_runs_after_the_lock_is_free(monkeypatch):
    calls = _count_flushes(monkeypatch)

    async def scenario():
        async with reactive.lock():      # a flush is running: the request comes from inside it
            flush_now.flush_soon()
            await asyncio.sleep(0.05)
            assert calls == []           # not run while the lock is held (no flush inside a flush)
        await asyncio.sleep(0.05)
        assert calls == [True]

    asyncio.run(scenario())


def test_requests_while_waiting_share_one_flush_and_a_later_one_gets_its_own(monkeypatch):
    calls = _count_flushes(monkeypatch)

    async def scenario():
        async with reactive.lock():
            flush_now.flush_soon()
            flush_now.flush_soon()
            flush_now.flush_soon()
        await asyncio.sleep(0.05)
        assert len(calls) == 1
        flush_now.flush_soon()
        await asyncio.sleep(0.05)
        assert len(calls) == 2

    asyncio.run(scenario())


def test_no_running_loop_is_not_an_error():
    flush_now.flush_soon()
    assert flush_now._waiting is False


def test_a_failing_flush_is_logged_and_the_next_request_still_works(monkeypatch, caplog):
    state = {"n": 0}

    async def flaky():
        state["n"] += 1
        if state["n"] == 1:
            raise RuntimeError("boom")

    monkeypatch.setattr(flush_now.reactive, "flush", flaky)

    async def scenario():
        flush_now.flush_soon()
        await asyncio.sleep(0.05)
        flush_now.flush_soon()
        await asyncio.sleep(0.05)

    asyncio.run(scenario())
    assert state["n"] == 2 and "the requested reactive flush failed" in caplog.text


def test_after_flush_then_flush_runs_fn_once_and_asks_for_a_flush(monkeypatch):
    calls = _count_flushes(monkeypatch)
    seen = []

    class FakeSession:
        def on_flushed(self, fn, once=True):
            self.fn = fn

    s = FakeSession()

    async def scenario():
        flush_now.after_flush_then_flush(s, lambda: seen.append("ran"))
        s.fn()
        await asyncio.sleep(0.05)

    asyncio.run(scenario())
    assert seen == ["ran"] and len(calls) == 1


def test_fn_that_raises_still_asks_for_the_flush(monkeypatch):
    calls = _count_flushes(monkeypatch)

    class FakeSession:
        def on_flushed(self, fn, once=True):
            self.fn = fn

    s = FakeSession()

    def bad():
        raise ValueError("x")

    async def scenario():
        flush_now.after_flush_then_flush(s, bad)
        with pytest.raises(ValueError):
            s.fn()
        await asyncio.sleep(0.05)

    asyncio.run(scenario())
    assert len(calls) == 1


def test_fn_returning_false_asks_for_no_flush(monkeypatch):
    calls = _count_flushes(monkeypatch)

    class FakeSession:
        def on_flushed(self, fn, once=True):
            self.fn = fn

    s = FakeSession()

    async def scenario():
        flush_now.after_flush_then_flush(s, lambda: False)
        s.fn()
        await asyncio.sleep(0.05)

    asyncio.run(scenario())
    assert calls == []
