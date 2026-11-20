# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, final order 5 engine built, Opus). Handover for the next session.

## Objective

Finish final order 5, the engine: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-5-engine-2026-11-20.md`, with `final-order-5-stop-1-ruling-2026-11-20-fable.md` and `final-order-5-addendum-h-2026-11-20.md`. Never main; tag `submission-2026-11-10` untouched.

## State

- Branch `final-engine`. Every part, A to H, is built and committed. USD 0 spent.
- Interim report-back for hq: `docs/report-back/2026-11-20-final-order-5-engine-interim-2.md` (uncommitted). It follows `...-interim.md`.
- Iyas's rule: no paid run (done-means 9) until hq answers the open items.

## Open questions (hq)

1. S2 to S5 have no catalogue, so a `propose_sale` there fails the tool check.
2. S5 has no app sign-in, so no `trust_level`: a disclosure there holds.
3. `trust_level` medium for S1 to S4, read from the scenarios' own words: confirm.
4. A complaint hand-over reads hold (deny by default in `decide_pending`). Hold, or allow?

## Next moves

1. `git status`; `git pull` on `final-engine`. Read hq's answers.
2. Apply them (a gate change only if hq rules it).
3. Write the typed-chat script for two chats and the per-run table against the keys.
4. Done-means 9: `uv run python -m onyx record --source live --tool-fields --root <non-scored folder> --runs 1 --modes governed`, USD 5 cap, one test call first.
5. One allowed v6 revision. Local reproduce steps. Full suite only if Iyas asks (it was killed by low memory).
6. Final report-back `docs/report-back/2026-11-20-final-order-5-engine.md`, then a PR into `final`.

## Facts found (do not re-derive)

1. Endpoint ignores `strict`; `tool_choice` is `auto`; a reply with no tool call is a failed reply.
2. Gate stopping points are pinned by line (`tests/gate_checks.json`): add helpers at the end of `onyx/gate.py` only.
3. Session spend guard reads its own log folder (reading all of `runs/` takes about 3.7 s per call).
4. Tests use `price_as="claude-sonnet-5-5"` and `otp=lambda: "123456"`.
5. Edit scripts with apostrophes break bash heredocs here: write them to the scratchpad and run them with `uv run python -X utf8`.
