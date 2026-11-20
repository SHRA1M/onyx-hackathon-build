# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, final order 5 interim, Opus). Handover for the next session.

## Objective

Finish final order 5, the engine: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-5-engine-2026-11-20.md`, with `final-order-5-stop-1-ruling-2026-11-20-fable.md` and `final-order-5-addendum-h-2026-11-20.md`. Never main; tag `submission-2026-11-10` untouched.

## State

- Branch `final-engine`. Built: part A (`onyx/tools.py`, the v6 tool path in `onyx/agents/base.py`, tool calls in `onyx/model.py`), part H (`no_act`), gate version `tool_fields`, demo data (`onyx/data/demo.json`), fixed sets (`onyx/data/tool_sets.json`), Arabic pairs (`onyx/data/live_text.json`). Tests: `tests/test_tool_fields.py` 14 passed. USD 0 spent.
- Interim report-back: `docs/report-back/2026-11-20-final-order-5-engine-interim.md` (uncommitted, for hq).

## Next moves

1. `git status`; `git pull` on `final-engine`.
2. Part B to E, G and H.7: one `LiveSession` class (`onyx/live.py`) driving `Coordinator(tool_fields=True)` one step per typed message; `onyx chat --subscriber ID --lang en|ar`. Facts by code: OTP and terms as session calls, then the stored proposal goes to the gate again; complaint signals 2 (words in `live_text.json` through `onyx/terms.py`, stem match is new) and 3 (`file_complaint()`); `release`/`refuse` via `gate.override(..., on_shift)`; mask; spend and length caps; 5 `no_act` in a row cap.
3. `tests/test_prompt_v6.py` (include the H.6 line word for word: `onyx/agents/care.py NO_ACT_LINE`).
4. Done-means 2 to 11, then the paid run outside `runs/` (logs under `runs/` feed `scripts/gate_lists.py` known names).

## Facts found (do not re-derive)

1. Endpoint ignores `strict`; `tool_choice` is sent as `auto`; a reply with no tool call is a failed reply (built).
2. `Coordinator.complaint(signal, entity_id)` writes `grievance_expressed` once and logs it; `Coordinator.write_fact` logs any code-written fact.
3. S1 has no one on shift, so a hand-over there holds on `human_gate`; the session needs the operator roster from `demo.json`.
4. Edit scripts with apostrophes break bash heredocs here: write them to the scratchpad and run them.
