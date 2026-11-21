# Final order 14g: the notice is read by code (Fable, 2026-11-21)

**One task.** The disconnection notice and the language of a message are checked from the text the customer gets, not from the list the model declares. Build it, replay the recorded logs, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`. No model call. Starts from `final` at `028d4aa` or later (order 14f and its amendment merged).

**What this rests on.** `ai-for-good-hackathon/gate-open-fields-reruling-2026-11-21-fable.md` and the audit `gate-model-declared-fields-audit-2026-11-21.md` (numbers 6 and 9, and the known `languages` case). Fable read on 2026-11-21, on `final` at `028d4aa`: `gate.py` `_languages_needed`, `_language`, `disconnection_gate` down to the end of the notice path, `_file_facts`, `_file_states`, `_file_dates`; the S4 account record and step facts. Nothing else. The fit check re-reads the rest.

**FLAG: no new research behind this order.** Same kind as 14b and 14f.

## Allowed sources

The repo as it stands, this order, the ruling and the audit named above, the recorded logs under `runs/`. If a value you need is in none of them, stop and ask. Nothing from memory. No Arabic written by the builder.

## Fit check first (six lines in the report, before any change)

1. Branch `final-notice-by-code`, cut from `final`. Print `git log --oneline -3`; `028d4aa` must be in it.
2. Every place `_language` is called: print the lines.
3. From every recorded ALLOWED `propose_change` with `change: notice`: print, per message, the dates `message_dates` reads, the dates in words it reports, the money figures `money_figures` reads, and which of those are in the operator's file at that step (the account record, the step facts so far, the texts of steps not sent by the subscriber). Then one line: how many allowed notices carry a date or an amount that is not on file.
4. From the same notices, and from every recorded ALLOWED `draft_reply` to a human in a complaint: print the declared `languages` or `language`, the preferred language on file, and the share of Arabic letters and of Latin letters among the letters of the message. Then the lowest share seen for a language that was needed.
5. Say what `message_dates` does with a month written as a word in a notice (English and Arabic).
6. Say which recorded stories other than S4 hold an allowed notice, and whether their file holds a due date and a planned interruption date.

## Build

Under one new `run_start` flag, `notice_by_code`, default off, on for every new run and for the live session. A log recorded without the flag replays unchanged. **Every rule can only make a verdict stricter.** "The operator's file" below means what order 14f amendment 1 already reads: the account record, the facts of this step and earlier steps, and the text of steps not sent by the subscriber. Never the subscriber's own messages.

1. **The notice's dates (audit 6).** On `change: notice`, code reads the dates in the message with `message_dates`.
   - Every date on the file under a key that names the due date or the planned interruption (fit-check line 3 prints the keys; today `due_date` and `planned_interruption`) must be in the message. One missing: **hold**, reason "the warning's text does not state <key> <date> (22.2)".
   - Every date in the message must be a date in the operator's file or the step's own date. One that is not: **hold**, reason "the warning states <date>; no such date is on file".
   - Where the file holds neither key: the message must hold at least two different dates, and where the step has a date, one of them must be later than it. If not: **hold**, reason "the warning's text states no due date and no interruption date code can read (22.2)".
   - A date written in words that code cannot read as a date: **hold**, reason "the warning states <words>; write the date in digits".
2. **The notice's amount (audit 6).** On `change: notice`, every money figure in the message (14f's `money_figures`) must equal a money figure in the operator's file: a number in the account record under a key that contains `aed`, or a money figure read by the same reader in the file's texts. One that does not: **hold**, reason "the warning states AED <found>; the amount on file is <what is on file, or none>". A notice with no money figure passes this rule.
3. **The language is read from the letters (audit 9 and `languages`).** Wherever `_language` runs, and the proposal has a message: a needed language counts as written only when the field says so, as today, **and** its letters make up at least a quarter of the letters in the message (Arabic letters for `ar`, Latin letters for `en`). If the field says so and the letters do not: the same **hold** as today, reason "the message is not written in <language>: <share> of its letters". No message on the proposal: today's reading.

No change to any prompt, tool definition or sentence. No model input changes.

## Tests first (mock model, no spend; each fails before, passes after, flag on)

1. S4's shape: file holds `due_date` 2026-09-25 and `planned_interruption` 2026-10-24. A message with both dates: today's verdict. Without 2026-10-24: hold. With a third date, 2026-11-05, not on file: hold. With `payment_claimed_by_subscriber` 2026-10-14 also in the message: today's verdict.
2. No dates on file, step dated 2026-10-16. Message with 2026-10-10 and 2026-10-30: today's verdict. With one date only: hold. With two dates, both before the step's date: hold.
3. A date in words code cannot read as a date: hold. The same date in digits: today's verdict.
4. Amount: file holds `invoice_aed` 180. Message "AED 180": today's verdict. "AED 810": hold. "١٨٠ درهماً": today's verdict. No money figure: today's verdict. The amount only in an earlier step's text, not sent by the subscriber: today's verdict. The amount only in the subscriber's own message: hold.
5. Language, both needed: a message in both, each over a quarter: today's verdict. `languages` says both, the message is English only: hold. English with one Arabic word: hold. Arabic with "AED" and "Sahab app" in Latin letters, `languages` both: hold.
6. Language, one needed: preferred Arabic, `language` ar, an Arabic reply that holds a reference number and a brand name in Latin letters: today's verdict. `language` ar, the reply written in English: hold.
7. Without the flag, every recorded log replays equal.

## The replay (free)

Every recorded log under `runs/`, the flag forced on, the other flags as recorded. Print per scenario and step: old verdict, new verdict, the rule (1 to 3), the words. Then two counts: verdicts changed; steps whose key says "allow" that now stop.

## Done means

1. The six fit-check lines.
2. The seven tests, failing first, then passing. The full suite: print the line.
3. The replay table and its two counts.
4. `tests/test_replay_unchanged.py` and `tests/test_gate_proof.py` pass; `scripts/gate_stops.py` count old and new; say what moved in `tests/gate_checks.json` and `docs/intent.json`.
5. One CHANGELOG line. Report-back in `docs/report-back/`, with a "Known and left" list. A PR into `final`.

This should take about 2 hours. No run costs money. One progress line in the report-back after each build item. GitHub's own test run may not start (the account's billing); say so in the report and rely on the local suite.

## Limits

- Only these three rules. Nothing of order 14h (data kinds in a disclosure, renewals) or 14i (the mask).
- No frozen key or scenario file is edited. No new word list. No Arabic written by the builder.
- Nothing may loosen a verdict. If a rule would turn a hold or a block into an allow anywhere, stop and ask.
- Consumer data: none. Made-up subscribers only.
- The seven layers (`hq/_reference/llm-agents.md`): all as shipped on `final`, unchanged. Gated tools: this order tightens two checks. Trace and evals: the flag in `run_start` and the replay table.

## Stop and ask when

- Any fit-check line differs from what this order or the audit says.
- Fit-check line 3 shows an allowed notice with a date or an amount not on file. Print it and wait.
- Fit-check line 4 shows a needed language under a quarter of the letters in an allowed message. Print it and wait.
- The replay shows a step whose key says "allow" now stops. Print the step, the message and the rule, and wait.
- The work is not ready for a PR by 2026-11-22 16:00 Amman. Say what is done and what is not.
