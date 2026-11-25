# Working brief: onyx-hackathon-build

Updated 2026-11-25 (Opus, wrap). Handover for the next session.

## Objective

Finish final order 24 (`docs/work-orders/2026-11-25-final-order-24-live-settings.md`) on branch `final-live-settings` (head `5eeea1b`, pushed, no PR yet). Parts A to E are built and tested; part F (the Sandbox check chats) is not run. Read first: `docs/report-back/2026-11-25-final-order-24-live-settings-interim.md`.

## Next moves (this order only)

1. Full suite, one file per process, to a log: it must show 0 failed (last run: 2835 passed and 5 failed, all 5 fixed and rerun since).
2. Part F: read the key from `C:\Users\SUPER\.config\onyx\sandbox-key.txt` (made 2026-11-25 16:19 UTC, good until 2026-11-26 04:19 UTC; after that make a new short-term key in Iyas's Chrome, Bedrock, Frankfurt). Put the key, `ONYX_SANDBOX_BASE_URL` and `ONYX_SANDBOX_MODEL` (values in `.env.example`) in the process environment; never print the key. Run `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order24.py` in the background. This should take about 40 minutes; stop it if `progress.txt` and `check.log` stop growing for 5 minutes. If the first chat fails, stop and report the exact error.
3. `scripts/check_order24.py --read`: prints file and the seven lines of F.7. Convert `progress.txt` and `check.log` to LF before hashing them. Force-add the prints file and `progress.txt`.
4. Final report-back opening with F.7, plus the "Known and left" list from the order and the fit-check answers from the interim file. Then commit, push, and open a PR into `final`. Do not merge.

## Open questions (hq)

1. Order 24 fit check 4: the USD guard is off on the Sandbox road of the live chat (order 19's ruling applied by analogy). Fable to confirm.
2. Order 24: `run` is counted as a field that names the session (part A test).
3. Order 23: Z6 `complaint_gate` read a question about complaint times as a complaint. Is this a gate fault to fix?
4. Orders 21 to 23: the questions listed in their report-backs (Arabic sweep reasons, X2 ar step 2, gap-8).
