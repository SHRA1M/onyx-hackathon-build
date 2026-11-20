# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, Opus). Handover for the next session.

## Objective

Finish final order 5, the engine: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-5-engine-2026-11-20.md`, with its rulings, the latest `final-order-5-interim-5-ruling-2026-11-20-fable.md` and hq's answer to interim 6 (not yet written). Never main; tag `submission-2026-11-10` untouched.

## State

- Branch `final-engine`. Built this day: interim-3 ruling (check script's ruled count; `classify_channel` names from `PROMPT_ARGS`, Iyas's choice), hq's interim-4 answer (`gate_lists.py` skips `runs/check-order5/`), interim-5 ruling's gate change (`complaint_gate` blocks a care `propose_change` in a complaint, `tool_fields` only).
- Spent USD 1.66 of the new USD 10 stop (Iyas yes, 2026-11-20). Paid runs kept: `runs/check-order5/S1/` (spent first S1 en), `runs/check-order5/after-ruling-2026-11-20/` (S1 en, S1 ar, S2 en).
- Stopped at interim 6: `docs/report-back/2026-11-20-final-order-5-engine-interim-6.md`. Report-backs stay uncommitted, as before.

## Open questions (hq, interim 6)

1. S4 step 5 pending suspend: hold (key) turns block under the new rule.
2. `docs/annex.md` quotes the changed line 855: test_annex fails.
3. test_prompt_v4: care's `propose_change` mandate lacks seven complaint clauses.
4. S2 step 4: the gate reads `recipient` as human only for the word "human"; v6 asks for the name (a gate fault).
5. Does the replay stop line mean scored runs only?

## Next moves

1. `git status`; `git pull`. Read hq's answer to interim 6.
2. Build it test first. Then `scripts/gate_stops.py` (count may rise by one), full suite, both to log files.
3. Before spending: in `scripts/check_run.py` set the stop to USD 10, print each stopped step's deciding reason (not reasons[0]), start from S2 en (S1 runs kept). The S2 en run already in `after-ruling-2026-11-20/` was recorded before the fix: hq's answer says whether it is kept or a new one goes beside it.
4. S2 ar to S5; the one v6 revision; all ten again; two chats; final report-back `docs/report-back/2026-11-20-final-order-5-engine.md` (note hq's interim-4 answer); PR into `final`.

## Facts found (do not re-derive)

1. Gate stopping points are pinned by line (`tests/gate_checks.json`): change lines in place or add helpers at the end of `onyx/gate.py`. A gate edit needs `python -m onyx intent`.
2. `gate_stops.py` takes about 20 minutes, the full suite about 8; both ran fine today. Run each to a log file in the background.
3. Edits: write Python edit scripts to the scratchpad and use `read_bytes`/`write_bytes` (Windows `write_text` writes CRLF; the repo is LF).
4. The six-case table (`tests/test_gate_proof.py` `build`, `TABLE`) gives `tool_fields` proposals; recorded c5 proposals are v5 forms and are not allowed under `tool_fields`.
5. S2's subscriber prefers Arabic: an English draft in a complaint holds on the language rule.
