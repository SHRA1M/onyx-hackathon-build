# Final order 54, report-back: the passcodes survive the key script and the suite (Opus, 2026-12-03)

**Done**, with stop 1 answered. Branch `final-passcodes-survive`, cut from `origin/final` `ef42e7c` (the merge of PR #70), worktree `D:\Projects\engineering\onyx-server`. PR #72 into `final`, not merged by the session.

## In plain words

1. The key script now changes the key line only. The staff and site passcodes, and every other line of `.env`, stay as they were, byte for byte. The site passcode can be set once this PR is merged.
2. The chat-cap test no longer reads the real site passcode. With a made-up one set, it passes.
3. The suite: 3,319 passed, **0 failed**, 3 errors, 5 skipped, 10 xfailed. The 3 errors are all in `tests/test_judges_42.py` and are not this order's: hq's `mizan-background.md` moved the sentence the judges' page quotes from line 112 to line 110. Order 44 v2 carries that fix.
4. The freeze logs replay: 131 of 131 equal.

## Stops and who answered them

- **Stop 1** (the 3 errors in `tests/test_judges_42.py`; interim `docs/report-back/2026-12-02-final-order-54-passcodes-survive-stop-1.md`): answered by Fable, `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-54-stop-1-ruling-2026-12-03-fable.md`. Neither fix is done here; the errors are named, not fixed; the full suite was not rerun. The fix reaches `final` with order 44 v2.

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
Nothing under `onyx/`. Plus the report-backs and `docs/report-back/order54/` (the prints).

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

**Check 3, full suite with the same made-up value: run, 0 failed, 3 errors (stop 1, answered).** One pytest process per file, the main folder's Python with Playwright laid over it (`docs/report-back/order55/chunk55.sh`), one half at a time: files 1 to 58 (`suite-half1.log`), then 59 to 116 (`suite-half2.log`). The four uncopied folders were already in the worktree, file counts equal to the main folder (24, 166, 24, 26).

**116 files: 3,319 passed, 0 failed, 3 errors, 5 skipped, 10 xfailed.** Only line not all passed: `tests/test_judges_42.py | 33 passed, 3 errors`. The same file with no site passcode in the environment: `33 passed, 3 errors`. Order 55 had 3,322 passed and `test_judges_42.py` 36 passed: the 3 missing passes are the 3 errors. Free memory at the start was 645 MB (another Claude session running, left alone); both halves finished.

**Check 4, freeze logs replay: run, 131 of 131** (`order54/replay.log`):
```
ALL: 131 logs, 131 whole and equal, 0 not
```

### 4. Merge `origin/final` if moved, push, PR: run

`git fetch`, then `git log origin/final -1`: still `ef42e7c`, not moved, nothing merged in. Pushed `final-passcodes-survive` by explicit refspec (new branch on origin). PR #72 into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/72. Not merged by the session.

### 5. This report-back: written

## Differences from the order

- The key script got a new `-EnvPath` parameter so check 1 could run on throwaway files; the key itself is still given by the clipboard only. The check 1 harness put a made-up key on the clipboard and restored the text that was there before.
- The suite shows 3 errors besides 0 failed; per the stop 1 ruling they stand as named.

## Open for hq

1. After PR #72 and order 44 v2 are both in `final`: `tests/test_judges_42.py` should give 36 passed (the ruling's check, Opus, in `mizan`).
2. Eight walk scripts start `serve` in a subprocess with no site-passcode stub (named in `order54/fit-checks.txt`). With a site passcode in the main folder's `.env`, a rerun of one of them would meet the door. Not in the suite; not changed by this order.
3. Iyas may set the site passcode once PR #72 is merged (`scripts/set-site-passcode.ps1`).

## Limits kept

No model call, USD 0. Nothing under `onyx/`. No page or words changed. The real `.env`: key names and the two non-secret values read, nothing written. One stub line in one test.

To merge PR #72, Iyas pastes this into Claude Code:

//
! gh pr merge 72 --repo SHRA1M/onyx-hackathon-build --merge
//

2026-12-03: the made-up key in this file was rewritten by order 44 v2's stop 4 ruling so the key scan passes. Nothing else changed.
