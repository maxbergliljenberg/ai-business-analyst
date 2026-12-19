from collections import deque
from threading import Lock
from types import SimpleNamespace

from src import demo_limits


def setup_tracker(monkeypatch):

    tracker = {
        "timestamps": deque(),
        "lock": Lock()
    }

    monkeypatch.setattr(
        demo_limits,
        "get_usage_tracker",
        lambda: tracker
    )

    return tracker


def test_minute_limit(monkeypatch):

    setup_tracker(monkeypatch)

    for _ in range(3):
        assert demo_limits.reserve_question() is None

    assert demo_limits.reserve_question() is not None


def test_daily_limit(monkeypatch):

    tracker = setup_tracker(monkeypatch)

    now = demo_limits.time.monotonic()

    tracker["timestamps"].extend(
        [now - 3600] * 30
    )

    assert demo_limits.reserve_question() is not None


def test_expired_limit(monkeypatch):

    tracker = setup_tracker(monkeypatch)

    monkeypatch.setattr(
        demo_limits,
        "time",
        SimpleNamespace(monotonic=lambda: 100000)
    )

    tracker["timestamps"].extend(
        [1000] * 30
    )

    assert demo_limits.reserve_question() is None