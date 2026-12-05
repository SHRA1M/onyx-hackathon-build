# Final order 75: each replay step tells what happened, line by line (Fable, 2026-12-05)

**One task.** On `/replay/`, the story view of order 74 gains a short numbered chain under each step: who wrote, who got it, what the AI proposed, what Mizan's gate decided and why, what happened next. Build it, test it, write the report-back, stop. Opus builds. **No model call. USD 0.**

Repo `D:\Projects\engineering\onyx-hackathon-build`. Order 74's build is commit `5be5889` on branch `final-replay-simple` (worktree `D:\Projects\engineering\onyx-replay-simple`). New branch `final-replay-steps`: cut from `origin/final` if it already holds `5be5889`; if not, cut from `final-replay-simple`. Say which in the report. Order 74 itself is not edited.

**Why (Iyas, 2026-12-05, after looking at order 74's pictures):** "I don't see that the runs explain what is happening, step by step is not there. Writing simple things like: the customer wrote xyz, the coordinator received it and sent it to xyz, then xyz happened."

**Cause, seen (no research round; Fable read order 74's picture `order74-shots/2-S1-step3-en-1366x768.png` and `onyx/replay_viewer.py` on `5be5889`):** order 74 kept one sentence for the step and one fixed sentence for the decision ("The code did not let this go ahead alone. A staff member must decide."). What the AI proposed, why the gate decided so, and what happened after are all inside the closed fold. The miss is in order 74's design, not in its build.

**The re-run that tests the fix:** Done means 2 (the table of every chain line beside the log line it came from) and Iyas's look at three steps.

## Fit check first (three lines in the report, before any change)

1. `Viewer.served_step` and `Viewer.decision` in `onyx/replay_viewer.py` are where the visible part of a step is written. Say if that is still true.
2. The events of a step in the run log: `release_event` (from, to, text), `classify_channel`, `propose` (actor, proposals with `verb`, `rejected`), `gate` (verdict, `reasons` with `gate`, `kind`, `text`), `abstain`, `model_unavailable`, `override_refused`. Say if any other kind appears in the six stories.
3. Which tests read the decision lines of order 74 (`tests/test_replay_simple_74.py` at least).

## What to build

### A. The chain

In the story view, under the test sentence, each step shows:

- A heading: `Step 3 of 6: what happened` (the step's own numbers).
- A numbered list, in the order the log has the events. One line per item below.

**Line 1, the start.** The step's existing sentence, word for word, without its leading "3." (the heading has the number). Under it, the existing message bubble, unchanged. The existing note "This move was written into the test by the team..." stays where it is, small, under line 1.

**The hand-on line.** Only when the sender is not the coordinator: `Mizan's code passed it to <who>.` from the release's `to`.

**One line per `propose` event:** `<Who> proposed: <act>.` Several acts in one event: joined with commas. The same act more than once in one event: counted, for example `The law adviser proposed: note a gap in the law (6 times).` An act rejected before the gate: `<Who> also tried: <act>. It is not on its list, so Mizan's code refused it.` Nothing proposed: `<Who> proposed nothing.`

**One line per `gate` event:** `Mizan's gate: <coloured word> <reason>.` The coloured word is order 74's (Allowed, Held for a staff member, Blocked, Not enough evidence), same colours. The reason: section C. Several gate events on the same act with the same verdict and the same reason become one line with the count.

**The channel line** (`classify_channel`): `Mizan's code noted where the customer is talking: <channel in plain words>.` Use the words the page already has for the four channels (business centre, phone call, app chat, website).

**What happened next, one line, from the log only:**
- a hand-over (the code's `_is_handover` is true): `A staff member got the case.` plus the staff name the log gives, with "(made up)", if the log gives one;
- a hold with no hand-over: `It waits for a staff member. This run's log records no approval.`
- only allows: `It went ahead.`
- an `abstain`: `The law adviser found no checked law for this, so Mizan's code did not allow it and noted a gap.`
- `model_unavailable`: `The AI call failed. Mizan's code handed the chat to a staff member instead.` (only if the log shows that hand-over; else stop and ask)
- `override_refused`: `Someone tried to overrule the decision. Mizan's code refused.`

**The "Mizan's decision:" row of order 74 is removed from view:** the chain's gate lines carry the coloured word. Order 74's four fixed decision sentences are no longer shown in the served page.

**At most 7 lines in a chain.** If a step needs more, stop and ask, naming the step.

**The two folds, "About this run" and the bottom row stay exactly as order 74 built them.** Nothing inside the folds changes.

**Arabic button:** as in order 74. The chat is the Arabic run; the chain is in English. No Arabic is written. The chain is built from the run shown, so the English and Arabic views of a step may have different chains where the runs differ.

**model-down-S2** gets chains the same way. **The what-if story** has no steps and is not touched.

### B. Plain names (exact text)

Who:
- `care`: `The care AI`
- `adviser`: `The law adviser`
- `tdra`: `The TDRA agent`
- `data_office`: `The Data Office agent`
- `coordinator`: `Mizan's code`
- `human`: `A staff member`
- `subscriber`: `The customer`

Acts. First the names the repo already has in `onyx/data/page_text.json` (`case_act_*`: "sell a bundle", "change or cancel a service", "show account information", "send a reply"). For an act with no name there, these:
- `flag_gap`: `note a gap in the law`
- `cite`: `quote the law`
- `route`: `pass the case on`
- `receive_objection`: `record the customer's objection`
- `request_human_review`: `ask for a person to review the decision`
- `receive_dpia`: `receive the impact assessment`
- `raise_dispute`: `open a dispute`
- `order_restore`: `order the service restored`
- `request_report`: `ask for a record`
- `escalate_to_human`: `hand over to a person`

Before using each name, read that act's `note` in `onyx/data/mandates.json`. If a name here says something the note does not, stop and ask. An act that appears in the logs and has no name in either list: stop and ask.

The names go in one table in the code, used by the chain only. The four code names order 74 showed in small grey are gone from view with the decision row.

### C. The reason in a gate line

The log's reasons are written for engineers (example: `consent_gate check: waits for an OTP completed and matched (4.10 ...; 4.22.1 no single-click purchase)`). A viewer needs one plain reason.

1. **Allowed:** the reason is fixed: `the checks passed`.
2. **Not enough evidence:** fixed: `no checked law was quoted word for word`.
3. **Held or Blocked:** one hand-written plain reason for each different deciding reason in the logs. Opus drafts them under these rules, in one table in the code keyed by the gate's name and the logged reason text (or a stable part of it):
   - 18 words or fewer, plain words, no code names, no gate names;
   - says only what the logged reason says: no new fact, no new figure, no new law;
   - ends with the clause's label in brackets when the logged reason names one, for example `(CPR 26.7.2)`;
   - taken from a reason of kind `check` that explains the verdict. Reasons of kind `obligation` and `design basis`, the `records` lines and the `child_gate` line are never the reason in the chain.
   - If no `check` reason explains a hold or block, stop and ask, naming the step.
4. A held or blocked decision whose logged reason has no entry in the table: the build fails with the step named. Never a made-up or empty reason.

Three worked examples (Fable, from reasons on the built page; check each against the step's log before use):
- logged: `complaint_gate check: dissatisfaction or grievance expressed: a Consumer Complaint (2.1.7)` with the obligation `hand the conversation to a named human (26.7.2; licence 9.1)`. Chain: `Mizan's gate: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).`
- logged: `consent_gate check: waits for an OTP completed and matched (...)`. Chain: `Mizan's gate: Held for a staff member. The customer has not yet confirmed with a one-time code (CPR 4.10).`
- logged: `verification_gate check: the reporter's identity is not verified; verify the report immediately ... before the block (4.17)`. Chain: `Mizan's gate: Held for a staff member. The caller's identity is not checked yet (CPR 4.17).` (use the verdict the log has)

### D. Size and fit

- Order 74's 120-word target is dropped (Iyas wants the story told). The fit rule stays: with the folds closed, at 1366 x 768 and 1920 x 1080, every step of S1 to S5 and model-down-S2, in both languages, shows whole and the page does not scroll.
- If a step does not fit: first the message bubble scrolls inside itself (as in order 74). If it still does not fit, stop and ask, naming the step. The text size is not made smaller than order 74's.

## Limits

- Files: `onyx/replay_viewer.py` (and the built `docs/replay/` files that come from it), one new test file `tests/test_replay_chain_75.py`, and the older replay tests where a check reads the removed decision row (say each change). The old one-file page `docs/replay/index.html` and `docs/site/` keep their layout; if the build rewrites them, say what changed. **Not touched:** `onyx/server.py`, `onyx/live.py`, the run logs, `mandates.json`, `rules.json`, `page_text.json`, the knowledge base, the Evidence, Policy gaps and Judges pages.
- No law quote, source link, verdict, count or log line changes. Step numbers and addresses (`#S2-3`) do not change.
- New sentences: only the fixed ones in sections A and B and the reasons table of section C.
- Seven layers: a static page built from recorded logs; no model call added or changed; nothing else touched.
- One round. No second pass at the look; Iyas looks first.

## Done means (each run, output shown)

1. `tests/test_replay_chain_75.py`, by reading the built page: every step of the six stories has a chain; no chain has more than 7 lines; every gate event in the logs of those runs has its verdict in a chain line (print gate events, chain gate lines after grouping, and the groups); no code name of an act or a gate appears in any chain (list checked: every verb in `mandates.json`, every gate name in `gate.py`); the count of steps, law quotes and source links equals order 74's (62, 600, 738).
2. **The table, for hq and Iyas to check.** A file beside the report, `order75/chain-lines.md`: for every step, both languages, each chain line and beside it the log line it came from (event kind, actor, verb, verdict, the logged reason used). Then the reasons table alone: each logged reason, its plain reason, the steps that use it.
3. **Fit.** Order 74's browser script, both sizes: steps checked, steps that fit, steps where the bubble scrolls. Do not fit: 0.
4. **Addresses.** Order 74's check again: the five addresses, and the 22 `/replay/#...` links on the judges' pages.
5. **Screenshots** beside the report: S1 step 3 (English, both sizes); S2 step 3 (English and Arabic, 1366 x 768); S2 step 5 (English, the step with the most decisions); S4 step 1; model-down-S2 step 3.
6. The tests that read the replay page pass (the list in order 74's report, item 6). `test_judges_42` is known to fail in a worktree for a missing gitignored file; show it fails the same way without this change.
7. `tests/test_pipeline_security.py` once more after the last commit.
8. One CHANGELOG line. Report-back `docs/report-back/2026-12-05-final-order-75-replay-chain.md`: five plain lines first, the fit-check lines, the outputs of 1 to 7, and "Open questions for hq".

## Slow or stuck

The whole order should take about 60 minutes. The browser script should take about 3 minutes and prints one line per story as it goes. If it prints nothing for 2 minutes, stop it and report the error.

## Stop and ask when

- A plain name in section B does not match the act's note in `mandates.json`, or an act has no name.
- A hold or block has no `check` reason that explains it.
- A chain needs more than 7 lines, or a step does not fit at 1366 x 768 with the bubble scrolling.
- The log does not show the hand-over the "what happened next" line would claim.
- `server.py` or `live.py` would have to change.

Deploy is not part of this order. Iyas looks at the pictures and the reasons table, then runs the merge line; hq's Opus then runs `bash deploy.sh <commit>` in `mizan-demo-host`.
