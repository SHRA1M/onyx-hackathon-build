# Working brief: onyx-hackathon-build

Updated 2026-11-30 (Opus, wrap, on `final-answer-beside-gap`). Handover for the next session.

## Objective

Final order 36 is built, run (22 chats on our key, USD 6.51) and reported. It waits for the push, the PR into `final`, and Fable's read.

## Open questions

1. Push and PR: Iyas's go (the push was not made this session).
2. For Fable (in the report): Q8's deadline still `tdra-cpr-v2-en:3.9`, 2 years, in 5 of 6 chats; the 15 answers now shown to staff, to read against the key.

## Next moves

1. On Iyas's "push": `git push -u origin final-answer-beside-gap`, then a PR into `final` (body from the report-back). No merge, no tag.
2. Iyas hands `docs/report-back/2026-11-29-final-order-36-answer-beside-gap.md` to hq.

## Notes

- Before any paid part, print free memory; this PC sits near 4,900 MB with everything closed.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- The full suite runs one file per process: `docs/report-back/order36-suite/suite.sh`.
