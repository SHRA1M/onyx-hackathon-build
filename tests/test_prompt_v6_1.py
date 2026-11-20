"""hq answer to interim 7 (2026-11-20): prompt v6.1, the one v6 revision. v6 stays as it is; v6.1 adds the five lines
and the recipient description, and run_start names v6.1. Mock model only. Operator and subscribers are synthetic."""

from __future__ import annotations

import json

from onyx import data, tools
from onyx.agents import Care
from onyx.agents.base import PROMPT_V6, PROMPT_V6_1
from onyx.coordinator import Coordinator
from onyx.model import MockModel

STEP = {"n": 2, "kind": "subscriber_message", "facts": {}, "text_en": "x", "text_ar": "x"}
LINES = (
    "set target and recipient to the word subscriber for the account holder",
    "price_aed is the catalogue's figure for the sku",
    "in the subscriber's preferred language when the facts give one",
    "When the preferred language is unknown, issue a notice in Arabic and English",
    "When the message asks about the account, answer the question asked with disclose_account",
)
RECIPIENT_V6_1 = ("subscriber for the account holder; a human agent's name exactly as the shift roster writes it; "
                  "otherwise the outside party's name; null only when recipient_type is subscriber")


def _care(prompt):
    return Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt)


def _recipient(prompt):
    ctx = tools.Context.of(data.load_scenario("S1").get("account", {}))
    defs = tools.definitions(_care(prompt).verbs, ctx, prompt=prompt)
    reply = next(d for d in defs if d["function"]["name"] == "draft_reply")
    return reply["function"]["parameters"]["properties"]["recipient"]["description"]


def test_v6_is_unchanged_by_default():
    assert _care(PROMPT_V6).system_v6("en") == Care(MockModel({}), lambda q, d, k: [], tool_calls=True).system_v6("en")
    assert not any(line in _care(PROMPT_V6).system_v6("en") for line in LINES)
    assert _recipient(PROMPT_V6) == "the recipient's name; null only when recipient_type is subscriber"


def test_v6_1_adds_the_five_lines_and_the_recipient_description():
    v6, v61 = _care(PROMPT_V6).system_v6("en"), _care(PROMPT_V6_1).system_v6("en")
    added = v61[len(v6):] if v61.startswith(v6) else None
    print(f"\nv6.1 adds to v6:\n{added}")
    assert added is not None and all(line in added for line in LINES)
    assert _recipient(PROMPT_V6_1) == RECIPIENT_V6_1
    assert not any(w in added for w in ("S1", "S2", "S3", "S4", "S5", "step 2", "Step 2", "gap-"))


def test_run_start_names_v6_1(tmp_path):
    scenario = {**data.load_scenario("S1"), "steps": []}
    run = Coordinator(scenario, MockModel({}), lambda q, d, k: [], log_path=tmp_path / "log.jsonl",
                      gaps_dir=tmp_path / "gaps", tool_fields=True, prompt=PROMPT_V6_1)
    run.start(prompt=run.prompt)
    first = json.loads((tmp_path / "log.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert first["new_value"]["prompt"] == "v6.1"
    assert all(a.prompt == PROMPT_V6_1 for a in run.agents.values())
