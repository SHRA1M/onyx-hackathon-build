# Report-back: final order 41 v2, the site passcode and the door pass (Opus, 2026-12-02)

Orders: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-41-site-passcode-2026-12-01.md` and `final-order-41-v2-site-door-stays-open-2026-12-02.md` (v2 wins where they differ). Worktree `D:\Projects\engineering\onyx-server`, branch `final-site-passcode`, cut from `origin/final` `7d1c87a`. PR into `final`: #70 (https://github.com/SHRA1M/onyx-hackathon-build/pull/70). **Not merged.**

## In plain words

The online copy can now be locked with one passcode. When `ONYX_SITE_PASSCODE` is set, the browser shows its own passcode box before any page, script, font or API answers. Any user name works; only the passcode counts. After one right entry the browser keeps a door pass (a cookie) for 30 days, so closing and opening the browser does not ask again. A server restart keeps the pass working; a new passcode ends every pass at once. The pass opens the door only: staff still sign in on `/staff` and `/adviser` as before. Five wrong passcodes from one address inside 10 minutes give that address a 10-minute wait. `--public` will not start without a site passcode of 8 or more characters that differs from the staff passcode. With no site passcode and no `--public`, the server works exactly as before. No page, word or Arabic changed. No model call, USD 0. Nothing deployed.

No stop was hit, so no stop was answered by anyone.

## Done means

### 1. Diff against the base

`git diff origin/final --stat` (before the report files were added):

```
 CHANGELOG.md                   |   1 +
 docs/serve.md                  |   3 +-
 onyx/server.py                 | 118 +++++++++++++++++-
 scripts/set-site-passcode.ps1  |  77 ++++++++++++
 scripts/walk_site_door_41.py   | 148 ++++++++++++++++++++++
 tests/test_site_passcode_41.py | 274 +++++++++++++++++++++++++++++++++++++++++
 6 files changed, 614 insertions(+), 7 deletions(-)
```

Under `onyx/`: `onyx/server.py` only (112 insertions, 6 deletions). Plus the logs in `docs/report-back/order41v2/`.

### 2. Hashes before and after

22 files: `onyx/live.py`, `onyx/gate.py`, `onyx/data/live_text.json`, `onyx/data/page_text.json`, every file in `onyx/pages/`, every prompt in `onyx/agents/*.py`, `rules.json`, `gate_lists.json`, `mandates.json`. `docs/report-back/order41v2/hashes-before.txt` and `hashes-after.txt`; `diff` of the two: empty. Printed: `HASHES: 22 files, before == after`.

### 3. The new test file: twelve tests, 15 cases, all pass

`tests/test_site_passcode_41.py` (test 5 has three cases, test 8 two). Log `docs/report-back/order41v2/tests41.log`:

```
1  unset: / 200, /api/options 200, no door cookie, server_start site_passcode_set False
2  set, no header: {'/': 401, '/staff': 401, '/static/page.css': 401, '/api/options': 401, '/staff/api/me': 401}, each with Basic realm="Mizan demo", charset="UTF-8"
3  right passcode with names ['judge', '', 'anyone at all']: 200 each; wrong: 401; site_entered 1, site_refused ['wrong']
4  five wrong [401, 401, 401, 401, 401]; right passcode during the wait 429, at 599 s 429, after 601 s 200; another address 200; site_refused ['wrong', 'wrong', 'wrong', 'wrong', 'wrong', 'waiting', 'waiting']
5  site passcode unset: --public needs ONYX_SITE_PASSCODE set (8 characters or more); not started
5  site passcode 7 characters: --public needs ONYX_SITE_PASSCODE set (8 characters or more); not started
5  site passcode 20 characters: --public needs ONYX_SITE_PASSCODE different from ONYX_STAFF_PASSCODE; not started
6  server log server-20261202T100000Z.jsonl: 9 lines; the passcode, a wrong one and the Basic header: in none
7  past the door, signed in: /staff/api/me 'Human agent H-01 (synthetic)'; staff cookie dropped: 401 {'notice': 'not_signed_in'}
8  public False: onyx_door=<pass>; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000; set once
8  public True: onyx_door=<pass>; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000; Secure; set once
9  pass, no header: {'/': 200, '/static/page.css': 200, '/api/options': 200}; /staff/api/me 401 {'notice': 'not_signed_in'}; a chat started (32 chars id)
10 bad passes ['another passcode', 'empty', 'cut'], twice each: [401, 401, 401, 401, 401, 401]; none counted as a wrong try; the passcode then 200
11 restart, same passcode: 200; restart, new passcode: 401
12 server log: 3 lines, the pass in none; site_entered once: passcode
15 passed in 0.36s
```

Test first: the file was run before the server change: `15 failed`.

### 4. Freeze logs replay

Order 37's `docs/report-back/order37-suite/replay_check.py` on the branch, log `docs/report-back/order41v2/replay.log`:

```
ALL: 131 logs, 131 whole and equal, 0 not
```

### 5. Full suite: 0 failed

`docs/report-back/order41v2/chunk41.sh` (one pytest process per file, the main folder's Python with playwright laid over it, `kb/index-bilingual` copied in first), two halves in parallel. Logs `suite-a.log`, `suite-b.log`: **115 files, 3,257 passed, 34 skipped, 0 failed.** `test_adviser_desk_chats_40c.py` ran (6 passed); `test_live_failures_20.py` 20 passed (the index was copied in). No existing test was edited: fit check 4 found only `test_server_25a.py::test_11_public_refuses_to_start` (3 cases), and each ends at the staff or Sandbox refusal before the new site checks.

### 6. The walk

`scripts/walk_site_door_41.py`, real server on the mock, Chromium through Playwright on a fresh profile outside the repo. Log `docs/report-back/order41v2/walk.log`:

```
1 passcode given once: / 200; chat on S2 started, one message sent, 3 lines on the page; door pass kept: httpOnly True, sameSite Lax, 30.0 days left; the door's 401s met in step 1: []
2 browser closed
3 opened again on the same profile, no passcode given: / 200, no passcode box; the account list holds 6 accounts (the page script's own request passed by the pass)
4 staff page: signed in as Human agent H-01 (synthetic), the case of step 1 opened, the customer's message shown
WALK DONE: step 2 replies ['200 /', '200 /api/options', '200 /api/roster', '200 /page_text.json', '200 /staff', '200 /staff/api/cases', '200 /staff/api/chat/<id>', '200 /staff/api/sign_in', '200 /static/chat.js', '200 /static/common.js', '200 /static/fonts/... (5 fonts)', '200 /static/page.css', '200 /static/staff.js', '401 /staff/api/me'] (the 401 is the staff page's own not-signed-in check, no box); the door's 401 or 429 in step 2: none; site_entered ['passcode']; the passcode and the pass in no server log line
```

So the page scripts' own requests (GET and POST, the staff sign-in included) pass on the door pass, and the POST origin check still holds. What the walk does not show: the passcode was given by Playwright's own setting, not typed into the real box by a person; the first run of the walk stopped on its own check, which counted the staff page's normal "not signed in yet" 401 as the door's, and was fixed to tell them apart by the `WWW-Authenticate` header (log above is the second run). Step 1's count of the door's 401s is empty, which shows Playwright sent the passcode without needing the box; a person's browser will show the box once.

### 7. Branch and PR

`origin/final` fetched before the push: still `7d1c87a`, nothing to merge. Pushed by explicit refspec to `final-site-passcode`, commit `9f9257b`. PR #70 into `final`, open. **Not merged.**

### 8. This file

## What differs from the order, and decisions taken

1. **A valid door pass opens the door even while that address is waiting.** The order did not say which comes first. A pass can only come from someone who typed the right passcode, and judges at one venue may share one address: one person's five wrong tries should not lock out everyone already in. The right passcode typed during the wait is still 429, as test 4 shows.
2. **During a wait, a request with no header gets 429 (plain text), not the box.** So the browser does not ask for a passcode it would refuse anyway.
3. **A malformed `Authorization` header counts as a wrong try** (a header was sent and it did not carry the passcode). A request with no header, or with a bad or old pass, is never a wrong try.
4. **`site_entered` carries `by: passcode` or `by: pass`** beside the hashed visitor, so the log shows which way the door was passed. Once per address per day either way.
5. **The 401 and 429 bodies are one plain English line each** ("This demo site needs its passcode." and "Too many wrong passcodes from this address: wait 10 minutes."). They are server replies, not page words; `page_text.json` is untouched.
6. **`scripts/set-site-passcode.ps1`** is new (done means 8 asks for it). A `!` command in Claude Code cannot take typed input, so it opens a small Windows window with two hidden boxes (type, type again). It refuses under 8 characters, a mismatch, or the staff passcode; keeps every other `.env` line; backs up first; prints only the key names. Tested on a throwaway `.env` with made-up values: short refused, equal-to-staff refused, a good one saved with the other keys kept and one backup. The window itself was not tested (it needs a person).

## Open questions for hq

1. `scripts/set-model-key.ps1` (older) rewrites `.env` with only the three model lines. Run after this one, it would drop both `ONYX_STAFF_PASSCODE` and `ONYX_SITE_PASSCODE`. Worth its own small fix order?
2. `tests/test_chat_cap_flag_37.py` starts the server through `serve` without stubbing the site passcode. Once Iyas's `.env` in the main folder holds `ONYX_SITE_PASSCODE`, running that file there would read it and its in-process requests would get 401. The order allowed edits only to tests fit check 4 named, so it was not touched. A one-line stub in that test would fix it; it needs an order.
3. On the public address, Basic authentication sends the passcode with each request until the pass is set. It must run behind HTTPS (the existing `--public` design already assumes an HTTPS proxy: facts file part H).

## For Iyas

Set your own site passcode in the main folder's `.env` (a window opens; type it twice; nothing is shown):

//
! powershell -ExecutionPolicy Bypass -File D:\Projects\engineering\onyx-server\scripts\set-site-passcode.ps1 -EnvPath D:\Projects\engineering\onyx-hackathon-build\.env
//

Start line, typed in a terminal opened in `D:\Projects\engineering\onyx-hackathon-build`, once this PR is merged into `final` and that folder is on `final` (the demo-day line from the working brief, unchanged; the door is on as soon as the passcode is in `.env`):

//
uv run --with sentence-transformers==6.2.0 python -m onyx serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20
//
