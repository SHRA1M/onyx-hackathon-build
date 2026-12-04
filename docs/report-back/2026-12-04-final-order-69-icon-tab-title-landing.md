# Final order 69: report-back (Opus, 2026-12-04)

## In plain words

- The site has its icon now, in the browser tab only. Iyas looked at the build and ruled the icon out of the top bar (section 9): the bar says "Mizan" in plain text again on all five pages, and the phone gap between tabs is back to what it was.
- The Evidence page's browser tab says "Evidence". Its heading on the page still says "For the judges" (the order changed only the tab).
- The plain address now opens the Mizan page. The Customer page lives at `/customer`, and "Customer" in every bar goes there.
- Three stops on the way, each answered by Iyas in the build window: the redirect code (303), the old "no image" tests (the icon is the one image allowed), and the phone bar (a slightly smaller gap between tabs, so it stays one line on an iPhone).
- One test was already failing on `final` before this order and still fails: it counts 19 wide tables on the Evidence page, and order 68 made it 20. Not touched here (outside this order's limits). Question 1 below.

Branch `final-icon-landing`, from `origin/final` 8b5b652. Build commit ff95210. PR #86 into `final`, waits for Iyas.

## Stops and answers

Full detail: `docs/report-back/2026-12-04-final-order-69-icon-tab-title-landing-stop-1.md`.

1. **Redirect code.** The order said "whichever code `Moved` already uses for `MOVED`; never 301 or 308". `Moved` used 301. Iyas: 303 (as the judges' link). `MOVED` entries now carry their own status: `{"/judges": ("/judges/", 301), "/": ("/mizan", 303)}`.
2. **"No image" tests.** `tests/test_mizan_page_62.py:80` (order 62) asserted no `<img` on `/mizan`. Iyas: the bar icon is the one image allowed; the check removes it, then asserts. The same answer was applied to `tests/test_four_tabs_44.py:150` (order 44 v2), which pinned the bare name link and "no image in the bar" (same reason, found after the answer).
3. **Phone bar.** With the icon, the bar needed 405 to 409 px on a 390 px phone and went to two lines. Iyas: on phones only, `column-gap` `0.9rem` to `0.6rem`, in `page.css` and the judges' style. Correction to the stop file's table: it said Mizan and Customer were already two lines on a phone. That was measured with a desktop scrollbar (15 px). Measured as a phone (touch, overlay scrollbar, as an iPhone), all five bars were one line before and are one line after.

## Done means

### 1. Fit check

1. `git log origin/final --oneline -3`: `8b5b652 Merge pull request #84` (order 68) heads `final`; `git merge-base --is-ancestor 06fa4f0 origin/final` passes (order 67). Pass.
2. `sha256sum mizan-icon.svg` = `9f73dc22014b8a508d5864487f1a46ad9abf1de92a585a7dd278e82f408aed76`. Pass. The copy `onyx/pages/mizan-icon.svg` has the same hash.
3. `<title>`: one line, `1905:<title>For the judges</title>`. Pass.
4. `tabs-name`: five lines, each with `<a href="/"` for Customer. Pass.
5. `STATIC["/"]` = `customer.html`; `MOVED = {"/judges": "/judges/"}`; `Moved` answers 301 for a `MOVED` entry. Stop 1.
6. Uses of `/` as the Customer page: 5 bars, the built `docs/judges/index.html`, 28 script lines in 18 shot and walk scripts (the stop file said 26 `goto` lines: a miscount; 25 `goto` lines and 3 loop entries), 20 test lines in 6 test files. All plainly "open the Customer page". No API path, cookie path, door address or sign-in return; no page script sends anyone to `/`. Pass.

### 2. Files changed (`git diff origin/final --stat`, at ff95210)

52 files, 343 insertions, 70 deletions: `onyx/server.py`; `onyx/pages/` (4 pages, `page.css`, new `mizan-icon.svg`); `scripts/build_judges_42.py`; `docs/judges/` (`index.html`, `judges.css`, `data.js` stamp line only: 1 line out, 1 in); 17 shot and walk scripts; 6 test files edited and 1 new; `CHANGELOG.md`; the filed order; the stop file; 14 shots. Nothing under `kb/`, `runs/`, `eval/`.

One generator change beyond the three: `onyx/server.py` grew 5 lines, so the judges' page quote of the four caps moved from lines 168 to 171 to 173 to 176 (words unchanged; order 55's rule). The build printed `missing 0` and `9 of 9` quotes found.

### 3. New tests: `tests/test_icon_landing_69.py`, 12 tests

Failed 12 of 12 on unchanged `final` (run in a throwaway worktree), pass 12 of 12 here. Their printed lines:

```
GET / -> 303 Location /mizan; GET /judges -> 301
GET / with no site passcode: 401, no Location; with it: 303 to /mizan
GET /customer 200, 3877 bytes, the file customer.html
GET /static/mizan-icon.svg 200 image/svg+xml, sha256 9f73dc22014b...
GET /favicon.ico 200 image/svg+xml, sha256 9f73dc22014b...
/customer: icon link in head, icon in tabs-name, Customer -> /customer
/staff: icon link in head, icon in tabs-name, Customer -> /customer
/adviser: icon link in head, icon in tabs-name, Customer -> /customer
/mizan: icon link in head, icon in tabs-name, Customer -> /customer
/judges/: icon link in head, icon in tabs-name, Customer -> /customer
```

Plus: the icon rule is in both style sheets; the judges' page has one `<title>`, "Evidence".

### 4. Tests of the files touched

- `test_judges_42`, `test_four_tabs_44`, `test_judges_link_50`, `test_mizan_page_62`, `test_customer_cards_56`, `test_icon_landing_69`: **94 passed, 0 failed.**
- `test_site_passcode_41`, `test_look_mic_25b2`, `test_server_25a`: **44 passed, 0 failed.**
- `test_fit_screens_65` (browser, with Playwright 1.57.0): **8 passed, 1 failed**: `test_8_evidence_tables_become_blocks_and_the_map_slides_on_a_phone`, `assert 20 == 19` at line 404. The same test on unchanged `final` (throwaway worktree): the same failure, `assert 20 == 19`. Order 68 added a table to the Evidence page; this test's count was not moved. Not caused by this order; see question 1.

Each edited test and script line, with the old address it pinned (all were `/`, now `/customer`), plus three lines pinning the bar's old look:

| line | old address | old line |
|---|---|---|
| `tests/test_site_passcode_41.py:23` | `/` | `PATHS = ("/", "/staff", "/static/page.css", "/api/options", "/staff/api/me")` |
| `tests/test_site_passcode_41.py:60` | `/` | `r = client("GET", "/", headers=[_basic(passcode)])` |
| `tests/test_site_passcode_41.py:70` | `/` | `page, api = c("GET", "/"), c("GET", "/api/options")` |
| `tests/test_site_passcode_41.py:123` | `/` | `statuses.append(c("GET", "/", headers=[_basic("wrong-passcode")]).status)` |
| `tests/test_site_passcode_41.py:125` | `/` | `during = c("GET", "/", headers=[_basic(SITE)])` |
| `tests/test_site_passcode_41.py:127` | `/` | `other = t25.Client(app, "127.0.0.4")("GET", "/", headers=[_basic(SITE)])` |
| `tests/test_site_passcode_41.py:130` | `/` | `assert c("GET", "/", headers=[_basic(SITE)]).status == 429` |
| `tests/test_site_passcode_41.py:132` | `/` | `after = c("GET", "/", headers=[_basic(SITE)])` |
| `tests/test_site_passcode_41.py:213` | `/` | `got = {path: c("GET", path).status for path in ("/", "/static/page.css", "/api/options")}` |
| `tests/test_site_passcode_41.py:232` | `/` | `r = c("GET", "/")` |
| `tests/test_site_passcode_41.py:238` | `/` | `assert c("GET", "/", headers=[_basic(SITE)]).status == 200` |
| `tests/test_site_passcode_41.py:269` | `/` | `c("GET", "/")` |
| `tests/test_look_mic_25b2.py:57` | `/` | `for path in ("/", "/staff", "/static/page.css", "/static/fonts/IBMPlexSans-Regular.woff2", "/nowhere"):` |
| `tests/test_server_25a.py:394` | `/` | `routes = [("GET", "/"), ("GET", "/staff"), ("GET", "/static/page.css"), ("GET", "/static/chat.js"),` |
| `tests/test_fit_screens_65.py:26` | `/` | `PAGES = ("/mizan", "/", "/staff", "/adviser", "/judges/")` |
| `tests/test_fit_screens_65.py:177` | `/` | `_open(page, "/")` |
| `tests/test_fit_screens_65.py:301` | `/` | `_open(page, "/")` |
| `tests/test_fit_screens_65.py:424` | `/` | `_open(page, "/")` |
| `tests/test_four_tabs_44.py:24` | `/` | `TABS = [("/", "Customer"), ("/staff", "Staff"), ("/adviser", "Adviser desk"), ("/judges/", "Evidence")]` |
| `tests/test_mizan_page_62.py:51` | `/` | `BAR = [("/mizan", "Mizan"), ("/", "Customer"), ("/staff", "Staff"), ("/adviser", "Adviser desk"),` |
| `scripts/shots_bigger_pages_38.py:114` | `/` | `page.goto(b36.BASE + "/")` |
| `scripts/shots_case_numbers_63.py:67` | `/` | `c.goto(base + "/")` |
| `scripts/shots_close_case_46.py:85` | `/` | `page.goto(b36.BASE + "/")` |
| `scripts/shots_closed_cases_48.py:95` | `/` | `page.goto(b36.BASE + "/")` |
| `scripts/shots_fit_screens_65.py:83` | `/` | `pg.goto(base + "/")` |
| `scripts/shots_fit_screens_65.py:127` | `/` | `pg.goto(base + "/")` |
| `scripts/shots_fit_screens_65.py:155` | `/` | `pg.goto(base + "/")` |
| `scripts/shots_handover_38b.py:109` | `/` | `page.goto(b36.BASE + "/")` |
| `scripts/shots_staff_plain_61.py:80` | `/` | `c.goto(base + "/")` |
| `scripts/walk_adviser_desk_chats_40c.py:98` | `/` | `customer.goto(b36.BASE + "/")` |
| `scripts/walk_beside_gap_36.py:83` | `/` | `page.goto(BASE + "/")` |
| `scripts/walk_customer_cards_56.py:97` | `/` | `page.goto(base + "/")` |
| `scripts/walk_customer_cards_56.py:173` | `/` | `pg.goto(base + "/")` |
| `scripts/walk_four_tabs_44.py:93` | `/` | `page.goto(base + "/")` |
| `scripts/walk_four_tabs_44.py:177` | `/` | `pg.goto(base + "/")` |
| `scripts/walk_held_answer_36.py:45` | `/` | `customer.goto(b36.BASE + "/")` |
| `scripts/walk_look_mic.py:126` | `/` | `page.goto(base + "/")` |
| `scripts/walk_look_mic.py:206` | `/` | `customer.goto(base + "/")` |
| `scripts/walk_look_mic.py:267` | `/` | `page.goto(base + "/")` |
| `scripts/walk_look_mic.py:282` | `/` | `for path, lang in (("/", "en"), ("/", "ar"), ("/staff", "en")):` |
| `scripts/walk_look_mic.py:285` | `/` | `if path == "/":` |
| `scripts/walk_look_mic.py:323` | `/` | `page.goto(base + "/")` |
| `scripts/walk_mizan_page_62.py:65` | `/` | `for path, name in (("/", "customer"), ("/judges/", "judges")):` |
| `scripts/walk_site_door_41.py:75` | `/` | `first = page.goto(BASE + "/")` |
| `scripts/walk_site_door_41.py:98` | `/` | `again = page.goto(BASE + "/")` |
| `scripts/walk_staff_adviser_57.py:96` | `/` | `pg.goto(b36.BASE + "/")` |
| `scripts/walk_staff_adviser_57.py:123` | `/` | `page.goto(base + "/")` |
| `scripts/walk_words_buttons.py:130` | `/` | `page.goto(BASE + "/")` |
| `tests/test_mizan_page_62.py:80` | bar look | `assert "<img" not in page and "<image" not in page` (stop 2) |
| `tests/test_mizan_page_62.py:132` | bar look | `'<a class="tabs-name" href="/mizan" aria-current="page">Mizan</a>' in bar` |
| `tests/test_four_tabs_44.py:150` | bar look | `'<a class="tabs-name" href="/mizan">Mizan</a>' in bar and "<img" not in bar` (stop 2's answer) |

No test pinned the old title "For the judges".

### 5. Shots, on the mock (order 36's server, mock model), in `docs/report-back/order69-shots/`

The pages have no dark style, so light only. 1920 x 1080 as a PC; 390 x 844 as a phone (touch, overlay scrollbar). Script kept outside the repo (`D:\Projects\engineering\shots_icon_landing_69.py`; the order's file list has no room for it).

Bar height in px, before (`origin/final`, same script) and after:

| page | 1920 x 1080 before / after | 390 x 844 before / after |
|---|---|---|
| Mizan | 43.9, 1 line / 43.9, 1 line | 41, 1 line / 41, 1 line |
| Customer | 43.9, 1 / 43.9, 1 | 41, 1 / 41, 1 |
| Staff | 43.9, 1 / 43.9, 1 | 41, 1 / 41, 1 |
| Adviser desk | 43.9, 1 / 43.9, 1 | 41, 1 / 41, 1 |
| Evidence | 43.9, 1 / 43.9, 1 | 41, 1 / 41, 1 |

Growth 0 px everywhere; no wrap. Sideways overflow 0 px in all 10. Icon box 19.8 x 19.8 px on the PC, 16.8 x 16.8 px on the phone, loaded; its middle sits 1.7 px (PC) and 1.5 px (phone) above the middle of the link box.

- `plain address`: `http://127.0.0.1:8869/` ends on `http://127.0.0.1:8869/mizan`, both sizes (`plain-address-*.png`).
- `/customer`: title "Sahab Telecom app chat (demo)", both sizes (`customer-*.png`).
- Console errors after: 4, all `401 at /staff/api/me` (the staff page asking "am I signed in?" before sign-in, excused since order 44 v2's stop 2). Before: 5, the same four and one `404 at /favicon.ico`. The favicon 404 no longer appears: the pages now name their icon, so the browser does not ask for `/favicon.ico`; if it does, it gets the icon (test 4). The old excuse is no longer needed. The walk scripts still carry it; harmless, left as is (they are outside this order's file list for that change).

### 6. The browser tab

No real-browser shot (a headless shot has no tab strip). The test line above shows the icon link in the head of all five pages. Iyas looks at the tab himself after the deploy.

### 7. Key scan

`uv run pytest tests/test_pipeline_security.py`: 5 passed, run after commit 50c7d4a (the report-back), before the PR.

### 8. PR

PR #86, `final-icon-landing` into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/86

## 9. Iyas's look (2026-12-04): the icon only in the browser tab

Iyas looked at PR #86 and ruled: the icon belongs only in the browser tab, not in the top bar. This undoes stop 2 and stop 3 above; sections 3 to 5 describe the build before this change.

**What changed.**

- The `<img class="tabs-icon">` is gone from the bar on all five pages (`onyx/pages/` four pages; the judges' page through `scripts/build_judges_42.py`, then `docs/judges/` rebuilt, `data.js` stamp line only).
- The rule `.tabs .tabs-icon` is gone from `page.css` and the judges' style.
- The phone gap between tabs is back to `0.9rem` (stop 3 set `0.6rem` only for the icon).
- `git diff 8b5b652` (the `final` this branch started from) on `onyx/pages/page.css` and `docs/judges/judges.css`: empty. Both style sheets are byte for byte as before order 69.
- Kept: the icon link in the head of all five pages, `/static/mizan-icon.svg`, `/favicon.ico`, the "Evidence" tab title, `/` to `/mizan` (303), `/customer`.

**Tests that pinned the bar icon, now pinning its absence.**

| line | was | now |
|---|---|---|
| `tests/test_icon_landing_69.py` test 5 | icon inside the `tabs-name` link | the link is plain `Mizan`, no `<img` in the bar, no `tabs-icon` on the page |
| `tests/test_icon_landing_69.py` test 6 | icon rule in both style sheets | no `tabs-icon` and phone gap `0.9rem` in `page.css`, the judges' style and the build script (3 cases) |
| `tests/test_four_tabs_44.py:151` | bar may hold the icon | back to order 44 v2's line: plain name link, no `<img` in the bar |
| `tests/test_mizan_page_62.py:81` | page may hold the icon | back to order 62's line: no `<img`, no `<image` |
| `tests/test_mizan_page_62.py:133` | name link with the icon | back to `<a class="tabs-name" href="/mizan" aria-current="page">Mizan</a>` |

Test first: with the tests changed and the pages not yet, 11 failed, 11 passed. After the change, all pass.

**Tests run (the 16 test files that read the touched pages, style sheets or build script).**

- Part 1 (`test_adviser_desk_40`, `test_adviser_desk_chats_40c`, `test_case_numbers_63`, `test_closed_cases_number_48`, `test_customer_cards_56`, `test_fit_screens_65`, `test_four_tabs_44`, `test_icon_landing_69`): 30 passed, 4 skipped (browser tests: Playwright is not in this environment, run below).
- Part 2 (`test_judges_42`, `test_judges_link_50`, `test_look_mic_25b2`, `test_mizan_page_62`, `test_server_25a`, `test_site_passcode_41`, `test_staff_adviser_layout_57`, `test_staff_plain_61`): 117 passed, 2 skipped.
- The browser tests, with Playwright 1.57.0 (`test_fit_screens_65`, `test_adviser_desk_chats_40c`): 14 passed, 1 failed: `test_8`, `assert 20 == 19` at line 404, the same failure as on `final` before this order (question 1).
- `test_icon_landing_69` printed lines now:

```
/customer: icon link in head, plain Mizan in the bar, Customer -> /customer
/staff: icon link in head, plain Mizan in the bar, Customer -> /customer
/adviser: icon link in head, plain Mizan in the bar, Customer -> /customer
/mizan: icon link in head, plain Mizan in the bar, Customer -> /customer
/judges/: icon link in head, plain Mizan in the bar, Customer -> /customer
14 passed
```

**The bar, measured on the mock (mock model, no spend), shots in `docs/report-back/order69-no-bar-icon-shots/`.**

| size | bar on all five pages | gap between tabs | image in the bar |
|---|---|---|---|
| 1920 x 1080 (PC) | 44 px, one line | 22 px | none |
| 390 x 844 (iPhone 12 to 16, touch) | 41 px, one line | 15.3 px (0.9rem) | none |
| 360 x 740 (narrower phone, touch) | 81 px, two lines | 15.3 px (0.9rem) | none |

Key scan after commit b4d09b8: `uv run pytest tests/test_pipeline_security.py`, 5 passed. Pushed to PR #86, not merged.

Sideways overflow 0 px in all 15. The two lines at 360 px come with the `0.9rem` gap Iyas asked back; the bar and both style sheets are the same as before order 69, so that page width wrapped before order 69 too (follows from the identical files; not run on `final` separately). Every page still names the icon in its head; the Evidence tab title is "Evidence". The older shots in `order69-shots/` show the bar icon and are kept as the record of the first build.

## Questions for hq

1. `tests/test_fit_screens_65.py:404` expects 19 tables of three columns or more on the Evidence page; since order 68 there are 20. A one-line fix (19 to 20) for a later order, or a ruling that 20 is right?
2. The judges' page heading still reads "For the judges" while its tab reads "Evidence". Intended (the order changed the tab only); named here in case hq wants them to match.

## After the merge

Deploy (separate step): `bash deploy.sh <merge commit>` in `D:\Projects\engineering\mizan-demo-host`. Then the plain address lands on Mizan, the tab shows the icon, "Customer" opens `/customer`. The booth's landscape screen uses `https://mizan.dp-technologies.net/customer`.
