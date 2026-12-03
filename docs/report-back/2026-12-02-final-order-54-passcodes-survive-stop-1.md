# Final order 54, interim report-back: stop 1 (Opus, 2026-12-03)

**Interim. The order is built and checked, but not finished:** the full suite has 0 failed and 3 errors, and the errors are a stop point of the order ("A test fails with the made-up site passcode set and one stub line does not fix it"). Nothing pushed, no PR. Branch `final-passcodes-survive`, cut from `origin/final` `ef42e7c` (the merge of PR #70), worktree `D:\Projects\engineering\onyx-server`.

## In plain words

1. The key script now changes the key line only. The staff and site passcodes, and every other line of `.env`, stay as they were, byte for byte.
2. The chat-cap test no longer reads the real site passcode. With a made-up one set, it passes.
3. The suite: 3,319 passed, **0 failed**, 5 skipped, 10 xfailed, and **3 errors**, all in `tests/test_judges_42.py`. They are not from this order: an hq file the judges' page quotes word for word changed this morning, and one quoted sentence moved two lines up. They happen the same way with no site passcode set, and on `final` too (the file is outside the repo).
4. The freeze logs replay: 131 of 131 equal.

## The stop: the one open question for hq

`scripts/build_judges_42.py` line 794 quotes `D:\Projects\hq\mizan\mizan-background.md` line 112: "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`". That file was last written 2026-12-03 at 03:13 by this PC's clock, by another session (this session did not write it). The sentence is now on line **110**, found once, words unchanged. The generator stops ("1 copied text(s) not found word for word"), so the 3 tests that build the page error at setup.

**Question:** how is it fixed? Two ways I can see, hq picks:
- (a) a new order moves the number 112 to 110 in `scripts/build_judges_42.py` and rebuilds `docs/judges/` (as orders 53 and 55 did). That is outside order 54's limits (no file but the key script, the stubbed tests and CHANGELOG).
- (b) hq puts the sentence back on line 112 of its own file.

Either way, it touches every branch cut from `final`, not only this one. Order 54's own change is ready to push once hq has answered; after the fix, the suite is rerun for `tests/test_judges_42.py` (36 expected) and the PR opened.

Who answered each stop: none answered yet. Stop 1 is open, for hq (`D:\Projects\hq\mizan\ai-for-good-hackathon\`).

## Done means, one by one

### 1. The four fit check prints: run

`docs/report-back/order54/fit-checks.txt`. Short form:
1. `origin/final` head `ef42e7c` "Merge pull request #70"; `gh pr view 70`: MERGED 2026-12-03T05:03:35Z.
2. `set-model-key.ps1` wrote three fixed lines (dropping every other line, `ONYX_MODEL=claude-opus-5-5`). `set-site-passcode.ps1` keeps the others by reading all lines and writing back every line but its own.
3. Main folder `.env` names: `ONYX_MODEL_BASE_URL`, `ONYX_MODEL`, `ONYX_MODEL_API_KEY`, `ONYX_STAFF_PASSCODE` (no site passcode yet). `ONYX_MODEL_BASE_URL=https://api.anthropic.com/v1/`, `ONYX_MODEL=claude-sonnet-5-5`. LF line endings.
4. `site_passcode()` is called only at `onyx/server.py:902`, in `_cli`. Only `tests/test_chat_cap_flag_37.py` (`_serve`) reached it without a stub. `tests/test_server_25a.py` test 11 stubs staff only, but all three cases return before line 902. Eight scripts start `serve` in a subprocess with no site stub; they are not in the suite and this order does not edit them (named in the fit-check file).

Test first: `test_chat_cap_flag_37.py` with a made-up site passcode, before the stub: 2 failed, 4 passed. After: 6 passed.

### 2. `git diff origin/final --stat`: run

```
 CHANGELOG.md                   |  4 +++
 scripts/set-model-key.ps1      | 63 +++++++++++++++++++++++++++++++++---------
 tests/test_chat_cap_flag_37.py |  1 +
 3 files changed, 55 insertions(+), 13 deletions(-)
```
Nothing under `onyx/`. Plus this report and `docs/report-back/order54/` (the prints).

The test edit, old and new:
```
     monkeypatch.setattr(server, "staff_passcode", lambda: t25.PASS)
+    monkeypatch.setattr(server, "site_passcode", lambda: None)
     monkeypatch.setattr(server, "run_server", lambda *a, **k: None)
```

The key script: the key still comes from the clipboard only (unchanged). It reads the old `.env` as text, keeps its line ending (LF or CRLF) and its last newline, replaces the `ONYX_MODEL_API_KEY=` line in place (adds it at the end if missing; a second key line, if any, is dropped), adds `ONYX_MODEL_BASE_URL=https://api.anthropic.com/v1/` or `ONYX_MODEL=claude-sonnet-5-5` only when missing, backs up first, clears the clipboard, prints key names (from `NAME=` lines only) and the key's length. New `-EnvPath`, for its own test on a throwaway `.env`, like `set-site-passcode.ps1`. It checks after writing and exits 1 if the check does not hold.

### 3. The three checks and the replay

**Check 1, key script on throwaway `.env` files: run, passed.** Scratchpad files, made-up values only; the harness saved the clipboard text and put it back (`order54/check1-key-script.ps1`, print `check1-key-script.txt`).
```
A: lines before 7, after 7; unchanged 6; changed: line 3: ONYX_MODEL_API_KEY=sk-ant-MADEUP-[rest removed]
A: bytes before 244, after 247; CR bytes after 0; ends with LF True
A: backups 1; backup equals before: True
Keys now: ONYX_MODEL_BASE_URL, ONYX_MODEL, ONYX_MODEL_API_KEY, ONYX_STAFF_PASSCODE, ONYX_SITE_PASSCODE, OTHER_MADE_UP. Added: none.
B (no key line): Keys now: ONYX_MODEL_BASE_URL, ONYX_MODEL, ONYX_STAFF_PASSCODE, ONYX_SITE_PASSCODE, ONYX_MODEL_API_KEY. Added: ONYX_MODEL_API_KEY.
B: backups 1
clipboard restored (143 characters)
```
File A held both passcodes, a comment line and one other line. The first run printed the comment line in the names list; the script was changed to list `NAME=` lines only and check 1 run again (the print above). The real `.env` was not touched; the real key was not read. Not run: a `.env` missing `ONYX_MODEL` or `ONYX_MODEL_BASE_URL` (the order did not ask for it).

**Check 2, the two test files with `ONYX_SITE_PASSCODE` set to a made-up 10-character value: run, passed.** `21 passed in 0.47s` (`order54/check2.txt`).

**Check 3, full suite with the same made-up value: run, NOT 0 errors.** One pytest process per file, the main folder's Python with Playwright laid over it (`docs/report-back/order55/chunk55.sh`), one half at a time: files 1 to 58 (`suite-half1.log`), then 59 to 116 (`suite-half2.log`). The four uncopied folders were already in the worktree, file counts equal to the main folder (24, 166, 24, 26).

**116 files: 3,319 passed, 0 failed, 3 errors, 5 skipped, 10 xfailed.** Only line not all passed: `tests/test_judges_42.py | 33 passed, 3 errors`. The same file with no site passcode in the environment: `33 passed, 3 errors`. Order 55 had 3,322 passed and `test_judges_42.py` 36 passed: the 3 missing passes are the 3 errors. Free memory at the start was 645 MB (another Claude session running, left alone); both halves finished.

**Check 4, freeze logs replay: run, 131 of 131** (`order54/replay.log`):
```
ALL: 131 logs, 131 whole and equal, 0 not
```

### 4. Merge `origin/final` if moved, push, PR: not run

Stopped at stop 1. Nothing pushed; the work is committed on the local branch `final-passcodes-survive` only.

### 5. Report-back at `docs/report-back/2026-12-02-final-order-54-passcodes-survive.md`: not written yet

This interim file stands in until stop 1 is answered.

## Limits kept

No model call, USD 0. Nothing under `onyx/`. No page or words changed. The real `.env`: key names and the two non-secret values read, nothing written. One stub line in one test.

2026-12-03: the made-up key in this file was rewritten by order 44 v2's stop 4 ruling so the key scan passes. Nothing else changed.
