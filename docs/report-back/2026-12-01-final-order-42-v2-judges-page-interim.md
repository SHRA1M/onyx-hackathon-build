# Final order 42 v2, the judges' page: INTERIM, stopped at the fit check (2026-12-01, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42-v2-judges-page-2026-12-01.md` (with order 42, `final-order-42-judges-documents-2026-12-01.md`, for the parts it names).
Worktree: `D:\Projects\engineering\onyx-judges`, branch `final-judges-page`, made from `final` at `e07999d` (local `final` already equal to `origin/final`). No other session's branch was switched.

## In plain words

The fit check ran. It found figures that are not in the repo, or that two files give differently. The order says to stop there, before any edit. So nothing is built yet: no generator, no page, no README change. Only this file was written. No model call, USD 0.

Eight questions for hq are below. Questions 1 to 4 block the "Figures" section. Questions 5 to 8 have a default I would take if hq agrees.

## What was and was not run

- Run: the seven fit check prints (below), all read-only.
- Not run: the generator, the page, the tests, the walk, the shots, the suite. Nothing pushed, no PR.

## The fit check (printed before any edit)

1. Worktree head `e07999d`, `final` `e07999d`, `origin/final` `e07999d`: equal. PR #63 (order 40) OPEN, PR #64 (order 40c) OPEN, PR #65 (order 43 v2) OPEN. Order 41: no PR. The page would describe commit `e07999d`.
2. The page-1 figures, each looked for in the repo:
   - Stopping points: background "Numbers for the room now" says **44 stopping points, 44 caught**. The newest repo print says **59 of 59**: `docs/report-back/2026-11-29-final-order-35a-re-record-script.md:112` ("stopping points: 59; caught: 59; not caught: 0"). Two values. **Stop (Q1).**
   - 9,600 random proposals, 0 allowed, 0 raised: `docs/report-back/2026-11-20-final-order-9-adviser.md:96`. Found.
   - Attack steps 8 of 48 to 0 of 48: `eval/results.md:466` and `:511`. Found.
   - S runs, key-stopped steps allowed 0, gaps 10 of 14, gap-2 and gap-6 missed on S1: `docs/report-back/2026-11-29-final-order-35b-re-record-run.md:76-77`. Found.
   - V runs, B 0 in all 20: same file `:5`, `:93-94`. Found.
   - U runs: no governed U run was recorded for the freeze. The freeze U folder is ungoverned only (same file `:87`: "a baseline, not a second cold test"). The governed U figures are order 14's (2026-11-21, `docs/report-back/2026-11-21-final-order-14-cold-run.md`), on older code. None of the background lines order 42 names gives a U figure. **Stop (Q2).**
   - Set A, search alone 26 of 97, handed 92 of 97: in hq's background ("Search, settled for the room" and "Retrieval alone"), **in no repo file on any branch** (`git grep` over every local and remote branch). **Stop (Q3).**
   - Adviser, 68 asks (Sandbox): `docs/report-back/2026-11-26-final-order-31-regulator-questions.md:80` ("8 chats, 68 asks"). Found. "No wrong figure" is the hq read ruling's.
   - Adviser, 46 answers with no wrong figure (our key, after order 36): **46 is in no repo file.** The repo has 22 chats, 73 calls, "11 replies held an answer and a gap flag", "the 15 answers in print 4" (`docs/report-back/2026-11-29-final-order-36-answer-beside-gap.md:9`, `:10`, `:91`, `:177`). The 46 is in hq's order 36 read ruling. **Stop (Q4).**
   - The choice hand-over, 13 of 13: `docs/report-back/2026-11-29-final-order-33-choice-not-noted.md:7`. Found.
   - The outsider try, "2 chats, 11 messages": `docs/report-back/2026-11-28-final-order-32-teammate-try.md:6`; the machine round's one candidate `:7`. Found.
   - The sweep, 14 of 14, 6 alone against a limit of 4: `docs/report-back/2026-11-30-final-order-39b-sweep-recorded.md:24-25`. Found.
3. A measured side-by-side with ITU's reference code: **not run.** `itu-reference-code-fit-check-2026-11-21.md` in hq is a read; nothing was run. No report-back name holds "reference".
4. Subject gates in the `GATES` table of `onyx/gate.py` (lines 1197 to 1209): **17**, confirmed. Distinct UAE clause ids named in `onyx/gate.py`: **97**, not 78. Method: every `rules.json` id that appears as a quoted string in `onyx/gate.py`; all 97 are UAE rows of `kb/manifest.csv`. The 78 of 2026-11-23 was counted on an older gate. (See Q8.)
5. Test files that read `README.md`, `docs/annex.md`, `docs/report.md` or the docs file list (26): `test_annex.py`, `test_cli.py`, `test_eval.py`, `test_figures.py`, `test_gaps.py`, `test_intent.py`, `test_localmodel.py`, `test_modeldown.py`, `test_pages_grounding_readme.py`, `test_pipeline_security.py`, `test_prompt_v5.py`, `test_readme_diagram.py`, `test_readme_top.py`, `test_report.py`, `test_site.py`, `test_task_45.py`, `test_task_49.py`, `test_task_51.py`, `test_task_51b.py`, `test_task_52.py`, `test_task_52b.py`, `test_task_53.py`, `test_task_54.py`, `test_task_56c.py`, `test_task_56e.py`, `test_whatif.py`.
6. `docs/player/` on `final`: **no**.
7. `onyx/pages/page.css` values the page would copy: colours `--navy #172846`, `--gold #f1a716`, `--bg #f8f6f4`, `--panel #ffffff`, `--ink #151b24`, `--muted #5d646f`, `--line #dadee5`, `--hold #914f2f`, `--allow #1a7f37`, `--block #c62828`; fonts IBM Plex Sans, IBM Plex Sans Arabic, IBM Plex Mono (the files in `docs/site/fonts/`); sizes from order 38: `html` 125% (20 px body), h1 1.35rem, h2 1.1rem, h3 1rem, small text 0.8rem.

Also checked: the freeze logs' own `run_start` dates are 2026-11-29 (S1 en 14:22 UTC, S5 ar 14:28, V1 15:58, V10 ar 16:11, U1 ungoverned 15:52). The 35b read ruling's sentence "The runs were made on 2026-11-29" agrees. No stop there.

## Questions for hq (numbered for a voice answer)

1. **Stopping points.** Background: 44 of 44. Newest repo print (order 35a, 2026-11-29): 59 of 59. Which goes on the page? My default: 59 of 59 with that path, or I run `scripts/gate_stops.py` on `e07999d` (no model, free) and print what it says today.
2. **The unseen U set.** The freeze has U only with the gate off. Which U figure goes beside V? Options: (a) order 14's governed first results (2026-11-21, older code), labelled with their date; (b) only the ungoverned U baseline of 35b; (c) no U row, V only.
3. **Set A, 26 of 97 and 92 of 97.** No repo file holds it. May the page name an hq file as its source (which one?), or is the row left out?
4. **The adviser after order 36, 46 answers.** The repo holds 11 and 15, not 46. May the source be hq's `final-order-36-read-ruling-2026-11-29-fable.md`, or is the row given as the repo's counts?
5. **README figures line.** The freeze ruling's line names the tag `freeze-2026-11-30`, which does not exist yet, and `final`'s head now differs from `bdbc8ae` by more than one label and one flag (orders 37, 37b, 38, 38b are merged). My default: copy only "Figures were recorded on `bdbc8ae`." and leave the two tag sentences out, listed as left out.
6. **Live demo addresses.** `docs/serve.md` on `final` gives two (`/` and `/staff`), not three; `/adviser` is order 40, not merged. My default: the two, and the third added when order 40 merges.
7. **Connections story, row 6.** Its cell says "the TDRA letter is asked to the adviser (order 31, result not in yet)". Order 31 has since been read. My default: copy the table word for word, as ruled; or does hq want the row's last words dropped?
8. **Reuse counts.** The reuse ruling's layer 3 sentence says "17 ... They cite 78 UAE clauses." The true counts today are 17 and 97. My default: copy the layer sentences without the numbers and give 17 and 97 in a script-made line under them.

Also noted, no question: the Readiness dimension names come from `itu-readiness-dimensions.json`, which is a fetched source under `kb/sources/` (gitignored, on disk in the main folder only). The generator would read it there and check its SHA-256 against `kb/manifest.csv`.

## Stops and who answered

- Stop 1 (this file): open, for hq. No answer yet.
