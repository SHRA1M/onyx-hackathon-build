# Final order 53: the judges' page branch takes `final` in (report-back)

Built on Opus, 2026-12-02, worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-page`. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-53-judges-page-takes-final-in-2026-12-02.md` (filed as `docs/work-orders/2026-12-02-final-order-53-judges-page-takes-final-in.md`). USD 0, no model call, no new dependency, no test edited.

## In plain words

`final` is merged into the judges' page branch, and PR #66 now shows "mergeable" into `final`. Only the four notes files clashed; both sides of each are kept. The code `final` brought is byte for byte `final`'s. After the merge the page generator needed 6 line numbers moved (order 46 added lines above six quoted code lines); with that, the rebuilt page differs from the branch's page in one line only, the stamp that names the commit it was built from. The full suite is 0 failed, the two index tests included, and the freeze logs replay 131 of 131. PR #66 is not merged: that is Iyas's line at the end.

`final` moved twice during the order. Order 47's wrap (`a5bbcc0`) landed before the first merge. Then order 48 (`7d1c87a`, PR #69) landed after the first push. By the ruling's answer 5 it was merged too (`3af8221`, only `CHANGELOG.md` clashed, both entries kept), the page rebuilt (stamp line only again), and the full suite and the replay ran again on that tree: 0 failed, 131 of 131. The final state is in "Second merge" below; PR #66 head `68bb61a` is "mergeable".

## Who answered each stop

- Stop 1 (generator line numbers; the page's stamp line): answered by Fable, `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-53-stop-1-ruling-2026-12-02-fable.md`. Interim report: `docs/report-back/2026-12-02-final-order-53-interim-stop-1.md`.

## Departures from the order

- **The head merged is `a5bbcc0`, not `715f912`.** Iyas's merge of PR #68 (order 47's wrap, three notes files only) landed on `final` during step 1. Upheld by the ruling, answer 4.
- **Six line numbers in `scripts/build_judges_42.py`** (ruling answer 1): `onyx/live.py` 90→93, 805→818; `onyx/server.py` 99, 100, 101, 102 → 103, 104, 105, 106. No word changed.
- **Done-means 3 as amended** (ruling answer 3): one changed line in `docs/judges/`, the stamp.
- **The stamp names `5bc807e`**, the branch head the page was built on: the merge commit `8adcbc7` plus the two interim-report commits (report files and the filed order only). That is how every earlier build of this page was stamped (the commit checked out at the build).
- **The suite ran with the repo's Python by full path and Playwright layered on** (`uv run --no-project --python <main .venv python> --with playwright==1.57.0`), script `docs/report-back/order53/chunk53.sh`: order 46's worktree chunk script with the 40c script's Playwright line, because the repo's Python has no Playwright and the worktree has no `.venv` of its own.

## Done means

**1. Fit check** (printed before any change; detail in the interim report):
- Heads: `origin/final` `715f912b1a61770a94c8c71dfc73854654b1a8a5` at the check, `a5bbcc04c5a5a487f62951bcb02a1c6584e162c7` at the merge and at the push; `origin/final-judges-page` `edebbcc341b23ef6d94b64a961309b8ec1dd081a` = local. Tracked changes: 0.
- `git merge-tree --write-tree --name-only`: `CHANGELOG.md`, `onyx-hackathon-build-archive.md`, `onyx-hackathon-build-background.md`, `onyx-hackathon-build-workingBrief.md`. No other file (same four against `a5bbcc0`).
- Page sha256 before: `data.js` `624dab43ea57c9ad94de5024fc27533e8f4a2ce1721b7b63a2feeb2854e7aa23`, `index.html` `278eeb70e919af577f90d9ac730ac0b309191d11f4460eb4225379e640f9bf0c`, `judges.css` `a594f1f5442551d1ee6612684ea75556731f018275fba9284d8357a2c7d6728c`, `judges.js` `a5aeec86255fd453be95a10486904f9697c3ca2ad570c66a2b7c09ec39453dd3`, `docs/report.md` `72d5faf09d7ea5f4e38b922ceb064e3ecf98cd3a2a58a67a105355896a41dbf6`, `docs/annex.md` `ebe215dbed7728c51b35686fd128544f587314a86f9e52b1025662404c1cf3f4`, `docs/site/index.html` `4f8cc694a0b2c7937ce1524a52f236bc12ef22c377f3f82cbfc30411bb119e96`.
- Guarded files on `origin/final`: the 12 hashes equal order 47's report, line for line.
- `kb/index-bilingual/` in the main folder: exists, 15 MB, 24 files (`docs/report-back/order53/fitcheck-index.txt`). `git diff --stat origin/final-judges-page origin/final -- kb/`: empty.

**2. Conflicts** (both sides printed whole: `docs/report-back/order53/conflicts.txt`). Merge commit `8adcbc7` (parents `edebbcc`, `a5bbcc0`).
- `CHANGELOG.md`: branch's 2026-12-02 entries (49, 42d, 42c, 42b) and 2026-12-01 (42 v2); `final`'s 2026-12-02 (46) and 2026-12-01 (40c, 40). All kept, one heading per date. No line of either side lost.
- Archive: branch's seven entries (42 v2 to 49) and `final`'s five (40, 40c, 45, 46, 47). All twelve kept, in date order; 1,836 lines = base 1,719 + 56 + 61.
- Background: header for this order; `final`'s merged list kept (head `a5bbcc0`); the branch's PR #66 line kept, its "conflicts, waits for Iyas's go" part replaced by this merge; the branch's separate 38/38b/46 line folded into `final`'s merged list; Next action rewritten.
- Brief: one version for today, as order 47 did; both sides' open questions and notes kept.

**3. `docs/judges/` after the rebuild** (`docs/report-back/order53/page-after-rebuild.txt`). `git diff edebbcc -- docs/judges/`: one file, one line:

```
- "fixed": "Every figure on this page was measured. The file it comes from is named under it. Made by script on 2026-12-02 from commit 39dcce0.",
+ "fixed": "Every figure on this page was measured. The file it comes from is named under it. Made by script on 2026-12-02 from commit 5bc807e.",
```

Equal sha256: `index.html`, `judges.css`, `judges.js`, `docs/report.md`, `docs/annex.md`, `docs/site/index.html`. Generator: 377 copied texts, 0 not found; paths named, 0 missing; a second build wrote the same bytes. Commit `bc8e3e3`.

**4. Guarded files after the merge: 12 of 12 equal to `final`** (`live.py`, `gate.py`, seven `onyx/agents/*.py`, `rules.json`, `gate_lists.json`, `mandates.json`; `docs/report-back/order53/sha-after.txt`).

**5. Named tests** (inside the full suite, `docs/report-back/order53/suite.log`): `tests/test_judges_42.py` 36 passed; `tests/test_adviser_desk_40.py` 7 passed; `tests/test_adviser_desk_chats_40c.py` 6 passed; `tests/test_case_close_46.py` 13 passed.

**6. Freeze logs replay: 131 of 131 whole and equal** (order 37's `replay_check.py`, `docs/report-back/order53/replay.log`: `ALL: 131 logs, 131 whole and equal, 0 not`). Run on the merge before the 6-number move; that move touches only the page generator, which the replay does not use.

**7. Full suite: 0 failed.** 114 files, one pytest process per file, two halves in parallel (about 12 and 30 minutes): **3,274 passed, 0 failed, 0 errors**, 34 skipped, 10 xfailed (`docs/report-back/order53/suite-totals.txt`). The 34 skipped are the same count as order 49's run in this worktree. The index was copied into the worktree first (`.gitignore:23`; `git status` does not show it). `tests/test_live_failures_20.py`: 20 passed; by name (`live-failures-20-named.txt`): `test_4_the_log_cannot_be_written PASSED`, `test_6_a_restart_keeps_the_old_log PASSED`.

**8. PR #66** after a plain push (`edebbcc..bc8e3e3`): `{"baseRefName":"final","headRefOid":"bc8e3e31affc31d33e044163ad48c1191939bba1","mergeable":"MERGEABLE","state":"OPEN"}`. `origin/final` checked again before the push: still `a5bbcc0`. **Not merged by the session.** (This report is pushed after that print, so the PR head moves to the report commit.)

## Second merge (ruling answer 5): `final` `7d1c87a` (order 48)

- `git fetch` after the first push: `origin/final` `a5bbcc0..7d1c87a` (order 48: `onyx/data/page_text.json`, `onyx/pages/page.css`, `onyx/pages/staff.js`, `scripts/shots_closed_cases_48.py`, `tests/test_closed_cases_number_48.py`, its report files, `CHANGELOG.md`). PR #66 showed `CONFLICTING`. `git merge-tree`: `CHANGELOG.md` only.
- Merge `3af8221` (parents `a641c5c`, `7d1c87a`). `CHANGELOG.md`: the branch's 2026-12-02 entries and order 48's entry, both kept; no line of either side lost. Both sides printed: `docs/report-back/order53/conflicts-2.txt`.
- It touches `onyx/` and `scripts/`, so the page was rebuilt (`build-2.txt`: 377 copied texts, 0 not found). `git diff edebbcc -- docs/judges/`: one line, the stamp, now `... from commit 3af8221.`; `index.html`, `judges.css`, `judges.js`, report, annex, site: equal (`page-after-rebuild-2.txt`). Commit `68bb61a`.
- Guarded files: 12 of 12 equal to `7d1c87a` and to `715f912`.
- Full suite again on `68bb61a`. A first try ran both halves together and was stopped by Claude Code for low memory after 8 files (nothing failed; one line cut); every leftover process was stopped. Iyas said go to re-run one half at a time: **115 files, 3,278 passed, 0 failed, 0 errors**, 34 skipped, 10 xfailed, no cut line (`suite2.log`, `suite2-totals.txt`). Named: `test_judges_42.py` 36, `test_adviser_desk_40.py` 7, `test_adviser_desk_chats_40c.py` 6, `test_case_close_46.py` 13, `test_closed_cases_number_48.py` 4, `test_live_failures_20.py` 20 (`test_4_the_log_cannot_be_written PASSED`, `test_6_a_restart_keeps_the_old_log PASSED`, `live-failures-20-named-2.txt`).
- Replay again: `ALL: 131 logs, 131 whole and equal, 0 not` (`replay-2.log`).
- `origin/final` checked again before the push: still `7d1c87a`. Plain push `a641c5c..68bb61a`. `gh pr view 66`: `{"baseRefName":"final","headRefOid":"68bb61a1be8d8ddb9ab92c82add89420fbec1e67","mergeable":"MERGEABLE","state":"OPEN"}`. **Not merged by the session.** This report's commit is pushed after that print.

## Open for hq

- The ruling's "seen, not ruled" item stays on the list for Iyas's look at the judges' page: the security table copies the background's demo-day line (`--chat-usd 10 --day-usd 50 --visitor-chats 20`), while the builds plan ruling (2026-12-02) set other demo-day count limits for order 50; after order 50.
- The background file is 30,239 characters after the merge, over the 30,000 limit; the next wrap moves the least current lines to the archive.

## Iyas's two lines, in order

//
! gh pr merge 66 --merge --repo SHRA1M/onyx-hackathon-build
//

//
! gh repo edit SHRA1M/onyx-hackathon-build --default-branch final
//
