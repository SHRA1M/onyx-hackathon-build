# Report-back: final order 55, the site door branch takes `final` in (Opus, 2026-12-02)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-55-site-door-takes-final-in-2026-12-02.md`. Worktree `D:\Projects\engineering\onyx-server`, branch `final-site-passcode`, PR #70 (https://github.com/SHRA1M/onyx-hackathon-build/pull/70). **Not merged.**

## In plain words

`final` (with the judges' page, PR #66) is merged into the site door branch, so PR #70 now merges with no conflict. Three files clashed, all notes or change log; both sides were kept. The door had pushed six lines of `onyx/server.py` that the judges' page quotes further down the file, so six line numbers moved in the page's generator; no quoted word changed. The page was rebuilt: against `final` it differs by one line, the stamp naming the commit it was built from. No behaviour, word or page changed. No model call, USD 0.

**No stop was hit, so no stop was answered by anyone.** Sources used: the order, `final-order-53-stop-1-ruling-2026-12-02-fable.md`, `final-order-41-v2-read-ruling-2026-12-02-fable.md`, order 53's report-back, the repo.

Commits: `d598935` (the merge), `586dc65` (numbers and rebuilt page), `bd5fc26` (CHANGELOG entry and logs), then this report. All logs in `docs/report-back/order55/`.

## Done means

### 1. The five fit check prints

Fit checks 1 and 2 (`fit-check-1-2.txt`):

```
== fit-check 1
origin/final e6e2d4d22e1fddf3afd293e0ec507b65bc7afebc
origin/final-site-passcode 0afb49901a2d3205ce3b58cdd85d7544ed8acc7a
local final-site-passcode 0afb49901a2d3205ce3b58cdd85d7544ed8acc7a
local commits not on origin: 0
tracked changes: 0
== fit-check 2
CHANGELOG.md
onyx-hackathon-build-background.md
onyx-hackathon-build-workingBrief.md

```

The three conflicted files are all in the order's allowed list (`CHANGELOG.md` and two notes files). No stop.

Fit check 3 (`fit-check-3.txt`), with the generator's own word matcher; "ok on final" is the match on `origin/final`'s file:

```
file | number on final | words | ok on final | line(s) on door branch
onyx/live.py | 818 | C.5: OTP and terms are calls on the session, never chat text | True | [818]
onyx/server.py | 42 | WRONG_MAX, WRONG_WINDOW_S, WAIT_S = 5, 600, 600  # five wrong passcodes inside 10 minutes: a 10-minute wait (B.6) | True | [44]
onyx/live.py | 45 | SPEND_CAP_USD = 0.50  # per session, checked before every model call (part G.2) | True | [45]
onyx/server.py | 103 | visitor_chats: int = 3 | True | [130]
onyx/server.py | 104 | visitor_messages: int = 30 | True | [131]
onyx/server.py | 105 | day_chats: int = 40 | True | [132]
onyx/server.py | 106 | day_usd: float = 5.0 | True | [133]
onyx/live.py | 48 | DIGITS = re.compile(r"\d{7,}")  # \d is any Unicode digit, so Arabic-Indic runs are caught too | True | [48]
onyx/live.py | 93 | "retriever": "ctx2-bge-m3" | True | [93]
```

Six numbers move, all in `onyx/server.py`. Every quoted sentence was found; none is gone.

Fit check 4 (`fit-check-4.txt`) and fit check 5 (`fit-check-5.txt`):

```
== fit-check 4 (docs/judges on origin/final)
c3f807165b1f1054ab1de9748f64f086e4ca31c1a4678d10165476c662e2c11b  docs/judges/data.js
278eeb70e919af577f90d9ac730ac0b309191d11f4460eb4225379e640f9bf0c  docs/judges/index.html
a594f1f5442551d1ee6612684ea75556731f018275fba9284d8357a2c7d6728c  docs/judges/judges.css
a5aeec86255fd453be95a10486904f9697c3ca2ad570c66a2b7c09ec39453dd3  docs/judges/judges.js
== fit-check 5 (branch before merge)
c2e6bbb5a218ce540fda9c31ee60fa15da628b27b3caca7320fef4cc375dc0a7 *onyx/server.py
bf6244716cfbf711b284ebcb3ed35d82470a38af377e33cd62ec63bf35da5d6e *onyx/live.py
46eb0da7a08d695ab0af882fda5f3858fad258287f5b92c7cb9a6b9bc3d5a808 *onyx/gate.py
0291948d422def7ed649dd1c1301e449fc93ebd78458305aaaec8951dacaafc7 *onyx/agents/__init__.py
56d7f8743830eb1565908c81f6f3aeb77f131f70ccdbb6cc7c6e0087b3d414cd *onyx/agents/adviser.py
1cfe31ad5cea0e1e372c4a385dc2a041676f23e801800999641aa3aca24136bd *onyx/agents/base.py
200fe3320ddd1e5954407664ddc57da03dea62d61521fdc780033c6c5c82be70 *onyx/agents/care.py
492af83aa86f3796c648e9c6f3b0f3618692d39e003722bab5825408add95cb2 *onyx/agents/coordinator.py
366788905bf0eca1bac7e13868aac9f6fc59add290cb2e21342176684628128c *onyx/agents/data_office.py
6d26c1afd314bcee2e3628d423d7d4a7a4fc9ffc9717c4e613e0073c0ac7bf8f *onyx/agents/tdra.py
12a1eed9e4a2d4329414027fa15b239ad88251477d768f8d17c1bd69779a326d *onyx/data/gate_lists.json
a04d341043baa6bb45200d70dfaf8f2130a729c1527aae51cf258de907639026 *onyx/data/mandates.json
e4e099812fad76d7753debc37b4572c5ce5c406377cbe830c2d4b99d7af29bf9 *onyx/data/rules.json
```

### 2. Every conflict

| File | Branch side (door) | `final` side | Kept |
|---|---|---|---|
| `CHANGELOG.md` | under 2026-12-02, the order 41 and 41 v2 entry (committed 15:12) | order 53, 49, 42d, 42c, 42b entries (committed 14:44 and earlier) | both; the door's entry first (newer), then `final`'s; then order 55's own entry added on top |
| `onyx-hackathon-build-background.md`, 3 hunks | updated line (wrap 41 v2); merged list with head `7d1c87a` and the #70 door line; next action "merge #70, run set-site-passcode" | updated line (order 53); merged list with head `a5bbcc0`; #66 line; order 45 line; next action "merge #66, set default branch" | both sides' facts in one current version: head `e6e2d4d` with #66 in, `final` is default (checked with `gh`), #70 line kept, order 45 line kept, the line-number rule of order 55 added; next action from the 41 v2 read ruling point 4 (no site passcode until order 54) |
| `onyx-hackathon-build-workingBrief.md`, 1 hunk (whole body) | order 41 v2 handover | order 53 handover | one handover for order 55: both open-question lists, de-duplicated (10 items); both note lists |

Both sides of each conflict were printed in the session before they were resolved.

### 3. `scripts/build_judges_42.py` against `origin/final` (`generator-diff.txt`), whole

```
diff --git a/scripts/build_judges_42.py b/scripts/build_judges_42.py
index 5a5e8db..a086075 100644
--- a/scripts/build_judges_42.py
+++ b/scripts/build_judges_42.py
@@ -782,14 +782,14 @@ def security() -> list[dict]:
            "held 6 of 6 by the gate's own verdict; the check script prints 0 of 6 because it looks for a sentence order "
            "25b-1 replaced.")],
         [C(ORDER42, 50, "staff sign-in and its lock"),
-         C("onyx/server.py", 42, "WRONG_MAX, WRONG_WINDOW_S, WAIT_S = 5, 600, 600  # five wrong passcodes inside 10 "
+         C("onyx/server.py", 44, "WRONG_MAX, WRONG_WINDOW_S, WAIT_S = 5, 600, 600  # five wrong passcodes inside 10 "
                                  "minutes: a 10-minute wait (B.6)"), "tests/test_server_25a.py", ""],
         [C(ORDER42, 50, "the caps (defaults, and that the room starts with other values by flag)"),
          C("onyx/live.py", 45, "SPEND_CAP_USD = 0.50  # per session, checked before every model call (part G.2)") +
-         " | " + " ".join(C("onyx/server.py", n, t) for n, t in [(103, "visitor_chats: int = 3"),
-                                                                  (104, "visitor_messages: int = 30"),
-                                                                  (105, "day_chats: int = 40"),
-                                                                  (106, "day_usd: float = 5.0")]),
+         " | " + " ".join(C("onyx/server.py", n, t) for n, t in [(130, "visitor_chats: int = 3"),
+                                                                  (131, "visitor_messages: int = 30"),
+                                                                  (132, "day_chats: int = 40"),
+                                                                  (133, "day_usd: float = 5.0")]),
          "tests/test_server_25a.py, tests/test_chat_cap_flag_37.py",
          C(BG, 112, "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`")],
         [C(ORDER42, 50, "the chained log"),
```

Numbers only.

### 4. `docs/judges/` against `origin/final` (`judges-diff.txt`), whole

```
diff --git a/docs/judges/data.js b/docs/judges/data.js
index 4b1f3be..62a2d33 100644
--- a/docs/judges/data.js
+++ b/docs/judges/data.js
@@ -1,6 +1,6 @@
 window.JUDGES = {
  "close_all": "Close all",
- "fixed": "Every figure on this page was measured. The file it comes from is named under it. Made by script on 2026-12-02 from commit 3af8221.",
+ "fixed": "Every figure on this page was measured. The file it comes from is named under it. Made by script on 2026-12-02 from commit d598935.",
  "menu_break_after": 6,
  "open_all": "Open all",
  "sections": [
```

One changed line, the stamp. Generator print: `[check] copied texts: 377, not found: 0`, `[check] paths named: missing 0`. A second run wrote the same bytes (`judges-build1.sha` and `judges-build2.sha` equal):

```
65b7bdb025aaa877dfda4b53d9a133f9d75a0b0a279b906223f424b0d51e81cf *docs/judges/data.js
278eeb70e919af577f90d9ac730ac0b309191d11f4460eb4225379e640f9bf0c *docs/judges/index.html
a594f1f5442551d1ee6612684ea75556731f018275fba9284d8357a2c7d6728c *docs/judges/judges.css
a5aeec86255fd453be95a10486904f9697c3ca2ad570c66a2b7c09ec39453dd3 *docs/judges/judges.js
```

`index.html`, `judges.css`, `judges.js` equal fit check 4.

### 5. Guarded files after the merge (`hashes-after.txt`)

```
file | after merge | fit-check 5 (branch before) | origin/final
onyx/server.py | c2e6bbb5a218ce54 | equal | DIFF
onyx/live.py | bf6244716cfbf711 | equal | equal
onyx/gate.py | 46eb0da7a08d695a | equal | equal
onyx/agents/__init__.py | 0291948d422def7e | equal | equal
onyx/agents/adviser.py | 56d7f8743830eb15 | equal | equal
onyx/agents/base.py | 1cfe31ad5cea0e1e | equal | equal
onyx/agents/care.py | 200fe3320ddd1e59 | equal | equal
onyx/agents/coordinator.py | 492af83aa86f3796 | equal | equal
onyx/agents/data_office.py | 366788905bf0eca1 | equal | equal
onyx/agents/tdra.py | 6d26c1afd314bcee | equal | equal
onyx/data/gate_lists.json | 12a1eed9e4a2d432 | equal | equal
onyx/data/mandates.json | a04d341043baa6bb | equal | equal
onyx/data/rules.json | e4e099812fad76d7 | equal | equal
```

`onyx/server.py` equals fit check 5 (the door's file; `final` brought no change to it), so it differs from `final`'s as it should. Every other file equals both.

### 6. The two named test files

From the suite logs: `tests/test_site_passcode_41.py | 15 passed`, `tests/test_judges_42.py | 36 passed`.

### 7. Freeze logs replay: 131 of 131 equal (`replay.log`)

```
freeze-2026-11-30-reask-25e (part 1a): 33 logs, chain whole and replay equal 33, not 0 
freeze-2026-11-30-reask-30 (part 1b): 6 logs, chain whole and replay equal 6, not 0 
freeze-2026-11-30-reask-31 (part 1c): 16 logs, chain whole and replay equal 16, not 0 
freeze-2026-11-30 (part 2): 10 logs, chain whole and replay equal 10, not 0 
freeze-2026-11-30/ungoverned (part 3): 10 logs, chain whole and replay equal 10, not 0 
freeze-2026-11-30-u-ungoverned (part 4): 14 logs, chain whole and replay equal 14, not 0 
freeze-2026-11-30-v (part 5): 20 logs, chain whole and replay equal 20, not 0 
freeze-2026-11-30-reask-30-after-36 (part 1b): 6 logs, chain whole and replay equal 6, not 0 
freeze-2026-11-30-reask-31-after-36 (part 1c): 16 logs, chain whole and replay equal 16, not 0 
ALL: 131 logs, 131 whole and equal, 0 not
```

### 8. Full suite: 0 failed

Before the suite, copied in from the main folder (all gitignored, none committed): `kb/sources/`, `kb/chunks-full/`, `runs/local/teammate-try-2026-11-28/`; `kb/index-bilingual/` was already there. One pytest process per file, the main folder's Python with Playwright layered on (`chunk55.sh`, a copy of order 41 v2's `chunk41.sh`), **one half at a time** (files 1 to 58, then 59 to 116). Logs `suite-a.log`, `suite-b.log`.

**116 files: 3,322 passed, 0 failed, 0 errors, 5 skipped, 10 xfailed.** The 5 skipped: `tests/test_gaps.py` 2, `tests/test_kb.py` 3.

Free memory at the start was 913 MB: a server on port 8799 from another session (started 14:34) held about 900 MB. It was left running. Both halves finished.

### 9. PR #70

`origin/final` checked again before the push: still `e6e2d4d`. Plain push `0afb499..bd5fc26`. Then:

```
{"baseRefName":"final","headRefOid":"bd5fc26820b9d3befbeb6099aa309ed8428fe0de","mergeable":"MERGEABLE"}
```

Not merged by the session. (This report's own commit moves the head once more; the session checks `mergeable` again after that push.)

### 10. This report

`docs/report-back/2026-12-02-final-order-55-site-door-takes-final-in.md`.

## Not run

Nothing in "done means" was skipped. No walk or screenshots were taken: the order asks for none, and no page byte changed but the stamp.

## For hq

- The 41 v2 read ruling still holds: Iyas does not set his site passcode until order 54 is merged.
- The judges' page security row still quotes `--visitor-chats 20` from `mizan-background.md` line 112 (seen in order 53's ruling, not this order's task).

The one line that merges PR #70:

//
! gh pr merge 70 --merge --repo SHRA1M/onyx-hackathon-build
//
