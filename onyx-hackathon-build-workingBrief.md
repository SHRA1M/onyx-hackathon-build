# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, wrap after order 59 was built; worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-readable` `c0ceefb`, pushed; PR #74 into `final` `cfc4aa7`). Handover for the next session.

## Objective

Orders 58 and 59 (the judges' page readable, then in plain words) are done in one PR, #74. They wait for hq's read of the report-back and Iyas's one look. No build is open in this worktree.

## Open questions

1. hq (order 59): the Readiness table's source line names `kb/sources/itu-readiness-dimensions.json`, which is gitignored. Keep it, or name it another way?
2. hq (order 59): accept the edit to `test_42b_every_block_before...` (it lifts out the new lines and the rewritten Readiness table, then compares the rest), or revert and stop?
3. Iyas's look: on a phone, the old map label "161 clauses, 21 documents" sits 1 px from its box edge.
4. hq (order 44 v2 stop 4 ruling): add "the key scan runs last" to a build-window rule list.
5. hq, after 2026-12-09: one small order on `walk_look_mic` A.7d's comparison point.

## Next moves

1. Hand the report-back to hq: `docs/report-back/2026-12-03-final-order-59-judges-plain-words.md`.
2. Iyas looks at http://127.0.0.1:8000/judges/ (mock start line at the end of that file), then merges PR #74.
3. The next order for this page comes from hq as a new dated order (order 62 renames the "Judges" tab with the bar).

## Notes

- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` set to the worktree, `PYTHONIOENCODING=utf-8` for the generator. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`.
- The generator copies every new word from an order by line number (`C(ref, line, text)`); a word not found on its line stops the build.
- The key scan reads committed files: run `tests/test_pipeline_security.py` after the last commit, before the push.
- Text with backslashes goes through the Write or Edit tool, never a Bash heredoc (the shell turns a double backslash into one).
- Push by explicit refspec: `git push origin final-judges-readable:final-judges-readable`.
