# Working brief: onyx-hackathon-build

Updated 2026-11-26 (Opus, wrap). Handover for the next session.

## Objective

Finish final order 25b-1 (the words and the buttons) on branch `final-words-buttons`. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1-words-and-buttons-2026-11-26.md`. Interim report-back: `docs/report-back/2026-11-26-final-order-25b-1-words-buttons-interim.md`.

## Next moves

1. Add `agreed_sentences=False` to the session helpers of `tests/test_prompt_v6_3.py` to `v6_6.py` (they pin the old "with staff" sentence).
2. Read and fix `tests/test_site.py`'s 2 failures (cause not read yet).
3. Full suite, one file per process, to 0 failed.
4. Fresh Sandbox key (the saved one is refused from 23:32 UTC 2026-11-26; Iyas signs in to the AWS console in Chrome).
5. `scripts/check_words_buttons.py --first`, then `--rest`, then `--print`; G.3's eight lines from the prints; force-add the prints and `progress.txt`.
6. Final report-back, PR into `final`. Do not merge.

## Open questions (for Fable, in the interim report)

- `_answer`'s fall-through shows the "no reply" sentence with no case behind it.
- The refusal hand-over's reason is not in `gate.HANDOVER_WHY`, so its staff text is the deny-by-default one.
- Earlier check folders commit `http.jsonl`, which CI's chain check would read as a log.
