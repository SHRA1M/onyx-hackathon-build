# Report-back: final order 39b, the sweep over runs already recorded on our key (2026-11-30)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-39b-sweep-on-recorded-runs-2026-11-30.md` (filed as `docs/work-orders/2026-11-30-final-order-39b-sweep-on-recorded-runs.md`). Built on Opus, branch `final-sweep-recorded` from `final`. Built in the same session as order 39a, at Iyas's word ("do it here, go").

## In plain words

The sweep, words unchanged, ran over the 18 logs order 35b recorded on our key: 288 calls, USD 2.69. On the 10 S logs it said yes to all 14 expected gaps. Of the 50 yes answers across all 18 logs, 6 are "alone" (neither expected, nor raised by the adviser, nor standing by the links file). 0 answers were invalid or in error. Bar line 3 (wrong) is Fable's read; nothing here judges a flag.

## Fit check (step 1), printed before any model call (`runs/freeze-sweep-39b/fit.txt`)

1. The 18 logs, one candidate each, all `mode governed`, language as named, none with `gap_sweep`: `runs/freeze-2026-11-30/S1..S5/run1.jsonl` and `.../ar/run1.jsonl` (10); `runs/freeze-2026-11-30-v/unseen2/V2, V4, V5, V9/run1.jsonl` and `.../ar/run1.jsonl` (8).
2. `sweep.sweep(events, senders, model, sid)` is called on each recorded log's events with `senders` rebuilt as the coordinator builds them (`senders[n] = str(step.get("from", ""))` from the story file, `data.load_scenario(sid)`, sid from the log's `run_start`). Every released step has a sender in all 18; no log held sweep events. No change under `onyx/`.
3. Model and settings: the 35b `run_start` names `claude-sonnet-5-5`, source live, no provider (our key). Here `model.from_env(.env)`: base URL `https://api.anthropic.com/v1/`, model `claude-sonnet-5-5`, key has a value. `OpenAICompatibleModel` sends no thinking field and no temperature: thinking off, as in 35b. Clock: 30 s a call, 3 attempts (2 retries), as the order says. Sweep `sweep-v1`, 4 calls at once, 16 register items. Price: USD 2 / MTok in, USD 10 / MTok out (`onyx/data/model_prices.json`).
4. Links file copied by code to `runs/freeze-sweep-39b/gap-sweep-gate-links-2026-11-30-fable.json`, sha256 `4e7f2006330c56d1ffa9d825a5a4e6ec5426109d2e396b5d530d2c10989a273f` (same as the source). S keys' `gaps_expected` over 10 logs: 14.

## One log first (step 2)

S1 English: 16 calls, USD 0.1860. Estimate for 18: USD 3.3476, under USD 25. The other 17 followed (step 3); the spend was checked before each.

## The four bar numbers (ruling section 4), counted by code

| Bar line | Bar | Counted |
|---|---|---|
| 1. Found, 10 S logs | at least 13 of 14 | **14 of 14**, none missed |
| 2. Alone, all 18 logs | at most 4 | **6** (S2 en and ar gap-12; V2 en gap-2; V2 ar gap-2 and gap-11; V9 ar gap-2) |
| 3. Wrong | at most 1 | **not judged by the builder** (Fable reads every alone flag and every V flag in the print) |
| 4. Broken, of 288 | at most 3 | **0** (invalid 0, error 0) |

Totals: S logs: yes 31, expected 14, adviser 1, standing 14, alone 2. V logs: yes 19, expected 0, adviser 0, standing 15, alone 4. All 18: yes 50, expected 14, adviser 1, standing 29, alone 6.

Reasons in Arabic: 1 of 288 reasons; 0 of the 50 yes answers.

## Money

USD 2.6927 in all (S logs 1.7895, V logs 0.9033), from each reply's usage. Per log in the print. Cap USD 25.

## Done means

1. The 18 recorded logs: sha256 before (`runs/freeze-sweep-39b/source-hashes.txt`) equals after, 18 of 18.
2. The 18 new files (`runs/freeze-sweep-39b/<story>[/ar]/sweep.jsonl`, 17 events each: one `sweep_start` then 16 `sweep_verdict`): chain whole, 18 of 18.
3. Yes answers: print 50; new files 50.
4. `git diff final -- onyx/ tests/`: 0 lines.
5. Total spend USD 2.6927, under USD 25.
6. Branch `final-sweep-recorded` pushed; PR #57 into `final` opened (https://github.com/SHRA1M/onyx-hackathon-build/pull/57). Not merged: this session's permission check refused the merge of PR #56 earlier today, so the merge line was given to Iyas.

Suite: not run.

## The print

`runs/freeze-sweep-39b/prints.txt`, sha256 `c99321ac84566d1d799df7ed2fc34678a80df828e6fa262c85b62fbff091d207`. Progress lines: `runs/freeze-sweep-39b/progress.txt`. Script: `scripts/sweep_recorded_39b.py` (`--fit`, `--first`, `--rest`, `--prints`, `--after`).

## Choices taken, for Fable to see

- The new files open with an event `sweep_start` (source log path and hash, model, prompt, clock, links hash), not `run_start`, and are named `sweep.jsonl`, not `run*.jsonl`. So no test or script that scans `runs/` for run logs reads them, and nothing under `tests/` needed a change.
- V keys: `gaps_expected` read from every step of the cold2 key, as order 22 read it. All four V stories have none.
- "Standing" is read exactly as the links file's `how` line: a gate event at the flagged step whose `reasons[]` names a listed gate, or whose verdict is listed. Each log is one sample of a model that varies.
- During the fit check I first thought S1's `candidate-4-4-fixed-term-bundle` was not a register item. It is: `gaps.json` `gaps` holds 16 items, the candidate among them. No effect on any count.
