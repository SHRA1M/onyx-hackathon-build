# Report-back: final order 62 as changed by 62b, the Mizan page and the bar's two names (Opus, 2026-12-03/04)

What changed, in plain words:

1. A new page at `/mizan`, "Mizan inside a telecom operator": a drawing of the TDRA, Sahab Telecom (made up) with Mizan as the navy band every AI step must pass, and the customers, with five numbered arrows.
2. Under the drawing: the five numbered sentences, "What Sahab gains", "What is built today, and what is not", and a link to Evidence. All words are the order's, word for word.
3. In the bar on every page, "Mizan" is now a link to that page, and the last tab reads "Evidence" instead of "Judges". The address `/judges/` and that page's title "For the judges" did not change.
4. The page has no script and no style written on an element; the security header is unchanged. It sits behind the site's door like every page and needs no staff sign-in.
5. PR #75 was already in `final` when the page phase ended, so the bar was done in the same session (62b, change 5, "it is there"). PR into `final`, not merged: it waits for Iyas's look.

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-62-mizan-page-and-tab-names-2026-12-03.md`, changed by `final-order-62b-mizan-page-now-2026-12-03.md`. Worktree `D:\Projects\engineering\onyx-pages`, branch `final-mizan-page`, cut from `origin/final` at `6b95eda`. No model call, USD 0.

## Done means

### 1. The five fit check prints (before any edit)

1. Head of `origin/final`: `6b95eda Merge pull request #74`. PR #74 merged (`6b95eda`), PR #76 merged (`e029271`). PR #75 not in `final` at the start (62b: checked later).
2. Pages are served by fixed entries in `STATIC` (`onyx/server.py`); a new page needs one entry and its file in `onyx/pages/`. The header of `GET /`, whole: `content-security-policy: default-src 'self'; frame-ancestors 'none'`, `x-frame-options: DENY`, `x-content-type-options: nosniff`, `referrer-policy: no-referrer`, `x-robots-tag: noindex, nofollow`, `cache-control: no-store`.
3. The bar is written in `customer.html:13`, `staff.html:13`, `adviser.html:14` and `scripts/build_judges_42.py:1616` (built into `docs/judges/index.html:10`). Pinned by `tests/test_four_tabs_44.py` lines 24, 148 and 150. `test_judges_42.py` pins no bar word.
4. The generator quotes `onyx/server.py` by number at lines 44, 139, 140, 141, 142.
5. The figures, each borne out:
   - 2 live agents (care, adviser): the judges' page, Agents table: "One care agent, Arabic and English, in the live app" and "Staff tell the adviser what the regulator sent ... Runs in Mizan today"; every other row "Design, not built".
   - "seven TDRA letters and ten pointed questions, 68 asks, no wrong figure": `docs/judges/data.js:3899` (Agents section).
   - "3 business days": `onyx/data/rules.json` rule `cpr-26-16-1`, value 3, unit business days, quote "the Licensee shall resolve the Dispute and respond to the TDRA within three (3) business days".
   - "fine from AED 50,000 (Cabinet Resolution 57/2024)": `docs/judges/data.js:3980`, seven moments row 4: "Cabinet Resolution 56/2024 art. 4(5); fine from AED 50,000 (Resolution 57/2024)".

### 2. `git diff origin/final --stat` (origin/final at `92d55a9`, PR #75 in it)

```
 CHANGELOG.md                                       |   1 +
 docs/judges/data.js                                |   2 +-
 docs/judges/index.html                             |   2 +-
 docs/report-back/order62-shots/ (12 png)           | new
 onyx/pages/adviser.html                            |   2 +-
 onyx/pages/customer.html                           |   2 +-
 onyx/pages/mizan.html                              | 117 +++++++++++++++++
 onyx/pages/page.css                                |  41 ++++++
 onyx/pages/staff.html                              |   2 +-
 onyx/server.py                                     |   1 +
 scripts/build_judges_42.py                         |  10 +-
 scripts/walk_mizan_page_62.py                      |  83 ++++++++++++
 tests/test_four_tabs_44.py                         |   6 +-
 tests/test_mizan_page_62.py                        | 142 +++++++++++++++++++++
 25 files changed, 398 insertions(+), 13 deletions(-)
```

(Plus this report-back.) Under `onyx/`: the new page, `page.css` (one block at its end), the three pages' bar line, the server's entry. sha256 (first 16), `origin/final` then branch:

```
c66a94b307908b57 c66a94b307908b57  onyx/live.py
46eb0da7a08d695a 46eb0da7a08d695a  onyx/gate.py
7da8853aec983337 7da8853aec983337  onyx/data/demo.json
```

`git diff origin/final --stat -- onyx/data onyx/agents`: empty (every rule, mandate, prompt and agent file equal).

### 3. The new test and the edited ones

- `tests/test_mizan_page_62.py`, 6 tests: 6 passed. Red first: with the server's entry taken out, 5 of the page tests failed (404); with it, 5 passed. The sixth (the bar on all five pages) failed until the judges' page was rebuilt, then passed. The test was written after the page, not before it.
  1. `GET /mizan` 200 with the site's 6 security headers unchanged.
  2. No `style="`, no `<style>`, no `<script>`, no `on...=` handler, no image; the only `url(...)` are the two arrowheads in the page.
  3. Heading, lead, the five sentences, the two lists of 4 and the last line: word for word, top to bottom in the order's order.
  4. One drawing, 23 labels as the order names them; figures in the page's words: only 3, 50,000, 57/2024.
  5. Its own bar: Mizan (marked), Customer, Staff, Adviser desk, Evidence.
  6. The bar on all five pages: the same five, each with its own tab marked, the same markup apart from the mark.
- `tests/test_four_tabs_44.py`: three lines that pinned the old bar words, edited:
  - line 24 old: `TABS = [("/", "Customer"), ("/staff", "Staff"), ("/adviser", "Adviser desk"), ("/judges/", "Judges")]`
    new: `TABS = [("/", "Customer"), ("/staff", "Staff"), ("/adviser", "Adviser desk"), ("/judges/", "Evidence")]`
  - line 148 old: `assert re.findall(r">([^<]+)</a>", bar) == [t for _, t in TABS], href`
    new: `assert re.findall(r">([^<]+)</a>", bar) == ["Mizan"] + [t for _, t in TABS], href`
  - line 150 old: `assert 'dir="ltr"' in bar and '<span class="tabs-name">Mizan</span>' in bar and "<img" not in bar, href`
    new: `assert 'dir="ltr"' in bar and '<a class="tabs-name" href="/mizan">Mizan</a>' in bar and "<img" not in bar, href`
- `tests/test_judges_42.py`: no edit needed.

### 4. Freeze logs and full suite

Not run, by Iyas's decision in the order: they run once, on `final`, after orders 59 to 62 are merged.

### 5. Every test file that reads a changed file

22 files (every test that reads `server.py`, `page.css`, the three pages, the generator or `docs/judges/`, or goes through `test_server_25a`'s client), run with Playwright so 40c and 48 are not skipped, after the bar and the rebuild:

- Part A, 11 files (`test_adviser_desk_40`, `test_adviser_desk_chats_40c`, `test_case_close_46`, `test_case_numbers_63`, `test_chat_cap_flag_37`, `test_closed_cases_number_48`, `test_customer_cards_56`, `test_enter_sends_34`, `test_four_tabs_44`, `test_judges_42`, `test_localmodel`): **109 passed** in 132 s, 0 skipped.
- Part B, 11 files (`test_look_mic_25b2`, `test_mizan_page_62`, `test_one_handover_38b`, `test_regulator_31`, `test_server_25a`, `test_site`, `test_site_passcode_41`, `test_staff_adviser_layout_57`, `test_staff_plain_61`, `test_task_56e`, `test_words_buttons_25b1`): **135 passed** in 81 s, 0 skipped.

**244 passed, 0 failed.** On the way, in the page phase (before the bar), `test_judges_42.py` (4 errors) and `test_four_tabs_44.py` test 6 (1 failed) stopped because the generator's four quotes of `server.py` had moved down one line; 62b had left that to the rebuild, which fixed it.

### 6. The judges' page rebuilt

The generator's line numbers moved, no word changed: `onyx/server.py` 139 to 140 (`visitor_chats: int = 3`), 140 to 141 (`visitor_messages: int = 30`), 141 to 142 (`day_chats: int = 40`), 142 to 143 (`day_usd: float = 5.0`). Line 44 did not move. Rebuilt once on commit `a2afb64`: `[check] copied texts: 477, not found: 0`, `[check] paths named: missing 0`. `git diff` of `docs/judges/`: `data.js` 1 line (the stamp: "Made by script on 2026-12-04 from commit a2afb64."), `index.html` 1 line (the bar).

### 7. Shots, measures, contrasts

Shots in `docs/report-back/order62-shots/`: `mizan-top-` and `mizan-bottom-` at 1920x1080, 1366x768, 390x844; `bar-customer-` and `bar-judges-` at the same three sizes. By `scripts/walk_mizan_page_62.py --base http://127.0.0.1:8062 --bar` on the mock.

| Size | Sideways /mizan | Drawing (w x h) | Drawing foot / window | Smallest label on screen | Sentence text | Sideways / and /judges/ |
|---|---|---|---|---|---|---|
| 1920 x 1080 | 0 px | 1100 x 570 | 764 / 1080, in first view | 16 px | 20 px | 0, 0 |
| 1366 x 768 | 0 px | 1100 x 528 (scaled 0.93) | 722 / 768, in first view | 14.8 px | 20 px | 0, 0 |
| 390 x 844 | 0 px | 345 x 179 | 517 / 844 | 5 px | 20 px | 0, 0 |

Bar read on each page and size: `/mizan` "Mizan [current], Customer, Staff, Adviser desk, Evidence"; `/` "Mizan, Customer [current], ..., Evidence"; `/judges/` "Mizan, Customer, Staff, Adviser desk, Evidence [current]".

Console on `/mizan`: 1 message, `404 http://127.0.0.1:8062/favicon.ico`, on the first load only; it is the favicon 404 every page gives, excused by order 44 v2's stop 2 ruling. Nothing else, on `/mizan` or on the other pages.

Label contrasts, worked out from `page.css`'s colours as Chrome applies them (the `oklch` values), all at least 4.5 to 1:

```
 6.00 : 1  small labels (Compliance staff, Staff on shift)  (muted on panel)
 5.18 : 1  TDRA's 'the telecom regulator'  (muted on bubble-out)
 5.58 : 1  labels on the page (papers, customers)  (muted on bg)
14.64 : 1  building names (Sahab, TDRA, Customers)  (navy on panel)
12.66 : 1  TDRA name on its fill  (navy on bubble-out)
13.62 : 1  Customers name on the page  (navy on bg)
14.97 : 1  Adviser AI, Care AI  (ink on bubble-out)
14.64 : 1  the band's two lines  (white on navy)
16.11 : 1  Sealed log line  (ink on bg)
 6.25 : 1  'held'  (hold on panel)
 7.16 : 1  arrow numbers  (navy on gold)
```

### 8. The key scan last

See "Key scan and PR" at the end.

### 9. Merge, PR

`origin/final` moved during the build (PR #75, `92d55a9`) and was merged in at `a9da6bd`, as 62b change 5 says. See "Key scan and PR" at the end.

### 10. This file

`docs/report-back/2026-12-03-final-order-62-mizan-page.md`.

## What differs from the order, and decisions taken

1. **CHANGELOG clash on the merge of `final`.** 62b says a clash outside `page.css`, `server.py` and the judges' page is a stop. The only clash was `CHANGELOG.md` (order 62's new line and the lines of orders 57, 61 and 63 in the same place). I asked; Iyas chose "keep all, go on". All four lines kept.
2. **The arrow numbered 4 has two legs** (Care AI up to the band; the band out to the customers), and each leg carries a "4" marker. So the drawing shows six number markers for five arrows.
3. **The page's `<title>`** is the heading's words, "Mizan inside a telecom operator" (the other pages fill their title by script; this page has none).
4. **The drawing's labels as the order wraps them.** "the telecom regulator", "regulations, letters, disputes" and "the app chat, Arabic or English" are each split over two lines; the words are the order's.
5. **The "Mizan" link keeps the name's look** through its existing class `tabs-name` (semi-bold, navy). On `/mizan` it carries `aria-current="page"` and so gets the gold underline like any marked tab.
6. **No favicon was added** (no new icon), so the excused favicon 404 stays on the first load.

## Open questions for hq

1. **The drawing on a phone.** At 390 x 844 the drawing is scaled to the width, as ordered, and its labels come out about 5 px high: the shape is visible, the labels are not readable. The five sentences under it are at full size (20 px). If the drawing must read on a phone, it needs its own phone layout (an order).
2. **Two walk scripts still name "Judges"**, and this order did not allow editing them: `scripts/walk_look_mic.py:39` (`BAR_WORDS`, used for A.7d's word count) and `scripts/walk_four_tabs_44.py` lines 120 and 203 (it clicks the tab "Judges"). Neither runs in any test, and neither was run here. The next time they run, `walk_four_tabs_44.py` will stop at the click, and `walk_look_mic.py` A.7d will count the bar's words as page words. A one-line order can fix both.
3. **The full suite and the freeze-log replay** run once on `final` after this PR is merged (order 60's rule, unchanged).

## Key scan and PR

- Key scan (`tests/test_pipeline_security.py`) after the report-back's commit `27722ea`, before the PR: `5 passed in 31.71s`. It is run once more after this paragraph's own commit, before its push (a file cannot hold the scan of the commit that holds it); that last result is given in the build window's closing message.
- `origin/final` at `92d55a9` before the push: it is in the branch (`git merge-base --is-ancestor`), no second merge needed.
- Pushed `final-mizan-page` by explicit refspec. **PR #79 into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/79. Not merged.** It waits for Iyas's look.

## Start line

Iyas: start the app with the line below, then open `http://127.0.0.1:8000/mizan`.

//
cd D:\Projects\engineering\onyx-pages; $env:PYTHONPATH="D:\Projects\engineering\onyx-pages"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
