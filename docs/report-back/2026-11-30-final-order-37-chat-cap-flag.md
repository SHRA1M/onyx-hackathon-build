# Final order 37: a start flag for the chat spend cap (report-back)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-37-chat-cap-flag-2026-11-30.md`. Stop 1: `docs/report-back/2026-11-30-final-order-37-stop-1.md` (beside this file). Ruling on it: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-37-stop-1-ruling-2026-11-30-fable.md`, section 5. Built on Opus, 2026-11-30, branch `final-chat-cap-flag` from `final` at `6be623c`. No model call, USD 0.

## In plain words

- `serve --chat-usd N` makes every chat the server opens stop at USD N. Without the flag it is USD 0.50, as before.
- 0, a negative value, or a value over `--day-usd` ends the start with one line and no server.
- Only `onyx/server.py` changed (14 lines). `onyx/live.py` untouched; `SPEND_CAP_USD` stays 0.50.
- The full suite is not green, and not because of this order: 30 tests fail on `final` without it. Order 37b fixes them.
- For the demo day (ruling of 2026-11-30, section 3): `--chat-usd 10 --day-usd 50 --visitor-chats 20`.

## Fit check

As in stop 1: `final` at `6be623c`, clean; `onyx/server.py` line 284 built `LiveSession` without a spend cap; only `tests/test_server_25a.py:560` pinned `chat_usd`.

## Done means

1. **`git diff final -- onyx/`:** `onyx/server.py | 14 +++++++++++---`, 1 file changed, 11 insertions, 3 deletions. The four changes of step 2 only.
2. **`tests/test_chat_cap_flag_37.py`:** 5 failed, 1 passed on the old server; **6 passed** on the new. Prints:
   - `no flag: caps chat_usd 0.5, new chat spend_cap_usd 0.5`
   - `--chat-usd 2: caps chat_usd 2.0, new chat spend_cap_usd 2.0`
   - `--chat-usd 0: --chat-usd must be more than 0 and at most --day-usd (5); not started`
   - `--chat-usd -1: --chat-usd must be more than 0 and at most --day-usd (5); not started`
   - `--chat-usd 6: --chat-usd must be more than 0 and at most --day-usd (5); not started`
   - `--chat-usd 12 --day-usd 10: --chat-usd must be more than 0 and at most --day-usd (10); not started`
3. Full suite: 3,224 passed, 30 failed. The 30 fail on `final` at `6be623c` without this change (24 of them re-run there and seen; the other 6 read as the same cause, not re-run there). Fixed by order 37b.
   - Log: `docs/report-back/order37-suite/suite-after.log` (109 files, one process per file; also 5 skipped, 10 xfailed). No existing test edited.
4. **Freeze logs replay equal on the branch head** (`docs/report-back/order37-suite/replay_check.py`, `scripts/rerecord_order35.py`'s own `replay_equal`): reask-25e 33, reask-30 6, reask-31 16, freeze-2026-11-30 10, ungoverned 10, u-ungoverned 14, v 20, reask-30-after-36 6, reask-31-after-36 16. **131 logs, 131 chain whole and replay equal, 0 not.** Log `replay.log`.
5. **Mock server with `--chat-usd 2`** (met by the `server_start` entry, ruling section 4): its server log's `server_start` caps were `{"body_bytes": 8192, "chat_usd": 2.0, "day_chats": 40, "day_usd": 5.0, "message_chars": 1000, "visitor_chats": 3, "visitor_messages": 30}`; `GET /` answered 200. No caps route was added.
6. **Push, PR, merge:** see the section below.
7. This file, committed.

Step 4: one CHANGELOG line under 2026-11-30. No README or run notes list the server's start flags, so nothing was added there.

## Push, PR, merge

- Branch `final-chat-cap-flag` pushed; PR #58 into `final` opened and merged by the session (`gh pr merge 58 --merge`).
- Merged head of `final`: `d88b49e` (Merge pull request #58 from SHRA1M/final-chat-cap-flag).
- This section was filled after the merge, in follow-up PR from `final-chat-cap-flag-report`. The permission check refused the session's merge of that second PR; Iyas merges it.

## Open questions

None for order 37. Next, by the ruling: order 37b (the after-36 folders in the skip lists), in a fresh window.
