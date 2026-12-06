# Report-back: final order 77, the adviser's answer drawn through the gate (Opus, 2026-12-05)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-77-adviser-arrow-on-the-site-2026-12-05.md`
(filed as `docs/work-orders/2026-12-05-final-order-77-adviser-arrow-on-the-site.md`).
Branch `final-adviser-arrow`, cut from `origin/final` at `45b2987` (order 78 merged). Worktree
`D:\Projects\engineering\onyx-adviser-arrow`; `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/`,
`runs/local/teammate-try-2026-11-28/` copied in.

## In plain words

Every drawing on the site that shows the adviser now shows the real path: staff ask the adviser, the adviser's
answer goes to the gate, and the gate passes the checked answer to the staff member. No two-headed arrow is left
between staff and the adviser. Step 2 under the Mizan drawing gained the one sentence. No box moved; no other word
changed.

## Progress (one line per step, as it goes)

- Start: worktree cut, four folders copied in.
- Step 5 first (test first): `tests/test_adviser_arrow_77.py` written; 4 of 4 failed before the change.
- Step 1, wide drawing: arrow 2 is now `x1=380 -> x2=552`, `marker-end` only (head at the Adviser AI); new line
  `660,172 -> 660,206` (Adviser AI down to the gate band); new path `M430 214 V160 H374` (gate band up, then left to
  Compliance staff), label "checked answer" (`mz-label`) at 500,198. Number 2 stays on arrow (a).
- Step 2, phone drawing: arrow 2 turned round, `x1=276 -> x2=188`, `marker-end` only (the adviser is on the left
  here, so the head now points at it); new line `115,334 -> 115,376`; new path `M228 384 V330 H278`; label
  "checked answer" on two lines ("checked", "answer") at x 184, beside arrow (c). One-box rule not hit: no box
  moved.
- Look: at x 172 (first try) the phone label sat midway between (b) and (c) and could be read as the adviser's
  own arrow; moved to x 184, beside (c). Label check and tests re-run after the move (below).
- Step 3: step 2 now ends "Mizan's gate checks the answer before the staff member relies on it." No Arabic added.
- Step 4: in `scripts/build_judges_42.py` `map_svg()`, the line between Staff page and Adviser AI is
  `826 -> 784`, one head at the adviser, label "asks"; new path `M780,222 H800 V266 H870 V326` from the Gates to
  the top of the Staff page, label "the checked answer" at 878,292. "Its answer is checked" and the caption
  unchanged. "asks / answers" taken off the list of words the generator checks are still in the hq map source
  (that list is the words the map keeps from the source; this one is no longer kept). The map is drawn from this
  generator (`docs/judges/data.js`, drawn by `docs/judges/index.html`'s `judges.js`), so no stop.
- Step 5: three existing tests pinned the old drawings, moved for that reason only: `tests/test_mizan_page_62.py`
  (step 2 text; "checked answer" in the label list), `tests/test_fit_screens_65.py` (24 labels to 25),
  `tests/test_judges_42.py` (map arrowheads 14 to 15; tests 67 and 70 compare today's map with order 77's change
  undone, `_undo_77`).

## Done means

**1. Three pictures** (`docs/report-back/`), taken with Chromium from the worktree's files:

- `2026-12-05-order-77-mizan-wide-1280.png`: (a) Compliance staff to Adviser AI, along the top, head at the
  adviser, number 2 on it; (b) straight down from the Adviser AI's bottom to the gate band; (c) up from the band
  just right of "Compliance staff", then left into the staff figure, "checked answer" to its right.
- `2026-12-05-order-77-mizan-phone-390.png`: (a) from Compliance staff (right) to Adviser AI (left), head at the
  adviser, number 2 above it; (b) down from the Adviser AI to the band; (c) up from the band in the middle, then
  right into the staff figure; "checked answer" just left of (c).
- `2026-12-05-order-77-evidence-map.png`: "asks", Staff page to Adviser AI, head at the adviser; "its answer is
  checked", Adviser AI up to Gates (unchanged); "the checked answer", from the Gates' lower right corner down, right
  and down into the top of the Staff page, beside the Hold or Block path on the far right, which it does not touch.

Label check (each label against every other label, arrow and shape, the fit test's own measure):

```
/mizan 1280: shown True, 25 labels, least gap -0.2 px, touches ['the telecom / regulator -0.2', 'regulations, / letters, disputes -0.2', 'the app chat, / Arabic or English -0.2']
/mizan 390: shown True, 25 labels, least gap 3.1 px, touches []
Evidence map: touches that name the new arrow, "the checked answer", "asks" or "its answer is checked": none
```

The three touches on the wide drawing are old two-line labels touching their own second line; the Evidence map's
other touches are the same kind (old two-line box texts). None is new; none involves an arrow of this order.

**2. Tests** (with `PYTHONIOENCODING=utf-8`):

```
uv run pytest tests/test_adviser_arrow_77.py (red, before the change)   4 failed
uv run pytest tests/test_adviser_arrow_77.py tests/test_mizan_page_62.py tests/test_judges_42.py
             tests/test_four_tabs_44.py tests/test_icon_landing_69.py   87 passed in 12.70s
after the phone label move:
uv run --with playwright --with sentence-transformers==6.2.0 pytest tests/test_adviser_arrow_77.py
             tests/test_mizan_page_62.py tests/test_fit_screens_65.py   20 passed in 51.36s
  /mizan 390x844: upright shown True, 365 px wide, 25 labels, smallest 14.2 px, least gap 3.1 px, touches []
  /mizan 360x740: upright shown True, 335 px wide, 25 labels, smallest 13.1 px, least gap 3.1 px, touches []
```

(Without `--with playwright` the fit test skips: the project's venv has no Playwright.)

**3. Generator twice:** `python scripts/build_judges_42.py` run twice, `diff -r` of the two outputs: SAME BYTES.
`git diff docs/judges/` before the commit: 2 lines, the stamp line (`42b0945` to `45b2987`) and the map's svg.
`tests/test_judges_42.py::test_the_committed_page_is_what_the_script_writes` passed.

**4.** `git grep -n "asks / answers" -- onyx docs/judges`: no match (exit 1).

**5.** Key scan and PR: see the end of this file.

## Limits kept

- Words changed: the step 2 sentence, "asks / answers" to "asks", the new "checked answer" and "the checked
  answer". Nothing else. No box moved.
- `onyx/server.py`, `onyx/live.py` not touched. No line-number quote to move (the generator does not quote
  `mizan.html`).
- No full suite. Seven layers unchanged: no prompt, tool, gate, identity, masking, cap or trace touched; no model
  call.

## Open questions for hq

1. hq's own copies of the old map (system design map, judges map source, study guide; items 11 to 13 of the
   helper's list) still show "asks / answers". This order did not touch hq.

## Key scan and PR

- `uv run pytest tests/test_pipeline_security.py`: 5 passed in 20.38s (after commit 136890b); run again after this
  line was committed, before the PR.
- PR `final-adviser-arrow` into `final`; Iyas merges. Not deployed (the next deploy carries it).
