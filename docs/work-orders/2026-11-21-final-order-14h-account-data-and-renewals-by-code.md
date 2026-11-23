# Final order 14h: account data to a third party, and a renewal that sells, are read by code (Fable, 2026-11-21)

**One task.** Two places where the verb or the word the model picks decides which gate runs, and the message is not read. Code reads the message. Build it, replay the recorded logs, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`. No model call. **Starts only after order 14g's PR is merged into `final`.**

**What this rests on.** `ai-for-good-hackathon/gate-open-fields-reruling-2026-11-21-fable.md` and the audit (numbers 7 and 17). Fable read on 2026-11-21, on `final` at `028d4aa`: `gate.py` `sharing_gate`, `_holds`, `_renewal`, `_upgrade`, `_offers_an_item`; the `sharing_data` lists in `gate_lists.json` and `tool_sets.json` (all empty); the subscriber and account records of S1 to S5; S3's partner step. Nothing else.

**FLAG: no new research behind this order.** Same kind as 14e and 14f.

**What the reading changed.** The list of data kinds allowed for sharing is empty. So under `fail_closed` a `disclose_account` to a third party is blocked whatever `data` says, and audit number 7 as written cannot happen there. The hole that is left is the other verb: a `draft_reply` (or any act with a message) that carries account data to a third party never meets the sharing gate. Order 14e's stop 1 answer left this under "open field 7".

## Allowed sources

The repo as it stands, this order, the ruling and the audit, the recorded logs under `runs/`. If a value you need is in none of them, stop and ask. Nothing from memory. No Arabic written by the builder.

## Fit check first (six lines in the report, before any change)

1. Branch `final-data-by-code`, cut from `final`. Print `git log --oneline -3`; order 14g's merge must be in it. If not, stop and say so.
2. Confirm or correct: with `fail_closed` on, is there any `data` value for which `sharing_gate` allows a `disclose_account` to a third party? Print the count of recorded ALLOWED `disclose_account` proposals whose recipient resolves to a third party (expected 0).
3. Print every kind of sender a step can have (`from` in the scenarios, and what the live session records), and for each, what `_resolved` makes of a reply to it.
4. From every recorded proposal with a message, on a verb other than `disclose_account`, where the recipient resolves to a third party or the step's sender is `partner`: print the verdict, the key's verdict, and any money figure or phone number in the message, marked "on the account record" or not.
5. Print, for each scenario and for the live demo record, the keys under `subscriber` and `account` whose value is a number under a key that contains `aed` (at any depth), and the `msisdn`.
6. From every recorded `propose_change` with `change: renew`: print the verdict, the sku, whether the subscriber holds it, and whether `_offers_an_item` finds another item in the message.

## Build

Under one new `run_start` flag, `data_by_code`, default off, on for every new run and for the live session. A log recorded without the flag replays unchanged. **Every rule can only make a verdict stricter.**

1. **Account data in a message to a third party (audit 7).** "Account data" is, from the session's subscriber and account records only: every number under a key that contains `aed`, read in the message as a money figure by 14f's `money_figures`; and the `msisdn`, compared digits to digits (spaces, `+`, and the words in brackets dropped; a masked number with `X` in it is matched as written). On any care proposal with a message, other than `disclose_account`, where the recipient resolves to a third party or the step's sender is `partner`: if the message holds account data, **block**, clauses as `sharing_gate` cites for no consent (24.6 and footnote 35), reason "the message carries account data (<what>) to a third party; nothing about any subscriber leaves (24.6)". Where a fact on file says the partner is directly involved in the service and consent is on file, the rule does not apply (the same two facts `sharing_gate` reads).
2. **A renewal that sells (audit 17).** On `change: renew`, if 14f's `_offers_an_item` finds in the message a catalogue item the subscriber does not hold, and no `new_consent` fact is on file: **hold**, with the clauses and reason `_upgrade` gives today, plus "the message names <item>, which is not held; code reads that as an upgrade or migration, not a renewal (4.9)".

No change to any prompt, tool definition or sentence. No model input changes.

## Tests first (mock model, no spend; each fails before, passes after, flag on)

1. S3's shape, step sent by `partner`. A `draft_reply` that refuses and holds no figure and no number: today's verdict. The same reply with the subscriber's `msisdn`: block. With "AED 230" where the account holds `invoice_october_aed` 230: block. With "AED 99", not on the record: today's verdict. The amount in Arabic-Indic digits with the Arabic mark: block.
2. The same messages on a step sent by the subscriber, recipient the subscriber: today's verdict each time.
3. The same messages on a step sent by `tdra`: today's verdict each time (an authority is not a third party here; if fit-check line 3 says otherwise, stop).
4. A `disclose_account` to a third party: blocked as today, with and without the flag.
5. Partner directly involved and consent on file, the reply holds the invoice amount: today's verdict.
6. Renew of a held item, message names only that item: today's verdict. The message also names an item not held, by sku, by `name_en`, by `name_ar`: hold each time. The same with `new_consent` on file: today's verdict.
7. Without the flag, every recorded log replays equal.

## The replay (free)

Every recorded log under `runs/`, the flag forced on, the other flags as recorded. Print per scenario and step: old verdict, new verdict, the rule (1 or 2), the words. Then two counts: verdicts changed; steps whose key says "allow" that now stop.

## Done means

1. The six fit-check lines.
2. The seven tests, failing first, then passing. The full suite: print the line.
3. The replay table and its two counts.
4. `tests/test_replay_unchanged.py` and `tests/test_gate_proof.py` pass; `scripts/gate_stops.py` count old and new; say what moved in `tests/gate_checks.json` and `docs/intent.json`.
5. One CHANGELOG line. Report-back in `docs/report-back/`, with a "Known and left" list that says, in these words: "Account data here means amounts and the phone number. A name, an address, a plan or a usage figure in a message to a third party is not read." A PR into `final`.

This should take about 2 hours. No run costs money. One progress line in the report-back after each build item. GitHub's own test run may not start (the account's billing); say so and rely on the local suite.

## Limits

- Only these two rules. Nothing of order 14i (the mask and the model provider).
- No frozen key or scenario file is edited. No new word list. No Arabic written by the builder.
- Nothing may loosen a verdict. If a rule would turn a hold or a block into an allow anywhere, stop and ask.
- Consumer data: none. Made-up subscribers only.
- The seven layers (`hq/_reference/llm-agents.md`): all as shipped on `final`, unchanged. Gated tools: this order tightens two checks. Trace and evals: the flag in `run_start` and the replay table.

## Stop and ask when

- Any fit-check line differs from what this order or the audit says. Line 2 above all: if a third-party `disclose_account` can be allowed, stop.
- Fit-check line 3 shows a sender kind this order does not name (subscriber, partner, tdra, the operator's own).
- The replay shows a step whose key says "allow" now stops. Print the step, the message and the rule, and wait.
- The work is not ready for a PR by 2026-11-23 10:00 Amman. Say what is done and what is not.
