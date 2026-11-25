# Final order 26, interim: stopped at the first Sandbox chat (2026-11-25)

**INTERIM.** Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-26-reply-follows-the-message-language-2026-11-25.md`. Branch `final-reply-language`, cut from `origin/final` at `80023a2`. Built on Opus. Nothing committed or pushed yet.

## In plain words

The code is built and tested. The language of each typed message is read from its letters, and every line the customer sees follows it. The 11 tests pass and the full suite passes. The check chats did not run: the first Sandbox call was refused with **HTTP Error 403: Forbidden**. The order says to stop there, so I stopped.

## The stop

- Stop rule hit: "The first Sandbox chat fails."
- Exact error (from `runs/check-order26/check.log`, 21:25:36 UTC): `chat-S1-1-care: HTTPError: HTTP Error 403: Forbidden`. One attempt, 32.2 s. The search worked (the retriever was built and searched; no search error).
- Key used: the saved key in `C:\Users\SUPER\.config\onyx\sandbox-key.txt`. Its first line says it was made 16:19 UTC 2026-11-25, so it was about 5.1 hours old: under 12 hours. The script refused nothing on age, and no new key was made. Whether the 403 means the key expired early or something else: not known; not guessed.
- What the session did: it logged `turn_language` (en), then `model_unavailable`, opened a hand-over and showed "I could not answer this. A member of staff will take it." Chain whole. `turn_failed` 0.
- Log kept: `runs/check-order26/C1-S1-en.jsonl`, sha256 `33c025586e971bbcbf8504b0a58e8e1e9dc9e6bbe42e2c952b0ec437de30484c`. The script refuses to run while any log is in that folder (no chat twice).

## Open questions for hq

1. A fresh short-term key: may the next session make one in Iyas's Chrome (Bedrock, Frankfurt, API keys), replace the saved file, and run the eight chats? The order's D.2 allows a new key only when the saved one is 12 hours old; this one was 5.1 hours old and refused.
2. The failed C1 log: move it to `runs/_failed/check-order26/` (as earlier failed runs were), so the eight chats can run into an empty `runs/check-order26/`? Or keep it there and count it?

## Done means, so far

1. **Fit check, six answers.**
   1. `origin/final` is `80023a2`.
   2. Every language read after start, one line each. `live.py`: `_open` (the opening line, once at start: fixed, as ruled), `_sentence`, `_why`, `_step` (the text key), `_complaint` (the units): all read `self.lang` per call. `coordinator.py`: `_ask` (the step key and the language handed to the agent), `_release` (the step text key), the `no_act` sentence, the candidate row: all read `self.lang` per call; `start` writes the run-start `lang` once (fixed, kept as the start language by B.5). Agents: `system_v6(lang)` and `messages_v6(..., lang)` per call. `server.py`: `_snap` reads `s.lang` per snapshot; `_log_path` and `chat_started` use the start language once (the log name, unchanged by B.5). The pages do not pick labels from it. No value blocks a per-turn read; no change in `coordinator.py` was needed.
   3. E = **S3** (`preferred_language` English), A = **S2** (Arabic). S1, S4, D1: unknown. S5: Arabic.
   4. `gate.letter_shares` and `gate.LANGUAGE_SHARE` import into `onyx/live.py` as they are (it already imports `gate`).
   5. Order 24's two own-plan chats ran from `scripts/check_order24.py` (`own_plan`). It took fixed messages per language only, so a new script `scripts/check_order26.py` was made from it: a list of steps per chat, a start language, a subscriber, an adviser question at a set point, and the session calls for the sale.
   6. `terms.complaint_hits`: C5 hits `complain`, C6 hits `شكوى`. Both hit.
2. **Tests.** `tests/test_reply_language_26.py`: tests 1 to 11 (21 cases). Before the code: 20 failed, 1 passed (test 9's replay of an order 24 log, which already held). After: 21 passed. Full suite, one file per process (`runs/check-order26/suite.log`, 96 files, sha256 `1519f10cb264ca79f9cb01c391a477504e21fb1827bf41c488f552bac43022d5`): **2885 passed, 0 failed, 5 skipped, 10 xfailed.**
3. **Diff.** `git diff --stat origin/final` touches only `onyx/live.py`, `scripts/gate_lists.py` and the three 14f/14g/14h test files (the `check-order26` skip entry), plus the new test file and script. No line of `onyx/gate.py`, the agents, `onyx/tools.py`, `rules.json`, `live_text.json`, `page_text.json`, the pages, `coordinator.py` or `server.py`.
4. **Part D:** not run past the first message. The ten lines of D.6: none judged.
5. CHANGELOG line: written. Final report-back: not yet.
6. Commit, push, PR: not done.

## What was built (`onyx/live.py`)

- `live_settings()["reply_follows_message"] = True`, in `RULED_DIFFERENT`; written on run-start when on; a log without it replays with it off.
- `turn_language(typed, current)`: ruling 3 word for word (Arabic share at or above 0.25: Arabic; else any Latin letter: English; else kept).
- `say` reads it first, before the length check and the mask, and sets the session's and the coordinator's language.
- `ask_adviser` reads the staff question for that call only and puts the customer's language back in a `finally`, so also when the call fails.
- One `turn_language` event per read: language, Arabic share, Latin share, before, kept, call, the record's `preferred_language`. No text.
- Replay takes each turn's language from the recorded events in order, never from the masked text.
- The run-start `lang` and the log name are unchanged.

## Not run

`scripts/gate_stops.py` was not rerun (`onyx/gate.py` is unchanged). The eight chats and `--read` were not run on the Sandbox. The script's `--read` was dry-run on a mock model in a scratch folder only: lines 1, 2, 4, 5, 7, 10 met there; 3, 6, 9 not met because the mock writes English or nothing. That dry run is no evidence about the Sandbox.

Who answered each stop: none answered yet. Owner of the failure: Iyas.
