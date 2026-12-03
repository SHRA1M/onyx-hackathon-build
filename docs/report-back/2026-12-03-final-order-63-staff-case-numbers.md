# Report-back: final order 63, the staff page counts its own cases (2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-63-staff-case-numbers-2026-12-03.md`. Built on Opus in worktree `onyx-server`, branch `final-staff-adviser-layout` (PR #75). Finished.

## What changed, in plain words

1. Two customers' cases no longer both say "Case C-1" on the staff page. The first case opened shows "Case 1", the next "Case 2", across all chats.
2. The number shows on the tile, on the open case's heading, and on a closed case's line ("Case 1, handover: closed by ...").
3. Inside the fold "The code's full reasons" the first line says "In this chat's log this case is C-1.", so every number traces to its log record.
4. The number is made by the server, in memory, for display only. The logs, `live.py`, and every request (release, refuse, close) still use the session's own id, C-1.
5. A restart starts again at Case 1, as the chats themselves are gone at a restart. The adviser desk's "Customer chats" rows show the same numbers; desk chats take none.

## Done means, each run

1. **Fit check** (8 prints): `docs/report-back/order63/fit-check.txt`. Main findings: `_snap` runs under each chat's own lock, so two chats can run it at once (the number has its own lock); chats live only in `App.chats = {}` (server.py:227), so they do not survive a restart; staff see a case id in three places (tile staff.js:201, case box heading staff.js:135, closed line staff.js:67); the customer page shows no case id; the judges' generator quotes server.py lines 44 and 139 to 142 only.
2. **Diff:** `git diff c3d8e26 --stat`: 31 files, 1058 insertions, 15 deletions (`order63/diff-stat.txt`; most lines are logs and shots). Code: `onyx/server.py` (+22 -2), `onyx/pages/staff.js` (+12 -5), `onyx/data/page_text.json` (2 keys changed to `{n}`, 1 new key `case_log_id`), `CHANGELOG.md`, `docs/judges/data.js` (stamp line). The `server.py` diff whole: `order63/server-diff.txt`.
3. **sha256 after:** equal to before for all 12 files: `live.py`, `gate.py`, `demo.json`, `rules.json`, `mandates.json`, the 7 files in `onyx/agents/` (`order63/sha256-before.txt`, `sha256-after.txt`, `diff` empty).
4. **New and edited tests:** `tests/test_case_numbers_63.py` **7 passed, 0 failed** (`order63/test63.log`). Before the code change it ran 6 failed, 1 passed, for the right reasons (`order63/test63-red.log`). One fix to the new test itself: test 2 first counted the AI's own answer in chat 1 as an act; it now counts only acts carried out by the signed-in person. Edited tests, old and new in `order63/edited-tests.txt`: `test_staff_plain_61.py` lines 60, 64 (11 passed); `test_adviser_desk_chats_40c.py` line 169 (6 passed); `test_closed_cases_number_48.py` lines 124 to 125 (4 passed). Each edit changes only the expected page text. No test of session behaviour was edited.
5. **Every test file that reads a changed file:** 36 of 120 (`order63/files-to-run.txt`), one pytest process per file, in three parts of 12: **745 passed, 5 skipped, 0 failed** (`order63/tests.log`). A first try ran "no tests" on 12 files because the list had Windows line ends; it was stopped, the lists fixed, and the whole run done again. **The full suite: not run** (Iyas, 2026-12-03). **Freeze replay: not run** (the order says so; `live.py`'s sha256 is equal).
6. **Judges' page:** generator ran clean, **no line number moved** (the change is below line 205), `data.js` differs by its stamp line only (`c3d8e26` in place of `33e3fc9`). `tests/test_judges_42.py` after the rebuild: **36 passed** (`order63/tests.log`, last lines).
7. **Walk and shots:**
   - `scripts/walk_staff_adviser_57.py` as it is: `done: the walk passed`; console errors 5, all 5 excused (`/favicon.ico`, `/staff/api/me` 401); any other: 0 (`order63/walk.log`). Order 57's shots it rewrites were put back (`git checkout`, 12 paths).
   - `scripts/shots_case_numbers_63.py`: 6 shots in `docs/report-back/order63-shots/`, sideways overflow 0 px in all:
     - `1-staff-two-cases-1920x1080.png`, `1-staff-two-cases-1366x768.png`: tiles "Case 1" (Maryam, S2) and "Case 2" (Khalid, S4); both are C-1 in their logs.
     - `2-case-2-open-fold-open-1920x1080.png`, `2-case-2-open-fold-open-1366x768.png`: heading "Case 2", fold open, first line "In this chat's log this case is C-1."
     - `3-closed-case-line-1920x1080.png`, `3-closed-case-line-1366x768.png`: "Case 1, handover: closed by Human agent H-01 (synthetic), ... UTC. Note: ...". The close request the page sent: `{"case":"C-1","note":"..."}`.
     - Console: 6 errors, all 401/404 excused; any other: 0 (`order63/shots.log`).
8. **Key scan** (`tests/test_pipeline_security.py`) on commit `c9d1dae`: **5 passed**. It runs again after this report's commit, before the push; that result is in PR #75's description.
9. **PR #75:** updated by the push. **Not merged.** `origin/final` (`e029271`) was not merged in. It waits for Iyas's look.

## Decisions taken

- The closed-case number comes from the same map as the open one, keyed by (chat id, session's case id), so a case keeps its number after it closes. A closed case never seen open (not possible on this server, since every call renews the snapshot) would take the next number.
- The case box heading (`h3`) showed "C-1" too; fit check 5 found it, so it shows "Case 2" as the order's step 3 asks for any other place.
- No new style: the fold's first line is a plain `<p class="case-log-id">`, drawn with the page's existing look.

## Open questions for hq

None from this order. PR #75's 5 conflicts with `final` are settled at its merge, as the ruling says.

## Start line for Iyas's look

Paste this in PowerShell. It loads the staff passcode from the main folder's `.env` without printing it; you type the passcode at sign-in.

//
cd D:\Projects\engineering\onyx-server; $env:PYTHONPATH="D:\Projects\engineering\onyx-server"; $env:ONYX_STAFF_PASSCODE=((Get-Content D:\Projects\engineering\onyx-hackathon-build\.env | Where-Object { $_ -like 'ONYX_STAFF_PASSCODE=*' }) -replace '^ONYX_STAFF_PASSCODE=',''); uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//

Then open `http://127.0.0.1:8000/staff` and `http://127.0.0.1:8000/adviser`.

To see two cases at once:

1. In one browser tab, open the Customer tab, pick Maryam's card (account S2, made-up customer), press start, and type: "I want to talk to a person".
2. In a second tab, open the Customer tab, pick Khalid's card (account S4, made-up customer), press start, and type the same: "I want to talk to a person".
3. Sign in on the Staff tab as Human agent H-01. The two tiles read "Case 1" and "Case 2". Open Case 2 and unfold "The code's full reasons": the first line reads "In this chat's log this case is C-1."

The line starts the server on the mock model (no `--live`): no model call, USD 0. On the mock, any message is handed to a person, so each chat opens one case.
