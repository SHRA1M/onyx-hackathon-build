# Report-back: final order 57, the staff page and the adviser desk use the whole window

Order: `docs/work-orders/2026-12-03-final-order-57-staff-adviser-layout.md` (Fable, 2026-12-03). Built on Opus, 2026-12-03, worktree `D:\Projects\engineering\onyx-server`, branch `final-staff-adviser-layout` cut from `origin/final` `cfc4aa7` (PR #73's merge). One round. PR: see the end.

## What changed, in five plain lines

1. Staff page, no case open: the cases now fill the whole window as tiles, as many across as fit (3 across at 1366 and at 1920).
2. Each tile starts with who it is, in bold: "Maryam · Account S2 · English". Under it is the same line the row showed before.
3. With a case open the page looks as it did before. A new plain button, "All cases", at the right end of the chat's heading row brings the full grid back. It sends nothing; the case stays open.
4. Adviser desk: it now uses the full width, "Ask the adviser" beside a 24rem "Customer chats" column. The "Customer file" box is out of sight but still in the page. Two new lines say what the desk is for and where answers appear. On a phone it is one column and fits (0 px sideways; it was 90 px).
5. The text links under the banner ("Adviser desk" on Staff, "Cases" on the desk) are gone. The bar of tabs does that job.

## Done means, each run

### 1. The six fit check prints (step 1, printed before any edit)

1. `origin/final` head `cfc4aa7` "Merge pull request #73 from SHRA1M/final-four-tabs" (merged 2026-12-03 17:37 UTC). PR #73 is in `final`.
2. `staff.js:146-153` `caseRow` drew one line, `subscriber + " " + lang + ", " + id + ": " + kind + ", " + verb`, then "Open". Fields: account, language, case id, kind, verb. `select()` (`staff.js:178-185`) showed `#case-view` (`hidden = false`). Nothing hid it again.
3. `adviser.js:115-120` fills `#subscriber` from `/api/options` in `demo.json` order S1, S2, S3, S4, S5, D1. Untouched, the box holds **S1** (measured on the mock). `adviser.js:64` sends the box's value on the first question. "New chat" (`adviser.js:36-41`) clears the desk chat and turns the box back on; the next first question reads it again at line 64.
4. What of the account reaches the adviser's prompt in a desk chat: see "For hq".
5. Tests and walk scripts that pin these parts:
   - `tests/test_four_tabs_44.py:141-143` asserted the two link lines exist. **Edited.**
   - `tests/test_look_mic_25b2.py:69` allowed `staff.html` one new key, `link_adviser_desk`. **Edited** (now `all_cases`).
   - `scripts/shots_adviser_desk_40.py:50-51` read `.page-link a` on `/staff`. **Edited** (null-safe, like line 37 of the same file).
   - Pinning row counts, `#cases li button`, `#case-view` or `#subscriber` on `/adviser`, all still working unedited: `tests/test_adviser_desk_chats_40c.py`, `tests/test_closed_cases_number_48.py`, `tests/test_adviser_desk_40.py`, `scripts/walk_look_mic.py`, `scripts/walk_four_tabs_44.py`, `scripts/walk_adviser_desk_chats_40c.py`, `scripts/shots_close_case_46.py`, `scripts/shots_closed_cases_48.py`.
6. Thread height at 1366 x 768 before this order: `/staff` with a case open **240 px**; `/adviser` **158 px**. Sideways 0 px on both.

### 2. Diff and hashes

`git diff origin/final --stat -- onyx/`:

```
 onyx/data/page_text.json |  4 +++
 onyx/pages/adviser.html  | 11 ++++----
 onyx/pages/page.css      | 71 +++++++++++++++++++++++++++++++++++-------------
 onyx/pages/staff.html    |  4 +--
 onyx/pages/staff.js      | 20 +++++++++++++-
 5 files changed, 82 insertions(+), 28 deletions(-)
```

`adviser.js` was not needed: the box keeps its id and its value, so the desk script is unchanged.

sha256 before and after, equal (`docs/report-back/order57/sha256-before.txt`, `sha256-after.txt`): `live.py`, `gate.py`, `server.py`, `data/demo.json`, every prompt file (`agents/__init__.py`, `adviser.py`, `base.py`, `care.py`, `coordinator.py`, `data_office.py`, `tdra.py`), `data/rules.json`; and against `origin/final`: `gate_lists.json`, `mandates.json`, `gaps.json`, `live_text.json`, `tool_sets.json`. Printed: `equal: True 12 files` and five `equal` lines.

In `page.css` every new or changed rule sits under `.staff`, `.adviser-desk`, `#desk`, `#case-view` or `#cases`. The one exception: the two unscoped `.page-link` rules were removed with the link. In `page_text.json` only four new keys were added; no customer line and no `card_` key was edited.

New keys (four): `adviser_desk_about` and `adviser_desk_empty` (the order's words), plus two the order's words needed. `all_cases` is "All cases" (the button). `case_lang_ar` is "Arabic" (the bold line), because the existing `lang_ar` reads "العربية" in English too. The bold line reuses `card_account` ("Account") and `lang_en` ("English"), read only.

### 3. The new tests

`tests/test_staff_adviser_layout_57.py`, mock only, 4 passed:

```
/adviser: about 'Ask about any rule in the knowledge base, '..., empty line "Your questions and the adviser's answers appear here." shown; box aria-hidden true, tabindex -1, label 1x1 px, inset(50%)
desk chat <id> on S1 (en); posts ['/staff/api/desk', '/staff/api/chat/<id>/ask_adviser']
staff.html and adviser.html: no page-link line
bold lines: ['Maryam · Account S2 · English', 'Noura · Account S5 · Arabic', 'Account X9 · English']; the line under S2's: 'S2 en, C1: handover, draft_reply '
```

Run together with the two edited tests: `15 passed`.

### 4. Freeze logs

`docs/report-back/order37-suite/replay_check.py`, log `docs/report-back/order57/replay.log`: **`ALL: 131 logs, 131 whole and equal, 0 not`**.

### 5. Full suite

`docs/report-back/order57/chunk57.sh`, one pytest process per file, two halves (1 to 59, then 60 to 118), free memory 2.0 GB at the start. Log: `docs/report-back/order57/suite.log`. **118 of 118 files passed, 0 failed: 3,332 passed, 5 skipped, 10 xfailed.** The skips and xfails are the files' own (`test_gaps.py` 2 skipped, `test_kb.py` 3 skipped, `test_gate_fail_closed.py` 1 xfailed, `test_gate_proof.py` 9 xfailed). Every test that pins session behaviour passed unedited.

Existing tests edited (fit check 5 named both). Neither pins session behaviour.

- `tests/test_four_tabs_44.py`
  - old: `assert ('<a href="/adviser" data-text="link_adviser_desk">' in page) or ('<a href="/staff" data-text="link_cases">' in page), name`
  - new: `assert 'data-text="link_adviser_desk"' not in page and 'data-text="link_cases"' not in page, name`
- `tests/test_look_mic_25b2.py`
  - old: `extra = set(MIC_KEYS) if name == "customer.html" else {"link_adviser_desk"}`
  - new: `extra = set(MIC_KEYS) if name == "customer.html" else {"all_cases"}`

### 6. Walks, shots, phones

`scripts/walk_staff_adviser_57.py` (1366 x 768, the mock; whole log with each shot's measures in `docs/report-back/order57/walk57.log`):

```
adviser reply: chat-S1-en-20261129T141057Z-2cffceef.jsonl chat-S1-2-adviser: ['cite', 'flag_gap']
1 Customer: picked Maryam (S2), started, sent one message (handed to a person)
2 Staff, signed in, no case open: the cases panel 1326 px wide, main 1326 px; tiles ['Maryam · Account S2 · English']
3 opened the case: three parts left to right (left x, width): cases [20, 440], chat [501, 395], reasons and adviser [916, 395]
4 "All cases": the case view hidden, the grid 1326 px wide again (main 1326)
5 opened it again: the case view and its chat are back
6 the person replied; at 1366 x 768 "Close the case" is reachable {'in_window': True, 'on_top': True, 'thread_px': 240, 'sideways_px': 0}
7 Adviser desk: the two lines shown, the box out of sight ([1, 1] px, value S1); asked G1: one answer, verdict lines ['Checked by code: the clause, its quoted words and any deadline.']
8 the desk's "Open" landed on /staff with the case open
failed loads: ['401 /staff/api/me'] (4 in all)
console errors: 5; excused 5 (['/favicon.ico', '/staff/api/me']); any other: 0 []
done: the walk passed; 12 shots in docs/report-back/order57-shots
```

Shots in `docs/report-back/order57-shots/`. Sideways overflow, then the thread's height:

| Shot | 1920 x 1080 | 1366 x 768 | 390 x 844 |
|---|---|---|---|
| `staff-no-case` (two cases waiting, plus the walk's) | 0 px; grid 1880 px = main, 3 across | 0 px; grid 1326 px = main, 3 across | 0 px; 1 across |
| `staff-case-open` | 0 px; thread 560 px | 0 px; thread **240 px** | 0 px; thread 422 px |
| `adviser-empty` | 0 px; thread 448 px | 0 px; thread **120 px** | 0 px; thread 120 px |
| `adviser-answer` | 0 px; thread 489 px | 0 px; thread 146 px | 0 px; thread 506 px |

Order 44 v2's stop 2 measures at 1366 x 768 with a case open still hold. "Close the case" is in the window and on top (checked with `elementFromPoint`); the thread is 240 px (floor 120); sideways 0 px.

At 1366 x 768 the empty desk thread is at its 120 px floor (it was 158 px). The new "about" line takes three lines there. With one answer the thread is 146 px, and the Ask box stays in the window (shot `adviser-empty-1366x768.png`).

**Does `/staff` fit a phone? Yes:** 0 px sideways at 390 x 844 (no case open and case open). **Does `/adviser` fit a phone? Yes:** 0 px sideways at 390 x 844 (it was 90 px). The desk is one column, "Ask the adviser" first.

Existing walks on the mock (logs in `docs/report-back/order57/walks/`); their rewritten shots were put back from git:

- `shots_close_case_46.py` (order 46's close walk): `done: 4 shots in docs/report-back/order46-shots`
- `shots_closed_cases_48.py`: `done: 3 shots in docs/report-back/order48-shots`
- `walk_four_tabs_44.py`: `done: the walk passed through the four tabs; the chat stayed; 18 shots in docs/report-back/order44v2-shots`
- `walk_adviser_desk_chats_40c.py`: `done: 6 shots in docs/report-back/order40c-shots, walk passed at both sizes`
- `shots_adviser_desk_40.py`: `done: 8 shots in docs/report-back/order40-shots`
- `walk_look_mic.py`: `16 of 26 checks passed`. All 10 failures are A.7d (0 others):
  - customer en and ar, steps 1 to 4 (8): the same as order 44 v2's accepted list.
  - staff steps 2 and 3 (2): the order's named exception. The misses are now the new bold lines.
  - Staff step 1 now **passes**: its only miss was the removed link line. That leaves 10 misses where the accepted list had 11, and no new failing check.

### 7. Key scan

`tests/test_pipeline_security.py` runs after the last commit, before the PR, as the order asks. A result written here would come before that commit, so its output is in the PR's description and in the build session's hand-over. In the full suite above, on the same files less this report, it passed (`suite.log`).

### 8. Merge and PR

`origin/final` did not move during the build (still `cfc4aa7` at the fetch before the commit), so nothing was merged in; order 56 has not merged. The PR runs from `final-staff-adviser-layout` into `final`. **Not merged**: it waits for Iyas's look.

## Decisions taken in the build

- The bold line is part of the one shared row drawing (`Onyx.caseRow`, order 40c). So the desk's "Customer chats" rows lead with it too. A second drawing for the desk was not made.
- With no case open on a wide screen, the grid's columns come from CSS (`#desk:has(> #case-view[hidden])`), so no new state is kept in the script. "All cases" sets the open chat to none and hides the case view, and nothing else.
- The grey "appear here" line hides itself in CSS once the thread holds a question.

## For hq

- **Fit check 4.** No fact of the first account's record (S1) reaches the adviser's prompt in a desk chat:
  - The record goes only to the agents that serve the subscriber, care and data_office (`coordinator.py:51` `SERVES_SUBSCRIBER`, `coordinator.py:727`).
  - The adviser's step is built with empty facts (`live.py:610`). Under `adviser_channel` it gets two operator facts, `channel` and `channel_note` (`live.py:1051-1052`), not account facts.
  - S1's record does reach **the gate**: the case's facts are S1's subscriber and account fields (`coordinator.py:417`), plus `trust_level` from S1's sign-in record (`coordinator.py:473-477`). The gate reads them when it decides on the adviser's proposals (`coordinator.py:751`).
  - S1's identifiers are also masked out of every outgoing message (`coordinator.py:780`).
  - So the open question for Fable: can S1's facts change a desk verdict? Should the desk run on an account with an empty record?
- Still owed and not measured: an ask on the desk with a real model (order 40, ruling 7; order 40b).
- `walk_look_mic.py` A.7d now has 10 accepted misses, not 11 (staff step 1 passes). hq's accepted list can drop that step.

## Start line for Iyas's look

Open `http://127.0.0.1:8000/staff` and `http://127.0.0.1:8000/adviser` after starting:

//
cd D:\Projects\engineering\onyx-server; $env:PYTHONPATH="D:\Projects\engineering\onyx-server"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
