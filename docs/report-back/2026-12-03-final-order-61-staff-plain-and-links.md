# Report-back: final order 61, the staff page says why in plain words, and each clause opens its source

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-61-staff-reasons-plain-and-clause-links-2026-12-03.md` (Fable, 2026-12-03). Built on Opus, 2026-12-03, worktree `D:\Projects\engineering\onyx-server`, branch `final-staff-adviser-layout` (PR #75). Finished in a second session on 2026-12-03: the first wrapped at 215k tokens after Claude Code stopped the test run for low memory at 40 of 63 files. The second ran the 23 files left in two halves, then the walk, then the shots, one at a time.

## What changed, in five plain lines

1. A case tile now reads: who (bold), one plain line saying why the case is there, then "Case C-1" in small grey. The code line "S2 en, C1: handover, draft_reply" is gone.
2. The case box starts with "Why this case is here" and the same plain line, then "The law behind it".
3. Each clause id there is a link that opens its law's document in a new tab (at the PDF page when known). The quoted words follow it as before.
4. The code's full reasons are unchanged, word for word, in a fold "The code's full reasons" that starts closed.
5. An adviser answer's clause ids (staff page and desk) are links the same way. Nothing a model writes or a customer types makes a link; addresses come only from `kb/manifest.csv`.

## Done means

1. **Fit check:** `docs/report-back/order61/fit-check.txt`, printed before any edit. Key facts: a staff row carries no time, so the tile shows "Case C-1" with no time (no server change). The real case ids are "C-1", "C-2" (the logs' numbering, kept). A case's clause ids are `rules.json` ids; an adviser's are chunk ids `document:clause`. The judges' generator quotes `live.py` 45, 48, 93, 818 and `server.py` 44, 139 to 142; the changes sit below them.
2. **Clause check** (`scripts/check_clause_sources_61.py`, log `docs/report-back/order61/clause-check.log`): 252 ids checked (109 `rules.json`, 143 adviser chunks), **252 passing, 0 failing**. 216 carry a PDF page; 36 open at the document's start. Cross-check against `kb/chunks-full/`: 243 equal; 9 differ only by spaces the PDF text layer put inside words ("anti- competitive", "pur suant"), which `kb/chunks/` joined in the 2026-10-21 quote audit (commit `3346010`). For `cpr-24-7` and `cpr-4-7-3` the quote stands in `kb/chunks/` and in the PDF (pypdf reads "opt-\nout", one word wrapped), not in the raw full copy. Not treated as a stop: the quoted words are the source's own. hq may rule otherwise. Web addresses, 15 distinct (one test call first, 30 s, 2 tries): 6 answered 200 (TDRA, ITU); 9 at uaelegislation.gov.ae answered 403 to the script. Reported, links kept, as the order says.
3. **Diff and hashes:** `git diff origin/final --stat` shows 41 files (it includes order 57's commit). Order 61's own changes: `onyx/live.py`, `onyx/server.py`, `onyx/pages/staff.js`, `onyx/pages/page.css`, `onyx/data/page_text.json` (14 new keys, none edited), `docs/judges/data.js` (stamp line), the new scripts and test, `scripts/walk_staff_adviser_57.py`, `tests/test_staff_adviser_layout_57.py`, `CHANGELOG.md`. sha256 equal before and after for `gate.py`, `data/demo.json`, `data/rules.json`, `data/mandates.json` and every file in `onyx/agents/` (11 files, `order61/sha256-before.txt`, `sha256-after.txt`). `live.py` and `server.py` diffs: `git diff origin/final -- onyx/live.py onyx/server.py` (the `sources` field and the check function only; nothing logged).
4. **New and edited tests:** `tests/test_staff_plain_61.py` **11 passed, 0 failed** (`order61/test61.log`). Edited: `tests/test_staff_adviser_layout_57.py` line 99, old `assert got[0][1] == "S2 en, C1: handover, draft_reply "`, new `assert got[0][1] == word("case_why_handover")`. Re-run after the edit: **4 passed, 0 failed** (`order61/tests-half2.log`).
5. **Freeze logs:** `ALL: 131 logs, 131 whole and equal, 0 not` (`order61/replay.log`).
6. **Test files that read a changed file:** 63 of 119 (`order61/files-to-run.txt`). **All 63 run, one pytest process per file: 1263 passed, 2 skipped, 0 failed.** First session, files 1 to 40: 944 passed, 2 skipped (`order61/tests.log`). Second session, files 41 to 52: 117 passed (`order61/tests-half1.log`); files 53 to 63: 202 passed (`order61/tests-half2.log`). Runner `order61/chunk61b.sh` (chunk61.sh reading a list file); lists `order61/half1.txt`, `half2.txt`. Free memory before each half: 3.05 GB, 2.92 GB. **The full suite: not run** (the order says so; it runs once on `final` after orders 59 to 62).
7. **Judges' page:** generator ran clean, no line number moved, `data.js` differs by its stamp line only. `tests/test_judges_42.py`: **36 passed, 0 failed** (`order61/tests.log` line 33; it was among the first 40. The interim report wrongly listed it among the 23.)
8. **Walk and shots** (logs outside the repo; walk log copied to `order61/walk.log`, shots log to `order61/shots.log`):
   - Walk, `scripts/walk_staff_adviser_57.py`: `done: the walk passed`. All 8 steps passed. New step 3b: `clicked the clause link 'licence-9-1' (Public Telecommunications Licence No. 2/2026 (e&), ...): a new tab asked for https://tdra.gov.ae/-/media/About/LICENSING/EN/Licence-22026-Etisalat-Public.ashx (address ...#page=22, rel 'noopener noreferrer'); stopped there; the staff page stayed on /staff`. Console: 5 errors, all 5 excused (`/favicon.ico`, `/staff/api/me` 401, order 44 v2's stop 2 ruling); any other: 0. The walk rewrites order 57's shots; they were put back with `git checkout docs/report-back/order57-shots` (12 paths).
   - Shots, `scripts/shots_staff_plain_61.py`: 12 shots in `docs/report-back/order61-shots/`, 4 at each of 1920 x 1080, 1366 x 768, 390 x 844. **Sideways overflow 0 px in all 12.** Every tile reads `Maryam · Account S2 · English` / `Handed to a person. The AI has stopped; the customer is waiting for you.` / `Case C-1`. Case open: the plain line under "Why this case is here", clause links `licence-9-1`, `cpr-26-7-2`, fold closed then open. Desk answer: clause link `tdra-cpr-v2-en:26.16.1`. Console: 3 errors, all 401/404 excused; any other: 0.
9. **Key scan** (`tests/test_pipeline_security.py`): runs after the last commit, before the push, as the order asks. A result written here would come before that commit, so its output is in PR #75's description and the session's hand-over to Iyas (the same practice as order 57).
10. **Merge and PR:** `origin/final` is still `cfc4aa7` (fetched before the commit), so nothing was merged in. PR #75 updated by the push. **Not merged**: it waits for Iyas's look.

## For hq

- The 9 `kb/chunks-full/` differences (item 2): is "the quote stands in the committed chunk and the PDF" enough, or should the raw copy be rebuilt?
- Adviser chunk ids have no fixed quote; the check proves the document and page only. The model's quote is checked by the gate on each answer.
- Order 57's fit check 4 is left as the ruling says.

## Start line for Iyas's look

Open `http://127.0.0.1:8000/staff` and `http://127.0.0.1:8000/adviser` after starting. The line loads the staff passcode from the main folder's `.env` without printing it; you type it at sign-in.

//
cd D:\Projects\engineering\onyx-server; $env:PYTHONPATH="D:\Projects\engineering\onyx-server"; $env:ONYX_STAFF_PASSCODE=((Get-Content D:\Projects\engineering\onyx-hackathon-build\.env | Where-Object { $_ -like 'ONYX_STAFF_PASSCODE=*' }) -replace '^ONYX_STAFF_PASSCODE=',''); uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
