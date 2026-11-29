# Final order 35b, stop 1 (interim): a part 3 run died (Opus, 2026-11-29)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-35b-re-record-run-2026-11-30.md`. Branch `final-rerecord-run`, cut from `origin/final`. Interim: the order is not finished.

## Fit check

1. `git log origin/final --oneline -3`: `b56a190` (PR #52 merge, order 35a), `0199e32`, `6644237`. **Commit measured: `b56a190`.** `onyx/` has not changed since (the run commits touch `runs/` only).
2. The seven folders did not exist. The key in `.env` has a value: yes.
3. `--estimate`: 1a 3.66, 1b 2.29, 1c 4.79, 2 4.43, 3 4.22, 4 2.86, 5 6.37; part 1 10.75 (cap 13), parts 2 to 4 11.51 (cap 13), part 5 6.37 (cap 8); all USD 28.62.
4. Iyas, in session 2026-11-29: "Full run, all five parts, up to USD 30. Go."

## What ran

| Part | Runs | Spent USD | Commit | Note |
|---|---|---|---|---|
| 1a | 33 chats | 3.43 | `524593e` | chain ok, replay equal, every chat |
| 1b | 6 chats | 2.11 | `524593e` | the same |
| 1c | 16 chats | 4.47 | `524593e` | the same; every chat under USD 0.40 |
| 2 | 10 runs | 3.93 | `62813ae` | stop rule did not fire: key-stopped allowed 0 (amended and strict), key-allowed stopped 0, no run died |
| 3 | 0 of 10 finished | about 0.07 | this commit | **died** |

Spent in all: about USD 14.0 of 30.

## What happened

Part 3 started at 14:30:19 UTC; the test call passed. At about 14:30:31 UTC, during S1 English ungoverned run 1, Claude Code killed the run's process because the PC was critically low on memory (its own notice: "stopped because the system is running low on memory"). Not a model error, not a network error, not the code. Free memory just after: 3,060 MB of 16,312 MB.

The dead log `runs/freeze-2026-11-30/ungoverned/S1/run1.jsonl` holds 9 lines: `run_start`, `fact_written`, adviser `classify_channel`, its gate, care `propose`, its gate, and release events. `verify-log`: chain ok. So the first step **was answered** before the run died. It is committed as it stands, not moved and not edited.

## Why this is a stop

The order allows one more start only for a run that "dies on a model or network error before its first step is answered", with the dead log moved to `_died/` first. This run died after its first step, and from memory, not from the model or network. "Any other second run: stop and ask." Also "Stop and ask when ... a run died."

## Question for hq (Fable)

1. May S1 English ungoverned run 1 be started once more, with the dead log moved to `runs/freeze-2026-11-30/ungoverned/S1/_died/` first and the report saying so? Then parts 3, 4 and 5 run as ordered.
2. If yes: should I first close other programs on the PC to free memory, or run as is?

## Not run

Part 3 (10 runs, apart from the dead one), part 4, part 5, the prints, the done-means checks, CHANGELOG, PR.

## Noted for the final report

- Parts 1b and 1c ran the server with `--day-usd 13.0`. The stop-1 answer said 12; the 35a read raised part 1's cap to 13, and the script ties the server's day cap to it. Part 1 spent 10.02, so neither number bound.
- One `tool_check_failed` in 1a (A7 Arabic chat 2) and one in each 1b chat: the system's own check re-asked; every chat finished.

## Who answered each stop

None answered yet. This file is the question.
