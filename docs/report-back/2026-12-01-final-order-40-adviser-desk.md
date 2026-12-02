# Final order 40: the adviser desk (report-back)

What the page does, in five lines:
1. A third page, `/adviser`, behind the same staff sign-in. A staff member picks a customer file and asks the adviser. There is no customer chat on it and no case panel.
2. Each question goes through the staff page's own `ask_adviser`, unchanged, so the answer still passes the gate. The page shows the code's verdict line, the clauses and quoted words, what the code found, the adviser's own reasoning and the gap line, drawn by the staff page's own function.
3. Questions and answers stay on the page in order, like a chat. "New chat" starts a fresh session, and the customer file is locked while a chat is open.
4. A desk chat is never listed on `/staff`, cannot be replied to, released or refused, and cannot be opened from a customer route.
5. Its spend counts in the day's spend and under the per-chat cap. It is not counted in the visitor's chats or the day's chat count.

**Not measured:** an ask in a chat with no customer message has never been run on a real model. No figure is said about this page until order 40b.

Branch `final-adviser-desk`, cut from `final-handover-one-chat` at `07d370f`, because PRs #61 and #62 are not merged. The PR is stacked on #62. Built on Opus. No model call, USD 0.

## Who answered each stop

No stop was raised. The order's six stop conditions were each checked:
- `ask_adviser` works as the first call of a session (fit check 2).
- `live.py` did not change (hash equal).
- All 131 freeze logs replay equal.
- No session-behaviour test failed.
- The answer is drawn by the staff page's own function, not a copy.
- No word was needed beyond the eight.

## Step 1: fit check (printed before any edit)

Full text: `docs/report-back/order40-suite/fit-check.txt`.
1. Base `final-handover-one-chat` at `07d370f`, no tracked change.
2. `ask_adviser` as the first call of a mock server session works. The adviser is handed step 1 (kind inject, to the adviser) with facts `{channel: app_chat, channel_note}` and a conversation holding only the opening disclosure line.
3. An adviser proposal cannot open a case. `LiveSession.ask_adviser` (`onyx/live.py` 974 to 996) returns `coordinator.step(step)` and never calls `_case`. Cases are appended only in `_case` (797 to 798), which is called from the customer turn, the complaint, the caps and refuse.
4. Tests that pin static paths, staff routes or `page_text.json` keys: `test_look_mic_25b2.py::test_a7c[staff.html]` and `::test_a7a`; `test_server_25a.py::test_3`, `::test_9` and `::test_page_text_holds_every_label...`; `test_words_buttons_25b1.py::test_1` and `::test_9`; `test_answer_beside_gap_36.py::test_b4_the_label...`; `test_look_mic_25b2.py::test_the_six_mic_strings...`.

## What was built

- `onyx/server.py`:
  - New routes: `GET /adviser` and `GET /static/adviser.js`. `POST /staff/api/desk` with `{subscriber, lang}` (lang defaults to `en`), signed-in staff only. It runs the day's spend check first, then builds the session the same way `start_chat` does (one shared `_new_chat`: same model factory, retriever, `chat_usd`, `one_handover`).
  - The `Chat` record gets `desk=True`. Its owner is a fresh random token that is never sent as a cookie. One server event `desk_started` (log name, subscriber, lang), with the signed-in name as actor. The log is named `desk-<subscriber>-<lang>-<stamp>-<hex>.jsonl`.
  - `open_cases()` and the `chats` list in `/staff/api/cases` leave desk chats out. `reply`, `release` and `refuse` on a desk chat answer `not_found`. `ask_adviser` is unchanged.
- **One read widened, as the order foresaw:** `_session_logs` reads every `*.jsonl` by its `run_start`, not by name pattern, so `day_usd` already prices desk logs. But `day_chats` would have counted them as chats too. `_session_logs(chats_only=True)` now skips `desk-*` names, and only `day_chats` passes it. The line: `return sum(1 for start, _ in self._session_logs(chats_only=True) if ...)`.
- `onyx/pages/adviser.html` and `adviser.js` are new.
  - The page has the same banner, sign-in form and signed-in line as `/staff`.
  - Its controls: "Customer file", "New chat", the thread, the question box and "Ask". Enter sends; Shift and Enter makes a new line; the key checks match `chat.js`. The box and button are off while an answer is awaited.
- `onyx/pages/staff.js`: the answer drawing (`adviser(data)`) now takes its box, as `drawAdviser(box, data)`. It is exposed as `Onyx.drawAdviser`, and `staff.js` only starts its own page where `#case-view` exists. The adviser page loads `staff.js` for that one function. Nothing is drawn twice.
- `onyx/pages/staff.html`: one link, "Adviser desk", to `/adviser`. The adviser page links back with "Cases".
- `onyx/pages/page.css`: one block for the desk layout. It is layout only and reuses existing colour variables; there is no new colour, font or logo.
- `onyx/data/page_text.json`: exactly the eight English keys.
- `CHANGELOG.md`: one entry. `docs/serve.md`: one line for the third address.

## Done means

1. **`git diff 07d370f --stat`** (25 files, 702 insertions, 29 deletions). Under `onyx/`: `server.py` (75), `pages/adviser.html` (46, new), `pages/adviser.js` (128, new), `pages/page.css` (25), `pages/staff.html` (1), `pages/staff.js` (9), `data/page_text.json` (10). Outside `onyx/`: `CHANGELOG.md`, `docs/serve.md`, `tests/test_adviser_desk_40.py` (new), `tests/test_look_mic_25b2.py` (one line), `scripts/shots_adviser_desk_40.py` (new), the shots, the suite logs and this file.
2. **Hashes** (`order40-suite/hashes-before.txt`, `hashes-after.txt`): `onyx/live.py`, `onyx/gate.py`, `onyx/coordinator.py`, `live_text.json`, `rules.json`, `mandates.json`, `gaps.json`, `gate_lists.json`, `tool_sets.json`, `demo.json` and all seven `onyx/agents/*.py` (the prompts) are equal before and after, 17 of 17. `page_text.json` differs, and its diff is only the eight added keys (the last old line gains its comma):
   ```
   + "adviser_desk_title": {"en": "Sahab Telecom adviser desk (demo)"},
   + "adviser_desk_heading": {"en": "Ask the adviser"},
   + "adviser_desk_file": {"en": "Customer file"},
   + "adviser_desk_new": {"en": "New chat"},
   + "adviser_desk_label": {"en": "Your question, or the text of a letter you received"},
   + "adviser_desk_you": {"en": "You"},
   + "link_adviser_desk": {"en": "Adviser desk"},
   + "link_cases": {"en": "Cases"}
   ```
3. **New tests pass, 7 of 7** (`order40-suite/new-tests.log`):
   - `GET /adviser 200, GET /static/adviser.js 200; POST /staff/api/desk not signed in: 401 {'notice': 'not_signed_in'}`
   - `desk chat desk-S1-en-...jsonl: session calls ['ask_adviser']; adviser proposals [('cite', 'allow')]; server event {'lang': 'en', 'log': 'desk-S1-en-...jsonl', 'subscriber': 'S1'} actor Human agent H-01 (synthetic)`
   - `/staff/api/cases chats 1 (the customer's only); desk refused: {'reply': 404, 'release': 404, 'refuse': 404}`
   - `a customer's cookie on the desk chat: [404, 404]; on its own chat: 200`
   - `two desk chats: day chats 0 raised, visitor counts {}; a desk log's USD 2.0 is in the day's spend; desk start over the day cap: cap_day_usd {...}`
   - `desk-S1-en-...jsonl: asks [...two questions...] at steps ['chat-S1-1', 'chat-S1-2']; chain whole, replay equal (2 decisions)`
   - `subscriber S99, empty, language fr: [400, 400, 400] bad_request; no chat started`
4. **Freeze logs replay equal on the branch head** (order 37's `replay_check.py`, `order40-suite/replay.log`): **ALL: 131 logs, 131 whole and equal, 0 not.**
5. **Walk scripts on the mock** (`order40-suite/walks.log`, full output in `walk-*.out`):
   - `walk_words_buttons` exit 0: `14 screenshots in docs/report-back/order25b1-shots`
   - `walk_look_mic` exit 1: `17 of 26 checks passed` (it was 18 of 26 under order 38b). Every miss is A.7d, the check that the visible words match the page before order 25b-2.
     - The 8 misses order 38b reported are the same: word order, and the person's name on the staff line.
     - The one new miss is `staff-1` (the sign-in step). It now shows the word "Adviser desk", the link this order asked for. Steps `staff-2` and `staff-3` were already misses and now show that word too.
     - No word was lost. The script is not edited.
   - `walk_beside_gap_36` exit 0: `shot docs/report-back/order36-shots/staff-adviser-gap-beside-ar.png`
   - `walk_held_answer_36` exit 0: `shot docs/report-back/order36-shots/staff-adviser-held-en.png`
   - `shots_handover_38b` exit 0: `done: 12 shots in docs/report-back/order38b-shots`
   - Their rewritten shots (orders 25b-1, 25b-2, 36 and 38b) were put back from git.
6. **Full suite: 0 failed** (one process per file, `order40-suite/suite.log`): 111 files, **3,248 passed, 0 failed, 5 skipped, 10 xfailed**. That is order 38b's 3,241 plus the 7 new tests. No test that pins session behaviour was edited.
7. **Branch pushed, PR #63 (https://github.com/SHRA1M/onyx-hackathon-build/pull/63), into `final-handover-one-chat`, stacked on #62. Not merged.** It waits for Iyas's look; merge #61, then #62, then #63.
8. This file.

**Test edits (fit check 4 named the test):** one line in `tests/test_look_mic_25b2.py::test_a7c` (`order40-suite/test-edits.txt`):
```
- extra = set(MIC_KEYS) if name == "customer.html" else set()
+ extra = set(MIC_KEYS) if name == "customer.html" else {"link_adviser_desk"}  # final order 40: the link to /adviser
```
`test_words_buttons_25b1.py::test_9` pins words in `staff.js`. It passes unedited, because the drawing stayed in `staff.js`.

## Shots (`docs/report-back/order40-shots/`, `scripts/shots_adviser_desk_40.py`, `order40-suite/shots.log`)

The mock adviser reply is order 35b's recorded English G1 reply (a cite and a flag_gap), as order 36's walk replays it. So both answers on the page are that one recorded reply. The two questions are read by code from order 31's set (G1 and L1).

Eight shots, at 1920 x 1080 and at 1366 x 768:
- `adviser-signed-out-*`: the sign-in form and the "Cases" link.
- `adviser-signed-in-empty-*`: the picker, "New chat", an empty thread and the question box.
- `adviser-after-two-questions-*`: two questions and two answers. Each answer has its verdict line, clauses, quote, reasoning and gap line. There is no case panel and no customer chat. The customer file is locked.
- `staff-with-adviser-link-*`: `/staff` with the "Adviser desk" link.

The page never grows past the window and never scrolls sideways at either size. At 1366 x 768 the thread is 202 px tall and scrolls; the newest answer is shown.

## Notes and open questions for hq

1. **Port 8000:** a mock server (`python -m onyx serve`, process 3500) was running there. The permission check refused to stop it, so as the order allows, the shots used ports 8783 and 8784 and the walks used their own ports (8765 to 8782). That old server still runs the code from before this order. Close it before looking.
2. **A stale git lock:** `.git/index.lock` was an empty file from 2026-11-30 at 18:34, left by a git process that crashed. It blocked restoring the shots. I removed it; nothing else ran git at the time except one read-only `git diff`.
3. At 1366 x 768 the thread shows about one answer at a time; it scrolls. Iyas's call whether that is enough.
4. The desk chat's language is fixed to English (`lang: en`), as the order says. A question typed in Arabic is answered in Arabic, as order 26 does, and the gap line's label follows the chat's language (English).
5. Order 40b (a paid ask through this page's route, read by Fable) is written after Iyas has looked.

## See it yourself on the mock

First close the old server on port 8000 (its PowerShell window, Ctrl+C). Then open a PowerShell window (not Claude Code: the server keeps running), paste this line, and wait about a minute for the line that starts "Mizan demo server" (mock model, no cost):

//
cd D:\Projects\engineering\onyx-hackathon-build; git checkout final-adviser-desk; uv run --with sentence-transformers==6.2.0 python -m onyx serve
//

The three addresses (the staff passcode is the one already saved in `.env`):
- Customer chat: http://127.0.0.1:8000/
- Staff page: http://127.0.0.1:8000/staff
- Adviser desk: http://127.0.0.1:8000/adviser
