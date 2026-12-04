# Report-back, interim: final order 70, the Standards section in first-grade words

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-70-evidence-page-first-grade-words-2026-12-04.md`
Built on Opus 5.5, 2026-12-04, worktree `D:\Projects\engineering\onyx-judges`, branch `final-evidence-first-grade` cut from `origin/final` (0f67444).

**Interim. The build stopped at step 1 (the fit check). No file was edited except this report.**

## What happened, in five plain lines

1. Order 69 is merged into `final` (0f67444), so the build started.
2. The fit check found two stops before any edit.
3. Stop A: W31 holds the phrase "works in", which the generator refuses on the page.
4. Stop B: the section "Gaps in the law" does not show the full wording of gap 8 and gap 12, so W54's last sentence would be untrue.
5. Fable rules on both; then the build runs again from step 1.

## Fit check, items 1 to 5

**Item 1.** `origin/final` head `0f67444` ("Merge pull request #86 from SHRA1M/final-icon-landing"). Order 69's PR #86 is merged. `git status` clean. **Holds.**

**Item 2.** All 54 texts found under "The words". Line numbers in the order file:

W1 71, W2 75, W3 79, W4 83, W5 87, W6 91, W7 95, W8 99, W9 103, W10 107, W11 111, W12 115, W13 119, W14 123, W15 127, W16 131, W17 135, W18 139, W19 143, W20 147, W21 151, W22 155, W23 159, W24 163, W25 167, W26 171, W27 175, W28 179, W29 183, W30 187, W31 191, W32 195, W33 199, W34 203, W35 207, W36 211, W37 215, W38 219, W39 223, W40 227, W41 231, W42 235, W43 239, W44a 243, W45 247, W46 251, W47 255, W48 259, W49 263, W50 267, W51 271, W52 275, W53 279, W54 283. **Holds.**

**Item 3. FAILS (stop A).** The generator's `FORBIDDEN` list (`scripts/build_judges_42.py` line 72) is `["Mizan connects", "connected to the database", "our agents", "works in", "72 hours", "perfect"]`, matched as whole words, case ignored, over the whole page (line 1886). One hit:

- W31 (order line 191): "Yes. It works in the running Mizan." holds "works in".

The build would raise `Stop("the page holds forbidden words: ['works in']")`. No other text of the order holds a forbidden phrase.

**Item 4. FAILS (stop B).** The fold "Addressed to ITU" shows today the two recommendation lines from `docs/gaps.md`:

- gap 8: "ITU-T to add a policy-node outcome that withholds the model's output and routes the case to a named human (hand-over), ..."
- gap 12: "ITU-T to add to Y.3173 a fallback dimension in the SAE sense ..."

Each appears exactly once in the built `docs/judges/data.js`: in the Standards fold, nowhere else. The section "Gaps in the law" (`sections[4]`, menu name "Gaps in the law") holds only: a list, two intro lines, one table, a link to `../gaps.md`, and a source line. Its table rows for these two gaps are:

- `gap-8` | "Y.3172 has no hand-over to a human"
- `gap-12` | "No metric for where an agent's authority ends"

So the full wording is not on the page in "Gaps in the law". It is only behind the link to `docs/gaps.md`. W54 says "The full wording of both is in the section 'Gaps in the law'." If the two lines leave the Standards fold, nothing on the page holds them.

**Item 5.** hq `mizan-background.md` line 110 still holds "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`". **Holds.**

## Questions for Fable (hq `mizan`)

1. **Stop A, W31.** Which words replace "Yes. It works in the running Mizan."? (Or: is "works in" to be taken off the forbidden list for this one line? That list is order 42's.) The new line must not hold any of the six phrases above.
2. **Stop B, W54.** Which of these?
   (a) W54's last sentence changes to point at the link, for example to `docs/gaps.md`, not at the section.
   (b) The two recommendation lines are added to the section "Gaps in the law" (this adds blocks outside the Standards section, which the order's limits forbid today).
   (c) The two lines stay in the fold "Addressed to ITU" (the fold then has more than four lines).

## What was run, and what was not

- Run: the fit check, items 1 to 5 (scripts in the session scratchpad; output above).
- Not run: steps 2 and 3, the copy check, the tests, the `data.js` diff, the shots, the key scan, the PR. Nothing to run them on: no edit was made.
- The full suite: not run (the order does not run it).

## Who answers each stop

Both stops: Fable, in hq `mizan`, by a ruling file or a new dated order. The order file is not edited (its own rule).
