# Final order 53: the judges' page branch takes `final` in (Fable, 2026-12-02)

**Why:** order 49 is built (PR #66, branch `final-judges-page`, head `edebbcc`), but the PR cannot merge. `final` moved on (order 46, then PRs #63 and #64, head `715f912`) and four notes files clash. The builds plan ruling, section 3, sets this as its own small task, as order 47 was.

**The one task:** merge `final` into `final-judges-page` so PR #66 can merge with no conflict. No word on the judges' page changes. Check: the page is rebuilt to the same bytes, the full suite is 0 failed, the recorded test chats replay equal.

## The ruling, short

Read for it: order 49 and its report-back; order 47 and its report-back; the builds plan ruling; `git merge-tree` of the two heads (read only, 2026-12-02: conflicts in `CHANGELOG.md`, `onyx-hackathon-build-archive.md`, `onyx-hackathon-build-background.md`, `onyx-hackathon-build-workingBrief.md`, no other file). Nothing was built or run. No research behind it: a merge of our own branches.

1. **Order 49's 2 failed tests do not block PR #66, and they are not "0 failed" either.** Both (`tests/test_live_failures_20.py`, tests 4 and 6) stop at "ctx2-bge-m3: index not built". The search index `kb/index-bilingual/` is kept out of Git (`.gitignore` line 23) and exists only in the main folder. The cause is the folder, shown in the run's own log, not the page. So no research round.
2. **The fix is in this order:** the index folder is copied from the main folder into this worktree before the suite. It is a copy of our own built file, ignored by Git, so nothing enters the repo. Then the suite must be 0 failed, with no exception.
3. **The page's bytes are the check that nothing moved.** After the merge the generator runs again. If it writes other bytes than the branch holds, something `final` brought changed the page: that is a stop, not a commit.
4. Notes files: both sides' entries are kept, in date order, as order 47 did.
5. A merge, never a rebase and never a force-push.

---

## The order

Worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-page`, PR #66. The repo's own Python by its full path, as orders 42c, 42d and 49 did. Built on Opus, in a fresh session. One task, one round. When the report-back is written, the session stops.

**Sources allowed:** this file; orders 47 and 49 with their report-backs; the repo. If something needed is not in them, stop and ask. Nothing from memory.

**Time:** about 30 minutes plus one full suite run (about 20 minutes). One line printed after each numbered step and after each suite file. Nothing new for 10 minutes: stop and report the last line.

### Step 1: fit check, printed before any change

1. `git fetch origin`. Heads of `origin/final` and `origin/final-judges-page`. No tracked change in the folder.
2. `git merge-tree --write-tree --name-only origin/final-judges-page origin/final`: the conflicted files. Any file outside the four notes files named above: **stop and ask**.
3. sha256 of the four files in `docs/judges/`, and of `docs/report.md`, `docs/annex.md`, `docs/site/index.html`.
4. sha256 on `origin/final` of the 12 guarded files order 47's report lists (fit check 4 there: `onyx/live.py`, `onyx/gate.py`, `onyx/agents/*.py`, `rules.json`, `gate_lists.json`, `mandates.json`).
5. `kb/index-bilingual/` in `D:\Projects\engineering\onyx-hackathon-build`: it exists, its size, its file list. `git diff --stat origin/final-judges-page origin/final -- kb/`: printed. If `kb/chunks/` or `kb/manifest.csv` differ between the two heads: **stop and ask** (the index would not fit the merged tree).

### Step 2: the merge

1. `git merge origin/final`. Each conflicted file printed with both sides before it is resolved. Both sides' entries kept, in date order.
2. Copy `kb/index-bilingual/` from the main folder into this worktree. `git status` must not show it.
3. Run `scripts/build_judges_42.py`. sha256 of the four files in `docs/judges/` compared with fit check 3.
4. `tests/test_judges_42.py`.
5. The freeze logs replay (order 37's `replay_check.py`).
6. The full suite, one process per file, with the chunk script order 47 used for a tree that holds order 40c (`order40c-suite/chunk.sh`).
7. Plain push. `gh pr view 66 --json mergeable,baseRefName,headRefOid`.

## Done means (each run, output in the report-back)

1. The five fit check prints.
2. Every conflict: file, the two sides, what was kept.
3. `docs/judges/` after the rebuild: the four sha256 equal to fit check 3. `docs/report.md`, `docs/annex.md`, `docs/site/index.html`: equal too.
4. The 12 guarded files on the branch after the merge: equal to `origin/final`'s.
5. `tests/test_judges_42.py` passes, count printed. `tests/test_adviser_desk_40.py`, `tests/test_adviser_desk_chats_40c.py`, `tests/test_case_close_46.py` pass, counts printed.
6. **The freeze logs replay equal: 131 of 131.**
7. **The full suite: 0 failed.** Counts printed. `tests/test_live_failures_20.py` tests 4 and 6 named as passed.
8. PR #66: `mergeable` printed. **Not merged by the session.**
9. Report-back at `docs/report-back/2026-12-02-final-order-53-judges-page-takes-final-in.md`. It says who answered each stop, by file. Its last lines give Iyas, between `//` lines, each on its own, the two lines he runs in order: `! gh pr merge 66 --merge --repo SHRA1M/onyx-hackathon-build`, then `! gh repo edit SHRA1M/onyx-hackathon-build --default-branch final`.

A check that was not run is reported as not run.

## Limits

- No model call. USD 0. No new dependency.
- No new behaviour, word, page or test. No existing test is edited: a test that fails after the merge is a stop.
- The index is copied, never rebuilt here, and never committed.
- No rebase, no force-push, no merge of a PR by the session.
- Nothing about competitors, the history clean or the old repo goes into any repo file.
- The seven layers of `_reference/llm-agents.md`: all as shipped and untouched; this order adds no call to a model.

## Stop and ask when

- A conflict sits in any file other than the four notes files.
- The rebuilt page differs from the branch's page by one byte.
- A guarded file differs from `origin/final` after the merge.
- A freeze log does not replay equal, or any test fails, the two index tests included.
- Anything here disagrees with the repo.

## For hq (not for the builder)

- Round 2 opens now: #63 and #64 are merged (`715f912`). Two suite windows at most, so: **order 53 and order 48 (closed cases) start now; order 41 v2 (site door) starts when order 53's report is in.** Order 53 is the short one, and order 44 v2 waits on all three.
- Order 49's own result stands as built: links and box as ordered, 8 of 9 done-means met, the suite line carried to this order.
