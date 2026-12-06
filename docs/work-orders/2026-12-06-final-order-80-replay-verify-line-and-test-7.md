# Final order 80: the replay page's "use Verify" line, and test 7 of the proofs tests (Fable, 2026-12-06)

Two small things on the served replay page (`/replay/`, the "Test runs" tab), both left over from orders 71 and 74 to 76.

**Read for it (Fable):** on `origin/final` at `f35bf5b`: `onyx/replay_viewer.py` (lines 124, 404 to 407, 617 to 632, 677 to 722, 799, 862 to 869, and the two `show()` functions), `tests/test_proofs_71.py` test 7, `onyx/server.py` searched for "verify" (no match), order 71 part 2, the order 78 report-back. **Not run:** anything. No research round: nothing new failed; both causes are in the files.

What the best audit-tool builder would refuse: a page that tells the reader to check with a tool the page does not give them.

## Ruling 1: the line "To check a run yourself, use Verify."

**Seen:** the served page is built with `Viewer(verify=None, ...)` (line 799), by order 71 ("no verify link"). So it has no "Verify this log" button, and the server serves no verify page. But the sentence `TOP` (line 124) is still printed twice on it: once at the top (`top-line`) and once inside "About this run" (`side-plain`). It points at nothing.

**Ruled:** in the served copy only, the second sentence is replaced. No verify page is added to the server four days before the final. The page already runs the chain check on each run's log when it is built (`audit.verify(path)`, line 696) and prints the result with the run ("The log is untouched." / "hash chain: ok"). The new sentence says that.

Served copy, both places:

> Every law quote here is checked word for word against the official text. The log of each run was checked when this page was built, and the result is shown with the run.

The one-file offline page (`docs/replay/index.html`) keeps today's words: it has its Verify buttons.

## Ruling 2: test 7 of `tests/test_proofs_71.py`

**Seen:** the test's last replay check reads `.run-tech.on[data-sid="S1"]` on `/replay/#S1` and looks for "model ...". Order 74 (part B) moved that block into the closed fold "About this run". **Inferred, the builder confirms it first:** the text is empty because the block sits inside a closed `<details>`, which a browser does not lay out.

**Ruled:** the page is right (order 74 put it there on purpose). The test is out of date. The test opens "About this run" first, then reads the line. The page is not changed for this.

## The task (Opus, one task)

Repo `D:\Projects\engineering\onyx-hackathon-build`, work branch `final-replay-verify-line` cut from `origin/final` **after order 79 is merged** (if 79 is not merged when this starts, stop and say so). Copy in what every build window copies.

1. **Confirm the cause of test 7 first.** Run `tests/test_proofs_71.py` with Playwright as the order 78 report did. Show the two failures. Show, by one browser check, that `.run-tech.on[data-sid="S1"]` has its text once "About this run" is open. If it does not, stop and report: the cause is something else.
2. **Fix test 7.** Before the `.run-tech` check, the test opens the story's "About this run" fold (a click on its summary, as a reader would). Nothing else in the test changes.
3. **The sentence.** In `onyx/replay_viewer.py`, the served copy prints the new sentence above in both places; the offline page keeps `TOP`. One new constant, used only when `served` is true.
4. **Check the sentence is true for every part of the served page.** List each kind of part (the five stories, each language; the "what if" part; the model-down part) and say, for each, where its chain result shows. **Fallback, not a stop:** if any part shows no chain result, the served copy uses only the first sentence ("Every law quote here is checked word for word against the official text."), and the report says which part and why.
5. **Rebuild** the served copy with the repo's own writer. Tests that pin the old sentence on the served page are moved for that reason only; name each one in the report.

## Done means (each one runs and shows output in the report-back)

1. `tests/test_proofs_71.py` with Playwright: 10 passed (it was 2 failed, 8 passed). The red run from step 1 is shown too.
2. `git grep -n "use Verify" -- docs/replay/served`: no match. The same search in `docs/replay/index.html`: still matches.
3. The table from step 4: each part, and where its chain result shows.
4. The writer run twice: same bytes. `git diff --stat` names only `onyx/replay_viewer.py`, `docs/replay/served/`, the tests, and the report-back.
5. The replay tests of orders 74 to 76 and 78 (`tests/test_test_runs_tab_78.py` and the replay tests those orders added): all pass. The key scan (`tests/test_pipeline_security.py`) passes.
6. One picture of `/replay/#S1` at 390 wide with "About this run" open, in `docs/report-back/`.
7. A PR into `final`. Iyas merges. Not deployed here.

## Limits

- Words changed: the one sentence, in the served copy. No other word, no layout, no box moved. No Arabic added.
- `onyx/server.py`, `onyx/live.py` not touched. No new page, no new address.
- The recorded runs and their logs are not touched.
- Seven layers unchanged: no prompt, tool, gate, identity, masking, cap or trace touched; no model call.
- No full suite.
- Time limit: about 45 minutes. Progress: one line per numbered step in the report-back file as it goes.
- **Cut-off:** if this is not live by the evening of 2026-12-07, it waits until after Dubai.

## Stop and ask when

- Order 79 is not merged into `final`.
- Step 1 shows another cause for test 7.
- The change needs any file outside the list in "Done means" 4.
