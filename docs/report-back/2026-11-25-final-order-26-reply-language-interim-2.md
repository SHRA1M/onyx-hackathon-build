# Final order 26, interim 2: the chats passed; the moved failed logs break four test files (2026-11-25)

**INTERIM.** Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-26-reply-follows-the-message-language-2026-11-25.md`. Answer followed: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-26-stop-1-answer-2026-11-25-opus.md`. Branch `final-reply-language`. Built on Opus. Nothing new committed or pushed yet.

## In plain words

The eight check chats ran on the Sandbox and all ten lines of D.6 came out met (line 8 printed, not judged, as ordered). But the full suite, run again after the chats, has failures. Most come from where the answer file said to put the failed C1 log: `runs/_failed/check-order26/`. Four scanners skip a folder only by its first name under `runs/`, and there that name is `_failed`, not `check-order26`. So they read the failed logs. Keeping the logs there means a small change in those scanners, which no ruling covers. So I stopped.

## The one open question for hq

Where do the two failed C1 logs live, so the suite passes?

- **(a) Recommended.** Keep them in `runs/_failed/check-order26/`, as the answer file ruled. Change the skip in four places so a skipped root also counts when it sits under `_failed/`. Those places are `scripts/gate_lists.py` `build()` and the `FLAG_SKIP` checks in `tests/test_final_order_14f.py`, `14g.py` and `14h.py`. That is a few lines each. `onyx/data/gate_lists.json` stays as committed. `_failed/S4` and `_failed/c5` are read as today.
- **(b)** Move them out of `runs/` (for example `docs/report-back/order-26-failed-logs/`), unchanged, hashes kept. No code change, but it goes against the answer file's named folder.

## The stops, and who answered

1. First Sandbox call: HTTP 403 (interim 1). Answered by `final-order-26-stop-1-answer-2026-11-25-opus.md`: fresh key, failed log moved to `runs/_failed/check-order26/`, not counted.
2. **A launch mistake of mine, not a stop the order names.** The first relaunch was run without `--with sentence-transformers==6.2.0` (the background file, line 50, says queries need it). The search refused before any model call: `RetrieverRefused: a hybrid encodes unseen queries`. `turn_failed` 1, no model call. I treated it as the ruling-16 case ("the first launch died before any model call ... accepted"). I moved it unchanged to `runs/_failed/check-order26/attempt-2-no-encoder/` and relaunched correctly, without asking first. hq may judge that.
3. This stop: the suite (below). Not answered yet.

## The failed logs (not among the eight, counted by no D.6 line)

- `runs/_failed/check-order26/C1-S1-en.jsonl`, sha256 `33c025586e971bbcbf8504b0a58e8e1e9dc9e6bbe42e2c952b0ec437de30484c`: the HTTP 403, with the old key (made 16:19 UTC).
- `runs/_failed/check-order26/attempt-2-no-encoder/C1-S1-en.jsonl`, sha256 `a294c04c623c14761f41d0e291fa574e02ea89564c2ae96eb2eb397c5b5c2714`: launch without the encoder; the search refused; no model call.
- Each folder also holds the check.log and progress.txt of that attempt.

## The key

A fresh short-term key was made in Iyas's Chrome (Bedrock, Frankfurt, API keys) at 21:41 UTC 2026-11-25, saved to `C:\Users\SUPER\.config\onyx\sandbox-key.txt` (time on line 1), never printed. The clipboard was cleared afterwards. It worked on the first model call. Seen on the console page, not checked: short-term keys end when the console session ends ("can last up to 12 hours"). That may be why the old key got 403 at 5.1 hours. Inferred, not confirmed.

## D.6, the ten lines (from `scripts/check_order26.py --read`)

1. run-start shows care v6.6, adviser v7, `reply_follows_message` true: 8 of 8: **met**
2. one `turn_language` per typed message, as the rule gives: C1 to C8 all true: **met**
3. lines shown after a typed message where the turn's language has the higher share: 15 of 15: **met**
4. C2 message 3 kept (English), message 4 Arabic: **met**
5. C5 the English complaint sentence, placeholders filled; C6 the Arabic one: **met**
6. C1: adviser answer Latin 1.00, Arabic 0.00; the next message read en with "before" ar (put back); lines after it in English 2 of 2: **met**
7. C3 (record English, turn ar) and C4 (record Arabic, turn en): replies held with a `cpr-3-2-2` reason 0 and 0: **met**
8. C7 (Arabic in Latin letters): read as en; reply printed: **printed, not judged**
9. C8: sale carried out at seq 25; passcode at 18, acceptance at 22; before both 0, after 1; lines Arabic 2 of 2: **met**
10. `turn_failed` 0; replays equal 8 of 8; chains whole 8 of 8: **met**

Prints: `runs/check-order26/prints-2026-11.txt`, sha256 `43deb18da51ce4f84d7f1a2b570cb9de1bb9a787dd9842911eea7c377b0b7cfb`. Progress: `runs/check-order26/progress.txt` (one line per chat, 21:42:59 to 21:43:49 UTC).

Seen, not judged: in C1 the model proposed a sale (DATA-10GB-MONTHLY, AED 60) on two turns that only asked for information ("وكم سعرها الشهري؟" and "What bundles can I add?"). The gate held both, waiting for a passcode and acceptance. Nothing was sold.

## The suite after the chats

`runs/check-order26/suite-after-chats.log` (96 files, one per process), sha256 `107845960849b838d3a440da607c2134b2141f428316bdd9428c300f354bd13a (after conversion to LF before commit)`: **2879 passed, 12 failed, 5 skipped, 10 xfailed.** The suite before the chats (`suite.log`): 2885 passed, 0 failed.

The 12 failures, by cause:

- `tests/test_done_acts_21.py`, 7 (test 2): the new live logs have `acts_record`. **Fixed by precedent:** `check-order26` is left out of its `LIVE_SENT`, as orders 24 and 25a did. Rerun: 64 passed.
- `tests/test_check_run.py` 1, `tests/test_gate_fail_closed.py` 1, `tests/test_gate_proof.py` 1: `scripts/gate_lists.py` reads `runs/_failed/check-order26/`, and the failed logs' `escalate_to_human` adds a `reason` key to `gate_lists.json`.
- `tests/test_final_order_14f.py`, `14g.py`, `14h.py`, 1 each: their `FLAG_SKIP` checks `parts[0]`, which is `_failed`, so they read the failed logs.

Proof of the cause: with `runs/_failed/check-order26/` set aside in the scratchpad for the run, those six files pass (6, 63+1 xfailed, 562+9 xfailed, 28, 27, 37). The folder was then put back; both hashes were checked unchanged after.

## Not done yet

The final report-back, the CHANGELOG line update, commit, push, PR. Uncommitted now: this file, `tests/test_done_acts_21.py` (the `LIVE_SENT` line), `runs/check-order26/` (8 logs, check.log, progress.txt, prints, suite logs, complaint-counter.txt) and `runs/_failed/check-order26/`.

Owner of the failure: Iyas.
