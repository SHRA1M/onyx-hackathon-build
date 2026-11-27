# Final order 25b-2, the look and the mic: interim report-back (2026-11-27)

INTERIM. Opus, branch `final-look-mic`, worktree `D:\Projects\engineering\onyx-look-mic`. Stopped at Iyas's "wrap" before the full suites ran. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-2-look-and-mic-2026-11-27.md`.

## In plain words

Part A (the look) and part B (the mic) are built and pass their own tests and the browser walk. The full suite before and after has not been run: both runs were stopped by Claude Code because the PC ran low on memory, and Iyas wrapped before a rerun. The real mic test with Iyas (B.8), the final report-back and the PR are not done. No model call, no money, the Sandbox not used. The main folder was not touched.

## Full suites (2026-11-27, evening, one at a time, nothing else running)

- Before, in `D:\Projects\engineering\onyx-before-25b2` (detached at `dcbbf1e`, search data copied): `3044 passed, 5 skipped, 10 xfailed in 946.88s (0:15:46)`. Log: `runs/check-look-mic/suite-before-full.log` (gitignored).
- After, in `D:\Projects\engineering\onyx-look-mic` (`215e3f8`): `3049 passed, 5 skipped, 10 xfailed in 994.85s (0:16:34)`. The 5 more are `tests/test_look_mic_25b2.py`. Log: `runs/check-look-mic/suite-after-full.log` (gitignored).
- Neither stopped for memory.

## Fit check

1. `git fetch`; `origin/final` = `dcbbf1e`. Nothing newer.
2. Main folder: on `final`, up to date, no tracked changes; untracked files as before (`.playwright-mcp/`, old report-backs, `docs/report-back/task-56e-shots/`, `runs/check-regulator/gaps/`). Left alone. Worktree made with `git worktree add ../onyx-look-mic -b final-look-mic origin/final`.
3. Strings file: 6 keys, each `en` and `ar`, none empty, none already in `page_text.json`: `mic_start`, `mic_stop`, `mic_listening`, `mic_note`, `mic_denied`, `mic_nothing`.
4. Tests that pin the pages: `tests/test_server_25a.py` test 8 (no inline script, no inline handler, no `http(s)://` in either page, the security headers on 13 routes) and the page_text test (every `data-text` key in `page_text.json`, the customer keys in both languages). No pin moved. The SVG icon has no `xmlns`, so test 8 still holds. No test pins a line of `page.css` or the `STATIC` map.
5. Suite before: first run in the new worktree `2 failed, 3014 passed, 33 skipped, 10 xfailed` (948 s). The 2 failures (`test_live_failures_20.py` tests 4 and 6) came from the gitignored search index missing in a fresh worktree ("RetrieverRefused: ctx2-bge-m3: index not built"); after copying `data/chromadb`, `kb/chunks-full`, `kb/index-bilingual`, `kb/sources` from the main folder, that file passed 20 of 20. A clean rerun was stopped for low memory. **Not finished.**
6. `docs/site/fonts/`: `IBMPlexMono-Regular`, `IBMPlexSans-Bold`, `IBMPlexSans-Regular`, `IBMPlexSans-SemiBold`, `IBMPlexSansArabic-Bold`, `IBMPlexSansArabic-Regular`, `IBMPlexSansArabic-SemiBold` (`.woff2`), 464,440 bytes.
7. 25b-1 drove Chromium 1243 through Playwright 1.57.0 (`scripts/walk_words_buttons.py`). Same here.

## What was built

- `onyx/pages/page.css`: the site's light values (hex, then `oklch` in `@supports`), `color-scheme: light`, IBM Plex from `/static/fonts/`. Navy top bar with a gold line; white panels, 6 px corners; customer lines on the end side in `--bubble-out`, system lines white with a border, staff lines with a gold `border-inline-start`; navy main buttons, plain Refuse, complaint, new-code, sign-out, open and mic; focus ring on every button and field; verdict colours allow, hold, block. Customer column 46 rem; staff up to 1440 px, case list beside the case view from 64 rem.
- `onyx/server.py`: 7 fixed `STATIC` entries, `font/woff2`, from `docs/site/fonts/`. Nothing else.
- `customer.html` / `staff.html`: a body class; a `send-row` wrapper; the mic button (SVG drawn in the page, label `data-text="mic_start"` on an inner span so relabelling keeps the icon), `mic-note`, `mic-status`, all hidden at first. No `id` or `data-text` removed.
- `chat.js`: the mic as rulings 7 to 13 say (Web Speech API, `ar-AE`/`en-US`, one utterance, fills the box, fires `input`, never sends; the mic follows the Send button's disabled and hidden state; error code to the console only).
- `staff.js`: class names only (`plain` on Refuse and Open; `verdict-<v>` on a case and on the adviser's verdict line).
- `onyx/data/page_text.json`: 6 keys copied by code (`scripts/mic_strings_25b2.py`, reusing 25b-1's writer).

## Checks run

- `tests/test_look_mic_25b2.py` (A.7 a, b, c and the six strings): red before the change (2 failed), then green. With `test_server_25a.py` and `test_words_buttons_25b1.py`: 53 passed.
- `scripts/walk_look_mic.py --part all` on the mock: **26 of 26**. A.7 d: visible words equal before (`dcbbf1e`'s pages) and after at 11 steps (customer en/ar, 4 moments each; staff 3). A.9: `document.fonts.check` true for "IBM Plex Sans" and "IBM Plex Sans Arabic" (one face loaded each); no sideways scroll at 390 (scrollWidth 390 = clientWidth 390 on the customer page in en and ar and on the staff page); no policy error in the console. B.7.1 to B.7.7 all pass (no recognition: three hidden; `en-US` and `ar-AE`; result fills the box, counter 17 / 1000, 0 say requests; "Hello add the UK bundle"; `not-allowed` and `no-speech` show the right words in en and ar, the code only in the console; `<b>x</b>` stays characters, 0 `<b>` elements; the spoken and typed send bodies equal).
- Screenshots: `docs/report-back/order25b2-shots/`, 19 files (customer 1280 and 390, en and ar, 4 moments; staff 1280, 3 moments). Headless Chromium has speech recognition, so the mic and its note show beside Send.

## Not run

- `gate_stops.py`; `git diff --stat origin/final` check at the end.
- B.8, the real mic test with Iyas.
- Final report-back and PR.

## Open questions for hq

None yet.
