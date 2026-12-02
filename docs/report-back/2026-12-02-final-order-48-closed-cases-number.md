# Report-back: final order 48, closed cases show as a number (Opus, 2026-12-02)

1. On the staff page, the closed cases of the open chat now show as one button: "Closed cases: N".
2. One closed case: its line shows under the button. Two or more: the lines are folded away; a click opens them, a second click folds them.
3. Found on the way and fixed in the same CSS file: at 1366 x 768 a closed case pushed the chat and the case details out of sight. The closed cases now have their own row.

Order: `docs/work-orders/2026-12-02-final-order-48-closed-cases-number.md` (copied from `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-48-closed-cases-number-2026-12-02.md`). Branch `final-closed-cases-number`, worktree `D:\Projects\engineering\onyx-pages`, cut from `origin/final` `a5bbcc0`. PR: __PR__ into `final`, not merged.

**Stops:** none was hit, so no stop was answered by anyone. The layout fix (point 3) is not a stop in the order; it is reported below as a departure for Iyas's look.

## What was built

- `onyx/pages/staff.js`, `renderClosed`: a `<button type="button" class="plain">` with "Closed cases: N", then the list (`ul#closed-list`, the button's `aria-controls`).
  - No closed case: the box is cleared, as before.
  - One closed case: the line shows. Two or more: folded. `aria-expanded` is `true` or `false`.
  - A click flips the list. The choice is kept in the page (`closedOpen`), so the 1.5 s refresh and any redraw keep it. It resets when the page draws the closed cases of another chat id.
  - Not clicked yet means "one case open, more folded". So with one case a click folds that one line too, and the button always does something.
  - The page still asks the server the same way; nothing about the refresh changed.
- `onyx/data/page_text.json`: new key `closed_cases_count`, English only, "Closed cases: {n}". `closed_cases_heading` removed: no test, page or script read the key (fit check 3).
- `onyx/pages/page.css`: the button is the page's plain button (`class="plain"`, no new colour, no new font, no new size); one margin line above it.
- Each closed case's line (`closed_case_line`) is unchanged.

## What differs from the order, and why

**The closed-cases row in the wide staff grid (`page.css`).** From 1280 px wide, the staff case view is a fixed-height grid (order 38b). Order 46 added the closed-cases box but gave it no place in that grid. Once a case was closed, the box fell into an extra row and the chat and the case details shrank to zero height. The walk showed it at 1366 x 768: no messages, no case, and the second close button could not be clicked. The fix: one more grid row, `closed`, under the case details on the adviser side, at most 25% of the window high, scrolling inside. Nothing else in the grid moved. Iyas sees it in shot 1 below. If he wants the row taller or elsewhere, that is one CSS line.

**Fit check timing.** The three fit checks ran and printed before any edit. `docs/report-back/order48/fit-check.txt` writes them down again from `origin/final` after the edits.

## Done means, each run

### 1. Fit checks

`docs/report-back/order48/fit-check.txt`:
- `origin/final` head `a5bbcc0`. PR #63 merged as `68f487c`, PR #64 as `715f912`; both in `final`.
- `renderClosed`, `closedLine`, `renderChat` as they stood; `closed_cases_heading` (line 89) and `closed_case_line` (line 90), English only. English-only staff keys are pinned by `tests/test_server_25a.py::test_page_text_holds_every_label_customer_in_both_languages_staff_in_english`.
- Tests that pin the closed list's markup or the words "Closed cases": none. Walk scripts: `scripts/shots_close_case_46.py` only. It reads `#closed-cases h3` into its printout, so after this order it prints `[]` there. It was not edited and not re-run.

### 2. `git diff origin/final --stat`, under `onyx/`

```
 onyx/data/page_text.json |  2 +-
 onyx/pages/page.css      |  8 ++++++--
 onyx/pages/staff.js      | 25 ++++++++++++++++++++++++-
 3 files changed, 31 insertions(+), 4 deletions(-)
```

### 3. Hashes before and after

`docs/report-back/order48/hashes-before.txt` and `hashes-after.txt`: sha256 of `onyx/server.py`, `onyx/live.py`, `onyx/gate.py`, every file in `onyx/agents/` (the prompts), and `rules.json`, `mandates.json`, `gate_lists.json`, `tool_sets.json`, `live_text.json`. `diff` prints nothing: **15 files, equal.**

### 4. The new tests, and order 46's

`tests/test_closed_cases_number_48.py`: the real server on the mock model, the page in headless Chromium at 1366 x 768, cases replied to and closed through the staff routes. The repo can run page script in a test (order 40c's pattern), so all four checks run in the test itself. Log `docs/report-back/order48/new-tests.log`:

```
1. no closed case: {'button': None, 'expanded': None, 'type': None, 'lines': 0, 'visible': []}
2. one closed case: 'Closed cases: 1', aria-expanded true, line ['C-1, handover: closed by Human agent H-01 (synthetic), 2026-12-02 22:33 UTC. Note: Closed in the order 48 test (synthetic note).']
3. three closed: 'Closed cases: 3' folded ([]); click: ['C-1, handover: closed by Human agent H-01 (synthetic), 2026-12-02 22:33 UTC. Note: Closed in the order 48 test (synthetic note).', 'C-2, handover: closed by Human agent H-01 (synthetic), 2026-12-02 22:33 UTC. Note: Closed in the order 48 test (synthetic note).', 'C-3, handover: closed by Human agent H-01 (synthetic), 2026-12-02 22:33 UTC. Note: Closed in the order 48 test (synthetic note).']; second click: []
4. opened, two refreshes: true; redrawn at 3: true; another chat: 'Closed cases: 2' false; back to the first: false
4 passed in 31.69s
```

`tests/test_case_close_46.py`: not edited. Its suite line: `tests/test_case_close_46.py | 13 passed in 5.51s` (suite-a.log)

### 5. Freeze logs replay

Order 37's `replay_check.py`, log `docs/report-back/order48/replay.log`:

```
ALL: 131 logs, 131 whole and equal, 0 not
```

### 6. Full suite

`docs/report-back/order48/chunk48.sh` (order 46's runner with playwright on the path, so the order 40c and order 48 browser tests run). One pytest process per file, two halves in parallel. Logs `suite-a.log`, `suite-b.log`:

```
114 files, one process each (suite-final.log)
passed: 3271
failed: 0
skipped: 5
xfailed: 10
error: 0
```

That is order 47's 3,267 plus this order's 4. The first run (`suite.log`) also had 0 failed, but 34 skipped. Seven files skipped tests because the worktree had no copy of the gitignored local folders `kb/sources/`, `kb/chunks-full/` and `runs/local/teammate-try-2026-11-28/`. Those were copied in from the main folder, and the seven files were run again (`suite-rerun-with-sources.log`), all passed. `suite-final.log` is `suite.log` with those seven lines replaced. The 5 skips left are the same as order 47's (`test_gaps.py` 2, `test_kb.py` 3).

### 7. The walk

`scripts/shots_closed_cases_48.py` (the real server on the mock, as order 46's walk; S2 in English; signed in as H-01). Log `docs/report-back/order48/walk.log`:

```
shot docs/report-back/order48-shots/1-one-closed-case-line-shown.png: {"button": "Closed cases: 1", "aria_expanded": "true", "lines_drawn": 1, "lines_visible": ["C-1, handover: closed by Human agent H-01 (synthetic), 2026-12-02 22:12 UTC. Note: Refund of 45 AED agreed with the customer; premium content removed (synthetic)."]}
shot docs/report-back/order48-shots/2-two-closed-cases-folded.png: {"button": "Closed cases: 2", "aria_expanded": "false", "lines_drawn": 2, "lines_visible": []}
shot docs/report-back/order48-shots/3-two-closed-cases-after-click.png: {"button": "Closed cases: 2", "aria_expanded": "true", "lines_drawn": 2, "lines_visible": ["C-1, handover: closed by Human agent H-01 (synthetic), 2026-12-02 22:12 UTC. Note: Refund of 45 AED agreed with the customer; premium content removed (synthetic).", "C-2, handover: closed by Human agent H-01 (synthetic), 2026-12-02 22:12 UTC. Note: Roaming pack restarted, one day credited (synthetic)."]}
console errors and page errors: 0 []
done: 3 shots in docs/report-back/order48-shots
```

Shots, 1366 x 768:
- `docs/report-back/order48-shots/1-one-closed-case-line-shown.png`: "Closed cases: 1" with its line.
- `docs/report-back/order48-shots/2-two-closed-cases-folded.png`: "Closed cases: 2", folded.
- `docs/report-back/order48-shots/3-two-closed-cases-after-click.png`: after the click, the list opens and scrolls in its row.

### 8. Push and PR

`origin/final` checked before the push: still `a5bbcc0`, not moved, so no merge was needed. Branch pushed; PR __PR__ into `final`. Not merged.

## Open questions for hq

1. Two or more folded, one shown: Fable's reading of "when there are many". If Iyas wants it folded always, it is one line in `renderClosed`.
2. At 1366 x 768 the opened list shows about one and a half lines and scrolls (the 25% cap). Iyas's call whether that is enough.
3. `scripts/shots_close_case_46.py` now prints `closed_heading: []` because the heading became a button. Its shots are history; nothing reads that print. Left as is.

## What Iyas opens and checks

Start the mock, sign in on `/staff` as H-01, and open S2's chat in a second window on `/`. In the customer window, write a message. On the staff page, reply, then close the case with a note: **the cases** (the case details and the chat stay in sight), **the number** ("Closed cases: 1" with its line under it). Write again as the customer, reply and close again: "Closed cases: 2", folded. **The click**: the button opens the two lines; a second click folds them.

//
cd D:\Projects\engineering\onyx-pages; $env:PYTHONPATH="D:\Projects\engineering\onyx-pages"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve
//

Then open `http://127.0.0.1:8000/staff` and `http://127.0.0.1:8000/` in Chrome. Tested: the line started the mock from the worktree and `/staff` answered 200. The worktree now has a copy of the main folder's `.env` (gitignored), so the staff passcode works there.
