# Final order 14j: a notice follows the subscriber's language, not the run's (prompt v6.3) (Fable, 2026-11-21)

**One task.** Care's prompt gains one sentence, as a new version v6.3, so a notice is written in the language the gate checks for. Build it, test it with a mock, run S4 twice with the real model as the prompt's check, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, branch cut from `final` at `5541bd5` or later. **This order spends money: cap USD 1.00.**

**What this rests on.** `test-coverage-audit-14e-14i-2026-11-21-fable.md` finding 1; order 14g's report-back, section "Stop 1 answer, section 3"; `final-order-14g-stop-1-answer-2026-11-21-fable.md` section 1. Fable read on 2026-11-21, on `final` at `5541bd5`: `onyx/agents/base.py` `system_v6` and the version names (lines 52 to 58); `onyx/agents/care.py` lines 57 to 79; `onyx/gate.py` `_languages_needed` and `_language`; `rules.json` `cpr-3-2-2`; the demo subscribers' `preferred_language`. Nothing was run.

**FLAG: no new research behind this order.** It is a fix to our own two sentences. The clause on file (CPR 3.2.2) says a notice is written "in the Arabic language or in the English Language as preferred by the Consumer". Both languages where the preference is unknown is our earlier reading, already in the gate; it is not re-argued here.

## The fault

Every agent's prompt says: "Write every message in the language of this run". Care's v6.1 says: "When the preferred language is unknown, issue a notice in Arabic and English (languages: both)." The model obeys the first in the text and the second in the field. Since order 14g the gate reads the letters, so the notice is held. Six recorded S4 notices show it, all from English runs. The same clash waits for a subscriber whose preferred language is not the run's.

## The change

A new care prompt version, `v6.3`: v6.2 word for word, plus this one sentence, added after v6.2's line. v6, v6.1 and v6.2 stay as they are.

"A notice (change: notice) does not follow the language of this run: write its message in the subscriber's preferred language when the facts give one; when the preferred language is unknown, write the whole notice twice in message, first in Arabic and then in English, with the same dates and amounts, in digits, in both, and set languages to both."

Wherever the code treats v6.2 in a special way (the `asks_for_person` field, the list of care prompts a log can be replayed on, any other test for the name), v6.3 is treated the same. v6.3 becomes care's prompt for every new run and for the live session. The base sentence in `system_v6` is not edited.

## Allowed sources

The repo as it stands, this order, the files named above, the recorded logs under `runs/`. If a value is in none of them, stop and ask. No Arabic written by the builder.

## Fit check first (four lines, before any change)

1. `git log --oneline -3` on the new branch; `5541bd5` must be in it.
2. Every place the name v6.2 is used: code, scripts, tests, the live app's start-up, and the built scripts of orders 15 and 16 if they exist. One line each, and what it will say after.
3. The words the model is given today for `language` and `languages` on `propose_change`, as written. If either says something that argues with the new sentence, stop.
4. From the recorded S4 logs on v6.1 or later: for each notice, the run's language, the letters' shares, and the verdict under `notice_by_code`. (14g's report has six; print the full count.)

## Build

1. `PROMPT_V6_3 = "v6.3"`, the sentence as `V6_3_LINE`, added to care's lines when the prompt is v6.3.
2. v6.3 wherever v6.2 is special (fit-check line 2).
3. v6.3 is the default care prompt for new scenario runs and the live session. The scripts of orders 15, 16 and the typed-chat runner name v6.3. A recorded log replays on the version in its own `run_start`.
4. `tests/test_prompt_v6_3.py`, as the standing rule asks.

No change to the gate, to any tool definition, to any sentence in `live_text.json`, or to any other agent's prompt.

## Tests first (mock model, no spend)

1. Care's system prompt on v6.3 equals v6.2's plus the one sentence, byte for byte. v6.2's own prompt is unchanged.
2. `asks_for_person` works on v6.3 as on v6.2.
3. A new live session and a new scenario run write `v6.3` in `run_start`.
4. Every recorded log replays equal (`tests/test_replay_unchanged.py`).
5. With a scripted reply: on S4's shape (preferred language unknown), a notice whose message is Arabic then English with 2026-09-25 and 180 in both gets today's verdict for a notice in both languages; the same notice English-only is held by the letters. This shows the sentence asks for what the gate checks.

Full suite: print the line.

## The paid check (the prompt's eval run; not a figure)

Only after the tests pass.

1. **One call first:** the first step of S4, English run. If the call fails, stop and print the exact error. Timeout 30 seconds, 2 retries.
2. Then S4 whole, governed, once in English and once in Arabic, care on v6.3, every flag as a new run sets it. Log folder `runs/check-order14j/`. After each step, one progress line in `runs/check-order14j/progress.txt`, flushed.
3. Print for every notice: the run's language, the message, the letters' shares, each date and amount read from it, the verdict and every reason. Then for every other S4 step: the verdict, and the verdict of the newest recorded S4 run on v6.2 beside it.

**One round only.** Whatever the two runs show, nothing is changed after them in this order. If a notice is still held, the report says so first, with the message, and Fable rules.

This should take about 1 hour to build and 10 minutes to run. If `progress.txt` has not grown for 5 minutes, stop the run and report the last line and the error.

**How it is named everywhere:** "prompt check for v6.3, S4, 2026-11-2x". It is not the re-record and never shown as a result. S4 is a story we built against; order 15 still runs it once for the figures.

## Done means

1. The four fit-check lines.
2. The five tests, failing first where they can, then passing. The full suite line.
3. The paid check's printout and its spend.
4. One CHANGELOG line. Report-back in `docs/report-back/`, with a "Known and left" list that says, in these words: "A notice in both languages is one message holding both texts. The single `language` field still names the run's language." and "Only S4 was run on v6.3 before the paid sets. What v6.3 does on other stories is first seen in orders 17, 16 and 15." A PR into `final`.

## Limits

- Only this sentence and the version. If the paid check suggests a second wording, that is a new order, never a second try here.
- No frozen key or scenario file is edited. No Arabic written by the builder.
- Consumer data: none.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt: v6.3 shipped by this order, with its test file and its eval run. Grounding, gated tools, identity, injection defence and masking, cost cap and router, trace and evals: as shipped on `final`, unchanged.
- Owner of any failure: Iyas.

## Stop and ask when

- Any fit-check line differs from what this order says, line 3 above all.
- A recorded log does not replay equal.
- Spend reaches USD 0.90.
- The work is not ready for a PR by 2026-11-23 10:00 Amman. Say what is done and what is not.
