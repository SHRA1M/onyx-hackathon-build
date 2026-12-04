# Final order 69: the Mizan icon, the Evidence tab title, the plain link lands on /mizan (Fable, 2026-12-04)

**Decided by Iyas, 2026-12-04:** the icon (he saw `icon-2026-12-04/preview-2.png` and said yes): an AI network of dots and lines in the shape of a level scale, amber, no background. The browser tab of `/judges/` says "Evidence". The plain link opens `/mizan`. This order builds that and does not re-decide it.

**Where:** `D:\Projects\engineering\onyx-judges`, a fresh Opus window, new branch `final-icon-landing` from `origin/final`. **Starts only after orders 67 and 68 are merged into `final`.** One task, three small changes, one PR against `final`.

No research behind this order: it is our own pages, and the routes were read in the code (`onyx/server.py` lines 54 to 80, 818 to 819; the bar line of the four files in `onyx/pages/`; `scripts/build_judges_42.py` lines 1746 and 1750, as they stood on branch `final-evidence-plain`, 2026-12-04). No model call is added or changed, so the seven layers of `_reference/llm-agents.md` are untouched.

## Sources allowed

This order; the icon file named below; the repo as it stands on `origin/final`. Nothing from memory. Anything this order does not settle is a stop, not a guess.

## Fit check (print each, before any edit)

1. `git log origin/final --oneline -3`: the merges of orders 67 and 68 are there. If not: stop.
2. `sha256sum` of `D:\Projects\hq\mizan\ai-for-good-hackathon\icon-2026-12-04\mizan-icon.svg` equals `9f73dc22014b8a508d5864487f1a46ad9abf1de92a585a7dd278e82f408aed76`. If not: stop.
3. `grep -n "<title>" scripts/build_judges_42.py`: exactly one line, `<title>For the judges</title>`.
4. The bar: `grep -n 'class="tabs-name"' onyx/pages/*.html scripts/build_judges_42.py`: five lines, each with `<a href="/"` for Customer.
5. `STATIC` in `onyx/server.py` has `"/": ("customer.html", ...)`; `MOVED` is `{"/judges": "/judges/"}`; print the status code `Moved` answers with for a `MOVED` entry.
6. Every other use of the address `/` as the Customer page: grep `onyx/`, `scripts/`, `tests/`, `docs/judges/` for a link, redirect, fetch or test that opens `/` (for example `href="/"`, `location` set to `"/"`, `get("/")`, `goto(base + "/")`). Print the list with file and line. This list is what change 3 edits.

## The three changes

### 1. The icon

- Copy the icon file byte for byte to `onyx/pages/mizan-icon.svg`. Serve it by one fixed entry in `STATIC`: `/static/mizan-icon.svg`, type `image/svg+xml`.
- **Browser tab:** every page (`customer.html`, `staff.html`, `adviser.html`, `mizan.html`, and the judges' page from its generator) gets `<link rel="icon" type="image/svg+xml" href="/static/mizan-icon.svg">` in its head. `/favicon.ico` answers with the same file and type (one more fixed entry), so a browser that asks for it no longer gets 404.
- **The bar:** in all five bars, the icon sits inside the `tabs-name` link, before the word "Mizan": an `<img>` of that file, `alt=""`, height about the height of the word (1.1em), a small gap after it, centred on the text line. The word "Mizan" and its link stay as they are. No inline style or script (the site's content-security-policy forbids them): the rule goes in `onyx/pages/page.css` and in the judges' style the generator writes.
- The icon is never redrawn, recoloured or given a background.

### 2. The tab title of /judges/

`<title>For the judges</title>` becomes `<title>Evidence</title>` in the generator; `docs/judges/` is rebuilt. The address `/judges/` does not change. No other title changes.

### 3. The plain link lands on /mizan

- New fixed entry: `/customer` serves `customer.html` (same file, same type as `/` today).
- `/` leaves `STATIC` and joins `MOVED`: `"/": "/mizan"`. The redirect is temporary (302, 303 or 307, whichever `Moved` already uses for `MOVED`; never 301 or 308, so no browser keeps it for good). It happens after the door, like `/judges`.
- In all five bars the Customer link becomes `href="/customer"`. Every item of fit check 6 that means "the Customer page" moves to `/customer`. The judges' link (`/j/<key>`) still lands on `/mizan`.
- A query string on `/` (if the Customer page uses one today) must still work on `/customer`; if the Customer page builds its own links to `/`, they move too.

## Done means (each printed in the report-back)

1. Fit check, all six items.
2. `git diff origin/final --stat`: only `onyx/server.py`, `onyx/pages/` (four pages, `page.css`, the new icon), `scripts/build_judges_42.py`, `docs/judges/`, tests and walk scripts that pinned the old address or title, `CHANGELOG.md`, the filed order and the report-back. `docs/judges/data.js`: the stamp line only (order 55's line-number rule, since `onyx/server.py` changes). No file under `kb/`, `runs/`, `eval/`.
3. New tests: `GET /` answers the redirect with `Location: /mizan`; `GET /customer` answers 200 with the Customer page; `GET /static/mizan-icon.svg` and `GET /favicon.ico` answer 200, type `image/svg+xml`, bytes equal to the icon file; each of the five pages holds the icon link in its head and the icon inside `tabs-name`; the judges' page title is "Evidence"; the Customer link is `/customer` in all five bars.
4. Tests of the files touched: `tests/test_judges_42.py`, `tests/test_four_tabs_44.py`, `tests/test_judges_link_50.py`, `tests/test_mizan_page_62.py`, `tests/test_customer_cards_56.py`, plus any test file edited: 0 failed. Each edited test line is listed with the old address or title it pinned.
5. Shots, on the mock server, at 1920 x 1080 and 390 x 844 (iPhone), light and dark where the page has both: the top of each of the five pages with the bar (icon beside "Mizan"); one shot proving the plain address ends on `/mizan`; one of `/customer`. In `docs/report-back/order69-shots/`. Sideways overflow 0 px in each; the bar's height in px before and after, per page and size (the icon must not make the bar taller by more than 2 px or wrap it onto a new line). Console errors: 0, and the old excuse for `/favicon.ico` 404 is no longer needed (say whether one still appears).
6. The browser tab: one real-browser shot (not headless) or a line from the test showing the icon link, since a headless shot has no tab strip. Iyas looks at the tab himself after the deploy.
7. Key scan (`tests/test_pipeline_security.py`) after the last commit, before the PR.
8. PR against `final`. Report-back `docs/report-back/2026-12-04-final-order-69-icon-tab-title-landing.md`, plain words first.

## Limits

- No word, figure, table or drawing changes anywhere else. On the judges' page nothing but the title, the head link, the bar's icon and the Customer link moves.
- No new colour, font or library. No change to the door, the passcodes, the judges' link, the caps or any model call.
- No full suite (Iyas, 2026-12-03). No model call: USD 0.
- The standing build rules hold (copy `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/`, `runs/local/teammate-try-2026-11-28/` in; a made-up key is never written whole).

## Stop and ask when

1. Any fit check item fails or differs.
2. Fit check 6 finds a use of `/` that is not plainly "open the Customer page" (for example an API path, a cookie path, the door, a sign-in return address).
3. A test fails for any reason other than the old address `/`, the old title, or the favicon 404 excuse.
4. The icon cannot be shown in the bar without an inline style, or it makes the bar wrap or grow on the phone size.
5. The staff or adviser sign-in sends a person back to `/` in a way the order did not name.

## After the merge (a separate step, not this build window)

Deploy to the online machine: `bash deploy.sh <merge commit>` in `D:\Projects\engineering\mizan-demo-host`, machine on. Then Iyas opens `https://mizan.dp-technologies.net` on his PC and iPhone: it lands on the Mizan page; the tab shows the icon; "Customer" in the bar opens the Customer page. The booth's landscape screen then uses `https://mizan.dp-technologies.net/customer`.
