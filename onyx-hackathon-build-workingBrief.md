# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, wrap after order 60; worktree `D:\Projects\engineering\onyx-pages`, branch `final-customer-cards`, pushed; PR #76 into `final` `cfc4aa7`). Handover for the next session.

## Objective

Orders 56 and 60 (the customer cards) are done and wait for Iyas's one look and his merge of PR #76. No build is open in this worktree.

## Open questions

1. Iyas: look at the customer cards (start line at the end of `docs/report-back/2026-12-03-final-order-60-customer-cards-story.md`), then merge PR #76.
2. hq: at 1366 x 768 every card hides its TRY ASKING line until scrolled inside (103 to 257 px). Noura's card hides 3 px at 1920 x 1080.
3. hq (44 v2 stop 4 ruling): add "the key scan runs last" to a build-window rule list.
4. hq (44 v2 stop 3 ruling), after 2026-12-09: one small order on `walk_look_mic` A.7d's comparison point.
5. hq (order 50): the adviser desk and the judges' page do not fit a phone.
6. Other worktrees: PR #74 (58, 59), #75 (57), #65 (step player) wait for Iyas.

## Next moves

1. Hand order 60's report-back to hq.
2. After orders 59 to 62 are merged: one session on `final` runs the full suite and the freeze-log replay (order 60's rule).
3. Then the freeze tag, by `freeze-tag-order-2026-11-30.md` in hq.

## Notes

- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` set to the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`. Test runners without it skip `test_adviser_desk_chats_40c.py` and `test_closed_cases_number_48.py` whole.
- `scripts/walk_customer_cards_56.py --shots <folder>` writes an order's own shots; without it, order 56's.
- `walk_look_mic.py` passes for an order when the only misses are the accepted A.7d lines (11 by 44 v2's stop 3 ruling).
- The key scan reads committed files: run `tests/test_pipeline_security.py` after the last commit, before the push.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. `*.txt` and logs are gitignored: `git add -f`.
- Push this branch by explicit refspec: `git push origin final-customer-cards:final-customer-cards`.
- Claude Code's tools turn a typed backslash-u escape into the character; build a backslash with `chr(92)` in Python when the escape itself is needed.
