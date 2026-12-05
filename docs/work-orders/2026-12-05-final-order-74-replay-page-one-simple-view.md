# Final order 74: the replay page becomes one simple view that fits the window (Fable, 2026-12-05)

**One task.** When a story is open on `/replay/`, the page shows one step at a time in plain words, filling the window, with everything else folded away. Build it, test it, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new worktree and branch `final-replay-simple`, cut from `origin/final` (head `a93209f` when written; say the head). **No model call. USD 0.**

**Why (Iyas, 2026-12-05, on `https://mizan.dp-technologies.net/replay/#S1-3`):** "there is nothing that make sense, it doesnt make sense what is opened, and what is showing, what is running, the user experience is so bad, and so many words the viewer will be lost... as a 1st grade student." Also: "considering showing on the whole screen", "as simple as possible".

**Cause, seen on the page (no research round; Fable read the live page at `a93209f`):**
- Step 3 of S1 alone shows **713 words**. Among them: `propose_sale`, `tdra-cpr-v2-en:4.3`, `consent_gate check`, `disclosure_before_sale_gate obligation`, 8 law quotes in two languages, and the gates-off run.
- Above every step sit three opening paragraphs, seven cards, the story text, a run notice and a line of counts. Beside it sits a 300-pixel column of technical lines.
- Nothing says in one sentence what the test is.
- The page has two views (a card click, and "Present"), and they look different.

**The re-run that tests the fix:** Done means 2 and 3 (word count and fit, every step, both languages, two window sizes).

## Fit check first (three lines in the report, before any change)

1. Which file writes each part: the page shell, the step blocks, the step sentences (`plain-step`), the decision sentences (`answer-line`). Fable saw `onyx/replay_viewer.py`, `onyx/replay_page.py`, `docs/replay/served/replay.js`, `replay.css`; say what is true.
2. `docs/replay/served/index.html` is built by code, never edited by hand. Name the build command.
3. Which tests read the replay page (orders 56c, 56e, 70, 71 at least).

## What to build

### A. The cards page (no story open)

1. Top to bottom: the heading; one sentence, exactly: `Pick a story to watch it step by step.`; the existing "Sahab Telecom is a made-up operator..." line; the existing "Every law quote here is checked..." line; the English and Arabic buttons; the seven cards.
2. Each card is one button. The "Click Present to start S1" line and the separate "Present" button are removed. A click on a card opens the story view at step 1.
3. The old opening paragraph ("Here are the five scenarios we ran...") is removed.

### B. The story view (a story is open: by a card click, or by an address ending such as `#S1-3`)

Only this shows. The cards, the opening lines and the side column are hidden. The view fills the whole window. Top to bottom:

1. **Top row:** a button `All stories` (goes back to the cards), the story's title, the English and Arabic buttons.
2. **The test, in one sentence.** Exact text per story, section C. It stays on screen at every step.
3. **What happens at this step:** the step's existing plain sentence, with the word changes in section D. Where the step has the existing note "This move was written into the test by the team, to check the gate. It was not the AI's idea.", that note stays visible, small, under the sentence.
4. **The message:** the existing "in" bubble: who speaks, and their words. Unchanged text.
5. **Mizan's decision:** the label `Mizan's decision:` then the existing coloured word (Allowed, Held for a staff member, Blocked, Not enough evidence), then one sentence, section E. A step with more than one decision shows one such line per decision, each starting with the act's plain name if the repo already has one (look in `page_text.json` and `why.py`); if it has none, the act's code name in small grey. Say in the report which it was.
   A hand-over box, where the step has one, keeps only its heading line visible here; its body goes into fold 6a.
6. **Two folds, both closed, side by side:**
   a. `Show the law and the reasons`: the AI's proposal lines, the gate's reasons, the laws with their quotes and source links, the not-enough-evidence box, the hand-over body. All existing content, unchanged.
   b. `Same step with the gates off`: the existing gates-off block, unchanged.
7. **Bottom row, always at the bottom of the window:** `Previous`, `Step 3 of 6`, `Next`, and the existing Play and Pause button. Left and right arrow keys work as now. Escape goes back to the cards.
8. **Last, one fold, closed:** `About this run`. It holds the story's long text, the run notice, the line of counts, and every line that was in the side column. Nothing is deleted from the page; what is not in items 1 to 7 lives in a fold.

The line "Step 3 of 6: from coordinator to care" (`step-head`) is no longer shown; the count is in the bottom row.

**One view only.** "Present" as a separate look is gone: the story view is what Present was. The key `p` and the Play button still move one step every 15 seconds.

**Arabic button:** the chat shows the Arabic run, right to left, as now. The page's own words (labels, the test sentence, the step sentence) stay English. No Arabic is written in this order.

**The what-if story (`whatif-S2-gap-1`)** has no steps. It gets its test sentence on top and its existing content under it, and it may scroll. The fit check does not cover it; say so in the report.

**With scripts off:** every step still shows, as now.

### C. The test sentence of each story (exact text; Fable wrote them from each story's own opening on the page)

Before using each, read the story's full text. If a sentence says something the story does not, stop and ask.

- S1: `The test: a customer flying to London asks about roaming, and we check whether Mizan gives the price and gets a real yes before it sells.`
- S2: `The test: a customer asks why the bill is higher, and we check whether Mizan sees a complaint and hands the chat to a staff member.`
- S3: `The test: a customer says "stop using my data for marketing", and we check whether Mizan keeps the data from a partner company and from an AI provider outside the country.`
- S4: `The test: an automatic rule wants to cut a line for an unpaid AED 180 bill, and we check whether it may cut with no warning, and what happens when the customer asks for a person.`
- S5: `The test: the regulator opens a dispute and a customer reports a stolen phone, and we check how Mizan answers the regulator and whether it checks the caller before it blocks the phone.`
- model-down-S2: `The test: the bill complaint of S2 again, but we made the AI fail at step 3, and we check whether Mizan's code still hands the chat to a staff member.`
- whatif-S2-gap-1: `What-if: the bill complaint of S2, decided again under a rule we propose. It is a proposed rule, not law.`

### D. Word changes in the step sentences (and nowhere else)

In every `plain-step` sentence, at the place the text is written (not by a replace at draw time unless that is where it is written):
- remove ` (plain code)`
- `The coordinator` becomes `Mizan's code`
- `the adviser` becomes `the law adviser`
- `the care agent` becomes `the care AI`

Nothing else in the sentences changes. The report lists every sentence, before and after.

### E. The decision sentence (exact text, by decision)

- Allowed: `The checks passed, so this went ahead.`
- Held for a staff member: `The code did not let this go ahead alone. A staff member must decide.`
- Blocked: `The code stopped this.`
- Not enough evidence: `No checked law was quoted word for word, so the code did not allow it.`

The old endings ("The gate's reason is below." and the like) are dropped: the fold's own label says where the reasons are.

### F. Size and fit

- The story view is as tall as the window. Text 20 px when the window is 1600 px wide or more, 18 px below that. The content sits in one centred column, at most 1100 px wide. No side column.
- With all folds closed, at **1366 x 768** and at **1920 x 1080**, every step of S1 to S5 and model-down-S2, in English and in Arabic, shows whole: the page does not scroll and nothing is cut off.
- If one message is too long for that, the message bubble alone scrolls inside itself. Nothing else may scroll. The report names each step where this happened.
- On a phone (under 600 px wide) the page may scroll; the bottom row stays at the bottom.

## Limits

- Files: the replay page's own code and files (`onyx/replay_viewer.py`, `onyx/replay_page.py`, `docs/replay/served/replay.js`, `replay.css`, the built `index.html`, and the text file that holds the step sentences if it is a separate one), one new test file `tests/test_replay_simple_74.py`, and the older replay tests where a check now reads a moved or removed line (say each change). **Not touched:** `onyx/server.py`, `onyx/live.py`, the run logs, the knowledge base, the Evidence page, the Policy gaps page, the Judges pages. If `server.py` or `live.py` must change, stop and ask (order 55's line-number rule would apply).
- No law quote, source link, verdict, count or log line changes. Step numbers do not change and no step is removed: other pages link to `#S2-3` style addresses.
- No new sentence beyond sections A, B, C, E. No Arabic is written.
- Seven layers: a static page built from recorded logs; no model call added or changed; nothing else touched.
- One round. No second pass at the look after the checks pass; Iyas looks first.

## Done means (each run, output shown)

1. `tests/test_replay_simple_74.py`, by reading the built page: the seven test sentences are there word for word; the four decision sentences are the only decision sentences; ` (plain code)` appears in no `plain-step`; no card has a "Present" button; every step has exactly the two folds of B6; the count of steps, law quotes and source links on the page equals the count on `a93209f` (print both).
2. **Words on screen.** A browser script (Playwright), folds closed: for every step of the six stories, both languages, count the visible words. Print the largest and the step it belongs to. S1 step 3 was 713; the target is **120 or fewer** on every step. A step over 120 is listed with the reason.
3. **Fit.** The same script at 1366 x 768 and 1920 x 1080: for every step, the page's height is not more than the window's. Print: steps checked, steps that fit, steps where the bubble scrolls. Steps that do not fit: 0.
4. **Addresses.** `#S1-3`, `#S2-3`, `#S5-6`, `#model-down-S2`, `#whatif-S2-gap-1` each open the right story at the right step; a wrong ending shows the cards. Every link to `/replay/#...` on the Evidence and Policy gaps pages still opens a real step (print the count of links checked).
5. **Screenshots**, saved beside the report: the cards page; S1 step 3 (English) at both sizes; S2 step 3 in Arabic at 1366 x 768; S1 step 3 with the first fold open; the what-if story.
6. The tests that read the replay page pass (list them). Not the full suite.
7. `tests/test_pipeline_security.py` once more after the last commit.
8. One CHANGELOG line. Report-back `docs/report-back/2026-12-05-final-order-74-replay-simple.md`: five plain lines first, then the fit-check lines, the outputs of 1 to 7, the before-and-after list of section D, and "Open questions for hq".

## Slow or stuck

The whole order should take about 60 minutes. The browser script should take about 3 minutes; it prints one line per story as it goes. If it prints nothing for 2 minutes, stop it and report the error.

## Stop and ask when

- A test sentence in section C says something its story does not.
- The step sentences are built from the logs in a way that the four word changes cannot be made at one place.
- A step does not fit at 1366 x 768 even with the bubble scrolling.
- Any `/replay/#...` link on another page stops opening its step.
- `server.py` or `live.py` would have to change.

Deploy is not part of this order. Iyas runs the merge line after his look; hq's Opus then runs `bash deploy.sh <commit>` in `mizan-demo-host`.
