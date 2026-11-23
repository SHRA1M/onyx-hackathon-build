"""Final order 19 (and its stop-1 answer): a second model road, Claude's Messages format to the ITU Sandbox.
Mock HTTP only: urlopen is replaced, no call is made. Operator, subscribers and numbers are synthetic."""

from __future__ import annotations

import io
import json
import urllib.error

import pytest

from onyx import audit, cost, runs, scripted
from onyx import model as model_mod
from onyx.model import BedrockMessagesModel, MissingModelKey, RecordedModel

PROVIDER = "itu-sandbox-bedrock"
SANDBOX_MODEL = "eu.anthropic.claude-sonnet-5-5"
TOOL = {"type": "function", "function": {"name": "no_act", "description": "nothing to do",
                                         "parameters": {"type": "object", "properties": {"why": {"type": "string"}},
                                                        "required": ["why"], "additionalProperties": False}}}


class _Reply:
    def __init__(self, body: dict) -> None:
        self.body = json.dumps(body).encode("utf-8")

    def read(self) -> bytes:
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _http_error(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError("https://sandbox.invalid/v1/messages", code, "x", {}, io.BytesIO(b"{}"))


def _fake(monkeypatch, replies):
    """urlopen returns (or raises) each item of replies in turn; sent keeps (request, body)."""
    sent, queue = [], list(replies)

    def urlopen(request, timeout=None):
        sent.append((request, json.loads(request.data.decode("utf-8"))))
        item = queue.pop(0)
        if isinstance(item, BaseException):
            raise item
        return _Reply(item)
    monkeypatch.setattr(model_mod.urllib.request, "urlopen", urlopen)
    return sent


def _model() -> BedrockMessagesModel:
    return BedrockMessagesModel("https://sandbox.invalid/anthropic", SANDBOX_MODEL, "k", sleep=lambda s: None)


def _messages_reply(content, stop_reason="end_turn", model=SANDBOX_MODEL) -> dict:
    return {"id": "msg_1", "type": "message", "role": "assistant", "model": model, "content": content,
            "stop_reason": stop_reason, "usage": {"input_tokens": 120, "output_tokens": 30}}


FULL = _messages_reply([
    {"type": "thinking", "thinking": "private", "signature": "sig"},
    {"type": "text", "text": "Two acts."},
    {"type": "tool_use", "id": "toolu_1", "name": "no_act", "input": {"why": "first"}},
    {"type": "tool_use", "id": "toolu_2", "name": "disclose_account", "input": {"target": "subscriber"}}],
    stop_reason="tool_use")


# 1 -------------------------------------------------------------------------------------------------------------
def test_1_request_body_is_messages_shape(monkeypatch):
    sent = _fake(monkeypatch, [_messages_reply([{"type": "text", "text": "ok"}])])
    _model().complete("S1-1-care", [{"role": "system", "content": "rules"}, {"role": "user", "content": "hi"}],
                      tools=[TOOL])
    (request, body), = sent
    assert request.full_url == "https://sandbox.invalid/anthropic/v1/messages"
    assert request.get_header("Authorization") == "Bearer k"
    assert request.get_header("Anthropic-version") == "2023-06-01"
    assert body["system"] == "rules"
    assert body["messages"] == [{"role": "user", "content": "hi"}]
    assert body["tools"] == [{"name": "no_act", "description": "nothing to do",
                              "input_schema": TOOL["function"]["parameters"]}]
    assert body["tool_choice"] == {"type": "auto"}
    assert "thinking" not in body and "temperature" not in body
    assert body["model"] == SANDBOX_MODEL


# 2 -------------------------------------------------------------------------------------------------------------
def test_2_reply_is_turned_into_the_chat_completions_shape(monkeypatch):
    _fake(monkeypatch, [FULL])
    r = _model().complete("S1-1-care", [{"role": "user", "content": "hi"}], tools=[TOOL])
    assert r.text == "Two acts."
    assert r.tool_calls == [("no_act", '{"why": "first"}'), ("disclose_account", '{"target": "subscriber"}')]
    assert r.raw["choices"][0]["finish_reason"] == "tool_calls"
    assert r.raw["usage"] == {"prompt_tokens": 120, "completion_tokens": 30}
    assert r.raw["provider"] == PROVIDER
    assert r.raw["provider_raw"] == FULL
    assert r.model == SANDBOX_MODEL
    assert "private" not in json.dumps(r.raw["choices"])


# 3 -------------------------------------------------------------------------------------------------------------
def test_3_text_only_reply(monkeypatch):
    _fake(monkeypatch, [_messages_reply([{"type": "text", "text": "Just words."}], stop_reason="max_tokens")])
    r = _model().complete("S1-1-care", [{"role": "user", "content": "hi"}])
    assert r.tool_calls == [] and r.text == "Just words."
    assert r.raw["choices"][0]["finish_reason"] == "max_tokens"


# 4 -------------------------------------------------------------------------------------------------------------
def test_4_retries_as_the_other_road(monkeypatch):
    sent = _fake(monkeypatch, [_http_error(503), _http_error(503), _messages_reply([{"type": "text", "text": "ok"}])])
    assert _model().complete("x", [{"role": "user", "content": "hi"}]).text == "ok"
    assert len(sent) == 3
    sent = _fake(monkeypatch, [_http_error(400)])
    with pytest.raises(urllib.error.HTTPError) as e:
        _model().complete("x", [{"role": "user", "content": "hi"}])
    assert len(sent) == 1 and model_mod.attempts_made(e.value) == 1
    assert isinstance(e.value, model_mod.UNAVAILABLE)


# 6 -------------------------------------------------------------------------------------------------------------
NAMES = ("ONYX_SANDBOX_BASE_URL", "ONYX_SANDBOX_MODEL", "ONYX_SANDBOX_API_KEY")


def test_6_sandbox_settings_come_from_the_process_environment_only(tmp_path, monkeypatch):
    for n in NAMES:
        monkeypatch.delenv(n, raising=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("".join(f"{n}=x\n" for n in NAMES), encoding="utf-8")
    with pytest.raises(MissingModelKey):
        model_mod.from_sandbox_env()
    monkeypatch.setenv("ONYX_SANDBOX_BASE_URL", "https://sandbox.invalid/anthropic")
    monkeypatch.setenv("ONYX_SANDBOX_MODEL", SANDBOX_MODEL)
    with pytest.raises(MissingModelKey):
        model_mod.from_sandbox_env()
    monkeypatch.setenv("ONYX_SANDBOX_API_KEY", "k")
    m = model_mod.from_sandbox_env()
    assert isinstance(m, BedrockMessagesModel) and m.model == SANDBOX_MODEL


# 8 to 11: runs.record and the provider ---------------------------------------------------------------------------
def _guard_fails(*a, **k):
    raise AssertionError("cost.guard called on a Sandbox run")


def _sandbox_record(monkeypatch, root, scenarios=("S1",), langs=("en",), max_runs=2, **kw):
    monkeypatch.setattr(cost, "guard", _guard_fails)
    return runs.record("live", root, scenarios=scenarios, runs=1, langs=langs, modes=("governed",),
                       retriever=scripted.retriever("S1"), spend_root=root, out=lambda s: None,
                       provider=PROVIDER, max_runs=max_runs, **kw)


def _text_replies(monkeypatch):
    """Every Sandbox call returns a Messages reply with no proposals (old text path)."""
    body = _messages_reply([{"type": "text", "text": json.dumps({"proposals": [], "reasoning_chain": ["none"]})}])

    def urlopen(request, timeout=None):
        return _Reply(body)
    monkeypatch.setattr(model_mod.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(model_mod, "from_sandbox_env", _model)


def _start(path):
    return json.loads(path.read_text(encoding="utf-8").splitlines()[0])


def test_8_record_without_provider_writes_todays_run_start(tmp_path, monkeypatch):
    """Order 18's settings, our key: the run_start equals a committed order-18 one, key for key, value for value
    (bar the run's own model id, retriever and answer-key hashes which come from the same files)."""
    from onyx.model import MockModel

    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())
    monkeypatch.setattr(cost, "spent_usd", lambda root: 0.0)
    (path,) = runs.record("live", tmp_path, scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                          retriever=scripted.retriever("S1"), retriever_name="ctx2-bge-m3", spend_root=tmp_path,
                          out=lambda s: None, tool_fields=True, prompt="v6.5", adviser_reads_all=True)
    config = _start(path)["new_value"]
    committed = _start(runs.kb.REPO / "runs" / "check-order18" / "S1" / "run1.jsonl")["new_value"]
    assert "provider" not in config
    assert config == committed


def test_9_sandbox_record_skips_the_guard_and_marks_the_provider(tmp_path, monkeypatch):
    _text_replies(monkeypatch)
    (path,) = _sandbox_record(monkeypatch, tmp_path / "sb")
    config = _start(path)["new_value"]
    assert config["provider"] == PROVIDER and config["model"] == SANDBOX_MODEL
    calls = []
    monkeypatch.setattr(model_mod, "from_sandbox_env", lambda: calls.append(1) or _model())
    with pytest.raises(ValueError, match="max_runs"):
        _sandbox_record(monkeypatch, tmp_path / "sb3", langs=("en", "ar"), scenarios=("S1", "S2"), max_runs=2)
    with pytest.raises(ValueError, match="max_runs"):
        _sandbox_record(monkeypatch, tmp_path / "sb4", max_runs=None)
    with pytest.raises(ValueError):
        runs.record("scripted", tmp_path / "sc", scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                    out=lambda s: None, provider=PROVIDER, max_runs=2)
    with pytest.raises(ValueError, match="provider"):
        runs.record("live", tmp_path / "un", scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                    out=lambda s: None, provider="somewhere-else", max_runs=2)
    assert calls == []
    assert not any((tmp_path / d).exists() for d in ("sb3", "sb4", "sc", "un"))


def test_10_a_root_holds_one_provider_only(tmp_path, monkeypatch):
    from onyx.model import MockModel

    _text_replies(monkeypatch)
    sb = tmp_path / "sb"
    _sandbox_record(monkeypatch, sb)

    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())
    with pytest.raises(ValueError, match="provider"):
        runs.record("live", sb, scenarios=("S2",), runs=1, langs=("en",), modes=("governed",),
                    retriever=scripted.retriever("S1"), spend_root=sb, out=lambda s: None)
    ours = tmp_path / "ours"
    runs.record("live", ours, scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                retriever=scripted.retriever("S1"), spend_root=ours, out=lambda s: None)
    with pytest.raises(ValueError, match="provider"):
        _sandbox_record(monkeypatch, ours, scenarios=("S2",))
    assert not (sb / "S2").exists() and not (ours / "S2").exists()


def test_11_a_sandbox_log_adds_no_spend(tmp_path, monkeypatch):
    body = _messages_reply([{"type": "text", "text": json.dumps({"proposals": [], "reasoning_chain": ["none"]})}],
                           model="claude-sonnet-5-5")  # a model field that has a price row
    monkeypatch.setattr(model_mod.urllib.request, "urlopen", lambda request, timeout=None: _Reply(body))
    monkeypatch.setattr(model_mod, "from_sandbox_env", _model)
    root = tmp_path / "sb"
    before = cost.spent_usd(root)
    (path,) = _sandbox_record(monkeypatch, root)
    assert cost.spent_usd(root) == before == 0
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    usage = cost.run_usage(events)
    assert usage["calls"] > 0 and usage["prompt_tokens"] == 120 * usage["calls"]
    assert usage["cost_usd"] is None


# 5 -------------------------------------------------------------------------------------------------------------
def test_5_a_sandbox_log_replays_through_recorded_model(tmp_path, monkeypatch):
    _text_replies(monkeypatch)
    (path,) = _sandbox_record(monkeypatch, tmp_path / "sb")
    assert audit.verify(path)
    replay = RecordedModel(path)
    for rid, raw in audit.iter_model_responses(path):
        r = replay.complete(rid, [])
        assert raw["provider"] == PROVIDER
        assert (r.text, r.tool_calls) == (model_mod.ModelResponse(rid, raw).text,
                                          model_mod.ModelResponse(rid, raw).tool_calls)
    recorded, replayed = runs.replay(path)
    assert recorded and replayed == recorded


def test_5b_a_sandbox_tool_reply_replays(tmp_path):
    raw = model_mod._from_messages(FULL)
    r = model_mod.ModelResponse("S1-1-care", raw)
    assert r.tool_calls == [("no_act", '{"why": "first"}'), ("disclose_account", '{"target": "subscriber"}')]
