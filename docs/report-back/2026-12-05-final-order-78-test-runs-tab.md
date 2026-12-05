# Report-back: final order 78, a "Test runs" tab (Opus, 2026-12-05)

Order: `docs/work-orders/2026-12-05-final-order-78-test-runs-tab.md`. Branch `final-test-runs-tab` from `origin/final` at `42b0945`, worktree `D:\Projects\engineering\onyx-test-runs-tab`.

## In plain words

Every page's bar now reads: Mizan, Customer, Staff, Adviser desk, **Test runs**, Evidence. "Test runs" opens the recorded test stories (`/replay/`). The replay page now has the same bar at the top, with "Test runs" underlined in gold as the open page, so a judge can go back to any tab. It looks the same as on the other pages. On a phone the bar takes two rows, as it already did. Nothing else on any page changed.

## Progress (one line per step, as it went)

- Set-up: worktree made; `kb/index-bilingual`, `kb/sources`, `kb/chunks-full`, `runs/local/teammate-try-2026-11-28`, `data/chromadb` copied in; order filed.
- Step 1: "Test runs" added to the bar in `mizan.html`, `customer.html`, `staff.html`, `adviser.html` and the bar text in `scripts/build_judges_42.py`; `docs/judges/` rebuilt.
- Step 2: `replay_viewer.SITE_BAR` passed as `nav` to the served render; bar rules copied into `replay.css`; served files rebuilt with `python -m onyx replay-page --html`. The offline `docs/replay/index.html` came out unchanged (no bar).
- Step 3: no change to `onyx/server.py` or `onyx/live.py`, so no line numbers moved.
- Step 4: the bar stays English, `dir="ltr"`, no text keys. No Arabic added.
- Step 5: tests moved and the new file written (below).
- Step 6: at 360 wide the bar wraps to two rows, no sideways scroll, labels and font as today.

## Decisions taken in the build

1. **The bar's look on the replay page.** The replay page has its own root size (16 px) and colours, and no `--navy` or `--gold`. With page.css's rules alone the bar would have been smaller (14.4 px) and had no gold mark. So `replay.css` carries page.css's bar rules word for word (check c), then a short block after them that gives the bar the site's colours and sizes (18 px text, same gaps), and stretches it to the full width. It now looks the same as on the other pages (pictures below).
2. **The story view still fits the window.** Order 74 made a story fill the window with nothing to scroll. With the bar above it, the page would have scrolled by the bar's height. Four CSS lines make the story fill what is left under the bar. Measured on the served files, page height beyond the window for S1 to S5: before `[0,0,0,0,0]`, after `[0,0,0,0,0]` at 1280x800 and 1920x1080. On a 360 phone the story already scrolled; it now scrolls 81 px more (the bar's two rows). The picker, the language switch and the stories are not touched.
3. The bar rules in `replay.css` are read from `onyx/pages/page.css` when the served page is built, so they cannot drift.

## Done means: the checks and their output

**1. The bar line from each of the six pages** (identical but for the open mark):

```
onyx/pages/mizan.html: <nav class="tabs" dir="ltr"><a class="tabs-name" href="/mizan" aria-current="page">Mizan</a><a href="/customer">Customer</a><a href="/staff">Staff</a><a href="/adviser">Adviser desk</a><a href="/replay/">Test runs</a><a href="/judges/">Evidence</a></nav>
onyx/pages/customer.html: <nav class="tabs" dir="ltr"><a class="tabs-name" href="/mizan">Mizan</a><a href="/customer" aria-current="page">Customer</a><a href="/staff">Staff</a><a href="/adviser">Adviser desk</a><a href="/replay/">Test runs</a><a href="/judges/">Evidence</a></nav>
onyx/pages/staff.html: <nav class="tabs" dir="ltr"><a class="tabs-name" href="/mizan">Mizan</a><a href="/customer">Customer</a><a href="/staff" aria-current="page">Staff</a><a href="/adviser">Adviser desk</a><a href="/replay/">Test runs</a><a href="/judges/">Evidence</a></nav>
onyx/pages/adviser.html: <nav class="tabs" dir="ltr"><a class="tabs-name" href="/mizan">Mizan</a><a href="/customer">Customer</a><a href="/staff">Staff</a><a href="/adviser" aria-current="page">Adviser desk</a><a href="/replay/">Test runs</a><a href="/judges/">Evidence</a></nav>
docs/replay/served/index.html: <nav class="tabs" dir="ltr"><a class="tabs-name" href="/mizan">Mizan</a><a href="/customer">Customer</a><a href="/staff">Staff</a><a href="/adviser">Adviser desk</a><a href="/replay/" aria-current="page">Test runs</a><a href="/judges/">Evidence</a></nav>
docs/judges/index.html: <nav class="tabs" dir="ltr"><a class="tabs-name" href="/mizan">Mizan</a><a href="/customer">Customer</a><a href="/staff">Staff</a><a href="/adviser">Adviser desk</a><a href="/replay/">Test runs</a><a href="/judges/" aria-current="page">Evidence</a></nav>
```

**2. Tests of the files touched, one process per file:**

```
test_test_runs_tab_78: 15 passed
test_four_tabs_44: 6 passed
test_mizan_page_62: 7 passed
test_icon_landing_69: 14 passed (unchanged: it pins only the name link and Customer)
test_replay_simple_74: 7 passed
test_replay_chain_75: 13 passed
test_replay_viewer: 11 passed
test_judges_42: 56 passed
test_fit_screens_65: 9 passed
test_site: 22 passed
test_proofs_71: 2 failed, 8 passed  (see below: fails the same on final without this order)
```

New file `tests/test_test_runs_tab_78.py`: (a) one bar, six links in order, on the five pages and `/replay/`, first thing in the body, same markup; the label is exactly "Test runs"; the offline replay has no bar; (b) only "Test runs" marked open on `/replay/`; (c) page.css's bar rules sit once, word for word, in `replay.css`; (d) `/replay/`, its CSS, its script and `/replay` answer 401 without the door; (e) `/replay/#S5` and `/replay/#S3` open their story in a browser, bar shown, no console error; a story fills the window under the bar at 1280x800 and 1920x1080; at 360 wide every page (six) has no sideways scroll, the links end inside the screen, and the replay's bar text is 18 px.

**test_proofs_71 test 7 (both screen sizes) fails on `final` already.** Run in worktree `onyx-replay-steps` (same content as `final` at `42b0945`, `git diff 42b0945` empty): `2 failed, 8 passed`. It looks for `.run-tech.on[data-sid="S1"]` text "model ..." on `/replay/#S1` and finds it empty. Inferred, not traced: one of orders 74 to 76 moved that side column into "About this run". Not caused by the bar; not fixed here (outside this order).

**3. `python scripts/build_judges_42.py` twice:** both exit 0; `sha256sum docs/judges/*` the same after each run (`SAME_BYTES`). Diff against the committed page: `docs/judges/index.html` the bar line only; `docs/judges/data.js` the stamp line only (`from commit 106f50e` to `from commit 42b0945`).

**4. Pictures** (local server `onyx serve --port 8078`, mock, no model call), in `docs/report-back/order-78-shots/`:

```
picture replay-1280.png: /replay/ at 1280 wide, sideways scroll 0 px, bar rows 1
picture replay-360.png: /replay/ at 360 wide, sideways scroll 0 px, bar rows 2
picture customer-360.png: /customer at 360 wide, sideways scroll 0 px, bar rows 2
```

Also `replay-story-from-evidence-1280.png`: story S5 opened from the Evidence page, bar on top.

**5. Clicks in a browser on the local server:**

```
click 1: Test runs on /mizan -> http://127.0.0.1:8078/replay/; open tab: Test runs; story cards shown: 7
click 2: Customer on /replay/ -> http://127.0.0.1:8078/customer; open tab: Customer
click 3: Evidence on /customer -> http://127.0.0.1:8078/judges/; open tab: Evidence
click 4: 'Watch test story S5' (/replay/#S5) on /judges/ -> http://127.0.0.1:8078/replay/#S5; story S5 open: True; bar there, Test runs marked: Test runs
```

**6. Key scan:** `tests/test_pipeline_security.py` after the work commit `f2cb040`: `5 passed`. Run again after the commit that adds this line, before the PR (result in the session's report to Iyas).

**7. PR into `final`:** opened from `final-test-runs-tab` after that last key scan. Iyas merges. Then Opus deploys (`bash deploy.sh <merge commit>` in `mizan-demo-host`) and one look on the phone.

## Limits kept

- Label exactly "Test runs"; no other page text changed (`git diff` of the HTML pages: the bar line only).
- Replay stories, steps and wording untouched (`test_replay_simple_74`, `test_replay_chain_75` pass unchanged).
- No full suite. No change to `onyx/server.py` or `onyx/live.py`.
- Seven layers: no text to a model, no prompt, tool, gate, identity, masking, cap or trace changed. All seven unchanged.

## Open questions for hq

1. `tests/test_proofs_71.py` test 7 fails on `final` at `42b0945` (it finds the `.run-tech` side column on `/replay/#S1` empty; which of orders 74 to 76 changed it was not traced). A small order could move that one check to "About this run".
