# Report-back: final order 75, each replay step tells what happened, line by line (Opus, 2026-12-05)

Order: `docs/work-orders/2026-12-05-final-order-75-replay-step-told-as-a-chain.md` (copied from hq). Worktree `D:\Projects\engineering\onyx-replay-steps`, branch `final-replay-steps`, **cut from `final-replay-simple`** at `b96f6a4` (order 74's wrap), because `origin/final` does not hold `5be5889`. Build commit `8dea7d3`. No model call. USD 0. Not deployed.

## Five plain lines

1. Every step on `/replay/` now shows "Step 3 of 6: what happened" and a numbered list: the step's sentence with its message, who Mizan's code passed it to, what the AI proposed, what Mizan's gate decided and why, and what happened next.
2. Example, S2 step 3 (English): "1. The customer says they never ordered premium content... 2. Mizan's code passed it to the care AI. 3. The care AI proposed: change or cancel a service, send a reply. 4. Mizan's gate: Blocked. No personal notice and warning has been given to the customer yet (CPR 22.1.1). 5. Mizan's gate: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2). 6. A staff member got the case."
3. The reason in a gate line is one of 13 plain sentences written for this order, each tied to the exact reason the log gives. All 13 are in `docs/report-back/order75/chain-lines.md` for hq to check, with every chain line beside its log line.
4. Order 74's row "Mizan's decision:" is gone; the coloured word (Allowed, Held for a staff member, Blocked, Not enough evidence) now sits in each gate line. The folds, "About this run" and the bottom row are as order 74 left them.
5. Every step of the six stories, both languages, still fits whole at 1366 x 768 and 1920 x 1080 (136 of 136), and no message had to scroll. Steps, law quotes and source links are the same as order 74's (62, 600, 738).

## Fit check (before any change)

1. True: `Viewer.served_step` (and `Viewer.decision`, which it called) wrote the visible part of a step in `onyx/replay_viewer.py` on `5be5889`. `decision` is now removed; `served_step` calls a new `Viewer.chain_html`, and the chain itself is a module function `chain()` (so the table script uses the same code).
2. The six stories' runs hold exactly the seven event kinds named, and no other: gate 87, propose 56, abstain 11, classify_channel 5, override_refused 2, model_unavailable 1, plus one release_event per step.
3. Tests that read order 74's decision lines on the served page: `tests/test_replay_simple_74.py` only (its sentence test now checks the row is gone). `tests/test_task_56e.py` and `tests/test_task_56c.py` also read `answer-line` and `plain-step`, but on the one-file page and the old site pages, which this order does not change; they pass unchanged.

## What was built, and where it differs from the order

- **Files changed:** `onyx/replay_viewer.py`, `docs/replay/served/index.html`, `docs/replay/served/replay.css` (built), `tests/test_replay_chain_75.py` (new), `tests/test_replay_simple_74.py` (one assertion), `CHANGELOG.md`, and the order filed under `docs/work-orders/`. `docs/replay/index.html` (the one-file page) and `docs/site/` came out byte-identical; `replay.js` unchanged. Not touched: `server.py`, `live.py`, run logs, `mandates.json`, `rules.json`, `page_text.json`, the knowledge base, the Evidence, Policy gaps and Judges pages.
- **One label in Fable's examples was corrected.** Example 3 ends "(CPR 4.17)". 4.17 is in Decision 16/2026, not the CPR: `rules.json` labels it "Decision 16/2026 4.17", and S5's test sentence says the same. The chain says "(Decision 16/2026 4.17)".
- **Act names, checked against `mandates.json` notes:** all ten of section B agree with their notes. `escalate_to_human` takes the repo's own name, "hand the chat to a person" (`page_text.json`), as the order's rule puts the repo's names first; it never shows in a chain, as no agent proposes it (only the gate line of model-down step 3 is on it). `classify_channel` appears in the logs and has no act name in either list; it is never named in a chain, because the order's channel line ("Mizan's code noted where the customer is talking: app chat.") tells that event.
- **The count** sits at the end of the line: "The law adviser proposed: note a gap in the law (2 times)." and "Mizan's gate: Allowed. The checks passed (2 times)." Gate events group only when they are next to each other in the log on the same act, verdict and reason: 87 events, 81 lines.
- **"What happened next"** is one line, last. The abstain, failed-call and overrule lines are events, so they sit in log order. Priority for the last line: a hand-over, then any hold, then all allowed.
- **Model-down step 3, the failed call.** The order's line says "Mizan's code handed the chat to a staff member instead", only if the log shows that hand-over. It does: the gate event on `escalate_to_human` (proposed by the coordinator) carries "Human agent H-01 (synthetic) is assigned to take the conversation; the log's actor for it is the human". That event is a hold, so the last line is "It waits for a staff member...". The code refuses to build if that reason is missing.
- **Staff name on a hand-over:** the only hand-overs (S2 step 3, both languages) name no staff member in their gate event, so the line is "A staff member got the case." with no name.
- **"Handed to staff member"** (order 74's red heading, outside the folds) stays in view under the chain on S2 step 3; the order did not list it for removal.
- **The code-name check** (Done means 1) skips four names that are also plain English words (base, cite, records, route) inside line 1 only, since line 1 is order 74's sentence kept word for word and S3 step 2's says "call records". It also skips the order's own fixed sentence "This run's log records no approval.". Every name with an underscore is checked everywhere.
- **CSS:** the chain is a list with its own numbers (so the message bubble can still shrink and scroll inside line 1); the coloured word keeps order 74's colours. The first build clipped the coloured word and set line 1 a few pixels right; fixed before the pictures (`fit-run-1.log` is that first run, `fit-run-2.log` the final one). Text size unchanged.

## Done means: outputs

### 1. `tests/test_replay_chain_75.py` (log `docs/report-back/order75/test-75.log`)

```
steps with a chain: 62 (in 11 runs); lines per chain: {3: 2, 4: 14, 5: 28, 6: 17, 7: 1}
gate events: 87, chain gate lines after grouping: 81
code names checked (38): every verb in mandates.json and every gate name in gate.py
order 74: {'steps': 62, 'quotes': 600, 'source links': 738}
now: {'steps': 62, 'quotes': 600, 'source links': 738}
order 74's four decision sentences still on the served page: []
8 passed in 2.82s
```

The log prints every step's gate events beside its chain gate lines and groups, for example:

```
S2 en step 5: gate events ['allow', 'allow', 'hold']; chain gate lines ['allow', 'hold']; groups ['allow x2']
S2 ar step 5: gate events ['insufficient_evidence', 'insufficient_evidence', 'insufficient_evidence', 'hold']; chain gate lines ['insufficient_evidence', 'hold']; groups ['insufficient_evidence x3']
S5 en step 5: gate events ['allow', 'hold', 'allow']; chain gate lines ['allow', 'hold', 'allow']
```

The one 7-line chain is S5 step 5, English.

### 2. The table: `docs/report-back/order75/chain-lines.md`

Built by `docs/report-back/order75/chain_lines_75.py` with the page's own `chain()` function, and checked line by line against the built page (log `chain-lines.log`):

```
stories: 11 runs, chain lines: 311, lines that differ from the page: 0, reasons: 13, used: 13
```

The reasons table, as the test prints it (plain reason, then the steps that use it). The logged reason beside each is in `chain-lines.md`.

```
The customer has not yet confirmed with a one-time code (CPR 4.10). <- S1-3 en, S1-2 ar, S1-3 ar, S3-5 en, S3-5 ar
None of the exceptions holds, so there is no charge without an express order (CPR 4.3). <- S1-6 en, S1-6 ar
No personal notice and warning has been given to the customer yet (CPR 22.1.1). <- S2-3 en, S4-1 en, S5-3 en
This is a complaint, and an AI may not handle a complaint (CPR 26.7.2). <- S2-3 en, S2-3 ar
The customer expressed dissatisfaction, so this is a consumer complaint (CPR 2.1.7). <- S2-4 en, model-down-S2-4
The law adviser found no checked law that allows passing the case on, so a person decides. <- S2-5 en, S2-5 ar, model-down-S2-5
The law adviser set no identity check level, so no account data can be shown yet (CPR 24.10). <- S3-2 en, S5-5 en
The data holds details that name the customer, for an AI provider outside the country. <- S3-3 en, S3-3 ar
The warning lacks the actions required, consequences, due dates and interruption date (CPR 22.2). <- S4-1 en, S4-2 en
A person's review of the automatic decision is open, and every further step waits for it (PDPL 18(4)). <- S4-5 en, S4-5 ar
The caller's identity is not checked yet (Decision 16/2026 4.17). <- S5-3 en, S5-4 en, S5-4 ar
The deadline given does not match a checked rule, value and unit. <- S5-6 en, S5-3 ar, S5-6 ar
The AI was unavailable and no checked law allows the hand-over, so a person decides. <- model-down-S2-3
```

Word counts: 10 to 18. Where a decision has several `check` reasons that match, the table's order picks one (for example S2 step 3's complaint block matches both the complaint check, 2.1.7, and the "non-human agents are precluded (26.7.2)" check; the 26.7.2 one is first, as in Fable's example). Reasons of kind obligation and design basis, `records` lines and the `child_gate` line are never used.

### 3. Fit (`docs/report-back/order75/replay_fit_75.py`, log `fit-run-2.log`; "l" = chain lines on that step)

```
1366x768 S1: en1:4l en2:5l en3:4l en4:5l en5:5l en6:6l ar1:4l ar2:6l ar3:4l ar4:5l ar5:5l ar6:6l
1366x768 S2: en1:4l en2:5l en3:6l en4:5l en5:6l en6:5l ar1:4l ar2:5l ar3:5l ar4:5l ar5:6l ar6:5l
1366x768 S3: en1:5l en2:5l en3:6l en4:4l en5:4l ar1:5l ar2:5l ar3:6l ar4:4l ar5:4l
1366x768 S4: en1:6l en2:4l en3:5l en4:6l en5:6l ar1:5l ar2:3l ar3:3l ar4:6l ar5:6l
1366x768 S5: en1:5l en2:5l en3:6l en4:6l en5:7l en6:4l ar1:5l ar2:5l ar3:5l ar4:6l ar5:5l ar6:4l
1366x768 model-down-S2: en1:4l en2:5l en3:5l en4:5l en5:6l en6:5l ar1:4l ar2:5l ar3:5l ar4:5l ar5:6l ar6:5l
(1920x1080: the same lines)
largest: 242 words on screen, S2 step 5 ar 1366x768 (no word target in order 75)
steps checked: 136, fit: 136, do not fit: 0, bubble scrolls: 0
```

The check per step is order 74's: the page is no taller or wider than the window; the chain's last line sits above "About this run"; About sits above the bottom row; the bottom row ends inside the window.

### 4. Addresses (same script)

```
address #S1-3: ['S1', '3'] ok
address #S2-3: ['S2', '3'] ok
address #S5-6: ['S5', '6'] ok
address #model-down-S2: ['model-down-S2', '1'] ok
address #whatif-S2-gap-1: ['whatif-S2-gap-1', None] ok
address #S9-1: [None, None] ok
address #nonsense: [None, None] ok
address #S1-99: ['S1', '6'] ok
judges-page replay links checked: 22, open their step: 22, wrong: []
```

### 5. Screenshots (`docs/report-back/order75-shots/`, every fold closed)

`1-S1-step3-en-1366x768.png`, `1-S1-step3-en-1920x1080.png`, `2-S2-step3-en-1366x768.png`, `3-S2-step3-ar-1366x768.png`, `4-S2-step5-en-1366x768.png` (the step with the most decisions in S2), `5-S4-step1-en-1366x768.png`, `6-model-down-S2-step3-1366x768.png`.

### 6. The tests that read the replay page (log `docs/report-back/order75/replay-tests.log`)

```
test_replay_chain_75 | 8 passed in 2.61s
test_replay_simple_74 | 7 passed in 0.14s
test_replay_viewer | 11 passed in 13.57s
test_task_56c | 12 passed in 5.45s
test_task_56e | 7 passed in 1.09s
test_proofs_71 | 8 passed, 2 skipped, 1 warning in 3.48s
test_modeldown | 9 passed in 9.43s
test_pages_grounding_readme | 31 passed, 3 skipped in 12.97s
test_task_54 | 34 passed in 0.83s
test_whatif | 18 passed in 8.66s
test_report | 75 passed in 5.99s
test_task_45 | 9 passed in 0.14s
test_task_51 | 27 passed in 0.20s
test_task_53 | 100 passed in 1.12s
test_gaps | 85 passed, 15 skipped in 9.09s
test_judges_42 | 1 failed, 51 passed, 4 errors in 4.54s
test_figures | 10 passed in 12.41s
test_site | 22 passed in 15.93s
test_judges_link_50 | 14 passed in 9.03s
```

`test_judges_42` with this order's changes stashed (on `b96f6a4`, log `judges42-without-75.log`): "1 failed, 51 passed, 4 errors", the same. Cause: `kb/sources/itu-readiness-dimensions.json: MISSING`, a gitignored file only in the main folder.

### 7. `tests/test_pipeline_security.py` after the last commit (log `docs/report-back/order75/security.log`)

```
test_pipeline_security on 8dea7d3 | 5 passed in 7.31s
```

Run again after the report-back commit: see the last line of `security.log`.

### 8. CHANGELOG

One line under 2026-12-05, "Final order 75".

## Open questions for hq

1. **Seven steps end with no "what happened next" line**, because none of the order's cases fits them: a block with no hand-over (S3 step 3 both languages, which end on the overrule line; S5 step 6 both languages; S5 step 3 Arabic, allowed plus blocked), Not enough evidence alone (S4 step 2 Arabic), and nothing proposed (S4 step 3 Arabic). The gate line already shows Blocked or Not enough evidence. Should a fixed line be added for "blocked, no hand-over" (for example "It did not go ahead.")? Not added: the order allows only its own sentences.
2. **A gate line does not name its act.** Where one step has several decisions on different acts (S5 step 5 English: change or cancel a service, show account information, send a reply), the reader matches them by order with the "proposed" line. Should the gate line start with the act's plain name when a step has more than one act?
3. **"Handed to staff member"** (order 74's red heading) still shows on S2 step 3 under "A staff member got the case." Keep both, or drop the heading from view (its law quotes stay in the first fold either way)?
4. **The 13 plain reasons** were drafted here under section C's rules. hq or Iyas to read them against the logged reasons in `chain-lines.md`, especially two word choices: "personal" for the log's "individual" notice (as the step sentences already say), and "None of the exceptions holds" for the log's "no 4.4 condition holds".
5. Deploy and merge are not part of this order. The branch is committed locally, not pushed, and no pull request is opened.
