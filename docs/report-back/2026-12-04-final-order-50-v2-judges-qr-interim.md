# Final order 50 v2, the judges' QR link: INTERIM report-back (Opus, 2026-12-04)

**Interim.** The build is done and checked on the mock. The session stopped before the last checks because its context passed the wrap line (Iyas's 35% rule). What is left is listed at the end. Nothing is committed, pushed or opened as a PR yet; the wrap commits the branch.

## What changed, in five plain lines

1. A judge who opens `/j/<secret key>` on a phone is signed in as staff, named "Judge 1", "Judge 2", and so on, with no passcode, and lands on the `/mizan` page.
2. This happens only when the server starts with `--judges N`. Without it, the link does not exist.
3. In every chat, the judge names count as staff on shift, so a judge can reply, release, refuse and close. The AI models never see these names.
4. Everything a judge does is written in the log under the judge's name; the sign-in is logged as `judge_signed_in`.
5. A new script makes the secret key and the QR picture (SVG and PNG), outside the repo.

Every `.log` and `.txt` named below is gitignored; their text is kept, word for word, in `docs/report-back/order50/prints.md`. The test list is `order50/affected-list.md`.

Worktree `D:\Projects\engineering\onyx-server`, branch `final-judges-link`, cut from `origin/final` `6091fd1`.

## Stops

None reached. No question was asked of hq in this build.

## Decisions taken (each inside the order's words)

- `guest_staff` is not a key in `live_settings()`. Its live value is the `--judges` names, given by the server. A key there would fail `scripts/rerecord_order35.py` and `tests/test_final_order_35.py` on every freeze log, and the order forbids editing them. It follows `case_close` everywhere else (constructor default `()`, `RULED_DIFFERENT`, `run_start` only when set, the replay line). Fit check 2.
- The redirect is kept (303, not 301, so no browser keeps the answer); the "Open Mizan" page is not needed. Fit check 7.
- A wrong key: 404 with an empty plain-text body (no new words). The wait after five wrong tries uses the door's existing 429 line.
- `server_start` gets `judges: N` only when N is above 0 (with 0, nothing of this order exists).
- QR library: **segno 1.6.6** (pure Python, writes SVG and PNG, no further dependency), by `uv run --no-project --with segno==1.6.6`. The script's check reads the module grid back from the PNG's pixels and compares it with the library's grid for the address, and compares the SVG with a fresh render.
- The walk script is at `docs/report-back/order50/walk_judges_50.py`, not in `scripts/` (the order allows only the QR script as new there).

## Done means, as run so far

1. **Fit check prints:** `docs/report-back/order50/fit-check.md` (written before any edit). On-shift list reaches no model: confirmed in the code paths named there.
2. **`git diff 6091fd1 --stat`** (before the final commit): `CHANGELOG.md` 1, `docs/judges/data.js` 2 (stamp line only), `docs/serve.md` 3, `onyx/live.py` 9, `onyx/server.py` 115, `scripts/build_judges_42.py` 10 (five line numbers only: 818 to 822; 140-143 to 168-171). New: `scripts/make_judge_qr.py`, `tests/test_judges_link_50.py`. `docs/judges/` must be rebuilt again after the code commit so the stamp names that commit (order 55's rule).
3. **`onyx/live.py`:** diff in `docs/report-back/order50/live-diff.txt`: the switch and `on_shift()` only. **sha256 of 24 protected files** (gate.py, demo.json, rules, mandates, gate lists, live and page text, tool sets, the agents, every file under `onyx/pages/`): before = after (`order50/sha-before.txt`, `sha-after.txt`).
4. **New tests:** `tests/test_judges_link_50.py`, 14 passed (10 tests, test 2 in five cases). Prints in `order50/tests-50.log`.
5. **Fit check 8 files, one per process:** 47 files, 860 passed, 0 failed (`order50/affected-tests.log`). **Not run yet properly:** 6 page-test files skipped because that Python has no Playwright: test_adviser_desk_chats_40c, test_case_numbers_63, test_closed_cases_number_48, test_fit_screens_65, test_staff_adviser_layout_57, test_staff_plain_61. Run them with Playwright (as `docs/report-back/order48/chunk48.sh` does).
6. **Freeze logs:** before the edit, 131 of 131 whole and equal (`order50/replay-base.log`). **After the edit: not run yet.** `scripts/gate_stops.py`: 59, unchanged (`order50/gate-stops.log`).
7. **Walk** (mock, door on, 390 x 844, empty profile): 9 stops, all reached. Link replied 303, landed on `/mizan` with the bar and no passcode box (0 replies of 401); Maryam's chat started; complaint sent; Staff showed the case with no sign-in form, "Signed in as Judge 1"; reply and close under Judge 1; Adviser desk answered with no sign-in form; Evidence opened. Key in 0 log files. **One console error:** `/favicon.ico` 404, the browser asking for a tab icon; the pages ask for none, and earlier reports show the same line. Not fixed: no page change is allowed here. Shots: `docs/report-back/order50-shots/1-link-lands-on-mizan.png` to `9-evidence.png`. Log: `order50/walk.log`.
8. **Key scan** after the last commit: not run yet.
9. **Merge of `origin/final`, push, PR into `final`:** not done yet.
10. This file is interim; the final one goes to `docs/report-back/2026-12-04-final-order-50-v2-judges-qr.md`.

## For hq

- The complaint sentence the customer sees still names the account's own person ("Human agent H-01 (synthetic) handles your complaint"), while a judge may be the one who replies. That sentence is unchanged by this order.
- `/favicon.ico` 404 shows as a console error on every page of the walk. A one-line fix would need a page or server change that this order does not allow.

## Left for the next session (same worktree and branch)

1. Run the 6 skipped page-test files with Playwright.
2. Run the freeze replay after the edit (`docs/report-back/order37-suite/replay_check.py`): expect 131 of 131.
3. Commit the code by name, rebuild `docs/judges/` (stamp line only), commit it.
4. Key scan (`tests/test_pipeline_security.py`); merge `origin/final` if it moved (then order 55's rule again); push; PR into `final`, not merged.
5. Write the final report-back with the two lines for Iyas: the QR command for `https://mizan.dp-technologies.net` and the start flag `--judges 12`.
