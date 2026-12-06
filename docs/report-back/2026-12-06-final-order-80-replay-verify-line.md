# Report-back: final order 80, replay "use Verify" line and test 7 (2026-12-06)

## Progress
- Set-up: worktree `D:\Projects\engineering\onyx-replay-verify`, branch `final-replay-verify-line` from `origin/final` 7614bc2 (order 79 merged, PR #99). Copied in kb/index-bilingual, kb/sources, kb/chunks-full, runs/local/teammate-try-2026-11-28, data/chromadb, .env. Order filed.
- Step 1: red run shown (below); one browser check confirms the cause Fable inferred. Not a stop.
- Step 2: test 7 now clicks the "About this run" summary on `/replay/#S1` before reading `.run-tech`. Nothing else in the test changed.
- Step 3: new constant `SERVED_TOP` in `onyx/replay_viewer.py`, used in the two served places (`about()` and `served_page()`); the offline page keeps `TOP`.
- Step 4: the model-down part shows no chain result, so the **fallback** was taken: the served copy uses only the first sentence (table below).
- Step 5: served copy rebuilt with `python -m onyx replay-page --html`, twice, same bytes. No test pinned the old sentence on the served page, so no test was moved for it.

## In plain words

The served replay page (the "Test runs" tab) no longer tells the reader "To check a run yourself, use Verify." That page has no Verify button, so the line pointed at nothing. It now says only: "Every law quote here is checked word for word against the official text." Fable's longer second sentence ("The log of each run was checked when this page was built, and the result is shown with the run.") was **not** used: the "Model down" part of the page shows no chain result, so the sentence would not be true for every part. That is the order's own fallback. The one-file offline page keeps its old words and its Verify buttons.

Test 7 of the proofs tests failed because it read lines that order 74 put inside the closed "About this run" fold. The test now opens that fold first, as a reader would. The page did not change for this.

## Done means

**1. `tests/test_proofs_71.py` with Playwright: 10 passed.** Command: `uv run --with playwright --with sentence-transformers==6.2.0 pytest tests/test_proofs_71.py -q`.

Red run (step 1, before the fix):
```
FAILED tests/test_proofs_71.py::test_7_one_link_of_each_kind_shows_its_target[1920-1080]
FAILED tests/test_proofs_71.py::test_7_one_link_of_each_kind_shows_its_target[390-844]
2 failed, 8 passed, 1 warning in 13.33s
```
Both fail at `assert re.search(r"model \S+", replay.locator('.run-tech.on[data-sid="S1"]').inner_text())` (line 257).

Cause check (one browser check, 390 wide, `/replay/#S1`):
```
closed: open=None text=''
opened: open='' text='Run runs/S1/run1.jsonl, prompt not logged (labels began with v4), model claude-sonnet-5-5, governed, en; hash chain: ok.\n\nWithout the gates: runs/ungoverned/S1/'
```
Green run (after the fix):
```
10 passed in 11.34s
```

**2. The old sentence.**
```
$ git grep -n "use Verify" -- docs/replay/served
(no match, exit 1)
$ git grep -c "use Verify" -- docs/replay/index.html
docs/replay/index.html:2
```

**3. Each part of the served page, and where its chain result shows** (counted in the built `docs/replay/served/index.html`, per `<section>`):

| Part | Where its chain result shows | Count in the section |
|---|---|---|
| S1, English and Arabic | "About this run": "The log is untouched." and "hash chain: ok" for each language | 2 and 2 |
| S2, English and Arabic | same | 2 and 2 |
| S3, English and Arabic | same | 2 and 2 |
| S4, English and Arabic | same | 2 and 2 |
| S5, English and Arabic | same | 2 and 2 |
| "What if" (`whatif-S2-gap-1`) | the text block: "Run `runs/c5/S2/run1.jsonl`; hash chain: ok" | 1 |
| Model down (`model-down-S2`) | **nowhere**: the section holds the story, the notice and the steps; no chain line | 0 |

Why model down has none: the served section is built by `Viewer.modeldown()` from `MODELDOWN_STORY`, `NOTICE` and the steps. The "chain ok" line exists only in `onyx/modeldown.py`'s own text render (line 120), which the served page does not use. Adding it would be a new line on the page, outside this order's limits. So the fallback: first sentence only.

**4. The writer run twice: same bytes.**
```
daeb2fb04cc672c2fffb8616bd444ff608eaf8cf85b26382bf5edf7f3f2d937e  docs/replay/served/index.html
020923e97d6596b6b174dfd10b2a25cb202fbecac233fc2c971c2f8b92d80b8b  docs/replay/served/replay.css
df664ae4ac4d326f4dd66faf556d4b53b5fe182a5c8de5d8fe9d4d270806d471  docs/replay/served/replay.js
d252fe6bddaef65da3d878999ca0c8f830942988c44afcfba0c74563ae231fbb  docs/replay/index.html
diff of the two runs' hashes: none (SAME-BYTES)
```
`docs/replay/index.html` (offline page) came out unchanged. The served `index.html` changed 7 lines: the top line, and the "About this run" line in the five stories and in model down.

`git diff --stat` against `origin/final` (before commit, plus the new files):
```
 docs/replay/served/index.html | 14 +++++++-------
 onyx/replay_viewer.py         |  9 +++++++--
 tests/test_proofs_71.py       |  2 ++
```
New files: this report-back, `docs/report-back/order-80-shots/S1-about-open-390.png`, and the filed order `docs/work-orders/2026-12-06-final-order-80-replay-verify-line-and-test-7.md` (every build files its order).

Tests moved because they pinned the old sentence on the served page: **none**. `tests/test_task_56c.py` names `replay_viewer.TOP` only to check it has no em dash and no Arabic; `TOP` is unchanged, so that test was not touched.

**5. Replay tests and the key scan.**
```
$ uv run --with playwright --with sentence-transformers==6.2.0 pytest tests/test_replay_simple_74.py tests/test_replay_chain_75.py tests/test_test_runs_tab_78.py tests/test_replay_viewer.py tests/test_replay_unchanged.py tests/test_task_56c.py -q
183 passed in 86.22s (0:01:26)
$ uv run pytest tests/test_pipeline_security.py -q
5 passed in 20.48s
```
Order 76's tests live in `tests/test_replay_chain_75.py` (no separate file for 76 on `final`).

**6. Picture:** `docs/report-back/order-80-shots/S1-about-open-390.png`, `/replay/#S1` at 390 x 844 with "About this run" open (shows "The log is untouched." and "hash chain: ok"). The same check read the fold's sentence: `Every law quote here is checked word for word against the official text.`

**7. PR into `final`:** https://github.com/SHRA1M/onyx-hackathon-build/pull/101 (waits for Iyas). Not deployed here.

## Limits kept

- One sentence changed, served copy only. No other word, no layout, no box moved, no Arabic added.
- `onyx/server.py`, `onyx/live.py`, recorded runs and logs: not touched. No model call. No full suite run.

## For hq

1. Fallback taken: the served page says only the first sentence. If hq wants the second sentence back, the model-down part first needs its own chain line ("chain ok", as `onyx/modeldown.py` writes it), which is a new line on the page and so a new order.
2. Deploy: after Iyas merges, `bash deploy.sh <final head>` in mizan-demo-host. The order's cut-off is the evening of 2026-12-07.
