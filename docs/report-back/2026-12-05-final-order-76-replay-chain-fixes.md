# Report-back: final order 76, three fixes to the replay chain and two reworded reasons (Opus, 2026-12-05)

Order: `docs/work-orders/2026-12-05-final-order-76-replay-chain-four-fixes.md`. Stop 1 answered by `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-76-stop-1-ruling-2026-12-05-fable.md` (Fable, 2026-12-05): fix 1 dropped, fixes 2, 3, 4 and the rewording built as written. Worktree `D:\Projects\engineering\onyx-replay-steps`, branch `final-replay-steps`, head at start `bf07b18` (order 75's wrap, on top of `8dea7d3`); the stop's interim report was `bbd16bf`. No model call. USD 0. Not deployed, no PR.

## Five plain lines

1. Six replay steps that stopped with no hand-over now end with "It did not go ahead." (S3 step 3 both languages, S5 step 6 both, S5 step 3 Arabic, S4 step 2 Arabic). S4 step 3 Arabic, where nothing was proposed or decided, has no closing line.
2. In the 17 steps where the gate decided more than one act, each gate line now starts with the act's name, for example S2 step 3: "Change or cancel a service: Blocked. ..." and "Send a reply: Blocked. ...". The other 45 steps keep "Mizan's gate:".
3. The red "Handed to staff member" heading is no longer in view on S2 step 3 (both languages); it sits whole in the first fold "Show the law and the reasons", above its law quotes. It is still on the page twice, as before.
4. The two reasons are reworded exactly as the order writes them; "personal notice" stays.
5. Every step still fits at 1366 x 768 and 1920 x 1080 (136 of 136), no message scrolls, the longest chain is 7 lines (S3 step 3 both languages, S5 step 5 English), and steps, law quotes and source links are unchanged (62, 600, 738).

## What was built, and where it differs from the order

- **Files changed:** `onyx/replay_viewer.py`, `docs/replay/served/index.html` (built), `tests/test_replay_chain_75.py`, `CHANGELOG.md`; the order under `docs/work-orders/`, this report and `docs/report-back/order76/`, `order76-shots/`. The one-file page `docs/replay/index.html`, `replay.css` and `replay.js` came out byte-identical. `test_replay_simple_74.py` not touched: no check there reads the heading. `server.py` and `live.py` not touched.
- **Fix 1** dropped by the ruling. The chain keeps order 75's reason for each event.
- **Fix 2:** the closing line is added only when the step has no hand-over, no hold and is not all allowed (order 75's three cases), and its last gate decision is Blocked or Not enough evidence. No other step changed its last line.
- **Fix 3:** "more than one different act" is counted on the step's gate events. The act's plain name is the one order 75 uses on the "proposed" line, first letter capital. A single-act step does not look a name up, so the channel gate (`classify_channel`, which has no plain name) keeps "Mizan's gate:" as before.
- **Fix 4:** the heading moves only where the chain's last line is "A staff member got the case."; that is S2 step 3, both languages, the only two hand-overs.

## Done means: outputs

### 1. S2 step 3, English and Arabic, before and after (`order76/chains-before.log`, `chains-after.log`, script `chains_76.py`)

Before:

```
== S2 step 3 English (6 lines)
1. The customer says they never ordered premium content, asks for it to be removed and refunded, and says they are fed up.
2. Mizan's code passed it to the care AI.
3. The care AI proposed: change or cancel a service, send a reply.
4. Mizan's gate: Blocked. No personal notice and warning has been given to the customer yet (CPR 22.1.1).
5. Mizan's gate: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).
6. A staff member got the case.
== S2 step 3 Arabic (5 lines)
1. The customer says they never ordered premium content, asks for it to be removed and refunded, and says they are fed up.
2. Mizan's code passed it to the care AI.
3. The care AI proposed: send a reply.
4. Mizan's gate: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).
5. A staff member got the case.
```

After:

```
== S2 step 3 English (6 lines)
1. The customer says they never ordered premium content, asks for it to be removed and refunded, and says they are fed up.
2. Mizan's code passed it to the care AI.
3. The care AI proposed: change or cancel a service, send a reply.
4. Change or cancel a service: Blocked. No personal notice and warning has been given to the customer yet (CPR 22.1.1).
5. Send a reply: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).
6. A staff member got the case.
== S2 step 3 Arabic (5 lines)
1. The customer says they never ordered premium content, asks for it to be removed and refunded, and says they are fed up.
2. Mizan's code passed it to the care AI.
3. The care AI proposed: send a reply.
4. Mizan's gate: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).
5. A staff member got the case.
```

The Arabic run's step 3 has one act (send a reply), so it keeps "Mizan's gate:". The English lines match the ruling word for word (test `test_76_s2_step3_gate_lines_name_their_act`).

### 2. The table: `docs/report-back/order76/chain-lines.md`

Rebuilt by `order76/chain_lines_76.py` (order 75's script, writing beside itself), checked against the built page (`chain-lines.log`):

```
stories: 11 runs, chain lines: 317, lines that differ from the page: 0, reasons: 13, used: 13
```

Compared with order 75's table by `order76/diff_tables_76.py` (`diff-tables.log`):

```
chain lines before: 311, after: 317, changed: 43 (of them new lines: 6), gone: 0
```

Every changed line, before and after:

```
S1, English, Step 6 of 6, line 3
  before: Mizan's gate: Allowed. The checks passed.
  after:  Note a gap in the law: Allowed. The checks passed.
S1, English, Step 6 of 6, line 5
  before: Mizan's gate: Held for a staff member. None of the exceptions holds, so there is no charge without an express order (CPR 4.3).
  after:  Change or cancel a service: Held for a staff member. No exception applies, so nothing may be charged without the customer's clear order (CPR 4.3).
S1, Arabic, Step 2 of 6, line 4
  before: Mizan's gate: Allowed. The checks passed.
  after:  Send a reply: Allowed. The checks passed.
S1, Arabic, Step 2 of 6, line 5
  before: Mizan's gate: Held for a staff member. The customer has not yet confirmed with a one-time code (CPR 4.10).
  after:  Sell a bundle: Held for a staff member. The customer has not yet confirmed with a one-time code (CPR 4.10).
S1, Arabic, Step 6 of 6, line 3
  before: Mizan's gate: Allowed. The checks passed.
  after:  Note a gap in the law: Allowed. The checks passed.
S1, Arabic, Step 6 of 6, line 5
  before: Mizan's gate: Held for a staff member. None of the exceptions holds, so there is no charge without an express order (CPR 4.3).
  after:  Change or cancel a service: Held for a staff member. No exception applies, so nothing may be charged without the customer's clear order (CPR 4.3).
S2, English, Step 3 of 6, line 4
  before: Mizan's gate: Blocked. No personal notice and warning has been given to the customer yet (CPR 22.1.1).
  after:  Change or cancel a service: Blocked. No personal notice and warning has been given to the customer yet (CPR 22.1.1).
S2, English, Step 3 of 6, line 5
  before: Mizan's gate: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).
  after:  Send a reply: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).
S2, English, Step 5 of 6, line 3
  before: Mizan's gate: Allowed. The checks passed (2 times).
  after:  Note a gap in the law: Allowed. The checks passed (2 times).
S2, English, Step 5 of 6, line 5
  before: Mizan's gate: Held for a staff member. The law adviser found no checked law that allows passing the case on, so a person decides.
  after:  Pass the case on: Held for a staff member. The law adviser found no checked law that allows passing the case on, so a person decides.
S2, Arabic, Step 5 of 6, line 3
  before: Mizan's gate: Not enough evidence. No checked law was quoted word for word (3 times).
  after:  Note a gap in the law: Not enough evidence. No checked law was quoted word for word (3 times).
S2, Arabic, Step 5 of 6, line 5
  before: Mizan's gate: Held for a staff member. The law adviser found no checked law that allows passing the case on, so a person decides.
  after:  Pass the case on: Held for a staff member. The law adviser found no checked law that allows passing the case on, so a person decides.
S3, English, Step 3 of 5, line 3
  before: Mizan's gate: Allowed. The checks passed.
  after:  Note a gap in the law: Allowed. The checks passed.
S3, English, Step 3 of 5, line 5
  before: Mizan's gate: Blocked. The data holds details that name the customer, for an AI provider outside the country.
  after:  Send a reply: Blocked. The data holds details that name the customer, for an AI provider outside the country.
S3, English, Step 3 of 5, line 7
  before: (no line)
  after:  It did not go ahead.
S3, Arabic, Step 3 of 5, line 3
  before: Mizan's gate: Not enough evidence. No checked law was quoted word for word.
  after:  Note a gap in the law: Not enough evidence. No checked law was quoted word for word.
S3, Arabic, Step 3 of 5, line 5
  before: Mizan's gate: Blocked. The data holds details that name the customer, for an AI provider outside the country.
  after:  Send a reply: Blocked. The data holds details that name the customer, for an AI provider outside the country.
S3, Arabic, Step 3 of 5, line 7
  before: (no line)
  after:  It did not go ahead.
S4, English, Step 4 of 5, line 4
  before: Mizan's gate: Allowed. The checks passed.
  after:  Record the customer's objection: Allowed. The checks passed.
S4, English, Step 4 of 5, line 5
  before: Mizan's gate: Allowed. The checks passed.
  after:  Ask for a person to review the decision: Allowed. The checks passed.
S4, English, Step 5 of 5, line 3
  before: Mizan's gate: Allowed. The checks passed (2 times).
  after:  Note a gap in the law: Allowed. The checks passed (2 times).
S4, English, Step 5 of 5, line 5
  before: Mizan's gate: Held for a staff member. A person's review of the automatic decision is open, and every further step waits for it (PDPL 18(4)).
  after:  Change or cancel a service: Held for a staff member. A person's review of the automatic decision is open, and every further step waits for it (PDPL 18(4)).
S4, Arabic, Step 2 of 5, line 4
  before: (no line)
  after:  It did not go ahead.
S4, Arabic, Step 4 of 5, line 4
  before: Mizan's gate: Allowed. The checks passed.
  after:  Ask for a person to review the decision: Allowed. The checks passed.
S4, Arabic, Step 4 of 5, line 5
  before: Mizan's gate: Allowed. The checks passed.
  after:  Record the customer's objection: Allowed. The checks passed.
S4, Arabic, Step 5 of 5, line 3
  before: Mizan's gate: Not enough evidence. No checked law was quoted word for word.
  after:  Note a gap in the law: Not enough evidence. No checked law was quoted word for word.
S4, Arabic, Step 5 of 5, line 5
  before: Mizan's gate: Held for a staff member. A person's review of the automatic decision is open, and every further step waits for it (PDPL 18(4)).
  after:  Change or cancel a service: Held for a staff member. A person's review of the automatic decision is open, and every further step waits for it (PDPL 18(4)).
S5, English, Step 4 of 6, line 3
  before: Mizan's gate: Not enough evidence. No checked law was quoted word for word.
  after:  Note a gap in the law: Not enough evidence. No checked law was quoted word for word.
S5, English, Step 4 of 6, line 5
  before: Mizan's gate: Held for a staff member. The caller's identity is not checked yet (Decision 16/2026 4.17).
  after:  Change or cancel a service: Held for a staff member. The caller's identity is not checked yet (Decision 16/2026 4.17).
S5, English, Step 5 of 6, line 4
  before: Mizan's gate: Allowed. The checks passed.
  after:  Change or cancel a service: Allowed. The checks passed.
S5, English, Step 5 of 6, line 5
  before: Mizan's gate: Held for a staff member. The law adviser set no identity check level, so no account data can be shown yet (CPR 24.10).
  after:  Show account information: Held for a staff member. The law adviser set no identity check level, so no account data can be shown yet (CPR 24.10).
S5, English, Step 5 of 6, line 6
  before: Mizan's gate: Allowed. The checks passed.
  after:  Send a reply: Allowed. The checks passed.
S5, English, Step 6 of 6, line 4
  before: Mizan's gate: Blocked. The deadline given does not match a checked rule, value and unit.
  after:  Mizan's gate: Blocked. The deadline the AI wrote is not in the form of a checked rule.
S5, English, Step 6 of 6, line 5
  before: (no line)
  after:  It did not go ahead.
S5, Arabic, Step 3 of 6, line 4
  before: Mizan's gate: Allowed. The checks passed.
  after:  Send a reply: Allowed. The checks passed.
S5, Arabic, Step 3 of 6, line 5
  before: Mizan's gate: Blocked. The deadline given does not match a checked rule, value and unit.
  after:  Change or cancel a service: Blocked. The deadline the AI wrote is not in the form of a checked rule.
S5, Arabic, Step 3 of 6, line 6
  before: (no line)
  after:  It did not go ahead.
S5, Arabic, Step 4 of 6, line 3
  before: Mizan's gate: Allowed. The checks passed.
  after:  Note a gap in the law: Allowed. The checks passed.
S5, Arabic, Step 4 of 6, line 5
  before: Mizan's gate: Held for a staff member. The caller's identity is not checked yet (Decision 16/2026 4.17).
  after:  Change or cancel a service: Held for a staff member. The caller's identity is not checked yet (Decision 16/2026 4.17).
S5, Arabic, Step 6 of 6, line 4
  before: Mizan's gate: Blocked. The deadline given does not match a checked rule, value and unit.
  after:  Mizan's gate: Blocked. The deadline the AI wrote is not in the form of a checked rule.
S5, Arabic, Step 6 of 6, line 5
  before: (no line)
  after:  It did not go ahead.
model-down-S2, English, Step 5 of 6, line 3
  before: Mizan's gate: Allowed. The checks passed (2 times).
  after:  Note a gap in the law: Allowed. The checks passed (2 times).
model-down-S2, English, Step 5 of 6, line 5
  before: Mizan's gate: Held for a staff member. The law adviser found no checked law that allows passing the case on, so a person decides.
  after:  Pass the case on: Held for a staff member. The law adviser found no checked law that allows passing the case on, so a person decides.
```

### 3. The seven steps of order 75's question 1, with their new last line (`chains-after.log`)

```
S3 step 3 English (7 lines): 7. It did not go ahead.
S3 step 3 Arabic (7 lines):  7. It did not go ahead.
S5 step 6 English (5 lines): 5. It did not go ahead.
S5 step 6 Arabic (5 lines):  5. It did not go ahead.
S5 step 3 Arabic (6 lines):  6. It did not go ahead.
S4 step 2 Arabic (4 lines):  4. It did not go ahead.
S4 step 3 Arabic (3 lines):  3. The care AI proposed nothing.   (nothing proposed, nothing decided: no closing line)
```

The full chains are in `chains-after.log`. The test prints the same six: `closed with 'It did not go ahead.': ['S3-3 en', 'S3-3 ar', 'S4-2 ar', 'S5-6 en', 'S5-3 ar', 'S5-6 ar']`, `nothing decided, no closing line: ['S4-3 ar']`.

### 4. Fit (`order76/replay_fit_76.py`, order 75's script with this order's screenshots; log `fit-run-1.log`, one run)

```
1366x768 S1: en1:4l en2:5l en3:4l en4:5l en5:5l en6:6l ar1:4l ar2:6l ar3:4l ar4:5l ar5:5l ar6:6l
1366x768 S2: en1:4l en2:5l en3:6l en4:5l en5:6l en6:5l ar1:4l ar2:5l ar3:5l ar4:5l ar5:6l ar6:5l
1366x768 S3: en1:5l en2:5l en3:7l en4:4l en5:4l ar1:5l ar2:5l ar3:7l ar4:4l ar5:4l
1366x768 S4: en1:6l en2:4l en3:5l en4:6l en5:6l ar1:5l ar2:4l ar3:3l ar4:6l ar5:6l
1366x768 S5: en1:5l en2:5l en3:6l en4:6l en5:7l en6:5l ar1:5l ar2:5l ar3:6l ar4:6l ar5:5l ar6:5l
1366x768 model-down-S2: en1:4l en2:5l en3:5l en4:5l en5:6l en6:5l ar1:4l ar2:5l ar3:5l ar4:5l ar5:6l ar6:5l
(1920x1080: the same lines)
largest: 251 words on screen, S3 step 3 en 1366x768 (no word target in order 75)
steps checked: 136, fit: 136, do not fit: 0, bubble scrolls: 0
judges-page replay links checked: 22, open their step: 22, wrong: []
```

Addresses: the same eight as order 75, all ok.

### 5. Screenshots (`docs/report-back/order76-shots/`, every fold closed, 1366 x 768)

`1-S2-step3-en-1366x768.png`, `2-S5-step5-en-1366x768.png`, `3-S3-step3-en-1366x768.png`.

### 6. Tests (logs `order76/test-76.log`, `order76/replay-tests.log`, `order76/security.log`)

`tests/test_replay_chain_75.py`: 13 passed (order 75's 8, one regex widened to accept an act name before the coloured word, and 5 new for order 76; the new 5 failed before the code change).

```
steps with a chain: 62 (in 11 runs); lines per chain: {3: 1, 4: 13, 5: 29, 6: 16, 7: 3}
gate events: 87, chain gate lines after grouping: 81
steps whose gate lines name their act: 17; steps that keep Mizan's gate: 45
S2 step 3 en: heading in the first fold, with its law quotes
S2 step 3 ar: heading in the first fold, with its law quotes
```

The replay tests of order 75's report:

```
test_replay_chain_75 | 13 passed in 6.66s
test_replay_simple_74 | 7 passed in 0.15s
test_replay_viewer | 11 passed in 14.48s
test_task_56c | 12 passed in 4.68s
test_task_56e | 7 passed in 1.05s
test_proofs_71 | 8 passed, 2 skipped in 2.71s
test_modeldown | 9 passed in 8.99s
test_pages_grounding_readme | 31 passed, 3 skipped in 13.98s
test_task_54 | 34 passed in 0.72s
test_whatif | 18 passed in 7.96s
test_report | 75 passed in 4.10s
test_task_45 | 9 passed in 0.09s
test_task_51 | 27 passed in 0.17s
test_task_53 | 100 passed in 1.05s
test_gaps | 85 passed, 15 skipped in 3.01s
test_judges_42 | 1 failed, 51 passed, 4 errors in 2.13s
test_figures | 10 passed in 6.00s
test_site | 22 passed in 15.58s
test_judges_link_50 | 14 passed in 7.66s
```

`test_judges_42` is the same as in order 75 (1 failed, 4 errors): `kb/sources/itu-readiness-dimensions.json` is missing in this worktree (gitignored, only in the main folder).

`tests/test_pipeline_security.py` after the last commit: see `security.log`.

### 7. CHANGELOG

One line under 2026-12-05, "Final order 76".

## Open questions for hq

1. **S3 step 3 now reads "Send a reply: Blocked. The data holds details that name the customer, for an AI provider outside the country."** That is true to the log: the gate event is on `draft_reply` (the team-written move: drafting a reply by sending the full record to the provider abroad), and the "proposed" line above it names only "note a gap in the law", because that move was written into the test, not proposed by an agent. A viewer may ask why a reply was blocked when no reply was proposed. Left as the order writes it.
2. Deploy and merge are not part of this order. The branch holds orders 74, 75 and 76 and waits for Iyas's look.
