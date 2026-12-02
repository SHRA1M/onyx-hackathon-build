# Report-back, final order 47: the adviser desk branches take `final` in (Opus, 2026-12-02)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-47-adviser-desk-onto-final-2026-12-02.md`. One task, one round. No model call, USD 0.

## In plain words

`final` (which now holds order 46, "close the case") is merged into both adviser desk branches. PR #63 now points at `final`. Both PRs show "mergeable". Nothing was added, changed or removed in what the app does. The one code overlap (`onyx/server.py`) was settled by keeping both sides. Both full suites: 0 failed. All 131 freeze logs replay equal. `live.py`, the gate, the prompts and the rule files are byte for byte the same as on `final`. No stop was needed, so no stop was answered by anyone.

New heads: `final-adviser-desk` `f77984a`, `final-adviser-desk-chats` `e7cab9c`, both pushed.

## Done means

### 1. The four fit check prints (before any change)

1. `git fetch origin`. Heads: `origin/final` `336437f683b94a5c9f51a82cfd1801f0342a365c`; `origin/final-adviser-desk` `3908ba23a207ad8546345b969a9bb772fe1e93a4`; `origin/final-adviser-desk-chats` `51d43d72645de8af32132aaee55cec8671ff5145` (local heads equal). Tracked changes in the folder: none.
2. `gh pr view`: #63 base `final-handover-one-chat`, head `final-adviser-desk` `3908ba2`, OPEN. #64 base `final-adviser-desk`, head `final-adviser-desk-chats` `51d43d7`, OPEN.
3. Merge base of both branches with `origin/final`: `07d370f`. `final-adviser-desk` changed 38 files, `final-adviser-desk-chats` 65, `final` 27. Common to both sides (the same 8 for each branch): `CHANGELOG.md`, `onyx-hackathon-build-archive.md`, `onyx-hackathon-build-background.md`, `onyx-hackathon-build-workingBrief.md`, `onyx/data/page_text.json`, `onyx/pages/staff.html`, `onyx/pages/staff.js`, `onyx/server.py`.
4. sha256 on `origin/final` (the prompts live in `onyx/agents/*.py`; the rule files are `rules.json`, `gate_lists.json`, `mandates.json`):

```
bf6244716cfbf711b284ebcb3ed35d82470a38af377e33cd62ec63bf35da5d6e  onyx/live.py
46eb0da7a08d695ab0af882fda5f3858fad258287f5b92c7cb9a6b9bc3d5a808  onyx/gate.py
0291948d422def7ed649dd1c1301e449fc93ebd78458305aaaec8951dacaafc7  onyx/agents/__init__.py
56d7f8743830eb1565908c81f6f3aeb77f131f70ccdbb6cc7c6e0087b3d414cd  onyx/agents/adviser.py
1cfe31ad5cea0e1e372c4a385dc2a041676f23e801800999641aa3aca24136bd  onyx/agents/base.py
200fe3320ddd1e5954407664ddc57da03dea62d61521fdc780033c6c5c82be70  onyx/agents/care.py
492af83aa86f3796c648e9c6f3b0f3618692d39e003722bab5825408add95cb2  onyx/agents/coordinator.py
366788905bf0eca1bac7e13868aac9f6fc59add290cb2e21342176684628128c  onyx/agents/data_office.py
6d26c1afd314bcee2e3628d423d7d4a7a4fc9ffc9717c4e613e0073c0ac7bf8f  onyx/agents/tdra.py
e4e099812fad76d7753debc37b4572c5ce5c406377cbe830c2d4b99d7af29bf9  onyx/data/rules.json
12a1eed9e4a2d4329414027fa15b239ad88251477d768f8d17c1bd69779a326d  onyx/data/gate_lists.json
a04d341043baa6bb45200d70dfaf8f2130a729c1527aae51cf258de907639026  onyx/data/mandates.json
```

### 2. Every conflict

**Merge 1: `origin/final` into `final-adviser-desk`** (commit `f77984a`). `page_text.json`, `staff.html` and `staff.js` merged with no conflict. Five files conflicted:

- `onyx/server.py`, in `start_chat`. Branch side (order 40): the chat is built by the new shared helper `_new_chat(...)` (used by both customer chats and desk chats). `final` side (order 46): the chat is built inline, with the new argument `case_close=live.SETTINGS["case_close"]`. **Kept both:** the branch's `_new_chat` call, and order 46's `case_close=...` argument moved into `_new_chat`, next to `one_handover` (the same way order 40 already carried `one_handover` there). So every chat is built as `final` builds it. A desk chat also gets the switch, but the server already lets a desk chat take only `ask_adviser` (other calls answer 404), so a desk chat can never be closed. Orders 40 and 46 tests pass together (below).
- `CHANGELOG.md`: branch added the 2026-12-01 order 40 entry; `final` added the 2026-12-02 order 46 entry, in the same place. Kept both, newest first.
- `onyx-hackathon-build-archive.md`: branch added the 2026-12-01 order 40 entry; `final` added the 2026-12-02 order 46 entry. Kept both, in date order.
- `onyx-hackathon-build-background.md`: both sides rewrote the "merged / not merged" list and "Next action". Kept every fact from both: `final`'s lines for 37, 37b, 38, 38b; order 46 now said as merged (PR #67, `336437f`); the branch's order 40 line, now saying PR #63's base is `final`. Next action: this order.
- `onyx-hackathon-build-workingBrief.md` (2 places): objective and questions rewritten to today (order 47), keeping the open questions of both sides that are still open; the Notes lists of both sides joined.

**Merge 2: `final-adviser-desk` into `final-adviser-desk-chats`** (commit `e7cab9c`, done in a temporary worktree while the first suite ran, worktree removed after). All code merged with **no conflict**. Three status files conflicted: archive (both entries kept, in date order), background (header line rewritten to this order; both lists kept, the order 40c and order 45 lines added after order 40's), brief (one version for today; the 40c-side questions on order 45 and the sixth key kept; one note added: on a branch with 40c the suite runs through `order40c-suite/chunk.sh`).

No behaviour was dropped or chosen between, so no stop was raised. **Stops answered: none.**

### 3. Guarded files after the merges

The 12 files above, hashed on `final-adviser-desk` and on `final-adviser-desk-chats` and compared with fit check 4: **all 12 equal on both branches**. `git diff --stat origin/final final-adviser-desk-chats` on those paths: empty.

### 4. Tests of orders 40, 40c and 46 on `final-adviser-desk-chats`

```
tests/test_adviser_desk_40.py | 7 passed in 1.36s
tests/test_adviser_desk_chats_40c.py | 6 passed in 19.59s
tests/test_case_close_46.py | 13 passed in 5.04s
```

### 5. Freeze logs replay, on `final-adviser-desk-chats`

Order 37's `replay_check.py`, log `docs/report-back/order47-suite/replay.log`:

```
ALL: 131 logs, 131 whole and equal, 0 not
```

### 6. Full suite on each branch (one pytest process per file, two halves in parallel)

- `final-adviser-desk` (`order37-suite/chunk.sh`, log `order47-suite/desk.log`): 112 files, **3,261 passed, 0 failed**, 5 skipped, 10 xfailed. That is order 40's 3,248 plus order 46's 13.
- `final-adviser-desk-chats` (`order40c-suite/chunk.sh`, playwright on the path; log `order47-suite/chats.log`): 113 files, **3,267 passed, 0 failed**, 5 skipped, 10 xfailed. That is order 40c's 3,254 plus order 46's 13.
- Note: Claude Code stopped the second run's shell for low memory, after both halves had written all their lines (56 + 57 = 113 files, each with a result). Nothing was cut short.

No existing test was edited.

### 7. PR state after the push

```
{"baseRefName":"final","headRefOid":"f77984a0cf3e72decf6223ddab27f4e7306903cd","mergeable":"MERGEABLE","number":63}
{"baseRefName":"final-adviser-desk","headRefOid":"e7cab9c8efb85671f6707ecaf3cb689eaedff343","mergeable":"MERGEABLE","number":64}
```

`git merge-base --is-ancestor origin/final e7cab9c`: true, so #64 against `final` has no conflict either.

### 8. This file

## What differs from the order

- The second merge was made in a temporary worktree (`D:\Projects\engineering\onyx-order47-chats`, removed after), so it could be done while the first suite held the main folder. Its suite and replay ran in the main folder.
- Pushed with an explicit refspec (`origin final-adviser-desk:final-adviser-desk ...`); same result as a plain push, since both branches track their own remote branch. No rebase, no force-push, no PR merged.

## Open for hq

- None from this order. Iyas's look at `/adviser` stays at the demo run (ruling point 4).

## Iyas's lines, in order

//
! gh pr merge 63 --merge
//

//
! gh pr edit 64 --base final
//

//
! gh pr merge 64 --merge
//
