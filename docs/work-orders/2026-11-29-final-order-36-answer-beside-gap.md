# Final order 36: in the live app, a noted gap does not hide the adviser's answer (Fable, 2026-11-29)

**One task.** Add one switch, on in the live session only, then ask order 30's and order 31's questions again on our key. Print, write the report-back, stop. **No tag in this order.** Opus builds it, in a fresh session. Repo `D:\Projects\engineering\onyx-hackathon-build`, branch `final-answer-beside-gap`, cut from `origin/final` after PR #53 is merged.

**Read first:** `final-order-35b-read-ruling-2026-11-29-fable.md` in this folder, sections 5 and 6. Where it differs from this file, this file wins.

**Research behind this order: none, by the rule of 2026-11-26.** The cause is seen in the run's own logs (15 adviser replies with a `cite` and a `flag_gap`, each turned into INSUFFICIENT_EVIDENCE by `onyx/coordinator.py` line 887; none began with INSUFFICIENT_EVIDENCE). The re-ask in part C tests the fix.

Iyas's word, 2026-11-29: "1" (the fix before the tag).

## Fit check (print each; a line that comes out against this order is a stop)

1. `git fetch`; `git log origin/final --oneline -3`; PR #53's merge is in it. Print the commit.
2. `onyx/coordinator.py` `_abstains`: the `flag_gap` line is as quoted in the ruling. Print it.
3. Every place that calls `_abstains` or reads a step's `answer`, `gaps` or `searched`: list them. Say which belong to the live session and the staff page, and which to scenario runs, eval, replay and what-if.
4. How the staff page draws an adviser answer today: (a) an abstention with gaps; (b) proposals. Open `onyx/server.py` near line 644 and the page's code. Say in two lines what a `flag_gap` proposal would look like if it reached the page as a proposal today.
5. By script, over the 22 chat logs in `runs/freeze-2026-11-30-reask-30/` and `-reask-31/`: the count of adviser replies with at least one non-`flag_gap` proposal and at least one `flag_gap`, that ended in `abstain`. Expected 15. Print the list.
6. The key in the env file has a value (yes or no). `python scripts/rerecord_order35.py --estimate` for parts 1b and 1c.

## A. The switch

1. A new setting `answer_beside_gap`, **off by default everywhere**. It is on in `live.live_settings()` and nowhere else. It is written in `run_start`, so a replay reads it from the log. It joins `live.RULED_DIFFERENT`.
2. With it on: a reply that holds at least one proposal that is not `flag_gap` does not abstain because it also holds a `flag_gap`. The two other causes of an abstention stay as they are: the model puts INSUFFICIENT_EVIDENCE first or proposes nothing; or every verdict is `insufficient_evidence`.
3. A reply with only `flag_gap` proposals abstains as today, on or off.
4. Every proposal still goes to the gate as today. The gate's verdict on each is shown as today. A held cite is shown as held.
5. The flagged gap ids of such a reply are logged on the step and handed to the staff page beside the answer. The page shows the answer as it shows an answer today, and under it one plain line per gap: the gap's id and its `line` from `gaps.json` (for gap-2: "consent elicited by an AI (channel classification)"). The label of that line is one English string and one Arabic string, given below. A `flag_gap` is not drawn as if it were an answer.
6. With the switch off, nothing changes, byte for byte: logs, replay, eval.
7. `onyx/gate.py` and the other gate files are not touched. No prompt, tool, sentence, key, scenario or retrieval change.

**The label, copied by code, not retyped:**

//
en: Also noted by the adviser, a gap in the rules:
ar: ولاحظ المستشار أيضاً فجوة في القوانين:
//

The Arabic is Fable's, new, not yet read by Iyas. The report-back lists it for his eye-check.

## B. Tests (failing first, then passing)

1. Switch off: a reply with cite plus `flag_gap` abstains, as today.
2. Switch on: the same reply does not abstain; the cite's verdict and the gap id both reach the staff payload.
3. Switch on: a reply with only `flag_gap` abstains. A reply that begins with INSUFFICIENT_EVIDENCE abstains.
4. `live_settings()` has it on; a scenario run's `run_start` has it off; `RULED_DIFFERENT` names it.
5. `tests/test_replay_unchanged.py` and `tests/test_final_order_35.py` pass with no test edited: **every freeze log of order 35b replays equal on the new code.** This is the proof that parts 2 to 5 keep their figures.
6. The full suite: passed and failed counts, before and after.
7. `scripts/gate_stops.py`: 59 of 59, `onyx/gate.py unchanged: True`. `scripts/gate_lists.py --check`: True.

## C. The re-ask on our key

Only after B passes. One test call first (30 s, 2 retries); if it fails, stop and print the exact error.

1. Parts 1b and 1c of `scripts/rerecord_order35.py`, the same asks in the same order and the same split into chats, into two new folders: `runs/freeze-2026-11-30-reask-30-after-36/` and `runs/freeze-2026-11-30-reask-31-after-36/`. The order 35b folders are not touched. The smallest change to the script that allows the two folder names; say what it was.
2. **Cap USD 9 for this order.** Stop before a chat that would pass it. Part 1a is not asked again.
3. No chat is asked twice. A chat that dies on a model or network error before its first answer may be started once more; the dead log goes to `_died/` first.
4. This should take about 15 minutes of run. A progress line is written after every chat. **If nothing is printed for 5 minutes, stop and report the exact error.**
5. Free memory is printed before the run. Under 5,000 MB: tell Iyas in one line what to close and wait.

## Prints (in the report, in this order)

1. The fit-check lines.
2. Order 31's table again: one class per ask, English and Arabic, three columns each: after order 36, order 35b, the Sandbox.
3. Order 30: Q7 answered with 5 years and `cpr-3-9-consent-2fa`, of 3 per language. Q8 as it fell, not classed.
4. **Every answer that was withheld in 35b and is shown now, whole:** the ask, the answer sentence, the clause ids, the deadline field, the gate's verdict, the gap ids beside it. These are for Fable to read against the key. The builder judges none.
5. Every reply with cite plus `flag_gap` in the new logs: the count, and how each was shown.
6. Every figure that appears in a sentence only. Every gate hold.
7. Calls, tokens, cost. Chain and replay per chat.
8. The staff page: one screenshot of an answer with a gap line under it, in English and in Arabic, from a mock or recorded step. Arabic is shown, not judged.

## Done means

1. The fit-check lines.
2. Section B's seven results, with output.
3. The re-ask's prints. Chains whole and replays equal for every new chat.
4. `onyx/` diff: named files only (expected `coordinator.py`, `live.py`, `server.py`, the page file, the settings plumbing). `gate.py` unchanged.
5. One CHANGELOG line. One row added to the table of differences between a scenario run and the live app (35a's table): `answer_beside_gap`, live session only.
6. Report-back in `docs/report-back/`. A PR into `final`. **The merge and the tag wait for Fable's read.**

## What the report must say plainly

- Each cell is one chat: one sample of a model that varies.
- The scenario runs were not run again; their figures stand on the replay result of B.5.
- The re-ask was made on our key, thinking off; the Sandbox column with thinking on.
- No sentence says a count improved without naming both counts.
- What was not run.

## Limits

- One task. Nothing is tuned or asked a second time because of what a chat shows.
- No Arabic written by the builder; the one new Arabic label is copied from this file by code.
- No consumer data. Nothing about other teams.
- The documents, the site, the README, `eval/` and the old folders are not touched.
- **The seven layers:** versioned prompt: shipped, unchanged. Grounding: shipped, unchanged. Gated tools: shipped, unchanged (`gate.py` untouched; every proposal still gated). The asker's identity: shipped, unchanged. Injection defence and masking: shipped, unchanged. Cost cap and router: shipped; this order's own cap is USD 9. Trace and evals: shipped; the new setting is written in `run_start`, and the re-ask is this order's eval.

## Stop and ask when

- A fit-check line comes out against this order; fit 5 gives a count other than 15.
- A freeze log does not replay equal with the switch off (B.5 fails). Change nothing more; report.
- The change needs a file under the gate files, or a prompt or tool change.
- The staff page cannot show the gap line without a larger rework of the page.
- The estimate or the spend passes USD 9. A chat died twice.
- A figure looks wrong on a real log: print what the script gave and what you think is right. Change nothing.
- The session's context passes 200k: wrap; the rest goes in a fresh session.
- Anything not ruled here.

## What the best engineer here would refuse

To change how a recorded scenario run is decided the day before the freeze, or to call the fix proven by tests alone, without asking the real model again.
