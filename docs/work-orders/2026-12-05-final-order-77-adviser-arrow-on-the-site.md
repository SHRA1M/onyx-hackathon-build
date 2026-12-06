# Final order 77: the adviser's answer drawn through the gate, on the site (Fable, 2026-12-05)

Iyas (2026-12-05): the adviser's answer goes to the gate, then reaches the staff member; every figure must show it. On the site, four figures show the adviser (`adviser-arrow-figures-2026-12-05-opus.md`, items 7 to 10). Three draw the adviser with no gate at all; one draws the answer going straight back to staff.

**The fact, read in the code (`log-page-read-2026-12-05-opus.md`, section 4):** the staff question goes to the adviser AI; its answer goes to the gate (`onyx/coordinator.py` line 626); the staff member then sees the answer with the gate's verdict on it: "Checked by code", "Held by code for a person" or "Stopped by code". The sentence is shown in all three cases. Nothing from it reaches the customer.

**Read for it (Fable):** the two helper files; `onyx/pages/mizan.html` lines 60 to 92 and 168 to 176 on `origin/final` (`42b0945`). **Not read:** the phone drawing, the Evidence page's drawing code. Nothing was run. No research round: nothing failed; the drawings are behind the code.

What the best technical illustrator would refuse: an arrow that shows a path the system does not take.

## The task (Opus, one task)

Repo `D:\Projects\engineering\onyx-hackathon-build`, work branch `final-adviser-arrow` cut from `origin/final` as it stands (after order 78 if that is merged). Copy in what every build window copies.

1. **Mizan page, wide drawing** (`onyx/pages/mizan.html`, the first svg; today's arrow 2 is the two-headed line from x 380 to x 552 at y 140):
   - (a) that arrow keeps one head only, pointing at the Adviser AI (staff ask);
   - (b) a new arrow from the Adviser AI down to the gate band, one head, pointing at the gate;
   - (c) a new arrow from the gate band to Compliance staff, one head, pointing at the staff, with the small label "checked answer" in the drawing's existing label style. It must not touch the red "held" and "released or answered" arrows of the care path, and no arrow may cross a label.
   - The number circle "2" stays on arrow (a).
2. **Mizan page, phone drawing** (the second svg, the helper names lines 93 to 166): the same three changes.
3. **Mizan page, step 2 under the drawings** (line 172). The sentence gains one sentence at its end, exactly: "Mizan's gate checks the answer before the staff member relies on it." The page has no Arabic copy of this text; none is added.
4. **Evidence page map** (the drawing in `docs/judges/data.js`, written by `scripts/build_judges_42.py`):
   - the two-headed arrow between the Adviser AI and the Staff page, labelled "asks / answers", keeps one head only, pointing at the adviser, and its label becomes "asks";
   - the arrow Adviser AI to Gates, "its answer is checked", stays;
   - a new arrow from the Gates to the Staff page, labelled "the checked answer", drawn beside the existing "Hold or Block" path, not on it.
   - Change the generator, then rebuild `docs/judges/`. The caption stays.
5. **Tests.** Add `tests/test_adviser_arrow_77.py`: in each of the two Mizan drawings, no line or path between the staff figure and the adviser carries both `marker-start` and `marker-end`; the label "checked answer" is in each drawing; the new step 2 sentence is on the page; in `docs/judges/data.js` the text "asks / answers" is gone and "the checked answer" is there. Update any existing test that pins the old arrows or step 2 text, for that reason only.

## Done means (each one runs and shows output in the report-back)

1. Three pictures saved in `docs/report-back/`: the Mizan page at 1280 wide, at 390 wide, and the Evidence page map. Under each, one line naming where the three arrows are.
2. The new test file and the tests of the files touched: passed counts.
3. `python scripts/build_judges_42.py` twice: same bytes; committed `docs/judges/` equals the output but for the stamp line.
4. `git grep -n "asks / answers" -- onyx docs/judges`: no match.
5. Key scan last (`tests/test_pipeline_security.py`), then the PR into `final`. Iyas merges. The deploy is not part of this task.

## Limits

- No word on the page changes except the one sentence and the two labels named here. No box moves unless an arrow cannot be drawn without it; then the smallest move, named in the report.
- `onyx/server.py` and `onyx/live.py` are not touched. If the generator's copied-line check stops on `mizan.html`, move its line numbers, words unchanged.
- No full suite (Iyas, 2026-12-03).
- Seven layers (`_reference/llm-agents.md`): no text is sent to a model and no prompt, tool, gate, identity, masking, cap or trace changes. All seven unchanged.
- Nothing about competitors, the history or the old repo in any repo file.
- Time limit: about 45 minutes. Progress: one line per numbered step in the report-back file as it goes.

## Stop and ask when

- The phone drawing has no room for arrow (c) without moving more than one box.
- The Evidence map is not drawn from the generator the helper names (`data.js` line 5828, drawn by `docs/judges/index.html`).

## After this order

Opus deploys with the next deploy. The deck's slide 13 picture (slides order 7) is made from this drawing: if slides order 7 has already run, its picture already shows the same three arrows and is not remade.
