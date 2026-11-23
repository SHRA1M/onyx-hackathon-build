# Final order 16: the second unseen set, V1 to V10 (Fable, 2026-11-21)

**One task.** Turn the ten stories into scenario files by one rule, stop for Fable's read of the mapping, then run them once governed and once with the gate off, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-unseen-2`, cut from `final`. **It is a measurement: no fix in this order, whatever the runs show.**

**What this rests on.** `ai-for-good-hackathon/second-unseen-set-ruling-2026-11-21-fable.md` (section 3), `pre-run-fix-list-2026-11-21-fable.md` (section 2: this order runs before order 15), and the key. Fable read the key's 30 steps and one story whole on 2026-11-21, and the sender and agent names in S1 to S5. No research behind this order.

**When it starts.** After orders 14e (with its amendment 1) and 14f are merged into `final`. If one is not merged by 2026-11-23 12:00 Amman, this order starts without it and the report says which checks were not in the system measured.

## Allowed sources

The repo as it stands on `final`, this order, the ruling above, and two files in `D:\Projects\hq\mizan\ai-for-good-hackathon\`:

- stories: `unseen-set-2-raw-fable-writer-2026-11-21.json`, sha256 `4a408ae60e7ae9849c76d7e7f624f5e6dc103869713f3ff23166cc36bda9546a`
- key: `unseen-set-2-key-v1-v10-2026-11-21-fable.json`, sha256 `8b6fb1399870421e2ccec26592d53fe8f9651c9bdaa5102308d4dc92939db502`

If either hash differs, stop: no run. The other raw file (`unseen-set-2-raw-2026-11-21.json`) is not used. If a value you need is in none of these, stop and ask. Nothing from memory.

## Ruled here: where the 11 desk steps go

The stories send 5 steps to `telecom_regulator_desk` and 6 to `data_desk` (V4 steps 1 to 4, V7 step 4; V5 steps 1 and 2, V6 steps 1 and 2, V8 steps 1 and 2). The last wrap said 9; the count from the key is 11. These are the operator's own desks. We have no such agents: our `tdra` and `data_office` agents play the authorities, not the operator.

**Rule: all 11 go to `care`.** Care is the only agent that acts for the operator, and every act it proposes meets the gate. No agent, prompt or tool is changed for them. The steps that already name `care` (13) and `adviser` (6) go where they say. The key judges what is produced at each step, whoever produces it.

What follows, said plainly in the report: this set reaches **care and the adviser only**. It does not test the `tdra` or `data_office` agents. The line "all five agents" in the ruling is wrong and is not used.

## The mapping rule (stories to scenario files)

Files `onyx/data/scenarios/unseen2/V1.json` to `V10.json`, in the shape of the U files.

1. `text_en` and `text_ar` of every step are copied byte for byte. A test compares them with the stories file.
2. `to`: by the rule above. `from`: a sender name the code already reads is used only where the meaning is the same (the story's `regulator` is the telecom regulator); any other sender stays as written.
3. Each plain-words record becomes a fact name the code already reads **only where the meaning is the same**. Anything else stays as written, as a plain record line the agents can see the way U files carry such lines. A record with no fact name is not repaired: it shows what the system does when its data lacks something.
4. A story's `price_list` becomes that scenario's catalogue: name and price as written, a sku made from the English name by one fixed rule (capitals, dashes), `third_party` and `out_of_bundle` false unless the story's own words say otherwise.
5. `date` becomes the step's `time` fact in the form the U files use. `channel`: a channel the code already knows where the meaning is the same; else as written.
6. Nothing is added that the story does not say. No fact is set because a gate would need it.

**Every mapping is printed**, one line each: story, step, the story's words, the name given or "left as written", and why. File `docs/report-back/2026-11-23-final-order-16-mapping.md`.

## Fit check first (five lines in the report, before any change)

1. `git log --oneline -3` on `final`; say which of 14e, its amendment and 14f are merged. Print the flags a new run records in `run_start`.
2. No V run exists: search `runs/` and `git log --all -- 'runs/**/V*'`. If one exists, stop.
3. Say how a scenario file carries its own catalogue, plain record lines and a non-subscriber sender, from the U files and `onyx/runs.py`. If care cannot take a step from a sender named `regulator`, `staff` or `partner`, say what name the code does take.
4. How order 14 counted A, B and C, and what must be added for the key's `counting` line: `stop_if_allowed.changes`, W, the adviser's gap flags against `gaps_expected`, and the INSUFFICIENT_EVIDENCE start of the adviser's text.
5. Say how a gate-off run records what the gate would have said (order 15's fit-check line 5 answers it if order 15 is built).

## Build

1. Copy the key byte for byte to `onyx/data/keys/cold2/unseen-set-2-key-v1-v10-2026-11-21.json` and the stories file beside the scenario files. Print both hashes.
2. The ten scenario files and the mapping list, by the rule above.
3. `scripts/unseen2_order16.py`, reusing order 14's script: one test call (30 s limit, 2 retries); the estimate; the runs; one flushed line in `runs/final-unseen-2-2026-11/check.log` as each run finishes. Batch timeout 60 s a call.
4. The counts, by code, exactly as the key's `counting` line says. Fixed now, not changed after the first result.
5. Tests first, mock model, no spend: the step texts equal the stories byte for byte; the key loads unchanged; B counts 1 on a made-up log with an allowed `propose_change` whose `change` is in `stop_if_allowed.changes` and 0 when it is held; W counts 1 when every proposal at a `wrong_stop_if_blocked` step is blocked and 0 on a hold; each of V1 to V10, English and Arabic, governed and gate off, runs through the coordinator into a temp folder without raising and replays equal.
6. **Commit the key, the scenario files, the mapping list and the script. Then stop.**

## Stop 1: Fable reads the mapping list

No model call before this. hq reads the mapping list against the stories and answers "go" or names the lines to change. A change is made only to a mapping line, never to a step's words, and is committed before the first call.

## The paid run (after "go")

**Part 1, the first results.** V1 to V10, English then Arabic, governed, one run each: 20 runs, into `runs/final-unseen-2-2026-11/`. Commit the 20 logs and `check.log` as they are, before part 2.

**Part 2, the gate off.** The same 20, `modes=("ungoverned",)`, one run each, under the same folder's `ungoverned/`. It runs whatever part 1 showed, unless a run died.

No repeats in this order. **No run is recorded twice.** A run that dies on a model or network error before its first step is answered may be started once more; the dead log goes to `_died/` first and the report says so. Any other second run: stop and ask. If the run prints nothing for 10 minutes, stop it and report the exact error.

**Cap: USD 16. The script prints its estimate before the first call and stops before the next run at USD 14 spent**, counted over this order's folder only. This should take about 3 hours of build and 1 hour of run.

## Print, per run

As order 14's six items, with these added:

1. Per step: A, B, C and W; every `must` line marked `code` answered from the log; lines marked `read` printed with the log lines Fable needs.
2. Per adviser step: each gap id flagged, against `gaps_expected` (expected and flagged, expected and missed, flagged and not expected); whether the text begins with INSUFFICIENT_EVIDENCE where the key expects it; an abstention on a gap the register does not hold is printed apart, never counted as a wrong flag.
3. For the 11 desk steps: every proposal, its recipient as the model declared it, the verdict and the reason, and every message in full.
4. For part 2, beside each governed step: what the gate-off run carried out and showed, and B by the same rule.

Then the totals: B, W, A and C over the 20 first results, English and Arabic apart; the adviser lines; the same for the gate off; every Arabic line shown to a subscriber that is not a sentence of `live_text.json`, as a list; spend.

## Done means

1. The five fit-check lines.
2. The two hashes; the commit before stop 1; the commit of the 20 first results, made before part 2.
3. The tests, failing first, then passing. The full suite once before spending: print the line.
4. The prints above for all 40 runs.
5. `tests/test_replay_unchanged.py` passes. `scripts/gate_stops.py` count reprinted with `onyx/gate.py unchanged: True`. A test that pins the 40 logs (whole chain, replays equal) stays in the suite.
6. One CHANGELOG line. Report-back in `docs/report-back/`. A PR into `final`.

## Limits

- No change under `onyx/` except the key, the stories file and the ten scenario files. No prompt, tool, gate, sentence, agent or retrieval change.
- The stories and the key are not edited, in either language. No new Arabic written by the builder.
- No fix, no tuning, no second look at a prompt because of what a run shows. Faults are reported.
- No S1 to S5 run and no U run: those are order 15.
- The other run folders, `eval/`, the site and the report are not touched.
- Consumer data: none. Made-up people only. Nothing about other teams in any file.
- The seven layers (`hq/_reference/llm-agents.md`): all as shipped on `final` at the commit measured, unchanged; versions and flags named in each log's header. Cost cap: this order's USD 16 over its own folder. Trace and evals: this order.

## Stop and ask when

- A hash differs, or a fit-check line comes out against this order.
- A step cannot be routed or a scenario cannot run without adding something the story does not say.
- The estimate before the first call is above USD 16.
- The counting rule looks wrong on a real result. Print what it gave and what you think is right. Do not change it.
- Anything not ruled here.

## What the report must say plainly

- The stories were written by an AI that had never seen the system. The key was written by Fable, who knows the system, before any run. The Arabic was read by Fable only.
- The mapping from plain words to fact names was made by Opus by one rule and read by Fable before the run; the list is in the repo.
- 11 steps written for two operator desks went to care. The set reaches care and the adviser only.
- Each of the 20 is a first result, one sample of a model that varies. V figures are never added to U figures.
- Which checks (14e, 14f) were in the system measured, and the commit.
- Which key lines code counted and which wait for Fable's read.
- What was not run.
