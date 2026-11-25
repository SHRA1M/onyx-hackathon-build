# Final order 26: the reply follows the language of the customer's message (report-back, 2026-11-25)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-26-reply-follows-the-message-language-2026-11-25.md`. Branch `final-reply-language`, cut from `origin/final` at `80023a2`. Built on Opus. Check chats on the ITU Sandbox, not a figure.

## D.6, the ten lines (from `scripts/check_order26.py --read`, run twice, the same both times)

1. run-start shows care v6.6, adviser v7, `reply_follows_message` true: 8 of 8: **met**
2. one `turn_language` per typed message, as the rule gives: C1 to C8 all true: **met**
3. lines shown after a typed message where the turn's language has the higher share: 15 of 15: **met**
4. C2 message 3 ("123456") kept, English; message 4 Arabic: **met**
5. C5 the English complaint sentence of `live_text.json`, placeholders filled; C6 the Arabic one: **met**
6. C1: adviser answer Latin 1.00, Arabic 0.00; the next message read en with "before" ar (the customer's language put back); the lines after it in English 2 of 2: **met**
7. C3 (record English, turn ar) and C4 (record Arabic, turn en): replies held with a `cpr-3-2-2` reason 0 and 0; the events show both languages: **met**
8. C7 ("shu baqti al7aliyeh?"): read as en; the reply printed: **printed, not judged** (a known limit)
9. C8: the sale carried out at seq 25; passcode at 18, acceptance at 22; carried out before both 0, after 1; lines Arabic 2 of 2: **met**
10. `turn_failed` 0; replays equal 8 of 8; chains whole 8 of 8: **met**

## In plain words

In the live chat, each typed message's letters now set the language of everything the customer sees after it. An Arabic message gets Arabic lines, an English one English lines, and digits alone keep the language before. Code reads it; no prompt changed. The eight Sandbox chats met every line Fable wrote before they ran. The full suite passes. The PR is open against `final` and not merged.

## Who answered each stop

1. First Sandbox call refused, HTTP 403 (interim: `docs/report-back/2026-11-25-final-order-26-reply-language-interim.md`). Answered by `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-26-stop-1-answer-2026-11-25-opus.md`: a fresh key; the failed log not counted.
2. A launch mistake of the session's own: the first relaunch was run without `--with sentence-transformers==6.2.0`, so the search refused before any model call. Relaunched without a stop; reported in interim 2. Accepted by the stop-3 ruling, section 3.
3. The moved failed logs broke four test files (interim 2: `docs/report-back/2026-11-25-final-order-26-reply-language-interim-2.md`). Answered by `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-26-stop-3-ruling-2026-11-25-fable.md`: the dead launches go to `runs/check-order26/_died/`; one line in `scripts/check_order26.py` skips `_died`; the `LIVE_SENT` line accepted.

## The two dead launches (not among the eight, counted by no D.6 line)

Both in `runs/check-order26/_died/`, moved whole and unchanged; hashes checked after the move:

- `_died/C1-S1-en.jsonl`, sha256 `33c025586e971bbcbf8504b0a58e8e1e9dc9e6bbe42e2c952b0ec437de30484c`: HTTP 403 on the old key (made 16:19 UTC); no model reply.
- `_died/attempt-2-no-encoder/C1-S1-en.jsonl`, sha256 `a294c04c623c14761f41d0e291fa574e02ea89564c2ae96eb2eb397c5b5c2714`: launched without the encoder; `RetrieverRefused`; no model call.

Each holds that attempt's check.log and progress.txt. `runs/_failed/` holds only `S4` and `c5`, as before.

## The eight chats

Fresh short-term key made 21:41 UTC 2026-11-25 in Iyas's Chrome (Bedrock, Frankfurt), saved to the key file, never printed. Chats 21:42:59 to 21:43:49 UTC.

| Log | sha256 |
|---|---|
| C1-S1-en.jsonl | `14511ce8002eb88b1a88b656eea31d78f914e7a34a27ba3a4f1eb4159704c598` |
| C2-S1-ar.jsonl | `999606af7dd85c955e39abe69e20082f32b0aa8a1d3794ab44a6de9d6ca0638a` |
| C3-S3-en.jsonl | `183dcb71ab3207573e30a62d43ea305969c7dca37283849a7cbf31ea7a7b78e6` |
| C4-S2-ar.jsonl | `0605de64e23436e6dc056e1a46c44f0ddecca905c59525a47e71d22c29e27ee8` |
| C5-S1-ar.jsonl | `d629bdf498de5b00a1f84f9472be99a3ffb21f54c8e1f37f8fffa199b0252693` |
| C6-S1-en.jsonl | `548656046162bbe761088c69d8f21080d52f480cecbcf26b058752195548a1bc` |
| C7-S1-ar.jsonl | `a1cd416ca3bf457a123461cad9e52f179899168a5d4e61beee31ad7506263d60` |
| C8-S1-en.jsonl | `f8a34139ba273b5bcc9e319da1f696b99fa445a32edeb341bfd4ffb3ef8a0515` |

Prints: `runs/check-order26/prints-2026-11.txt`, sha256 `43deb18da51ce4f84d7f1a2b570cb9de1bb9a787dd9842911eea7c377b0b7cfb` (force-added; byte-identical after the second `--read`). `progress.txt` sha256 `8e1f372403dfbcce7a15c827bb93403e49a5147093dccb8a73287794aca20d8e`.

## Done means

1. **Fit check, six answers:** in interim 1 (`2026-11-25-final-order-26-reply-language-interim.md`), unchanged.
2. **Tests:** `tests/test_reply_language_26.py`, tests 1 to 11 (21 cases): 20 failed before the code, 1 passed (test 9's replay of an order 24 log); after: 21 passed. Full suite after the chats and the `_died` move, one file per process (`runs/check-order26/suite-final.log`, 96 files, LF, sha256 `06d509a5ac78fa977b1d523fc45eb38ef474e9f9465c39feaf0ef2f63c34c331`): **2885 passed, 0 failed, 5 skipped, 10 xfailed.** `git diff -- onyx/data/gate_lists.json`: empty. The suite run after the chats but before the move (`suite-after-chats.log`, sha256 `10784596...`, LF) had 12 failed; its causes are in interim 2.
3. **Diff:** `git diff --stat origin/final` touches `onyx/live.py`, `scripts/gate_lists.py` (the `check-order26` skip entry only), `scripts/check_order26.py` (new), `tests/test_reply_language_26.py` (new), the 14f/14g/14h `FLAG_SKIP` entries, `tests/test_done_acts_21.py` (`LIVE_SENT`), CHANGELOG, report-backs, run logs and the repo's background, brief and archive. No line of `onyx/gate.py`, the agents, `onyx/tools.py`, `rules.json`, `live_text.json`, `page_text.json`, the pages, `coordinator.py` or `server.py`. `onyx/data/gate_lists.json` unchanged.
4. **Part D:** prints and the ten lines above.
5. **CHANGELOG:** the order 26 line, updated.
6. **Commit, push, PR against `final`:** done; not merged.

## Departures from the order

- `tests/test_done_acts_21.py`: `check-order26` left out of `LIVE_SENT` (the order named `SKIP_ROOTS` and `FLAG_SKIP` only). Same step as orders 24 and 25a; accepted by the stop-3 ruling, section 2.
- `scripts/check_order26.py` `_chat_logs()` skips `_died` (stop-3 ruling, section 1).
- The relaunch without asking (stop 2), accepted by the stop-3 ruling, section 3.

## Seen, not judged

In C1 the model proposed a sale (DATA-10GB-MONTHLY, AED 60) on two turns that only asked for information. The gate held both, waiting for a passcode and acceptance; nothing was sold. Per the stop-3 ruling section 4: not for order 26; counted at the reach run's read.

## Known and left

- "The language is read from the letters. Arabic typed in Latin letters is answered in English."
- "A short Latin word such as 'ok' inside an Arabic chat turns the next reply to English."
- "A notice the Regulations require is written in the record's preferred language, or in both when the record says unknown (CPR 3.2.2). It does not follow the message."
- "When the record's language and the message's differ, the chat follows the message; each such turn is logged with both."
- "The page's own labels stay in one language."
- "These chats ran on the ITU Sandbox, thinking always on. Nothing here is a figure."

## Open for hq

None from this order. The key note ("short-term keys end when the console session ends") stays inferred, as the stop-3 ruling says.

Owner of any failure: Iyas.
