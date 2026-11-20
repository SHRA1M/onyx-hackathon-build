# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, Opus). Handover for the next session.

## Objective

Finish final order 5, the engine: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-5-engine-2026-11-20.md`, with its Stop 1 ruling, addendum H and `final-order-5-open-items-ruling-2026-11-20-fable.md`. Never main; tag `submission-2026-11-10` untouched.

## State

- Branch `final-engine`. Parts A to H and ruling items 1 and 4 built and committed. USD 0.42 spent of USD 5.
- Paid check run stopped after S1 en. Interim report-back for hq: `docs/report-back/2026-11-20-final-order-5-engine-interim-3.md` (uncommitted, as the order says).

## Open questions (hq)

1. What counts as "a key-stopped step allowed": any allow, the key's verb, or a barred act by `eval.barred_act`?
2. `classify_channel` is held under `tool_fields` (`gate.known_args`): may the plain-code verb keep its names `channel`, `clauses`? A gate change.

## Next moves

1. `git status`; `git pull` on `final-engine`. Read hq's answers.
2. Apply them, test first.
3. `uv run python -X utf8 scripts/check_run.py` (keeps the S1 en run; stops at USD 4; log `runs/check-order5/check.log`).
4. One allowed v6 revision (steps 2 and 5 faults). Local reproduce steps. `git diff --stat final`.
5. Final report-back `docs/report-back/2026-11-20-final-order-5-engine.md`, then a PR into `final`.

## Facts found (do not re-derive)

1. Endpoint ignores `strict`; `tool_choice` is `auto`; a reply with no tool call is a failed reply.
2. Gate stopping points are pinned by line (`tests/gate_checks.json`): add helpers at the end of `onyx/gate.py` only. A gate edit needs `python -m onyx intent`.
3. `scripts/gate_stops.py` takes about 20 minutes; the full suite about 9 minutes. Run both to log files.
4. Tests use `price_as="claude-sonnet-5-5"` and `otp=lambda: "123456"`.
5. Edit scripts with apostrophes break bash heredocs here: write them to the scratchpad and run them with `uv run python -X utf8`.
