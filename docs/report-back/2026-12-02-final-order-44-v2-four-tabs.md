# Report-back: final order 44 v2, four tabs, six account cards, the chat stays (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-44-v2-four-tabs-account-cards-2026-12-02.md`. Worktree `D:\Projects\engineering\onyx-pages`, branch `final-four-tabs`, `origin/final` `98ddbc7` merged in. **Done. PR into `final`, not merged: it waits for Iyas's look (one round).**

## What changed, in five lines

1. Every page (Customer, Staff, Adviser desk, Judges) opens with one bar, "Mizan" and the four tabs, English and left to right in both languages, its own tab marked.
2. The customer page shows six cards in place of the bare list of ids: who each made-up customer is and what the account holds, in the order's words, English only.
3. The open customer chat is kept in the browser tab and comes back after a change of tab; "Change customer" forgets it and shows the cards; picking a customer always starts a new chat.
4. The server serves the judges' page at `/judges/` by fixed entries (its files and its four fonts); `/judges` redirects there; all behind the site's door.
5. On the way: the staff page's case column at 1366 x 768 got a layout fix so "Close the case" stays reachable under the bar (stop 2), and `final` at `98ddbc7` fails the key scan test (order 54's made-up key); **this PR fixes it** (stop 4).

## Who answered each stop

| Stop | What | Answered by (hq, `D:\Projects\hq\mizan\ai-for-good-hackathon\`) |
|---|---|---|
| 1 | S5's two card lines; the judges' fonts | `final-order-44-v2-stop-1-ruling-2026-12-02-fable.md` |
| 2 | The bar covered "Close the case" at 1366; two walk scripts | `final-order-44-v2-stop-2-ruling-2026-12-03-fable.md` |
| 3 | `walk_look_mic.py` cannot exit 0 | `final-order-44-v2-stop-3-ruling-2026-12-03-fable.md` |
| 4 | `final` fails `test_pipeline_security` | `final-order-44-v2-stop-4-ruling-2026-12-03-fable.md` |

Interims: `docs/report-back/2026-12-02-final-order-44-v2-interim-stop-1.md`, `2026-12-03-...-interim-stop-2.md`, `-stop-3.md`, `-stop-4.md`.

## Done means, one by one

**1. The eight fit check prints.** In full in `2026-12-02-final-order-44-v2-interim-stop-1.md`, section "The eight fit check prints". Fit check 1 again at the end: `origin/final` is now `98ddbc7` (order 54, PR #72), merged in (`095576e`); the merges the order names are still in it. Order 54 changed no file under `onyx/`, so fit checks 3 and 7 stand. Fit check 8 before the bar: `/staff` 256 px, `/adviser` 202 px.

**2. `git diff origin/final --stat`** (product, scripts, tests and the four order 54 files; the rest are this order's report-back files):
```
 CHANGELOG.md                                       |   3 +
 docs/judges/data.js                                |   2 +-
 docs/judges/index.html                             |   1 +
 docs/judges/judges.css                             |  15 ++
 ...2-02-final-order-54-passcodes-survive-stop-1.md |   4 +-
 .../2026-12-02-final-order-54-passcodes-survive.md |   4 +-
 docs/report-back/order54/check1-key-script.ps1     |   8 +-
 docs/report-back/order54/check1-key-script.txt     |  10 +-
 onyx/data/page_text.json                           |  34 ++-
 onyx/pages/adviser.html                            |   1 +
 onyx/pages/chat.js                                 | 107 ++++++++-
 onyx/pages/common.js                               |   7 +-
 onyx/pages/customer.html                           |   9 +-
 onyx/pages/page.css                                |  46 +++-
 onyx/pages/staff.html                              |   1 +
 onyx/server.py                                     |  24 +-
 scripts/build_judges_42.py                         |  26 +-
 scripts/walk_four_tabs_44.py                       | 234 ++++++++++++++++++
 scripts/walk_look_mic.py                           |  12 +-
 tests/test_four_tabs_44.py                         | 262 +++++++++++++++++++++
```
Under `onyx/`: `server.py` (the `STATIC` entries for `/judges/` and the fonts, the `MOVED` table and `class Moved` for the one redirect), the page files, `page.css`, `common.js`, `data/page_text.json`. sha256 of every tracked file under `onyx/` and `docs/judges/` against `origin/final` after the merge: **122 of 133 equal**; the 11 changed are the ones above. `live.py`, `gate.py`, `demo.json`, `mandates.json`, `rules.json`: equal. No file is named a prompt under `onyx/`; every other file there is equal.

**3. `docs/judges/` differs only by the bar** (and the stamp line, order 55's rule):
```
- "fixed": "... Made by script on 2026-12-02 from commit d598935.",
+ "fixed": "... Made by script on 2026-12-03 from commit a75c19c.",
+<nav class="tabs" dir="ltr"><span class="tabs-name">Mizan</span><a href="/">Customer</a><a href="/staff">Staff</a><a href="/adviser">Adviser desk</a><a href="/judges/">Judges</a></nav>
judges.css: +15 lines, the bar's rules (the same values as page.css).
```
The generator's quoted line numbers moved, words unchanged: `onyx/server.py` 130 to 133 became 139 to 142; hq's `mizan-background.md` 112 became 110 (order 54's stop 1 left that fix to this order; `test_judges_42.py` 36 passed).

**4. The new tests pass** (`tests/test_four_tabs_44.py`, `order44v2/test44.log`; 6 passed again in the full suite after the merge):
```
4 pages carry one bar (Mizan, Customer, Staff, Adviser desk, Judges), left to right, its own tab marked aria-current=page; the judges' style holds the same 9 rules
4 judges' files and 4 fonts answer 200 with their bytes and type; /judges answers 301 to /judges/; 11 other paths (with and without ..) and /demo/ answer 404
with a site passcode set: 9 judges' paths give 401 without it (/judges too, before its redirect), and pass with the door pass
customer page: the bar, the cards and 'Change customer' are dir=ltr in markup and style; their 32 words are English only and read in English in both page languages
22 card sentences and the lines above and below equal the order's (S5 as ruled); 19 figures and dates each stand in the demo.json field that bears them out
the generator wrote the same 4 files twice, with the bar; tests/test_judges_42.py: 36 passed in 3.72s
```

**5. Freeze logs replay equal** (order 37's `replay_check.py` after the merge, `order44v2/replay-final.log`): `ALL: 131 logs, 131 whole and equal, 0 not`.

**6. Full suite: 0 failed.** One pytest process per file, one half at a time, after the merge (`order44v2/suite-final.log`): 58 of 58 and 58 of 59 files; the one failure was `test_pipeline_security.py`, which fails on `final` itself (stop 4). After stop 4's fix (`d513fb7`, the four order 54 files only):
```
tests/test_pipeline_security.py: 5 passed in 4.13s
the scan's hit list: tracked files read: 2465; hits: 0 []
tests or scripts naming the four files: none
```
So, by the stop 4 ruling, **117 of 117 files pass**, no third full run. Run once more after the last commit, before the PR: see "Key scan last" below. Existing tests edited: none. Two scripts edited, as stop 2 ruled: `walk_look_mic.py` A.7d leaves out the bar's five words; A.9 presses "Change customer" before the Arabic chat.

**7. The walk, the shots, the phone list.**
- `scripts/walk_four_tabs_44.py` last line: `done: the walk passed through the four tabs; the chat stayed; 18 shots in docs/report-back/order44v2-shots`. Its steps: Customer, Maryam, start, send; Staff, sign in, open the case; Adviser desk and back; Judges, two sections opened; Customer: the chat with its message (same id); Staff replies; Customer shows it; Change customer: six cards; Khalid: a new chat id. Console: only `404 /favicon.ico` and `401 /staff/api/me` before a sign-in, both on `final` before this order and excused by the stop 2 ruling.
- Shots: `docs/report-back/order44v2-shots/`, 18 files: the customer cards (English, Arabic), the customer chat, the staff page with a case open, the adviser desk, the judges' page, each at 1920 x 1080, 1366 x 768 and 390 x 844. Measures in `order44v2/walk44.log`.
- Sideways overflow 0 px everywhere but the adviser desk on a phone. Bar: 44 px, one line, on wide screens; 67 px, two lines, nothing cut, at 390 x 844.
- Thread at 1366 x 768: `/staff` **240 px** (after stop 2's fix), `/adviser` **158 px**; floor 120 px.
- The other 11 walks (`order44v2/walks44-stop2.log`): 10 exit 0; `walk_look_mic` exit 1 with `15 of 26 checks passed`, accepted by the stop 3 ruling. Its 11 miss lines (`order44v2/walks/walk_look_mic.log`):
```
FAIL A.7d visible words equal at customer-ar-1280-1 (7 text nodes)
FAIL A.7d visible words equal at customer-ar-1280-2 (24 text nodes)
FAIL A.7d visible words equal at customer-ar-1280-3 (23 text nodes)
FAIL A.7d visible words equal at customer-ar-1280-4 (28 text nodes)
FAIL A.7d visible words equal at customer-en-1280-1 (7 text nodes)
FAIL A.7d visible words equal at customer-en-1280-2 (24 text nodes)
FAIL A.7d visible words equal at customer-en-1280-3 (23 text nodes)
FAIL A.7d visible words equal at customer-en-1280-4 (28 text nodes)
FAIL A.7d visible words equal at staff-1 (7 text nodes)
FAIL A.7d visible words equal at staff-2 (49 text nodes)
FAIL A.7d visible words equal at staff-3 (61 text nodes)
```
  No check other than A.7d fails. These are exactly the ruling's accepted list (customer English and Arabic steps 1 to 4, staff steps 1 to 3).
- Their rewritten shots of other orders put back from git.

| Page at 390 x 844 (a phone) | Fits? |
|---|---|
| Customer, cards (English and Arabic) | **Yes**: 844 of 844, the form scrolls inside |
| Customer, chat | **Yes**: 844 of 844 |
| Staff, case open | **Yes**: scrolls down (3,550 px tall), no sideways overflow, every control reachable |
| Adviser desk | **No**: 90 px sideways overflow, the same without the bar (order 40c's 22rem column) |
| Judges | **No**: the 15rem side menu leaves the text about 90 px; "Open all" and "Close all" outside the window (same without the bar) |

Not fixed here (order 7 of the ruling); the phone ruling comes with order 50.

**8. `origin/final` merged before the push** (`98ddbc7`, `095576e`; one clash in `CHANGELOG.md`, both sides kept); it had not moved again at the push. **PR #73** into `final`, https://github.com/SHRA1M/onyx-hackathon-build/pull/73, OPEN, MERGEABLE. Not merged.

**9. This file.**

## Stop 2's fix, what it is

`onyx/pages/page.css`, screens 80rem and wider, the staff case column: the case details row keeps 12rem, the closed cases row takes its own height (up to its 25vh), an adviser's answer, when there is one, keeps 8rem, and the column scrolls (`overflow-y: auto`, was `hidden`). Layout only. With it: `shots_closed_cases_48.py` exit 0, 0 console errors; order 46's close walk exit 0; the close button is the element on top at its own centre.

## Stop 4's fix, what it is

`final` at `98ddbc7` fails `tests/test_pipeline_security.py`; this PR fixes it. Order 54 had saved a made-up key whole in four files. Now: in `order54/check1-key-script.ps1` the key's start `sk-ant-` is one variable joined to the rest in each string when the script runs (the four strings it builds are equal before and after, checked by expanding them with PowerShell's own parser; the script was not run, since it sets the clipboard); in `check1-key-script.txt` and the two order 54 report-backs the key keeps its first 14 characters and then `[rest removed]`. Each of the four files carries the ruling's note line. No other word changed.

## Key scan last

After the last code commit (`d1af8b4`) and before the PR, `tests/test_pipeline_security.py` ran once more: `5 passed in 14.53s`. It ran again after this file got its PR line (same result, in the session report).

## Decisions taken by the builder

- The bar is the same markup written into each page and the generator, not drawn by script; test 1 checks the four are equal but for the marked tab.
- The cards' words are read with `Onyx.TL(key, "en")`, outside order 25a's two-language check, as the order rules them English.
- `#subscriber` stays in the page, out of sight (clipped, not `display: none`), so the 11 walk scripts still pick a customer through it; the cards and it follow each other.
- `/judges` answers 301 with an empty body.
- Stop 2: the adviser's answer gets an 8rem floor only when there is one; without it, a scrolling column would give the answer 0 px.

## For hq

- The stop 4 ruling's rule "The key scan runs last" is for a working brief's "Rules for every build window". No file in this repo or in hq's folder has that section yet, and this build writes nothing outside its repo: hq adds it.
- Owed by the stop 3 ruling, after 2026-12-09: one small order on A.7d's comparison point (`dcbbf1e`).
- Phones: the adviser desk and the judges' page do not fit a phone (table above), for the order 50 ruling.

## For Iyas's look

Start the mock (no model call, no cost) in PowerShell:

//
cd D:\Projects\engineering\onyx-pages; $env:PYTHONPATH="D:\Projects\engineering\onyx-pages"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve
//

Tested 2026-12-03: up in about 70 s; each address below answered 200 with the bar.

- http://127.0.0.1:8000/
- http://127.0.0.1:8000/staff
- http://127.0.0.1:8000/adviser
- http://127.0.0.1:8000/judges/
