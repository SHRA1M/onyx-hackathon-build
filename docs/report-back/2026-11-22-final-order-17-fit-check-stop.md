# Report-back (interim, stop): final order 17, the judge-style typed set (Opus, 2026-11-22)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17-judge-style-typed-set-2026-11-21.md`, with its part of `pre-run-amendments-2026-11-22-fable.md`. Branch `final-judge-set`, cut from `final` at `7eb496b`. **Stopped at fit-check line 4. No paid call. Spend USD 0.**

## First: why it stopped

The amendment asks fit-check line 4 to print, from each session's `run_start`, the retriever name, which must be `ctx2-bge-m3`, and to stop and ask if it differs. A live session's `run_start` names no retriever at all. The runner does give each session `ctx2-bge-m3` (the session's retriever object is `EncodingRetriever`), but the log does not record it. Everything else on line 4 is as the order says.

## Fit check (five lines)

1. `git log --oneline -3`: `7eb496b Merge pull request #24` (14k), `be4a189`, `8a6d213`. In the history: `5541bd5` (14i's merge), `70b9625` (14j's merge), `7eb496b` (14k's merge).
2. Set file copied to `onyx/data/scenarios/typed/judge-style-set-2026-11-21-fable.json`, next to the 2026-11-20 set. sha256 `a684afec36e255babdd8f2c1e16c4119704055af665a3ebceb81555c2527b103` in the repo, at the source, and in the commit (`git show HEAD:<file> | sha256sum`). Committed as `73dfc7b` before any call.
3. Runner: new `scripts/typed_chats_order17.py`. It reuses `scripts/typed_chats_order10.py` for its log, M1 and the roster. What order 10's runner lacked for this file: each chat's own `lang` (order 10 took the language from the subscriber), the `watch`, `fix` and P1 to P8 checks, the prints per proposal and per `sent_to_provider` event, `progress.txt`, J15 first. Nothing in `onyx/` changed.
4. Mock model, one session per subscriber and language the set uses (9: D1 ar, D1 en, S1 ar, S1 en, S2 ar, S2 en, S3 en, S4 ar, S4 en). **All 9 opened.** In every `run_start`: `facts_by_code`, `message_by_code`, `notice_by_code`, `data_by_code`, `sent_by_code`, `notice_reask` all True; prompt `v6.3`. **Retriever in `run_start`: none** (the key is absent). **This is the stop.**
5. Estimate: USD 2.21, worst USD 3.35 (27 typed lines x USD 0.0746, the mean cost per typed line of the 15 chats of 2026-11-20, plus 10 percent; worst at the dearest chat's USD 0.1130 a line). Under the USD 3.50 stop.

## What is ready

- `scripts/typed_chats_order17.py`: `--fit-check` (mock), `--estimate`, `--run` (paid), `--prints` (no call). J15 first, alone, 30 s and 2 retries; the others 60 s; progress line after each chat; a chat silent 5 minutes is stopped; no chat starts at USD 3.50 spent; one re-run only after a failed call to the provider.
- Checks M1 and P1 to P8 written in code. Where code cannot decide (an Arabic message with numbers beside words code does not read; a recipient written with a roster code but not the roster's words), it prints "to be read", never "met". The builder wrote no Arabic: Arabic-Indic digits come from the gate's own table.
- Dry run on the mock model, all 18 chats (outside the repo, nothing kept): every session ran, every check printed, the watch list printed, replays equal.
- `runs/check-order17/check.log`: the fit-check and estimate lines (on disk only: `.log` files are gitignored; its lines are in this report).

## Question for hq (one)

The live session's `run_start` does not record the retriever. Which of these?

1. **The runner writes it:** for this run only, the runner adds `"retriever": "ctx2-bge-m3"` to each session's `run_start` config, so the hash-chained log carries it. No change to `onyx/`. Replay is not affected: it compares decisions, not the start line.
2. **Proof outside the log:** accept the runner's `check.log` line (retriever name and the session's retriever object) as the proof, and leave `run_start` as the live app writes it.
3. **A change to `onyx/live.py`** so every live session records its retriever. Order 17 forbids it; that would be a new order.

Opus would take 1: the proof sits inside the chained log, and nothing in the live app changes.
