# Final order 69, stop 1 (interim, Opus, 2026-12-04)

**Plain words first:** the order asks for the redirect from `/` to `/mizan` to use "whichever code `Moved` already uses for `MOVED`", and also says "never 301 or 308". The code `Moved` uses for `MOVED` today is 301. Both cannot be true, so the build stopped before any edit (stop rule 1: a fit check item differs).

Branch `final-icon-landing` made from `origin/final` (8b5b652). No file changed yet.

## Fit check, as run

1. `git log origin/final --oneline -3`: `8b5b652 Merge pull request #84` (order 68) at the head; `git merge-base --is-ancestor 06fa4f0 origin/final` passes (order 67, PR #83). Pass.
2. `sha256sum mizan-icon.svg`: `9f73dc22014b8a508d5864487f1a46ad9abf1de92a585a7dd278e82f408aed76`. Matches. Pass.
3. `grep -n "<title>" scripts/build_judges_42.py`: one line, `1905:<title>For the judges</title>`. Pass.
4. `class="tabs-name"`: five lines (`adviser.html:14`, `customer.html:13`, `mizan.html:11`, `staff.html:13`, `build_judges_42.py:1909`), each with `<a href="/"` for Customer. Pass.
5. `STATIC` has `"/": ("customer.html", ...)` (server.py:54); `MOVED = {"/judges": "/judges/"}` (server.py:76). **Status `Moved` answers for a `MOVED` entry: 301.** `class Moved.__init__(self, location, status=301)` (server.py:230), and `raise Moved(MOVED[path])` (server.py:819) passes no status. The only other use is the judges' link: `raise Moved(JUDGE_LANDING, 303)` (server.py:758), which already lands on `/mizan` with 303. **Differs from the order.**
6. Uses of `/` as the Customer page: the five bars (above); `docs/judges/index.html:10` (built); 26 `goto(... + "/")` lines in 18 shot and walk scripts (`scripts/shots_*`, `scripts/walk_*`); tests `test_fit_screens_65.py` (26, 177, 301, 424), `test_four_tabs_44.py:24`, `test_mizan_page_62.py:51`, `test_look_mic_25b2.py:57`, `test_server_25a.py:394`, `test_site_passcode_41.py` (23, 60, 70, 123, 125, 127, 130, 132, 213, 232, 238, 269). Every one opens the Customer page (the door tests open it through the passcode and expect 200). None is an API path, cookie path, door address or sign-in return; no page script sets `location` to `/`. Pass (no stop 2, no stop 5).

## Question for Iyas (or hq `mizan`)

1. Which status should `/` answer with?
   - **(a) 303, recommended.** Same as the judges' link, which already lands on `/mizan` with 303; `/judges` keeps its 301. One extra entry, the rest of `MOVED` untouched.
   - (b) 302 for `/`, `/judges` keeps 301.
   - (c) Change every `MOVED` entry to a temporary code, `/judges` included (wider than the order).

## Answer (Iyas, 2026-12-04, in the build window)

(a) 303. `/` answers 303 with `Location: /mizan`; `/judges` keeps its 301. The build went on.

# Stop 2 (interim, Opus, 2026-12-04)

**Plain words first:** a test from order 62 says the Mizan page holds no image at all (`tests/test_mizan_page_62.py:80`, `assert "<img" not in page and "<image" not in page  # no photo, no picture file`). Order 69 puts the icon in the bar as an `<img>`, so this test fails. Stop rule 3 allows only three reasons for a failing test (the old address `/`, the old title, the favicon 404 excuse); this is a fourth.

Run: 7 named test files, 102 tests: 15 failed. 14 are the old address `/` (it now answers 303, the tests expected 200) or the bar lists that pinned `/`. 1 is this line.

## Question

1. May the line become "no image except the bar's icon"? It would remove the one `<img class="tabs-icon" src="/static/mizan-icon.svg" alt="">` from the page before checking, so a photo or any other picture file still fails the test.
   - (a) yes, recommended.
   - (b) no: take it to hq.

## Answer (Iyas, 2026-12-04, in the build window)

(a) yes. The check removes the one bar icon, then asserts no `<img` and no `<image`. The build went on.

# Stop 3 (interim, Opus, 2026-12-04)

**Plain words first:** on the iPhone size (390 x 844) the icon pushes the bar onto two lines on three pages. Stop rule 4.

Bar height in px, mock server, measured in Chromium on `origin/final` (before) and this branch (after):

| page | 1920 x 1080 before / after | 390 x 844 before / after |
|---|---|---|
| Mizan | 43.9, 1 line / 43.9, 1 line | 81, 2 lines / 81, 2 lines |
| Customer | 43.9 / 43.9 | 81, 2 lines / 81, 2 lines |
| Staff | 43.9 / 43.9 | **41, 1 line / 81, 2 lines** |
| Adviser desk | 43.9 / 43.9 | **41, 1 line / 81, 2 lines** |
| Evidence | 43.9 / 43.9 | **41, 1 line / 81, 2 lines** |

On a 390 px phone the bar needs 405 to 409 px with the icon. The gap between tabs on a phone is `0.9rem` (15.3 px). Tried by script, not built:

| gap on phones | width needed | lines on all five pages |
|---|---|---|
| 0.9rem (today) | 405 to 409 | 2 |
| 0.7rem | 392 to 395 | 2 |
| 0.6rem | 385 to 388 | 1 (41 px), Mizan and Customer included |
| 0.5rem | 378 to 382 | 1 |

## Question

1. What should the phone bar do?
   - (a) recommended: on phones only, the gap between tabs goes from `0.9rem` to `0.6rem`, in `page.css` and the judges' style. All five bars are then one line at 390 px, Mizan and Customer too (they were two lines before this order). Narrower phones (360 px) still wrap, as Mizan and Customer did before.
   - (b) keep two lines on phones on all five pages (81 px), as Mizan and Customer already had.
   - (c) take it to hq.

## Answer (Iyas, 2026-12-04, in the build window)

(a) the smaller gap: on phones only, `column-gap` `0.9rem` to `0.6rem`, in `page.css` and the judges' style. The build went on.
