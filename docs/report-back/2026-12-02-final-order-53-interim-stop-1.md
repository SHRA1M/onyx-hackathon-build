# Final order 53, interim: stop 1 (the judges' page branch takes `final` in)

**Interim.** Built on Opus, 2026-12-02, worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-page`. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-53-judges-page-takes-final-in-2026-12-02.md`. USD 0, no model call.

## In plain words

`final` is merged into the judges' page branch (local commit `8adcbc7`, **not pushed**). Only the four notes files clashed; both sides of each are kept. The code `final` brought is byte for byte `final`'s, and the freeze logs replay 131 of 131. The stop: the page generator could not rebuild the page as it stands. Two things, both answered by nobody yet:

1. **The generator stopped on 6 line numbers.** It checks every copied sentence on its source line. Order 46 (now merged in) added lines to `onyx/live.py` and `onyx/server.py`, so 6 quoted code lines moved down. Same words, new line numbers. The page does not show line numbers; they are only the generator's check.
2. **With the 6 numbers moved, the page differs by one stamp.** `docs/judges/data.js` says "Made by script on 2026-12-02 from commit `39dcce0`." A rebuild writes the commit it was built from, now `8adcbc7`. Nothing else on the page changed. The order says one byte different is a stop.

Both changes are undone in the folder. The page and the generator are the branch's bytes again.

## Questions for hq (stop 1)

1. May the build move the 6 line numbers in `scripts/build_judges_42.py` (90→93 and 805→818 in `onyx/live.py`; 99, 100, 101, 102 → 103, 104, 105, 106 in `onyx/server.py`)? The words stay the same. The background's recorded trap does this for hq files. Diff: `docs/report-back/order53/proposed-line-numbers.diff.txt`.
2. The page's stamp line: commit the rebuilt `data.js` with the new commit (`39dcce0` → the merge commit, the only byte change), or keep the branch's `data.js` as it is (`39dcce0`) and leave the generator's output uncommitted?
   - Fact for the ruling: with the 6 numbers moved and the new stamp, `tests/test_judges_42.py` passes 36 of 36, including `test_the_committed_page_is_what_the_script_writes` and `test_a_second_run_writes_the_same_bytes`. The repo's own test leaves the stamp out of its comparison.
   - Without the move, after the merge, 3 of its tests error (`test_a_second_run_writes_the_same_bytes`, `test_the_committed_page_is_what_the_script_writes`, `test_every_copied_sentence_is_found_word_for_word_on_its_line`); 33 pass.

## A fact the order did not have

`origin/final` moved during step 1: Iyas's merge of PR #68 (order 47's wrap, `a5bbcc0`) landed after the fit check printed `715f912`. `a5bbcc0` changes only three notes files (archive +17, background, brief), all three already in the four that clash. `git merge-tree` against `a5bbcc0`: the same four files, no other; `kb/` equal; the guarded files untouched. I merged `a5bbcc0` (a merge of `715f912` would have left PR #66 still clashing with `final`). Taken by the builder, not ruled.

## Done means, as far as run

1. **Fit check** (all printed before any change):
   - Heads: `origin/final` `715f912b1a61770a94c8c71dfc73854654b1a8a5` at the check, `a5bbcc04c5a5a487f62951bcb02a1c6584e162c7` at the merge (above); `origin/final-judges-page` `edebbcc341b23ef6d94b64a961309b8ec1dd081a` = local. Tracked changes: 0.
   - `git merge-tree --write-tree --name-only`: `CHANGELOG.md`, `onyx-hackathon-build-archive.md`, `onyx-hackathon-build-background.md`, `onyx-hackathon-build-workingBrief.md`. No other file.
   - Page sha256 (branch): `data.js` `624dab43…a7aa23`, `index.html` `278eeb70…f9bf0c`, `judges.css` `a594f1f5…2a728c`, `judges.js` `a5aeec86…453dd3`; `docs/report.md` `72d5faf0…dbf6`, `docs/annex.md` `ebe215db…f4`, `docs/site/index.html` `4f8cc694…96`. Full hashes: `docs/report-back/order53/sha-after.txt` (first block, taken before any rebuild wrote).
   - Guarded files on `origin/final`: the 12 hashes equal order 47's report line for line (`live.py` `bf624471…`, `gate.py` `46eb0da7…`, seven `onyx/agents/*.py`, `rules.json` `e4e09981…`, `gate_lists.json` `12a1eed9…`, `mandates.json` `a04d3410…`).
   - `kb/index-bilingual/` in the main folder: exists, 15 MB, 24 files (list: `docs/report-back/order53/fitcheck-index.txt`). `git diff --stat origin/final-judges-page origin/final -- kb/`: empty.
2. **Conflicts** (both sides printed: `docs/report-back/order53/conflicts.txt`):
   - `CHANGELOG.md`: branch's 2026-12-02 (49, 42d, 42c, 42b) and 2026-12-01 (42 v2) entries; `final`'s 2026-12-02 (46) and 2026-12-01 (40c, 40). Kept all, under one heading per date. No line of either side lost (checked by line sets).
   - Archive: branch's seven entries (42 v2 to 49), `final`'s five (40, 40c, 45, 46, 47). Kept all twelve, in date order. 1,836 lines = base 1,719 + 56 (`final`) + 61 (branch).
   - Background: header rewritten to this order; `final`'s merged list kept (head now `a5bbcc0`); the branch's PR #66 line kept, its "conflicts, waits for Iyas's go" part replaced by order 53's merge; the separate 38/38b/46 line dropped (`final`'s merged list holds it); Next action rewritten.
   - Brief: one version for today, as order 47 did: both sides' open questions and notes kept (the index note now says copy it).
3. Page after the rebuild: **stop 1** (above). Not equal: `data.js` stamp only. The other three page files and report, annex, site: equal.
4. Guarded files on the branch after the merge: **12 of 12 equal** to `final` (`docs/report-back/order53/sha-after.txt`).
5. Tests (with the 6 numbers moved): `tests/test_judges_42.py` 36 passed; `tests/test_adviser_desk_40.py` 7 passed; `tests/test_adviser_desk_chats_40c.py` 6 passed (repo Python with `uv run --no-project --with playwright==1.57.0`); `tests/test_case_close_46.py` 13 passed. Prints: `docs/report-back/order53/tests-short.txt`, `test-judges-restored.txt`.
6. **Freeze logs replay: 131 of 131 whole and equal** (`docs/report-back/order53/replay.log`).
7. Full suite: **not run** (waits for the ruling). The index is copied into the worktree (`git status` does not show it; `.gitignore:23`).
8. PR #66: **not pushed, not merged.** The merge commit `8adcbc7` is local only.

## Who answered each stop

- Stop 1 (generator line numbers and page stamp): open, for hq.

## Next, after the ruling

Apply the ruling in this worktree, rebuild, run the full suite (one process per file, Playwright layered for the 40c file), push `final-judges-page`, `gh pr view 66`, write the final report-back with Iyas's two lines.
