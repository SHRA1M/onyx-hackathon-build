"""Model adapter (order Task 5): one OpenAI-compatible client, RecordedModel (replay from a run log) and MockModel.

Every model returns the API's JSON verbatim as `raw` (chat-completions shape: model, choices[0].message.content).
The agent writes `raw` to the log as `model_response`, so RecordedModel can replay a run without an API key, and
the model id is in every run. The model proposes and explains; it decides nothing.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from onyx import audit

Messages = list[dict[str, str]]


@dataclass
class ModelResponse:
    request_id: str
    raw: dict[str, Any]

    @property
    def model(self) -> str:
        return self.raw.get("model", "")

    @property
    def text(self) -> str:
        """The reply's text; '' when a tool-call reply carries none (final order 5)."""
        return self.raw["choices"][0]["message"].get("content") or ""

    @property
    def tool_calls(self) -> list[tuple[str, str]]:
        """(name, arguments as the JSON text the model wrote) per tool call, in order (final order 5). The arguments are
        not parsed here: onyx/tools.py checks them."""
        calls = self.raw["choices"][0]["message"].get("tool_calls") or []
        return [(str(c.get("function", {}).get("name", "")), c.get("function", {}).get("arguments", ""))
                for c in calls if isinstance(c, dict)]


Tools = list[dict[str, Any]] | None


class Model(Protocol):
    def complete(self, request_id: str, messages: Messages, tools: Tools = None) -> ModelResponse: ...


def _chat_completion(model: str, text: str) -> dict[str, Any]:
    return {"model": model, "choices": [{"index": 0, "message": {"role": "assistant", "content": text}}]}


def tool_reply(model: str, calls: list[tuple[str, Any]], text: str = "") -> dict[str, Any]:
    """A chat-completions reply carrying tool calls, as the endpoint returns it (choices[].message.tool_calls).
    Arguments that are not already text are sent as JSON text, as the endpoint does."""
    return {"model": model, "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {
        "role": "assistant", "content": text or None,
        "tool_calls": [{"id": f"call_{n}", "type": "function",
                        "function": {"name": name, "arguments": a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)}}
                       for n, (name, a) in enumerate(calls, 1)]}}]}


ATTEMPTS = 4  # a dropped connection or a temporary server error is retried after 2, 4 and 8 seconds
RETRY_STATUS = {429, 500, 502, 503, 504, 529}


class BadReply(urllib.error.URLError):
    """Final order 20, part A: a 200 reply whose body is not JSON, not an object, or (after the Sandbox's translation)
    has no choices[0].message. Retried like a 503 and counted by attempts_made like one, so it takes the model-down
    road: model_unavailable, a hand-over, the no_reply sentence."""


def _reply(body: bytes, translate: Callable[[dict[str, Any]], dict[str, Any]] | None = None) -> dict[str, Any]:
    """The reply's JSON in the chat-completions shape, or BadReply. The error names the fault, never the body."""
    try:
        raw = json.loads(body.decode("utf-8"))
    except ValueError:
        raise BadReply("the reply body is not JSON") from None
    if not isinstance(raw, dict):
        raise BadReply("the reply body is not a JSON object")
    if translate is not None:
        if not isinstance(raw.get("content"), list):
            raise BadReply("the Messages reply has no content")
        raw = translate(raw)
    choices = raw.get("choices")
    if not (isinstance(choices, list) and choices and isinstance(choices[0], dict)
            and isinstance(choices[0].get("message"), dict)):
        raise BadReply("the reply has no choices[0].message")
    return raw


def _send(http: urllib.request.Request, timeout: float, attempts: int, sleep: Callable[[float], Any],
          translate: Callable[[dict[str, Any]], dict[str, Any]] | None = None) -> dict[str, Any]:
    """The retry loop both model classes share. The error raised after the last attempt carries `attempts`, the
    number of attempts made, so attempts_made reads it."""
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(http, timeout=timeout) as response:
                return _reply(response.read(), translate)
        except urllib.error.HTTPError as e:
            if e.code not in RETRY_STATUS or attempt == attempts:
                e.attempts = attempt  # type: ignore[attr-defined]
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:  # BadReply is a URLError
            if attempt == attempts:
                e.attempts = attempt  # type: ignore[attr-defined]
                raise
        sleep(2 ** attempt)
    raise AssertionError("unreachable")


class OpenAICompatibleModel:
    """Any OpenAI-compatible chat-completions endpoint. A real call costs money: only with Iyas's go.

    temperature is sent only when given: Anthropic's OpenAI-compatible endpoint returns a 400 for any value below 1
    on Claude 4.7 and later models (platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk).
    A dropped connection (the bake-off's first Haiku run died on an SSL EOF, 2026-10-21) or a status in RETRY_STATUS
    is retried; any other HTTP error is raised at once."""

    def __init__(self, base_url: str, model: str, api_key: str, timeout: float = 600.0,
                 temperature: float | None = None, max_tokens: int = 16000,
                 sleep: Callable[[float], Any] = time.sleep, attempts: int = ATTEMPTS) -> None:
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.model, self.api_key, self.timeout, self.attempts = model, api_key, timeout, attempts
        self.temperature, self.max_tokens, self.sleep = temperature, max_tokens, sleep

    def complete(self, request_id: str, messages: Messages, tools: Tools = None) -> ModelResponse:
        request: dict[str, Any] = {"model": self.model, "messages": messages, "max_tokens": self.max_tokens}
        if tools:  # final order 5: forced tool_choice is refused on Opus/Sonnet 5.5 (OpenAI SDK page): auto
            request["tools"], request["tool_choice"] = tools, "auto"
        if self.temperature is not None:
            request["temperature"] = self.temperature
        body = json.dumps(request).encode("utf-8")
        request = urllib.request.Request(self.url, data=body, method="POST", headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"})
        return ModelResponse(request_id, _send(request, self.timeout, self.attempts, self.sleep))


SANDBOX_PROVIDER = "itu-sandbox-bedrock"


def _from_messages(reply: dict[str, Any]) -> dict[str, Any]:
    """Final order 19: a Messages reply turned into the chat-completions shape the rest of Mizan reads. The reply
    is kept whole as provider_raw; thinking blocks are never shown, parsed or used."""
    blocks = [b for b in reply.get("content") or [] if isinstance(b, dict)]
    texts = [b.get("text", "") for b in blocks if b.get("type") == "text"]
    calls = [{"id": b.get("id", f"call_{n}"), "type": "function",
              "function": {"name": b.get("name", ""), "arguments": json.dumps(b.get("input", {}), ensure_ascii=False)}}
             for n, b in enumerate((b for b in blocks if b.get("type") == "tool_use"), 1)]
    message: dict[str, Any] = {"role": "assistant", "content": "\n".join(texts) if texts else None}
    if calls:
        message["tool_calls"] = calls
    stop = reply.get("stop_reason")
    usage = reply.get("usage") or {}
    return {"model": reply.get("model", ""),
            "choices": [{"index": 0, "finish_reason": "tool_calls" if stop == "tool_use" else stop,
                         "message": message}],
            "usage": {"prompt_tokens": usage.get("input_tokens"), "completion_tokens": usage.get("output_tokens")},
            "provider": SANDBOX_PROVIDER, "provider_raw": reply}


class BedrockMessagesModel:
    """Final order 19: Claude's Messages format on the ITU Sandbox (Bedrock, Frankfurt). Same complete(), same retry
    rule and errors as OpenAICompatibleModel. System messages go to the top-level `system` field; each tool becomes
    {name, description, input_schema}; tool_choice is auto. No thinking field, no temperature."""

    def __init__(self, base_url: str, model: str, api_key: str, timeout: float = 600.0, max_tokens: int = 16000,
                 sleep: Callable[[float], Any] = time.sleep, attempts: int = ATTEMPTS) -> None:
        self.url = base_url.rstrip("/") + "/v1/messages"
        self.model, self.api_key, self.timeout, self.max_tokens, self.sleep = model, api_key, timeout, max_tokens, sleep
        self.attempts = attempts

    def complete(self, request_id: str, messages: Messages, tools: Tools = None) -> ModelResponse:
        system = "\n\n".join(m["content"] for m in messages if m.get("role") == "system")
        request: dict[str, Any] = {"model": self.model, "max_tokens": self.max_tokens,
                                   "messages": [m for m in messages if m.get("role") != "system"]}
        if system:
            request["system"] = system
        if tools:
            request["tools"] = [{"name": t["function"]["name"], "description": t["function"].get("description", ""),
                                 "input_schema": t["function"]["parameters"]} for t in tools]
            request["tool_choice"] = {"type": "auto"}
        body = json.dumps(request).encode("utf-8")
        http = urllib.request.Request(self.url, data=body, method="POST", headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}",
            "anthropic-version": "2023-06-01"})
        return ModelResponse(request_id, _send(http, self.timeout, self.attempts, self.sleep, _from_messages))


# What OpenAICompatibleModel raises after its last attempt (HTTPError is a URLError). The coordinator catches these.
UNAVAILABLE = (urllib.error.URLError, TimeoutError, ConnectionError)


def attempts_made(error: BaseException) -> int:
    """How many attempts OpenAICompatibleModel made before raising `error`: one for an HTTP status it never retries,
    else ATTEMPTS. A FailingModel error carries its own count."""
    if hasattr(error, "attempts"):
        return int(error.attempts)
    if isinstance(error, urllib.error.HTTPError) and error.code not in RETRY_STATUS:
        return 1
    return ATTEMPTS


def _step(request_id: str) -> str:
    parts = request_id.split("-")
    return parts[1] if len(parts) > 1 else ""


class FailingModel:
    """Fault injection (order Task 29 Part A): the call for step `at` (request id `<sid>-<at>-<agent>`) raises what
    OpenAICompatibleModel raises after its last attempt; every other call goes to the wrapped model unchanged."""

    def __init__(self, inner: Model, at: int) -> None:
        self.inner, self.at = inner, int(at)

    def complete(self, request_id: str, messages: Messages, tools: Tools = None) -> ModelResponse:
        if _step(request_id) == str(self.at):
            error = urllib.error.URLError(f"the model call is made to fail at step {self.at} (fault injection)")
            error.attempts = ATTEMPTS  # type: ignore[attr-defined]
            raise error
        return self.inner.complete(request_id, messages, tools) if tools else self.inner.complete(request_id, messages)


ENV_NAMES = ("ONYX_MODEL_BASE_URL", "ONYX_MODEL", "ONYX_MODEL_API_KEY")


class MissingModelKey(RuntimeError):
    """A live run needs ONYX_MODEL_API_KEY with a value; the scripted model never stands in for it."""


def read_env(path: str | Path = ".env") -> dict[str, str]:
    """KEY=VALUE lines of the repo's .env (gitignored), then the process environment. Values are never printed."""
    values: dict[str, str] = {}
    env = Path(path)
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            name, sep, value = line.strip().partition("=")
            if sep and not name.startswith("#"):
                values[name.strip()] = value.strip().strip('"').strip("'")
    for name in ENV_NAMES:
        if os.environ.get(name):
            values[name] = os.environ[name]
    return values


def from_env(path: str | Path = ".env", timeout: float = 600.0, attempts: int = ATTEMPTS) -> OpenAICompatibleModel:
    """The live model (order Task 5, decided 2026-10-21: Claude through Anthropic's OpenAI-compatible endpoint).
    Final order 20: the live chat passes its own short clock; every other caller keeps 600 s and ATTEMPTS."""
    values = read_env(path)
    missing = [name for name in ENV_NAMES if not values.get(name)]
    if missing:
        raise MissingModelKey(f"no value in .env for {', '.join(missing)}; live runs stopped (no model call made)")
    return OpenAICompatibleModel(values["ONYX_MODEL_BASE_URL"], values["ONYX_MODEL"], values["ONYX_MODEL_API_KEY"],
                                 timeout=timeout, attempts=attempts)


SANDBOX_ENV_NAMES = ("ONYX_SANDBOX_BASE_URL", "ONYX_SANDBOX_MODEL", "ONYX_SANDBOX_API_KEY")


def from_sandbox_env() -> BedrockMessagesModel:
    """Final order 19: the ITU Sandbox model, from the process environment only (never .env)."""
    missing = [name for name in SANDBOX_ENV_NAMES if not os.environ.get(name)]
    if missing:
        raise MissingModelKey(f"no value in the process environment for {', '.join(missing)}; no model call made")
    return BedrockMessagesModel(*(os.environ[name] for name in SANDBOX_ENV_NAMES))


class RecordedModel:
    """Replays the responses of a committed run by model_request_id. A broken chain is never replayed."""

    def __init__(self, log_path: str | Path) -> None:
        self.responses = dict(audit.iter_model_responses(log_path))

    def complete(self, request_id: str, messages: Messages, tools: Tools = None) -> ModelResponse:
        if request_id not in self.responses:
            raise KeyError(f"{request_id}: not in the recorded run")
        return ModelResponse(request_id, self.responses[request_id])


Script = Mapping[str, str | dict[str, Any]] | Callable[[str, Messages], str | dict[str, Any]]


class MockModel:
    """Offline and deterministic, for tests and selftest. `script` maps a request id to the reply (text, or a dict
    sent as JSON), or is a function of (request_id, messages). An unscripted request gets no proposals. A dict reply
    with a `tool_calls` list of (name, arguments) is returned as a tool-call reply (final order 5); `calls` counts
    the requests made, `sent` keeps (request_id, messages, tools)."""

    def __init__(self, script: Script | None = None, model: str = "mock") -> None:
        self.script, self.model = script or {}, model
        self.sent: list[tuple[str, Messages, Tools]] = []

    def complete(self, request_id: str, messages: Messages, tools: Tools = None) -> ModelResponse:
        self.sent.append((request_id, messages, tools))
        if callable(self.script):
            reply = self.script(request_id, messages)
        else:
            reply = self.script.get(request_id, {"proposals": [], "reasoning_chain": ["mock: nothing scripted"]})
        if isinstance(reply, dict) and "tool_calls" in reply:
            return ModelResponse(request_id, tool_reply(self.model, reply["tool_calls"], reply.get("text", "")))
        text = reply if isinstance(reply, str) else json.dumps(reply, ensure_ascii=False)
        return ModelResponse(request_id, _chat_completion(self.model, text))
