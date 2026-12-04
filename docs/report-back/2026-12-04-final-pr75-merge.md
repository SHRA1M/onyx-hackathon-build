# Report-back: PR #75 takes `final` in and merges (Opus, 2026-12-04)

Task from Iyas (in chat, no hq order file): bring `origin/final` into PR #75 (branch `final-staff-adviser-layout`, orders 57, 61 and 63), resolve the conflicts on `final`'s side except the staff and case-number changes of orders 61 and 63, rebuild `docs/judges/` by order 55's rule, run every test file that reads a changed file plus `tests/test_judges_42.py`, then the key scan last. If all pass, merge PR #75 the way PR #76 was merged.

Worktree `D:\Projects\engineering\onyx-server`. No model call, USD 0.

## In plain words

PR #75 is merged. `final` is now `92d55a9` (merged 2026-12-04 02:14 UTC). The staff and adviser desk layout (order 57), the plain "why this case is here" line with clause links (order 61) and the "Case 1, Case 2" numbers (order 63) are in `final`, next to the customer cards (orders 56, 60) and the judges' page work (orders 58, 59, 64). Every check passed. No word on any page changed in the merge except what the orders already made.

## Commits

| Commit | What |
|---|---|
| `2d6f23a` | merge of `origin/final` (`6b95eda`, 18 commits) into `final-staff-adviser-layout` |
| `cc71316` | `docs/judges/` rebuilt on the merge commit: the stamp line only |
| `1949a5c` | test list and test log (`docs/report-back/pr75-merge/`) |
| `92d55a9` | GitHub merge commit of PR #75 into `final` (`gh pr merge 75 --merge`, as #76 was: `e029271`) |

## Every conflict

| File | Branch side | `final` side | Kept |
|---|---|---|---|
| `onyx/data/page_text.json` | new keys for the staff page and cases (orders 61, 63: `all_cases`, `case_why_*`, `case_act_*`, `case_number`, `case_law_heading`, `case_code_reasons`, `case_log_id`, `case_lang_ar`) and the adviser desk (order 57: `adviser_desk_about`, `adviser_desk_empty`); `cards_above` and `cards_below` as on the merge base | new `cards_above` and `cards_below` text (orders 56, 60) | the branch's new keys and `final`'s two card lines. The branch had not changed the card lines (equal to the base `cfc4aa7`), so `final`'s are the real change. The two order 57 keys are kept because the adviser page reads them; they were new keys, not a clash with `final`. JSON parses; 0 CR. |
| `docs/judges/data.js` | built from an older commit | built by order 64 | `final`'s, then rebuilt (below) |
| `CHANGELOG.md` | entries for orders 63, 61, 57 | entries for orders 64, 59, 58, 60, 56 | both, the branch's first |
| `onyx-hackathon-build-archive.md` | order 61 entries | orders 58/59 and 56/60 entries | both |
| `onyx-hackathon-build-background.md` | "Open" list and "Next action" as of order 61 | as of order 64 | `final`'s, plus the branch's one "Order 61 ..." line in "Open" |
| `onyx-hackathon-build-workingBrief.md` | order 61's | order 64's | `final`'s |

## Checks

### 1. Judges' page rebuilt by order 55's rule

`scripts/build_judges_42.py` on the merge commit `2d6f23a`:

```
[check] copied texts: 477, not found: 0
[check] paths named: missing 0
[done] wrote D:\Projects\engineering\onyx-server\docs\judges from commit 2d6f23a (2026-12-03)
```

No quoted line had moved, so no line number was changed in the generator. `git diff origin/final -- docs/judges/`:

```
 docs/judges/data.js | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
- "fixed": "... Made by script on 2026-12-03 from commit 2ed8f6f.",
+ "fixed": "... Made by script on 2026-12-03 from commit 2d6f23a.",
```

A second run: "second build: same bytes" (sha256 of the four files equal):

```
4c30a87808de92e5943b6b89af3465d9aee7ada05d307ae4b39692f8ef1fede5 *docs/judges/data.js
0d632fab3ffc0b02aad6c51a256b5792bab18f98dc6c84f99147c1b98f06d57e *docs/judges/index.html
7ea1f777426a0299ef0ca519b6cd0d4b76eea6ede71c18cb335dc5c7e54cb47f *docs/judges/judges.css
c534ccdead11c81794d528a1dfabde901d78d52478053e0318cee8ddf2a165ce *docs/judges/judges.js
```

### 2. Test files that read a changed file: 65, all passed

Changed files (either side of the merge, outside notes and report-backs): `docs/judges/*`, `onyx/data/page_text.json`, `onyx/live.py`, `onyx/server.py`, `onyx/pages/` (`adviser.html`, `chat.js`, `customer.html`, `page.css`, `staff.html`, `staff.js`), `scripts/build_judges_42.py`, order 57's work order and the orders' shot and walk scripts.

List (`docs/report-back/pr75-merge/files-to-run.txt`): order 61's 63 files (`order61/files-to-run.txt`, which also counts tests that reach `onyx/server.py` and `onyx/live.py` through `onyx/__main__`), plus `tests/test_case_numbers_63.py` and `tests/test_customer_cards_56.py` (found by name search), with `tests/test_judges_42.py` in it. The key scan was kept out of the list and run last.

Run: order 61's runner `docs/report-back/order61/chunk61b.sh`, one pytest process per file, the main folder's Python. Full log: `docs/report-back/pr75-merge/tests.log`.

**65 files: 1281 passed, 2 skipped, 0 failed.** `tests/test_judges_42.py`: 44 passed. The 2 skipped are in `tests/test_gaps.py` (98 passed, 2 skipped), as in order 61's run.

### 3. Key scan, last, on the committed files

After commit `1949a5c`: `tests/test_pipeline_security.py`: **5 passed in 30.07s**.

### 4. Merge

Before: `origin/final` still `6b95eda`; branch pushed by explicit refspec; GitHub: `MERGEABLE`, head `1949a5c`. `gh pr merge 75 --merge`: `MERGED 92d55a93064229883220a1b59d061265b4fcd21a`. New `final` head: **`92d55a9`**.

## Not run

- The full suite (121 files): not run; the task named the affected files only. Order 60's rule still stands: one session on `final` runs the full suite and the freeze-log replay once orders 59 to 62 are merged. Order 62 is not in `final` yet.
- No browser walk and no shots: the task did not ask for them.
- No freeze-log replay this time (order 61 ran it: 131/131).

## Departures

- This report-back was written after the merge, on a new branch `final-pr75-report` from `final` `92d55a9`, because a commit on the merged branch never reaches `final`. It goes in by its own PR.
- A stray `.venv` was created in the worktree by a `uv run` call (gitignored, never committed) and deleted; every check used the main folder's Python.

## For hq

1. Open PRs into `final` left: #65 (order 43 v2, step player, worktree `onyx-player`); the wrap PRs #71 and #77; this report's PR.
2. The status files on `final` (background, brief) still describe PR #75 as open. The next wrap on `final` brings them up to date.
