# Working brief: onyx-hackathon-build

Updated 2026-12-01 (Opus, wrap, on `final-adviser-desk`). Handover for the next session.

## Objective

Three page PRs wait for Iyas's look, stacked: #61 (order 38, bigger pages), #62 (order 38b, one hand-over per chat) and #63 (order 40, the adviser desk at `/adviser`). After his look: merge in that order, then order 40b and the freeze tag.

## Open questions

1. PRs #61, #62, #63: Iyas looks on the mock, then merges #61, #62, #63 in that order, or asks hq for a second round (a new order naming one change).
2. At 1366x768 the staff chat box shows about two messages and the adviser desk thread about one answer (both scroll). Iyas's call whether that is enough.
3. Order 40b (a paid ask through the desk's route, read by Fable): hq writes it after Iyas's look. Until then no figure is said about the desk.
4. Fable's read of 39b's bar line 3 (the 6 alone flags, the V flags): hq's.

## Next moves

1. Iyas: close the old mock server on port 8000 (it still runs code from before orders 38 to 40), start the mock with the line at the end of `docs/report-back/2026-12-01-final-order-40-adviser-desk.md`, look at `/`, `/staff` and `/adviser`, then `gh pr merge 61 --merge`, `62`, `63`, and hand the 38, 38b and 40 report-backs to hq.
2. Next session (fresh, Opus): the order hq gives (40b or the freeze tag, `freeze-tag-order-2026-11-30.md` in hq).

## Notes

- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling).
- Before any paid part, print free memory; this PC sits near 4,900 MB with everything closed.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- The full suite runs one file per process: `docs/report-back/order37-suite/chunk.sh <log> <first> <last>`, four chunks of about 28 files (111 files now).
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. Suite logs are gitignored: `git add -f`.
- CI `reproduce` is red from the GitHub billing block, not the code.
