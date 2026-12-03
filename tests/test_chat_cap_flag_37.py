"""Final order 37: the server's start flag `--chat-usd`. Every chat the server opens stops at that spend; without the
flag it is `live.SPEND_CAP_USD` (0.50), as before. The server is started through the real `serve` parser and `_cli`,
on the mock model with the test retriever, and `run_server` is replaced so nothing listens. No model call, no spend.
SYNTHETIC operator and subscribers."""

from __future__ import annotations

import pytest

import test_live_session as tls
import test_server_25a as t25
from onyx import live, server
from onyx.__main__ import build_parser
from onyx.model import MockModel


def _serve(tmp_path, monkeypatch, *flags):
    """Start `serve` with these flags; return (exit code, the app it would have served or None)."""
    built: dict[str, server.App] = {}
    real_app = server.App

    def app(settings, **kw):
        built["app"] = real_app(settings, model_factory=lambda: MockModel({}), build_retriever=lambda: tls._retriever(
            "4.3", "4.4", "4.10", "4.22.1"), **kw)
        return built["app"]

    monkeypatch.setattr(server, "App", app)
    monkeypatch.setattr(server, "staff_passcode", lambda: t25.PASS)
    monkeypatch.setattr(server, "site_passcode", lambda: None)
    monkeypatch.setattr(server, "run_server", lambda *a, **k: None)
    args = build_parser().parse_args(["serve", "--out", str(tmp_path / "app"), *flags])
    return args.func(args), built.get("app")


def _new_chat_cap(app):
    chat = t25._start(t25.Client(app))
    return app.chats[chat].session.spend_cap_usd


def test_default_start_keeps_the_chat_cap_at_the_constant(tmp_path, monkeypatch):
    code, app = _serve(tmp_path, monkeypatch)
    assert code == 0 and live.SPEND_CAP_USD == 0.5
    assert app.settings.caps()["chat_usd"] == 0.5
    assert _new_chat_cap(app) == 0.5
    print(f"\nno flag: caps chat_usd {app.settings.caps()['chat_usd']}, new chat spend_cap_usd 0.5")


def test_started_with_two_dollars_every_chat_stops_at_two(tmp_path, monkeypatch):
    code, app = _serve(tmp_path, monkeypatch, "--chat-usd", "2")
    assert code == 0
    assert app.settings.caps()["chat_usd"] == 2.0
    assert _new_chat_cap(app) == 2.0
    print(f"\n--chat-usd 2: caps chat_usd {app.settings.caps()['chat_usd']}, new chat spend_cap_usd 2.0")


@pytest.mark.parametrize("flags", [("--chat-usd", "0"), ("--chat-usd", "-1"), ("--chat-usd", "6"),
                                   ("--chat-usd", "12", "--day-usd", "10")])
def test_a_chat_cap_of_zero_negative_or_over_the_day_is_refused_at_start(tmp_path, monkeypatch, capsys, flags):
    code, app = _serve(tmp_path, monkeypatch, *flags)
    out = capsys.readouterr().out.strip().splitlines()
    assert code == 2 and app is None
    assert len(out) == 1 and out[0].startswith("--chat-usd must be more than 0 and at most --day-usd")
    assert out[0].endswith("; not started")
    print(f"\n{' '.join(flags)}: {out[0]}")
