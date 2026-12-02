# Final order 42 v2, the judges' page: FINAL (2026-12-01, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42-v2-judges-page-2026-12-01.md`. Stop 1 answers: `final-order-42-v2-stop-1-ruling-2026-12-01-fable.md`. Stop 2 answers: `final-order-42-v2-stop-2-ruling-2026-12-01-fable.md` (both in the same hq folder). Interims: `docs/report-back/2026-12-01-final-order-42-v2-judges-page-interim.md` (stop 1), `docs/report-back/2026-12-01-final-order-42-v2-judges-page-interim-2.md` (stop 2).
Worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-page`, from `final` at `e07999d`. No model call, USD 0.

## In plain words

The judges' page is done: `docs/judges/index.html`, one page with ten sections, opened from the file on disk. It is made by `scripts/build_judges_42.py` from the repo's data and from sentences copied word for word. The report, the annex and the site are back exactly as submitted, as stop 2 ruled; the way in is the README's "Start here" block. The new tests caught two faults in the generator, both fixed before the page was committed (below). PR into `final`, not merged.

## What the page holds (five lines)

1. Standards: the report's Y.3172 table, all 13 Readiness 2.0 dimensions marked, the other ITU texts used, ITU's reference code ("not run"), the two gaps addressed to ITU.
2. Error scenarios: the unseen U and V results first, then the S1 to S5 table against the frozen keys, then the misses.
3. The law, the foreign rules per gap and where each is used, the 15 gaps and 2 candidates: tables made from `kb/manifest.csv`, `kb/chunks/` and `onyx/data/gaps.json` at each build.
4. Dialect and limits (dialect line first), then the menu line, then Figures, Security, Knowledge base and search, Agents and reuse.
5. Under every table: "Source:" and the repo paths; where the text rests on hq's files, the ruling's line for a read or for design notes.

## Sections and word counts (every word on the page, cells and source lines included)

| # | Section | Words |
|---|---|---|
| 1 | Standards | 990 |
| 2 | Error scenarios | 908 |
| 3 | The law followed | 953 |
| 4 | Foreign rules | 1764 |
| 5 | Gaps in the law | 379 |
| 6 | Dialect and limits | 423 |
| 7 | Figures | 636 |
| 8 | Security | 375 |
| 9 | Knowledge base and search | 219 |
| 10 | Agents and reuse | 980 |
| | Total | 7627 |

## What this session did (stop 2 answers)

1 to 3. `docs/report.md`, `docs/annex.md`, `docs/site/index.html`: put back with `git checkout final --`. `git diff final -- docs/report.md docs/annex.md docs/site/index.html`: empty.
2. The annex correction is on the page, "Dialect and limits", under "Correction to the submitted annex", the ruling's line word for word. Checked first: annex lines 314 to 315 hold "Readiness dimensions per document"; `kb/manifest.csv` has 108 rows, `itu_dimensions` non-empty in 0, `node` column present.
4. README: the "entry as submitted" line now reads "... (branch `main`); its report, annex and site are unchanged. Everything since is on this branch." (The ruling's sentence, with order 42's "Everything since is on this branch." kept after it.) The three test edits, one line each:
   - `tests/test_gaps.py:116`
     old: `assert headings[:5] == ["For the reviewer", "Three things to look at first", "What Mizan is", "Why", "Gap register"]`
     new: `assert headings[:6] == ["Start here (final, 9 December 2026)", "For the reviewer", "Three things to look at first", "What Mizan is", "Why", "Gap register"]  # order 42 v2`
   - `tests/test_pages_grounding_readme.py:225`
     old: `assert headings[:5] == ["For the reviewer", "Three things to look at first", "What Mizan is", "Why",`
     new: `assert headings[:6] == ["Start here (final, 9 December 2026)", "For the reviewer", "Three things to look at first", "What Mizan is", "Why",`
   - `tests/test_task_51.py:136`
     old: `top = README[:README.index("## For the reviewer")]`
     new: `top = README[README.index("\n# Mizan\n"):README.index("## For the reviewer")]  # order 42 v2: after the "Start here" block`
5. Source lines: reads of recorded answers keep "The read is the team's own and its file is kept outside the repository." The three design descriptions (where Mizan sits, the connections stories, the reuse layers) now end "Source: <repo paths>, the team's design notes, kept outside the repository." (with no repo path: "Source: the team's design notes, kept outside the repository.").
6. Agents ruling row 3 stays out.
7. The S1 to S5 column is "What the frozen key expects Mizan to do"; under the table, "What Mizan did in the recorded runs is in the Figures section."
8. The adviser line is the ruling's new line. The check, printed by the generator at every build: 40 documents on the adviser's list, 15 with chunks, 143 chunks, not VERIFIED: 0. Per document: `tdra-cpr-v2-en` 71, `pdpl-45-2021-en` 24, `licence-2-2026` 9, `etransactions-46-2021-en` 9, `consumer-law-15-2020-en` 5, `spam-calls-v4-en` 5, `cabinet-66-2023-en` 4, `child-digital-safety-26-2025-en` 4, `cabinet-56-2024-en` 3, `telecom-law-3-2003-en` 2, `decision-16-2026-ar` 2, `itu-t-y3172` 2, `cabinet-57-2024-en` 1, `qos-v3-en` 1, `cybercrimes-34-2021-en` 1, all VERIFIED; the other 25 have no chunk (the foreign texts among them). Full list: `docs/report-back/order42-suite/build.txt`. No stop.

## Two faults found by the new tests, fixed in the generator

- **Subject gates read 8 on the page.** The count took only the verbs that start a line in `GATES`. Now it counts the distinct gate functions across the verbs: **17**, the figure fit check 4 confirmed. The test checks it against `onyx.gate.GATES`.
- **The forbidden-words check could never fire.** The script held two backspace bytes where `\b` was meant. Now it matches whole words (so "networks including" in an ITU title is not "works in"). The page holds none of the six.
- Also: removing the report's 2-line banner moved the report and annex lines the script copies from by 2; and hq's `mizan-background.md` lines 114 and 118 moved to 112 and 123 (same words). The line numbers in the script were moved; every text is still found word for word.

## Done means, each run

1. `git diff final --stat`: printed below (last commit). Nothing under `onyx/`, `kb/`, `runs/`, `docs/player/`: `git diff final --stat -- onyx kb runs docs/player` is empty. Beyond the order's list: the three one-line test edits (allowed by done means 3 and the stop 2 ruling), the set A file `docs/report-back/2026-11-20-final-order-8-heldout.md` (stop 1 ruling, Q3), the two interims, the prints in `docs/report-back/order42-suite/`, and the walk script beside the shots.
2. The seven fit check prints: in interim 1, section "The fit check". Re-run today for items 1 and 6: `final` `e07999d`, `origin/final` `e07999d`, worktree forked at `e07999d`; open PRs #63, #64, #65 (order 43 v2, into `final`); `docs/player/` on `origin/final`: no.
3. Tests: `tests/test_judges_42.py` 18 passed. The 26 pinned files, after the three edits: before the edits 3 failed (the three README tests), 677 passed, 25 skipped; the three files after the edits: 143 passed, 18 skipped. The names test (`test_no_other_entry_is_named_in_a_tracked_file`) passed; the page's own `.js` and `.css` (which it does not read) are checked by `test_the_page_names_no_other_entry`.
4. Generator: `[check] copied texts: 332, not found: 0`; `[check] paths named: missing 0`; a second build into another folder: `diff -r` empty. Print: `docs/report-back/order42-suite/build.txt`.
5. The walk, last line: `[walk] done: 10 sections by click, 18 arrow moves, reload on #gaps kept, console errors 0, problems 0`. Print: `docs/report-back/order42-shots/walk.txt`. Shots, page width / window width: `1920-01-standards.png` to `1920-10-agents.png`, each 1920 / 1920; `1366-standards.png` and `1366-figures.png`, each 1366 / 1366; the right pane never wider than its box. All in `docs/report-back/order42-shots/`. Run with an installed Chromium (`chromium-1243`) because Playwright 1.57.0's own build is not downloaded on this PC.
6. Full suite: run (no other suite was running on this PC). **2 failed, 3228 passed, 34 skipped, 10 xfailed** in 16 min 58 s. Print: `docs/report-back/order42-suite/full-suite.txt`. The two failures, `tests/test_live_failures_20.py::test_4_the_log_cannot_be_written` and `::test_6_a_restart_keeps_the_old_log`, both stop on "RetrieverRefused: ctx2-bge-m3: index not built". The bge-m3 index is gitignored and built only in the main folder (`kb/index-bilingual`); this worktree has none. This branch changes nothing under `onyx/` and does not touch that test (`git diff final --stat -- onyx tests/test_live_failures_20.py` is empty). Not caused by this order; not re-run with an index built here (that would write under `kb/`).
7. Branch pushed, PR into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/66 (branch `final-judges-page`). Not merged.
8. This file.
9. The worktree is kept.

## `git diff final --stat` (before this file's last edit)

```
 CHANGELOG.md                                       |    4 +
 README.md                                          |   12 +
 docs/judges/data.js                                | 2154 ++++++++++++++++++++
 docs/judges/index.html                             |   18 +
 docs/judges/judges.css                             |   33 +
 docs/judges/judges.js                              |   78 +
 .../2026-11-20-final-order-8-heldout.md            |   37 +
 ...2-01-final-order-42-v2-judges-page-interim-2.md |   55 +
 ...-12-01-final-order-42-v2-judges-page-interim.md |   56 +
 .../2026-12-01-final-order-42-v2-judges-page.md    |  101 +
 docs/report-back/order42-shots/1366-figures.png    |  Bin 0 -> 107913 bytes
 docs/report-back/order42-shots/1366-standards.png  |  Bin 0 -> 107546 bytes
 .../order42-shots/1920-01-standards.png            |  Bin 0 -> 200187 bytes
 docs/report-back/order42-shots/1920-02-errors.png  |  Bin 0 -> 150357 bytes
 docs/report-back/order42-shots/1920-03-law.png     |  Bin 0 -> 128367 bytes
 docs/report-back/order42-shots/1920-04-foreign.png |  Bin 0 -> 230672 bytes
 docs/report-back/order42-shots/1920-05-gaps.png    |  Bin 0 -> 168610 bytes
 docs/report-back/order42-shots/1920-06-limits.png  |  Bin 0 -> 219184 bytes
 docs/report-back/order42-shots/1920-07-figures.png |  Bin 0 -> 198812 bytes
 .../report-back/order42-shots/1920-08-security.png |  Bin 0 -> 195173 bytes
 docs/report-back/order42-shots/1920-09-kb.png      |  Bin 0 -> 122168 bytes
 docs/report-back/order42-shots/1920-10-agents.png  |  Bin 0 -> 165289 bytes
 docs/report-back/order42-shots/walk.txt            |   51 +
 docs/report-back/order42-shots/walk_judges_42.py   |  147 ++
 docs/report-back/order42-suite/build.txt           |  142 ++
 .../order42-suite/fit-check-5-tests.txt            |  661 ++++++
 docs/report-back/order42-suite/full-suite.txt      |  527 +++++
 docs/report-back/order42-suite/gate-stops.txt      |  122 ++
 scripts/build_judges_42.py                         | 1037 ++++++++++
 tests/test_gaps.py                                 |    2 +-
 tests/test_judges_42.py                            |  253 +++
 tests/test_pages_grounding_readme.py               |    2 +-
 tests/test_task_51.py                              |    2 +-
 33 files changed, 5491 insertions(+), 3 deletions(-)
```

## Column names taken from data field names

`id`, `name`, `mark`, `evidence` (dimensions.json); `document_id`, `title`, `status`, `gaps`, `in onyx/ (not gaps.json)`; `set`, `run start`, `runs`, `en`, `ar`; `step`; `status`, `rows`, `instruments`, `chunks`, `chunks with Arabic`, `language`; `kind`, `category`, `addressee`, `exposed by`; `agent`, `may do`, `reads`, `where it runs`; `GATES`, `UAE clause ids`; `folder`, `files`; `search alone`, `handed`.

## Left out (no source, or a phrase the page may not hold)

- Agents ruling, table row 3 ("Connected to the database (prices) ..."): a phrase the page may not hold (stop 2, answer 6).
- The README figures line's two tag sentences (stop 1 ruling, answer 5).
- Connections row 6: the words ", result not in yet" dropped (stop 1 ruling, answer 7).
- The old adviser line of order 42 ("answers from VERIFIED UAE clauses only and does not quote foreign rules"), replaced by stop 2's line.

## Stops and who answered

- Stop 1 (fit check): Fable, `final-order-42-v2-stop-1-ruling-2026-12-01-fable.md`.
- Stop 2 (the pinned tests): Fable, `final-order-42-v2-stop-2-ruling-2026-12-01-fable.md`.
- No stop in this session.

## Open for hq

- One round is done. Nothing more changes until Iyas has looked.
- The page names the commit it was built from (`f9f5d86`, which holds the exact script and data); the commit that adds the page comes after it.

//
D:\Projects\engineering\onyx-judges\docs\judges\index.html
//

After the merge only:

//
! gh repo edit SHRA1M/onyx-hackathon-build --default-branch final
//
