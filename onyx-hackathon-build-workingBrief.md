# Working brief: onyx-hackathon-build

Updated 2026-11-30 (Opus, wrap, on `final-handover-one-chat`). Handover for the next session.

## Objective

Orders 38 (bigger pages, PR #61) and 38b (one hand-over per chat, names, layout, PR #62 stacked on #61) are built and wait for Iyas's look before their merge. Then the freeze tag.

## Open questions

1. PRs #61 and #62: Iyas looks at the pages on the mock, then merges #61 first, then #62, or asks hq for a second round (a new order naming one change).
2. At 1366x768 the staff chat box shows about two messages (it scrolls; nothing cut off). Iyas's call whether that is enough.
3. Fable's read of 39b's bar line 3 (the 6 alone flags, the V flags): hq's.

## Next moves

1. Iyas: close the old mock server on port 8000, start the mock with the line at the end of `docs/report-back/2026-11-30-final-order-38b-handover-one-chat.md`, look at `/` and `/staff`, then `gh pr merge 61 --merge` and `gh pr merge 62 --merge`, and hand the 38 and 38b report-backs to hq.
2. Next session (fresh, Opus): `git checkout final && git pull`, then the freeze tag order (`freeze-tag-order-2026-11-30.md` in hq).

## Notes

- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling).
- Before any paid part, print free memory; this PC sits near 4,900 MB with everything closed.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- The full suite runs one file per process: `docs/report-back/order37-suite/chunk.sh <log> <first> <last>`, four chunks of about 28 files.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run.
- CI `reproduce` is red from the GitHub billing block, not the code.
