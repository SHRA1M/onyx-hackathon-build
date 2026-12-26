"""Final order 20: the live chat never crashes, hangs or loses its record. Mock only: no model call, no spend. Every
"model" here is OpenAICompatibleModel or BedrockMessagesModel with urlopen replaced, or a scripted reply. Operator,
subscribers and numbers are synthetic."""

from __future__ import annotations

import json
import types
import urllib.error

import pytest

from onyx import audit, coordinator, gate, live, model as model_mod
from onyx.model import ModelResponse, tool_reply

NO_REPLY = live.live_text()["sentences"]["no_reply"]["en"]
NO_ACT = ("no_act", {"kind": "clarify", "consumer_complaint": False, "rationale": "asks what is meant"})


def _empty(q, d, k):
    return []


def _events(session):
    return session._events()


def _actions(session):
    return [e["action"] for e in _events(session)]


class _Body:
    """What urlopen returns: a 200 response with this body."""

    def __init__(self, body: bytes) -> None:
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.body


def _urlopen(monkeypatch, bodies):
    """urlopen returns the next body (bytes) or raises it (an exception); counts the calls."""
    calls = []

    def fake(request, timeout=None):
        calls.append(timeout)
        body = bodies(len(calls)) if callable(bodies) else bodies
        if isinstance(body, BaseException):
            raise body
        return _Body(body)

    monkeypatch.setattr(model_mod.urllib.request, "urlopen", fake)
    return calls


def _good(n):
    return json.dumps(tool_reply("claude-sonnet-5-5", [NO_ACT])).encode("utf-8")


def _openai():
    return model_mod.OpenAICompatibleModel("http://synthetic.invalid/v1", "claude-sonnet-5-5", "synthetic-key",
                                           sleep=lambda s: None)


def _session(tmp_path, model, retriever=_empty):
    return live.LiveSession("D1", "en", model, retriever, tmp_path / "chat.jsonl", price_as="claude-sonnet-5-5",
                            otp=lambda: "123456", prompt="v6",
                            agreed_sentences=False)  # final order 25b-1, fit check 6: order 5's sentences


def _handed_over(session):
    return [c for c in session.open_cases() if c["kind"] == "handover"]


# --- test 1: a 200 reply that is not JSON ------------------------------------------------------------------------

def test_1_a_reply_that_is_not_json_hands_over_and_the_chat_goes_on(tmp_path, monkeypatch):
    calls = _urlopen(monkeypatch, lambda n: b"<html>gateway says hello</html>" if n <= 4 else _good(n))
    session = _session(tmp_path, _openai())
    first = session.say("hello")
    down = [e for e in _events(session) if e["action"] == "model_unavailable"]
    print(f"\nshown: {first}; model_unavailable: {[d['new_value'] for d in down]}; calls: {len(calls)}")
    assert first == [NO_REPLY]
    assert len(down) == 1 and down[0]["new_value"]["error"] == "BadReply"
    assert len(_handed_over(session)) == 1
    second = session.say("hello again")
    assert second and second != [NO_REPLY]  # the next typed line is answered


# --- test 2: no choices; the Sandbox with no content -------------------------------------------------------------

@pytest.mark.parametrize("body", [{"model": "m"}, {"model": "m", "choices": []}, [1, 2], {"choices": [{"index": 0}]}],
                         ids=["no-choices", "empty-choices", "not-an-object", "no-message"])
def test_2_a_reply_with_no_choices_hands_over(tmp_path, monkeypatch, body):
    _urlopen(monkeypatch, json.dumps(body).encode("utf-8"))
    session = _session(tmp_path, _openai())
    shown = session.say("hello")
    assert shown == [NO_REPLY]
    assert "model_unavailable" in _actions(session) and len(_handed_over(session)) == 1


def test_2_the_sandbox_given_a_body_with_no_content_hands_over(tmp_path, monkeypatch):
    _urlopen(monkeypatch, json.dumps({"model": "m", "stop_reason": "end_turn"}).encode("utf-8"))
    sandbox = model_mod.BedrockMessagesModel("http://synthetic.invalid", "claude-sonnet-5-5", "synthetic-key",
                                             sleep=lambda s: None)
    session = _session(tmp_path, sandbox)
    shown = session.say("hello")
    down = [e for e in _events(session) if e["action"] == "model_unavailable"]
    print(f"\nshown: {shown}; model_unavailable: {[d['new_value'] for d in down]}")
    assert shown == [NO_REPLY]
    assert len(down) == 1 and down[0]["new_value"]["error"] == "BadReply"
    assert len(_handed_over(session)) == 1


# --- test 3: the retriever raises --------------------------------------------------------------------------------

class SearchBroke(RuntimeError):
    pass


def test_3_the_retriever_raises_hands_over_and_the_chat_goes_on(tmp_path):
    broken = {"on": True}

    def retriever(q, d, k):
        if broken["on"]:
            raise SearchBroke("collection kb_main is gone")
        return []

    session = _session(tmp_path, model_mod.MockModel({"chat-D1-3-care": {"tool_calls": [NO_ACT]}}), retriever)
    shown = session.say("hello")
    failed = [e for e in _events(session) if e["action"] == "turn_failed"]
    print(f"\nshown: {shown}; turn_failed: {[f['new_value'] for f in failed]}")
    assert shown == [NO_REPLY]
    assert len(failed) == 1 and failed[0]["new_value"]["error"] == "SearchBroke"
    assert failed[0]["new_value"]["where"].endswith(".py:" + failed[0]["new_value"]["where"].rsplit(":", 1)[1])
    assert len(_handed_over(session)) == 1
    broken["on"] = False
    again = session.say("hello again")
    assert again and again != [NO_REPLY]
    assert audit.verify(tmp_path / "chat.jsonl")


# --- test 4: the log cannot be written ---------------------------------------------------------------------------

def _cli(tmp_path, monkeypatch, typed, out=None, live_flag=False):
    lines = iter(typed)

    def fake_input(prompt=""):
        try:
            return next(lines)
        except StopIteration:
            raise EOFError

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(coordinator, "_kb_retriever", lambda: _empty)
    monkeypatch.setattr(live, "named_retriever", lambda name: _empty)  # order 81: the one onyx chat calls
    args = types.SimpleNamespace(subscriber="D1", lang="en", live=live_flag, max_usd=live.SPEND_CAP_USD,
                                 out=str(out or tmp_path / "chat.jsonl"))
    return live._cli(args)


def test_4_the_log_cannot_be_written(tmp_path, monkeypatch, capsys):
    real = audit.AuditLog.append
    state = {"broken": False}

    def append(self, event):
        if state["broken"]:
            raise OSError(28, "No space left on device")
        return real(self, event)

    monkeypatch.setattr(audit.AuditLog, "append", append)
    original_say = live.LiveSession.say

    def say(self, typed, recorded_masked=None):
        state["broken"] = True
        return original_say(self, typed, recorded_masked)

    monkeypatch.setattr(live.LiveSession, "say", say)
    code = _cli(tmp_path, monkeypatch, ["hello", "this line must never reach the model"])
    out = capsys.readouterr()
    text = out.out + out.err
    print(f"\nexit {code}; output tail: {text.strip().splitlines()[-2:]}")
    assert code != 0
    assert f"  > {live.live_text()['sentences_v2']['no_reply']['en']}" in text  # 25b-1: onyx chat is live
    assert "the log could not be written; this chat is closed" in text
    assert "Traceback" not in text


def test_4_a_missing_key_at_start_is_one_line(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)  # no .env here
    for name in model_mod.ENV_NAMES:
        monkeypatch.delenv(name, raising=False)
    code = _cli(tmp_path, monkeypatch, [], live_flag=True)
    out = capsys.readouterr()
    print(f"\nexit {code}; output: {out.out.strip()}")
    assert code != 0 and "Traceback" not in out.out + out.err
    assert len(out.out.strip().splitlines()) == 1 and "no model call made" in out.out


# --- test 5: a cut-off reply -------------------------------------------------------------------------------------

class Replies:
    model = "claude-sonnet-5-5"

    def __init__(self, replies):
        self.replies, self.sent = replies, []

    def complete(self, request_id, messages, tools=None):
        self.sent.append(request_id)
        return ModelResponse(request_id, self.replies[request_id])


def _cut(reason):
    raw = tool_reply("claude-sonnet-5-5", [NO_ACT])
    raw["choices"][0]["finish_reason"] = reason
    return raw


@pytest.mark.parametrize("reason", ["length", "max_tokens"])
def test_5_a_cut_off_reply_is_not_used_asked_once_more_then_handed_over(tmp_path, reason):
    model = Replies({"chat-D1-1-care": _cut(reason), "chat-D1-1-care-retry": _cut(reason)})
    session = _session(tmp_path, model)
    shown = session.say("hello")
    failed = [e["new_value"] for e in _events(session) if e["action"] == "tool_check_failed"]
    print(f"\n{reason}: calls {model.sent}; tool_check_failed {failed}; shown {shown}")
    assert model.sent == ["chat-D1-1-care", "chat-D1-1-care-retry"]
    assert [f["errors"] for f in failed] == [["the reply was cut off at the token limit"]] * 2
    assert shown == [NO_REPLY] and len(_handed_over(session)) == 1
    assert "no_act" not in _actions(session)


def test_5_a_cut_off_reply_then_a_whole_one_is_used(tmp_path):
    model = Replies({"chat-D1-1-care": _cut("length"), "chat-D1-1-care-retry": tool_reply("m", [NO_ACT])})
    session = _session(tmp_path, model)
    shown = session.say("hello")
    assert shown != [NO_REPLY] and "no_act" in _actions(session) and _handed_over(session) == []


# --- test 6: a restart keeps the old log -------------------------------------------------------------------------

def test_6_a_restart_keeps_the_old_log(tmp_path, monkeypatch, capsys):
    out = tmp_path / "chat-D1-en.jsonl"
    _cli(tmp_path, monkeypatch, ["/quit"], out=out)
    old = out.read_bytes()
    capsys.readouterr()
    _cli(tmp_path, monkeypatch, ["/quit"], out=out)
    printed = capsys.readouterr().out
    kept = [p for p in tmp_path.glob("chat-D1-en.*.jsonl")]
    print(f"\nkept: {[p.name for p in kept]}; line: {printed.splitlines()[0]}")
    assert len(kept) == 1 and kept[0].read_bytes() == old
    assert kept[0].name[len("chat-D1-en."):-len(".jsonl")].replace("-", "").isdigit()
    assert str(kept[0]) in printed and "not reloaded" in printed
    new = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert new[0]["seq"] == 1 and new[0]["action"] == "run_start" and audit.verify(out)


# --- test 7: the live clock ----------------------------------------------------------------------------------------

def test_7_the_live_model_has_a_short_clock_and_from_env_does_not(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("ONYX_MODEL_BASE_URL=http://synthetic.invalid/v1\nONYX_MODEL=claude-sonnet-5-5\n"
                   "ONYX_MODEL_API_KEY=synthetic-key\n", encoding="utf-8")
    for name in model_mod.ENV_NAMES:
        monkeypatch.delenv(name, raising=False)
    chat = live.live_model(env)
    other = model_mod.from_env(env)
    print(f"\nlive: {chat.timeout} s x {chat.attempts}; from_env: {other.timeout} s x {other.attempts}")
    assert (chat.timeout, chat.attempts) == (30, 2)
    assert (other.timeout, other.attempts) == (600, 4) and model_mod.ATTEMPTS == 4


# --- test 8: a hanging call ----------------------------------------------------------------------------------------

def test_8_a_hanging_call_two_attempts_then_no_reply(tmp_path, monkeypatch):
    calls = _urlopen(monkeypatch, TimeoutError("timed out"))
    chat = model_mod.OpenAICompatibleModel("http://synthetic.invalid/v1", "claude-sonnet-5-5", "synthetic-key",
                                           timeout=live.LIVE_TIMEOUT, attempts=live.LIVE_ATTEMPTS, sleep=lambda s: None)
    session = _session(tmp_path, chat)
    shown = session.say("hello")
    down = [e["new_value"] for e in _events(session) if e["action"] == "model_unavailable"]
    print(f"\ncalls {calls}; model_unavailable {down}; shown {shown}")
    assert calls == [30, 30]
    assert down[0]["attempts"] == 2 and down[0]["error"] == "TimeoutError"
    assert shown == [NO_REPLY]


# --- test 9: the two re-ask places, made to raise -----------------------------------------------------------------

def _raises(*a, **k):
    raise ZeroDivisionError("made to raise in the re-ask check")


def test_9_the_notice_reask_check_raises(tmp_path, monkeypatch):
    from test_final_order_14k import WRONG, Replies as R14k, _args

    notice = _args(WRONG, services=["DATA-10GB-MONTHLY"])

    def run(path, patch):
        model = R14k({"chat-D1-1-care": notice, "chat-D1-1-care-reask": notice})
        session = live.LiveSession("D1", "en", model, _empty, path, price_as="claude-sonnet-5-5",
                                   otp=lambda: "123456", notice_reask=patch, message_reask=False, prompt="v6.5")
        if patch:
            monkeypatch.setattr(coordinator.gate, "decide", _raises)
        return session.say("I got a message about my invoice."), session, model

    before, _, _ = run(tmp_path / "off.jsonl", False)
    shown, session, model = run(tmp_path / "on.jsonl", True)
    skipped = [e["new_value"] for e in _events(session) if e["action"] == "reask_skipped"]
    print(f"\nreask_skipped {skipped}; shown {shown}; before {before}")
    assert skipped == [{"error": "ZeroDivisionError", "check": "notice"}]
    assert model.ids() == ["chat-D1-1-care"] and shown == before


def test_9_the_message_reask_check_raises(tmp_path, monkeypatch):
    from test_final_order_17a import J11, SOON, Replies as R17a, _read
    from onyx import runs

    def run(path, patch):
        model = R17a({"chat-S1-1-care": SOON})
        session = live.LiveSession("S1", "en", model, runs.RecordedRetriever(_read(J11)), path,
                                   price_as="claude-sonnet-5-5", otp=lambda: "123456", message_reask=patch, prompt="v6.5")
        if patch:
            monkeypatch.setattr(coordinator.gate, "decide", _raises)
        return session.say("If I buy the UK roaming bundle now, how fast is it activated? I fly in 2 hours."), \
            session, model

    before, _, _ = run(tmp_path / "off.jsonl", False)
    shown, session, model = run(tmp_path / "on.jsonl", True)
    skipped = [e["new_value"] for e in _events(session) if e["action"] == "reask_skipped"]
    print(f"\nreask_skipped {skipped}; shown {shown}; before {before}")
    assert skipped == [{"error": "ZeroDivisionError", "check": "message"}]
    assert model.ids() == ["chat-S1-1-care"] and shown == before


# --- test 10: turn_failed carries no error text -------------------------------------------------------------------

def test_10_turn_failed_never_holds_the_error_message(tmp_path):
    number = "0501234567"  # made up

    def retriever(q, d, k):
        raise ValueError(f"subscriber {number} said something")

    session = _session(tmp_path, model_mod.MockModel(), retriever)
    session.say("hello")
    log = (tmp_path / "chat.jsonl").read_text(encoding="utf-8")
    assert "turn_failed" in log and number not in log and "said something" not in log


# --- the catch is in the live chat only ---------------------------------------------------------------------------

def test_a_scenario_run_still_dies_loudly(tmp_path):
    from onyx import data

    def retriever(q, d, k):
        raise SearchBroke("loud")

    run = coordinator.Coordinator(data.load_scenario("S1"), model_mod.MockModel(), retriever,
                                  log_path=tmp_path / "run.jsonl", gaps_dir=tmp_path / "gaps", lang="en")
    with pytest.raises(SearchBroke):
        run.run()


def test_bad_reply_is_a_url_error_and_is_retried_like_a_503(monkeypatch):
    calls = _urlopen(monkeypatch, b"not json")
    with pytest.raises(model_mod.BadReply) as caught:
        _openai().complete("x", [{"role": "user", "content": "hi"}])
    assert isinstance(caught.value, urllib.error.URLError)
    assert len(calls) == model_mod.ATTEMPTS == model_mod.attempts_made(caught.value)
