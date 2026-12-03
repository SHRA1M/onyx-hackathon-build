# Report-back, interim: final order 44 v2, stop 2 (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-44-v2-four-tabs-account-cards-2026-12-02.md`. Stop 1 answered by `final-order-44-v2-stop-1-ruling-2026-12-02-fable.md` (same folder). Worktree `D:\Projects\engineering\onyx-pages`, branch `final-four-tabs`, on `origin/final` `ef42e7c` (not moved). **Interim: built, then stopped at the walk scripts.** Committed on the branch, pushed, no PR.

## What changed, in five lines

1. Every page (Customer, Staff, Adviser desk, Judges) opens with one bar: "Mizan" and the four tabs, left to right in both languages, its own tab marked.
2. The customer start form shows the six account cards with the order's words (S5's two lines as ruled), English only, left to right.
3. The open customer chat is kept in the browser tab (`sessionStorage`, id and language) and shown again after a change of tab; "Change customer" forgets it.
4. The server serves `/judges/`, its three files and the four fonts its style names by fixed entries; `/judges` redirects to `/judges/`, behind the site's door.
5. **The stop:** with the bar, the staff page at 1366 x 768 lays the closed-cases box over the "Close the case" button; order 48's script cannot click it.

## The stop (for hq)

`scripts/shots_closed_cases_48.py` (1366 x 768) fails at its second close: Playwright reports `<div id="closed-cases"> intercepts pointer events` and `<h2 id="case-heading"> intercepts pointer events` on `#case-details form.close-form button`. The same script with the bar taken out of `staff.html` (one run, file restored after): **exit 0, 3 shots, 0 console errors** (`order44v2/walks/shots_closed_cases_48-without-bar.log`). So the bar's 44 px causes it: the staff page's case column is that much shorter, and the closed-cases box then lies over the close button.

The order lets this build fix the bar only, and changes no case behaviour. Making the button reachable again means changing the staff page's own layout (the case column at 64rem to 80rem wide), not the bar. The bar itself cannot get much thinner at 1366 (44 px: one line of 0.9rem text and the marked tab's 3 px line).

**Question 1:** may this order change the staff page's layout so that the case column scrolls and nothing lies over the close form at 1366 x 768 (layout only: no word, colour or behaviour)? Or what else?

## Two walk scripts that now fail by the order's design (not a fault; for hq to rule)

- `scripts/walk_look_mic.py` (order 25b-2): **A.7d "visible words equal"** fails on every page, because the bar adds five words ("Mizan", "Customer", "Staff", "Adviser desk", "Judges") that its before/after compare does not know. Then **A.9** times out: in one browser tab it starts an English chat, then opens `/` again to start an Arabic one. The kept chat now comes back (step 4 of this order), so the start form and its language list are hidden.
- **Question 2:** may this build change these two scripts (A.7d told about the bar's words; A.9 presses "Change customer" or uses a fresh tab)? The order allows edits to named tests only, and these are scripts.

## Found, not of this order (for hq)

The console on every walk shows two kinds of message that are on `final` before this order: `404 /favicon.ico` (the browser's own ask for a site icon; the site has none) and `401 /staff/api/me` (the staff pages' "who is signed in" ask before a sign-in, `staff.js:327`, `adviser.js:148`). The new walk names them and fails on any other error. The order says "no error in the console"; hq's call whether these two count.

## What was run, with output

**Fit checks 1 to 8:** in the stop 1 interim (`2026-12-02-final-order-44-v2-interim-stop-1.md`); `final` has not moved, so they stand.

**New tests** (`tests/test_four_tabs_44.py`, log `order44v2/test44.log`): 6 passed.
```
4 pages carry one bar (Mizan, Customer, Staff, Adviser desk, Judges), left to right, its own tab marked aria-current=page; the judges' style holds the same 9 rules
4 judges' files and 4 fonts answer 200 with their bytes and type; /judges answers 301 to /judges/; 11 other paths (with and without ..) and /demo/ answer 404
with a site passcode set: 9 judges' paths give 401 without it (/judges too, before its redirect), and pass with the door pass
customer page: the bar, the cards and 'Change customer' are dir=ltr in markup and style; their 32 words are English only and read in English in both page languages
22 card sentences and the lines above and below equal the order's (S5 as ruled); 19 figures and dates each stand in the demo.json field that bears them out
the generator wrote the same 4 files twice, with the bar; tests/test_judges_42.py: 36 passed in 3.72s
```
The code was written before these tests (not test first). To show they can fail: a wrong figure (AED 181) returns `['181']`, a wrong date (21 October) `['2026-10-21']`, and the old S5 line is not equal to the order's.

**Freeze logs** (order 37's `replay_check.py`, `order44v2/replay.log`): `ALL: 131 logs, 131 whole and equal, 0 not`.

**The new walk** (`scripts/walk_four_tabs_44.py`, `order44v2/walk44.log`): passed. Steps: 1 Customer, picked Maryam, started, sent; 2 Staff, signed in, opened the case; 3 Adviser desk and back; 4 Judges, opened "Error scenarios" and "The law followed"; 5 Customer: the chat is there with its message (same chat id); 6 Staff replied; 7 Customer shows the reply; 8 Change customer: six cards, kept id gone; 9 Khalid: a new chat id. Last line: `done: the walk passed through the four tabs; the chat stayed; 18 shots in docs/report-back/order44v2-shots`.

**Shots and measures** (`docs/report-back/order44v2-shots/`, all in `walk44.log`). Sideways overflow 0 px everywhere except the adviser desk on a phone. Threads at 1366 x 768: `/staff` 212 px (256 before the bar), `/adviser` 158 px (202 before); floor 120 px. Bar: 44 px, one line, on wide screens; 67 px, two lines, nothing cut, at 390 x 844.

| Page at 390 x 844 | Fits a phone? |
|---|---|
| Customer, cards (English and Arabic) | Yes: 844 of 844, the form scrolls inside |
| Customer, chat | Yes: 844 of 844 (the bar takes less padding below 30rem; before that change it was 851) |
| Staff, case open | Scrolls down (3,550 px tall), no sideways overflow, every control reachable |
| Adviser desk | **No:** 90 px sideways overflow, the same with the bar taken out (order 40c's 22rem column) |
| Judges | **No:** the 15rem side menu leaves the text about 90 px; "Open all" and "Close all" sit outside the window (same with the bar taken out) |

**The 11 walk scripts fit check 5 named** (`order44v2/walks44.log`; their rewritten shots put back from git): 9 exit 0; `shots_closed_cases_48` exit 1 (the stop); `walk_look_mic` exit 1 (question 2).

**sha256** (`order44v2/sha256-before.txt`, `sha256-after.txt`, every tracked file under `onyx/` and `docs/judges/`): 122 of 133 equal; the 11 changed are `onyx/server.py`, the six page files, `page.css`, `page_text.json` and three files of `docs/judges/`. `live.py`, `gate.py`, `demo.json`, `mandates.json` and `rules.json` are equal.

**`docs/judges/`** against `origin/final`: `index.html` +1 line (the bar), `judges.css` +15 (the bar's rules), `data.js` the stamp line only. Five line numbers moved in the generator, words unchanged (order 55's rule): `onyx/server.py` 130 to 133 became 139 to 142; hq's `mizan-background.md` 112 became 110 (hq's file moved; same words).

## Not run

The full suite (waits for the answer: a fix would change the files again). The PR. The report-back's final form.

## Decisions taken by the builder

- The bar is the same markup written into each page (and the generator), not drawn by script; test 1 checks the four are equal but for the marked tab. No `aria-label` on it (no word outside the order's).
- The cards' words are read with `Onyx.TL(key, "en")`, not `T()` or `data-text`. Order 25a's test (customer labels in both languages) counts only `T()` and `data-text`, so the English-only cards stand outside it, as the order rules them part of the English frame.
- `#subscriber` stays in the page, out of sight (clipped, not `display: none`), with `tabindex="-1"` and `aria-hidden`; picking a card sets it, and setting it marks the card.
- Redirect: 301 with an empty body.

## Who answered

Stop 1: `final-order-44-v2-stop-1-ruling-2026-12-02-fable.md` (Fable). Stop 2: not answered yet.
