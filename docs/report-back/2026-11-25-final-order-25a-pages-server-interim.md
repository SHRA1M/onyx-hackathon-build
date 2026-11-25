# Report-back, INTERIM: final order 25a, the server, the pages, the staff sign-in, the caps (Opus, 2026-11-25)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25a-server-pages-sign-in-2026-11-25.md`. Branch `final-pages-server`, cut from `origin/final` `4ba5d89`.

**Status: parts A, B, C and D are built and their tests pass. Part E (browser walk, warm-up times on the real index, Sandbox check chats) is not run.** The session stopped at its context limit (past 240k), at the end of a part, as the order allows. No model call was made, USD 0, nothing recorded on our key or the Sandbox, no PR yet.

The eight lines of E.4: **not run, none counted.** They need part E.

Limits, repeated: no change to `onyx/gate.py` or `onyx/live.py` (`git diff origin/final -- onyx/gate.py onyx/live.py`: 0 lines), no prompt, tool, rule, live text, knowledge base or index touched; no frozen key, scenario or set file edited; no Arabic written; fails closed (nothing outward, nothing pushed to a host); owner of any failure: Iyas.

## Fit check (all seven, before any change)

1. `origin/final` is `4ba5d89` (Merge pull request #39). Met.
2. `uvicorn` 0.54.0 in `uv.lock`; `import uvicorn` works in the project's environment. The Python page `https://docs.python.org/3.12/library/http.server.html` says: "Warning: http.server is not recommended for production. It only implements basic security checks."
3. The ctx2 retriever is **not shown safe across threads**: `retrieval._query_model` loads the query model lazily under `lru_cache` (no lock, so two first searches can load it twice), and `EncodingRetriever.vectors` is a plain dict written on each new query. Nothing in the repo or its libraries promises thread safety. So the server puts one lock around every search (`server.LockedRetriever`).
4. Walkers of `runs/` that pick up a new folder: `scripts/gate_lists.py` (`SKIP_ROOTS`), `tests/test_final_order_14f.py`, `14g`, `14h` (`FLAG_SKIP`, test 6), `tests/test_done_acts_21.py` (`LIVE_SENT`); also one-off scripts that walk all of `runs/` (`scripts/*_order14*.py`, `reply_price_replay_17c.py`, `cancel_fit_check_17f.py`, `plain_days_*`), and CI's chain check (tracked logs only). **`runs/local/` is left out by git (`.gitignore` line 41) but by none of the walkers**: a session log there (the server's default folder) makes 14f/14g/14h test 6 and `LIVE_SENT` fail. I did not widen the lists for it (not ordered); see open question 1. `check-order25a` is now in all five lists.
5. Rosters in `demo.json`: operator `Human agent H-01 (synthetic)`, `H-03`, `H-04`; S2's own `H-01`; S5's own `H-04`; S1, S3, S4, D1 none (they get the operator's). Joined list: H-01, H-03, H-04.
6. `ask_adviser` returns a `StepResult`. Abstaining (the only live case in order 24's prints): `answer` = `INSUFFICIENT_EVIDENCE`, `searched` (each `label`, `rule`, `says`), `gaps`. Answering (from the code, not seen live): `verdicts`, each a proposal with `verb`, `target`, `clause_ids`, `quote`, `rationale`, `args.message`, and the gate's verdict. The staff page shows those fields (`server.adviser_view`).
7. `onyx/cost.py` cannot total a day as it stands: `spent_usd` reads only `run*.jsonl` with `source: live` and has no date. Its `call_usage` and `cost_usd`, applied to each `model_response` event whose `ts` is on the UTC day, can: 40 logs (2.0 MB, copies of order 24's) took 0.033 s. The gate re-ask after the code and the acceptance (`LiveSession._again`) calls only the gate, never the model, so the day's spend is checked before `say` and `ask_adviser` only.

## What was built

- `onyx/server.py`: `onyx serve [--live | --sandbox --out DIR] [--out] [--port] [--public] [--visitor-chats] [--visitor-messages] [--day-chats] [--day-usd] [--runs-link]`. Plain ASGI on uvicorn; no other new library. Listens on 127.0.0.1 unless `--public`; `--public` refused without a passcode of 12+ characters, and on the Sandbox. Model, folder provider check and settings taken as `onyx chat` takes them; sessions start with `source="app"`. Warm-up before any request (retriever built, one search, both timed, in the server log). One lock per chat; reads for news use the snapshot the last finished call left, so they never wait. Chat id 128 random bits; each chat bound to the visitor cookie that started it. Log per chat `chat-<sub>-<lang>-<UTC stamp>-<8 hex>.jsonl`, never reused.
- Staff: passcode from `ONYX_STAFF_PASSCODE` (process env, else `.env`), compared on sha256 digests with `hmac.compare_digest`; token cookie HttpOnly, SameSite=Strict, 8 hours, Secure under `--public`; every POST must carry this site's `Origin`; the gate gets the name in the server's sign-in record, never the body's; 5 wrong in 10 minutes from one address: a 10-minute wait.
- Caps as the order's table; visitor by a keyed hash (key random per start); day chats and day spend counted again from the folder's logs, so a restart keeps them; Sandbox not priced (count caps alone).
- `onyx/pages/` (`customer.html`, `staff.html`, `common.js`, `chat.js`, `staff.js`, `page.css`): text set with `textContent` only, no inline script, no other site called. Headers on every response: `default-src 'self'; frame-ancestors 'none'`, `X-Frame-Options: DENY`, `nosniff`, `no-referrer`, `X-Robots-Tag: noindex, nofollow`, `Cache-Control: no-store`.
- `onyx/data/page_text.json`: 73 entries, 73 without Arabic.
- Server log per start, `server-<UTC stamp>.jsonl`, chained through `onyx/audit.py`; first event `server_start` (not `run_start`), so no walker and no `folder_providers` takes it for a session log.
- `docs/serve.md` (five lines). `pyproject.toml`: one added dependency `uvicorn==0.54.0`; `uv.lock`: two lines, only the project's own entry naming it, no package or version moved.
- No new helper in `live.py`: the server reads the session's log file itself to find a gate refusal after a staff call.

## Tests

`tests/test_server_25a.py`, 24 passed (red first: import error before `onyx/server.py` existed). Order tests: 1 `test_1_a_whole_chat_through_the_server`; 2 `test_2_run_start_of_a_server_session_equals_a_recorded_run` (differs only on fields in `RULED_DIFFERENT`); 3 `test_3_staff_routes_refuse_without_a_sign_in_and_wrong_passcodes_wait` (8 routes 401; wrong passcodes 403 x5 then 429); 4 `test_4_..._under_the_signed_in_name`; 5 `test_5_..._refused_by_the_gate` (H-03 on S2's chat); 6 `test_6_a_release_sent_for_a_block_...`; 7 six `test_7_*` (each cap, a restart keeps the day count, body 8 KB, the session's own adviser guard); 8 `test_8_...`; 9 three `test_9_*` (script as text, headers on 13 routes, another site's POST refused, cookie flags); 10 two `test_10_*` (two at once; a read does not wait); 11 `test_11_public_refuses_to_start` x3; 12 `test_12_the_passcode_and_the_code_appear_in_no_log`. Plus the page-text count and the server-log test.

Full suite, one file per process: see `runs/check-order25a/suite-interim.log` (its last lines are pasted at the end of this file when the run finishes). `scripts/gate_stops.py`: **not rerun** (about 10 minutes; `onyx/gate.py` diff against `origin/final` is empty).

## Not run (part E)

1. E.1 browser walk on the mock: the first start failed before the server ran (the walk's passcode line called the Windows `python` stub, exit 49); not retried.
2. E.2 warm-up and first-search times on the real index.
3. E.3 Sandbox check chats and `progress.txt`; E.4 lines.
4. Commit is made and pushed; the PR is opened after part E.

## Decisions taken (for hq to see)

1. The customer page shows the chat as the session keeps it, so a typed number or email shows masked to the customer too.
2. `/api/roster` (the sign-in list) is reachable without a sign-in; the sign-in route itself must be. Every other staff route refuses without one.
3. Errors in staff calls (no such case, not open) are a plain line; customer-side errors take the session's failed-turn path, as `onyx chat` does.
4. The visitor message cap counts typed messages only, not the code, acceptance or complaint buttons.
5. The cap link defaults to the README's runs page, `https://shra1m.github.io/onyx-hackathon-build/site/runs.html`.

## Open questions for hq

1. `runs/local/` (the server's and `onyx chat`'s default folder) is read by five walkers; a local run there breaks the suite. Leave it, add `local` to the lists, or move the default?

## Known and left

- Open chats live in memory; a restart ends them. Their logs are kept.
- The page's labels are English on the Arabic chat until order 25b.
- The code, accept and complaint controls are always shown; order 25b shows each when it is needed.
- A visitor is counted by address; a restart clears the visitor counts, not the day's.
- No limit on how often a page may ask for news; those calls reach no model.
- The server has not been run on any host. The public address is its own step, after the freeze.

## Next session

Start on Opus in this repo, branch `final-pages-server`. Do part E only: E.1 (start the server with `uv run python` for any helper line, logs outside `runs/local/`), E.2, E.3, then the final report-back and the PR into `final`.

## Suite result (filled in after the run)

`runs/check-order25a/suite-interim.log`, 95 test files, one pytest process each, summed: **2864 passed, 0 failed, 5 skipped, 10 xfailed** (order 24's 2840 plus the 24 new tests).
