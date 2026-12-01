# Working brief: onyx-hackathon-build

Updated 2026-12-01 (Opus, wrap, on `final-adviser-desk-chats`). Handover for the next session.

## Objective

Four page PRs wait for Iyas's look, stacked: #61 (order 38, bigger pages), #62 (order 38b, one hand-over per chat), #63 (order 40, the adviser desk at `/adviser`) and #64 (order 40c, the desk lists the open customer chats). After his look: merge in that order, then order 40b and the freeze tag.

## Open questions

1. PRs #61 to #64: Iyas looks on the mock, then merges #61, #62, #63, #64 in that order, or asks hq for a second round (a new order naming one change).
2. Order 40c: hq confirms the sixth key `desk_chats_count_one` (the order's one-chat words in their own entry).
3. At 1366x768 the staff chat box shows about two messages and the adviser desk thread about one answer (both scroll). Iyas's call whether that is enough.
4. Order 40b (a paid ask through the desk's route, read by Fable): hq writes it after Iyas's look. Until then no figure is said about the desk.
5. Fable's read of 39b's bar line 3 (the 6 alone flags, the V flags): hq's.

## Next moves

1. Iyas: close any old mock server on port 8000, start the mock with the line at the end of `docs/report-back/2026-12-01-final-order-40c-adviser-desk-chats.md`, look at `/`, `/staff` and `/adviser`, then `gh pr merge 61 --merge`, `62`, `63`, `64`, and hand the 38, 38b, 40 and 40c report-backs to hq.
2. Next session (fresh, Opus): the order hq gives (40b or the freeze tag, `freeze-tag-order-2026-11-30.md` in hq).

## Notes

- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling).
- Before any paid part, print free memory; this PC sits near 4,900 MB with everything closed.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- The full suite runs one file per process: `docs/report-back/order37-suite/chunk.sh <log> <first> <last>`, four chunks of about 28 files (112 files now; with playwright on the path, `docs/report-back/order40c-suite/chunk.sh`).
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. Suite logs are gitignored: `git add -f`.
- CI `reproduce` is red from the GitHub billing block, not the code.
