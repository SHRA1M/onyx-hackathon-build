# Order 66, the return arrow on /mizan: INTERIM, stopped at step 1 (fit check)

Built on Opus 5.5, 2026-12-04, worktree `D:\Projects\engineering\onyx-pages`, branch `final-return-arrow` from
`origin/final` `6091fd1`. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-66-return-arrow-on-mizan-2026-12-04.md`.

**In three plain lines:**
1. Nothing in the page was changed. Only the fit check ran.
2. On the wide (PC) drawing the new arrow and the words "released or answered" fit, with room to spare.
3. On the upright (phone) drawing they do not fit next to "Staff on shift" without touching something, so the order's
   first stop applies. hq decides what may move.

## Stop that applies

Order, "Stop and ask when", line 1: "The label cannot sit beside its arrow, on one line or two, without touching something,
when only the 'held' arrow and 'held' are moved." Answered by: nobody yet. Question for hq below.

## Fit check, as run

**1. Start.** `origin/final` head `6091fd1`; branch `final-return-arrow` starts at `6091fd1`.

**2. The code lines, as the ruling says (all there):**
- `onyx/server.py:88` `STAFF_CALLS = ("release", "refuse", "reply", "ask_adviser", "close")`
- `onyx/server.py:89` `GATE_REFUSALS = ("override_refused", "staff_reply_refused", "case_close_refused")`
- `onyx/live.py:940` (inside `release`) `verdict = gate.override(case.verdict, approver, reason, self.log, case.request_id, self.on_shift())`

**3. Tests that read the page `/mizan`:** `tests/test_mizan_page_62.py`, `tests/test_fit_screens_65.py`,
`tests/test_four_tabs_44.py` (this one reads only the bar link at line 150, not the drawings). Pins:
- `tests/test_mizan_page_62.py:46-49` the list `LABELS` (23); `:105` the comment "the same 23 labels"; `:115` labels
  equal `LABELS`; `:116` six `mz-num`.
- `tests/test_fit_screens_65.py:167` `len(tall["words"]) == 23`; `:129` reads every `.mz-arrow` for the overlap measure.

**4. Overlap measure "before"** (the `TALL` script of `tests/test_fit_screens_65.py`, run as it is, mock server):

```
1920x1080 wide: shown True, 23 labels, smallest 23.9 px, least gap -0.2 px, touches ["the telecom / regulator -0.2", "regulations, / letters, disputes -0.2", "the app chat, / Arabic or English -0.2"]
1366x768 wide: shown True, 23 labels, smallest 15.7 px, least gap -0.5 px, touches ["the telecom / regulator -0.5", "regulations, / letters, disputes -0.5", "the app chat, / Arabic or English -0.5"]
390x844 upright: shown True, 23 labels, smallest 14.2 px, least gap 3.1 px, touches []
360x740 upright: shown True, 23 labels, smallest 13.1 px, least gap 3.1 px, touches []
```

The three wide touches are old: each is the two lines of one label wrapped as two `<text>` (order 62). None names "held".

## Why the phone drawing does not fit

Measured in the page (drawing units, class `mz-hold-text`, 17 px bold): "held" 34.7 wide, "released" 68.2,
"or answered" 97.6, "released or answered" 169.8. One line of it is 22 units tall (17.4 above the baseline, 4.7 below).
2 px clear at 360 wide is about 2.5 units.

The upright drawing (`viewBox 0 0 410 914`) around "Staff on shift":
- The band ends at y 480. The person's head starts at y 518. Between them: 38 units, which both arrows must cross.
- Left of the person: from the Sahab box edge (x 30) to the person's body (x 74): about 40 units.
- Right of the person: from the head (x 114) or body (x 126) to arrow 5 (x 200): 70 to 80 units. Below that, number
  5's circle (x 162-190, y 552-580) and the Care AI box (x 220).
- Under the person: "Staff on shift" (y 603-625), then the log box at y 644.

So "or answered" (97.6 wide) has no place beside the person on either side, and two lines (about 42 tall) do not fit
in the 38 units above the head. "released or answered" on one line (170) fits nowhere near. Moving only the "held"
arrow and "held" frees no space: they are 35 units of text and a 28-unit line.

The wide drawing is fine: "released" / "or answered" at x 380-478, y 313-355, right of a new arrow from the person's
right shoulder up to the band, with "held" and its arrow moved to the person's left. Clear of the band (6 units), arrow
5 (x 540), number 5 (x 552) and the person.

## Question for hq (one decision)

On the phone drawing, what may move or change so the label fits? Some ways, measured, not chosen:
1. Allow "Staff on shift" (person and label) to move left by about 20 to 30 units, and the label to sit right of the
   person between it and arrow 5. Still short: right of the person would be about 95 to 100 units, at the edge.
2. Allow arrow 5, number 5 and the Care AI box to move right by about 30 units (Care AI box would then reach x 380,
   past the Sahab box edge at x 370), so it also needs the box narrower.
3. Allow the drawing to grow taller (the `viewBox` height) and the band and everything above it to stay, with the
   row of "Staff on shift" and below moved down, so two lines fit between the band and the head.
4. A shorter label on the phone only. This changes Iyas's words, so it is his call.

## What was and was not run

- Run: fit check 1 to 4 above; one width measure of the four words in the page.
- Not run: steps 2 to 6, the tests, the shots, the key scan, the PR. No file outside this report-back changed.
- No model call, USD 0.
