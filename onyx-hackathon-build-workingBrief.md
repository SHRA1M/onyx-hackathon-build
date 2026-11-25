# Working brief: onyx-hackathon-build

Updated 2026-11-25 (Opus, wrap). Handover for the next session.

## Objective

Finish final order 26 (the reply follows the message language). Code, tests and suite are done on branch `final-reply-language` (pushed, no PR). The eight Sandbox check chats stopped at the first call: `HTTP Error 403: Forbidden`. Interim report-back: `docs/report-back/2026-11-25-final-order-26-reply-language-interim.md`.

## Open questions (Iyas brings the answers)

1. May a fresh Sandbox key be made in Iyas's Chrome (Bedrock, Frankfurt, API keys, short-term) and the saved file replaced, though the saved key was only 5.1 hours old when refused?
2. Move the failed log `runs/check-order26/C1-S1-en.jsonl` to `runs/_failed/check-order26/`? `scripts/check_order26.py` refuses to run while any log is in `runs/check-order26/`.

## Next moves

1. With the answers: run `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order26.py` (about 15 minutes; watch `runs/check-order26/progress.txt`, stop at 5 quiet minutes), then `--read` (prints and the ten D.6 lines).
2. One round: if a D.6 line is not met, report it and change nothing.
3. Final report-back opening with the ten D.6 lines and the order's six "Known and left" lines word for word; force-add the prints file and `progress.txt`; commit, push, open the PR into `final`. Do not merge.
4. Deadline: ready for a PR by 2026-11-27 21:00 Amman. The Sandbox closes 2026-11-28 23:59 CET.

## Other open (hq)

- Order 25a fit check 4: `runs/local/` is read by five walkers; a local run breaks the suite.
- GitHub Actions not starting since 2026-11-25 (billing): Iyas checks "Billing & plans".
