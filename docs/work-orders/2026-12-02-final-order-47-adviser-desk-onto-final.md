# Final order 47: the adviser desk branches take `final` in (Fable, 2026-12-02)

**Why:** order 46 (close the case) was merged into `final` as PR #67 (`336437f`). The adviser desk (order 40, PR #63) and its chat list (order 40c, PR #64) were built before it and touch the same files. Order 46's read ruling, point 3, set this as its own small task. Every later page and server order is cut from `final` with the adviser desk in it, so this goes first.

**The one task:** bring `final` into the two adviser desk branches so PR #63 and PR #64 can merge with no conflict. No behaviour is added, changed or removed. Check: both suites of tests (40, 40c, 46) pass together and the freeze logs replay equal.

## The ruling, short

Read for it: `repo-facts-for-orders-2026-12-02-opus.md` (hq, same folder), part A; the order 46 read ruling; the background's lines on PR #63 and #64. Nothing was run. No research behind it: a merge of our own branches.

1. PR #63's base is changed to `final` (it still points at `final-handover-one-chat`, which is merged).
2. `final` is merged into `final-adviser-desk`, then `final-adviser-desk` into `final-adviser-desk-chats`. A merge, never a rebase and never a force-push: the PRs keep their history.
3. Where both sides changed the same lines, both behaviours are kept. Choosing one behaviour over the other is not the builder's call: that is a stop.
4. **Iyas merges #63 and then #64 after this order's report, before his look at `/adviser` (Fable, 2026-12-02).** The look still happens, at the demo run. A change he asks for after the look is its own small order. Reason: four other orders wait on `final` holding the adviser desk, and `final` is the working branch, not the freeze.

---

## The order

Repo: `D:\Projects\engineering\onyx-hackathon-build` (the main folder; it is checked out on `final-adviser-desk-chats` at `51d43d7`). Built on Opus. One task, one round. When the report-back is written, the session stops.

**Sources allowed:** this file, the facts file named above, the repo. If something needed is not in them, stop and ask.

**Time:** about 1 hour plus two full suite runs (one file per process). Print a line after each numbered step and after each suite file. If the suite prints nothing new for 10 minutes, stop it and report the last line.

### Step 1: fit check, printed before any change

1. `git fetch origin`. Heads of `origin/final`, `origin/final-adviser-desk`, `origin/final-adviser-desk-chats`. No tracked change in the folder.
2. `gh pr view 63` and `gh pr view 64`: base and head of each.
3. The files both sides changed since they split: `git diff --name-only` of each branch against the merge base with `origin/final`, and the names common to both. Printed.
4. sha256 of `onyx/live.py`, `onyx/gate.py` and every prompt and rule file on `origin/final`. Printed.

### Step 2: the two merges

1. `gh pr edit 63 --base final`.
2. On `final-adviser-desk`: `git merge origin/final`. Each conflicted file is printed with both sides before it is resolved. Both behaviours stay.
3. The suite on `final-adviser-desk`.
4. On `final-adviser-desk-chats`: merge `final-adviser-desk`. The same rule.
5. The suite on `final-adviser-desk-chats`.
6. Push both branches (plain push).

## Done means (each run, output in the report-back)

1. The four fit check prints.
2. Every conflict: file, the two sides, what was kept. "No conflict" if none.
3. `onyx/live.py`, `onyx/gate.py`, every prompt and rule file on each branch after the merge: sha256 equal to `origin/final`'s (fit check 4).
4. `tests/test_adviser_desk_40.py`, `tests/test_adviser_desk_chats_40c.py`, `tests/test_case_close_46.py`: all pass on `final-adviser-desk-chats`, counts printed.
5. **The freeze logs replay equal:** 131 of 131 on `final-adviser-desk-chats`.
6. **The full suite on each branch: 0 failed.** Counts printed.
7. `gh pr view 63 --json mergeable,baseRefName` and the same for 64. Printed.
8. Report-back at `docs/report-back/2026-12-02-final-order-47-adviser-desk-onto-final.md`. It says who answered each stop, by file. Its last lines give Iyas, between `//` lines, the lines he runs in order: merge #63; `gh pr edit 64 --base final`; merge #64.

A check that was not run is reported as not run.

## Limits

- No model call. USD 0.
- No new behaviour, word, page or test. An existing test is edited only where the merge itself makes two tests disagree, and then it is a stop first.
- No rebase, no force-push, no merge of a PR by the session.
- Nothing about competitors, the history clean or the old repo goes into any repo file.
- The seven layers of `_reference/llm-agents.md`: all as shipped and untouched; this order adds no call to a model.

## Stop and ask when

- A conflict can only be settled by dropping or changing one side's behaviour.
- A freeze log does not replay equal, or a test of orders 40, 40c or 46 fails after the merge.
- `live.py`, the gate, a prompt or a rule file differs from `origin/final` after the merge.
