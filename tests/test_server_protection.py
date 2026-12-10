"""Guards for the Kidsnote server-protection logic (request pacing).

These tests fail if the 1 s API / 2 s media floor is lowered, if the client
stops routing traffic through PacedSession, or if the pacer is bypassed.
Do not delete or weaken them; see AGENTS.md.
"""
from __future__ import annotations

import ast
from pathlib import Path
import time

import pytest

from test_kr_kidsnote_kit import CC, _load_pkg_module

pacing = _load_pkg_module("pacing")


def test_interval_floor_constants_unchanged() -> None:
    assert pacing.MIN_API_INTERVAL >= 1.0
    assert pacing.MIN_MEDIA_INTERVAL >= 2.0
    assert pacing.API_INTERVAL >= pacing.MIN_API_INTERVAL
    assert pacing.MEDIA_INTERVAL >= pacing.MIN_MEDIA_INTERVAL
    assert pacing.COOLDOWN_SECONDS >= 3600


@pytest.mark.parametrize("value", [0, -1, 0.1, float("nan"), float("inf") * -1, None, "fast"])
def test_intervals_cannot_go_below_floor(value) -> None:
    pacer = pacing.RequestPacer(api_interval=value, media_interval=value)
    assert pacer.api_interval >= 1.0
    assert pacer.media_interval >= 2.0
    pacer.api_interval = value
    pacer.media_interval = value
    assert pacer.api_interval >= 1.0
    assert pacer.media_interval >= 2.0


def test_consecutive_requests_are_spaced(monkeypatch) -> None:
    pacer = pacing.RequestPacer()
    monkeypatch.setattr(pacing.random, "uniform", lambda a, b: 0.0)
    pacer.wait()
    start = time.monotonic()
    pacer.wait()
    assert time.monotonic() - start >= 0.95


def test_paced_session_waits_before_every_request(monkeypatch) -> None:
    calls: list[bool] = []
    pacer = pacing.RequestPacer()
    monkeypatch.setattr(pacer, "wait", lambda media=False: calls.append(media))
    session = pacing.PacedSession(pacer)
    monkeypatch.setattr(pacing.requests.Session, "request", lambda self, m, u, *a, **k: "ok")
    assert session.get("https://example.invalid/a") == "ok"
    assert session.get("https://example.invalid/b", stream=True) == "ok"
    assert calls == [False, True]


def test_paced_session_requires_pacer() -> None:
    with pytest.raises(TypeError):
        pacing.PacedSession(None)


def test_client_uses_paced_session_only() -> None:
    source = (CC / "client.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr == "Session":
            raise AssertionError("client.py must not create a plain requests.Session")
    assert "PacedSession(self.pacer)" in source


def test_no_unpaced_http_calls_in_integration() -> None:
    banned = ("requests.get(", "requests.post(", "requests.request(", "urlopen(", "httpx.", "aiohttp.ClientSession(")
    for path in Path(CC).glob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in banned:
            if token == "urlopen(" and path.name == "kidsnote_auth.py":
                continue  # login uses its own opener and calls pacer.wait() itself
            assert token not in text, f"{path.name} sends traffic outside the pacer: {token}"


def test_provenance_marker_present() -> None:
    assert pacing.PROVENANCE == "rk-pacing-7f3c9a1e-redchupa"
