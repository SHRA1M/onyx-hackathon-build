# Final order 28, interim: the lead-in is built, no model call yet (Opus, 2026-11-26)

Interim. The build and its tests are done and committed (`c677037`, branch `final-lead-in`). The Sandbox runs, the prints, the after-suite, `gate_stops.py`, the final report-back and the PR are not done yet. The session stopped at 222k tokens of context, by the wrap rule, before the first model call. Nothing here is a figure.

## Fit check (printed before any change, `scripts/lead_in_order28.py --fit`)

1. `git fetch`; PR #42 is open, not merged (`{"mergedAt":null,"state":"OPEN"}`). Branch `final-lead-in` cut from `origin/final-reach` at `fc43fa5`: the order-27 wrap commit, one commit above the `7b3212c` the order names (it touches only the background, archive and brief).
2. The adviser's clause list at Q10 in order 27's English part C chat (`runs/check-reach-live/chat-S1-en-20261125T235912Z-699af51d.jsonl`), rebuilt by replay with the recorded replies, no model call: 12 adviser requests, 1 carries Q10 (`chat-S1-11-adviser`). Its entry: `[tdra-cpr-v2-en:26.7.2] preclude the use of non-human agents by Licensees in conversations with Consumers regarding Consumer Complaints.` No lead-in. `kb.get_chunk` for 26.7: KeyError (26.7 is not in `kb/chunks/`; it is in `kb/chunks-full/`: en `The provisions of sub-article 26.6:`, ar read from the file). 26.7.2: en as above, ar read from the file.
3. One place: `onyx/agents/base.py`, `Agent.messages_v6` (and `Agent.messages` for prompts before v6). Every agent passes through it: care, adviser, data_office, tdra, coordinator. Limited to the adviser by an attribute set on the adviser alone, as `reads_all` is.
4. The 20-character quote check is in `onyx/gate.py`, `decide` (line 1286), not in `onyx/tools.py`. It compares the quote with the cited clause's `text_en` and `text_ar` from `kb/chunks/`, never with the list the model was handed. `tools.check` only tests that `quote` is text. The order's "fails the tool check" is therefore the gate's quote check (verdict `insufficient_evidence`, "the quote is not 20+ characters verbatim in a cited clause"). Test 6 shows it.

No fit line went against the order.

## Built

- `onyx/lead_in.py`: the order's rule in code. The lead-ins for the committed clauses are copied from `kb/chunks-full/` into `kb/lead-in.json` (committed, sha256 `19497790fd05ce675491aa9b24f4c9b5f443bc39fed4651d1590edb3d5bffd75`), because `kb/chunks-full/` is gitignored. A test checks the file equals a fresh build wherever `kb/chunks-full/` exists.
- Mark (the builder's choice, symbols): `⟨` and `⟩` around the lead-in, in front of the clause text, on the English line and the `(Arabic)` line. Example: `[tdra-cpr-v2-en:26.7.2] ⟨The provisions of sub-article 26.6:⟩ preclude the use of ...`.
- Run flag `lead_in`: in `run_start` when on; on in `live.live_settings()` and in `live.RULED_DIFFERENT`; off by default in `Coordinator`; `runs.record` has no such parameter; replay reads it from the log. On only with `tool_fields`.
- `check-lead-in` added to `SKIP_ROOTS`, the 14f/14g/14h `FLAG_SKIP` and left out of `LIVE_SENT`.

## Continuation print (`--continuations`)

Clauses on file (committed, `kb/chunks/`) 161; continuations 31; with a lead-in 31 (28 with the Arabic side too); without 0. `tdra-cpr-v2-en:26.7.2` gets `The provisions of sub-article 26.6:`, found word for word on the source's line 2269. The full list goes in the prints file. One for Fable to see: `itu-t-y3173:3.2.1` gets `Terms defined in this Recommendation This Recommendation defines the following term:`, because the parent chunk holds its heading as well. That is correct by the rule, not edited.

## Tests and suite

- `tests/test_lead_in_28.py`: failed first (no module), then 17 passed.
- Suite one file per process, 98 files: 2970 passed, 0 failed, 5 skipped, 10 xfailed (`runs/check-lead-in/suite-before-runs.log`, sha256 `3fbe7be3...a8a3`).
- `git diff -- onyx/gate.py onyx/data/rules.json onyx/data/gate_lists.json`: empty.
- Commit before the first model call: `c677037`.

## What the next session runs (all in `scripts/lead_in_order28.py`)

1. `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/lead_in_order28.py --first`: part 1, English, chat 1. It stops with the exact error if the call or the search fails, or if `run_start` lacks `lead_in: true`.
2. `... --rest`: part 1's five other chats, then part 2 (English and Arabic, Q1 to Q10).
3. `uv run python -X utf8 scripts/lead_in_order28.py --print`, then the after-suite, `scripts/gate_stops.py`, the report-back, push and the PR against `final` (not merged).

The saved Sandbox key was made 21:41 UTC on 2026-11-25. It is refused from 09:41 UTC on 2026-11-26 (12:41 Amman). The runs must finish by 2026-11-28 18:00 Amman.

## Not run

No model call. No prints file. No after-suite. No `gate_stops.py` reprint. No PR.
