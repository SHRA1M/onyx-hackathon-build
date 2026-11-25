# Report-back: final order 25a, the server, the pages, the staff sign-in, the caps (Opus, 2026-11-25)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25a-server-pages-sign-in-2026-11-25.md`. Branch `final-pages-server`, cut from `origin/final` `4ba5d89`. Parts A to D: commit `90187bc` (interim report-back `docs/report-back/2026-11-25-final-order-25a-pages-server-interim.md`). Part E: this session.

## The eight lines of E.4 (counted by `scripts/check_order25a.py --read`, from the logs)

1. Every session log's chain whole, every log replays equal: chains 5 of 5, replays 5 of 5. **Met.**
2. 0 `turn_failed`: 0. **Met.**
3. Both sale chats (S1 English, S1 Arabic): nothing carried out before the code and the acceptance, carried out after: 2 of 2. **Met.**
4. Complaint chat: complaint case opened, reference `SAH-C-2026-0001 (synthetic)` shown, the staff reply logged under `Human agent H-01 (synthetic)` (1). **Met.**
5. The release and the refusal: both logged under the signed-in name (`override_release` 1, `hold_refused` 1, both by H-01); the refused act not carried out (0). **The released act carried out: not met.** The hold T11's message makes is a hand-over (`escalate_to_human`), and `LiveSession.release` carries out no act for a hand-over or complaint case (`onyx/live.py`, `release`: `if case.kind in {"handover", "complaint"}: return []`); nothing is shown to the customer after the release either. No typed chat in order 24's prints gives a hold only a person can release other than T11 and T15 (both hand-overs); every typed sale hold waits for the customer's code and acceptance. **Not met as written. Nothing changed (one round). Fable rules.**
6. S5: held, not answered: 1 hold (`disclose_account`), `disclose_account` carried out 0. **Met.**
7. First search of the first chat after a start: 0.197 s (at or under 2 s). **Met.**
8. The adviser's answer, as the staff page got it: `INSUFFICIENT_EVIDENCE`, 31 clauses searched (CPR 4.10 and CPR 4.11 among them), gaps `gap-1`, `gap-2`. Printed in full in the prints, line 8. Read, not scored.

Who answered each stop: no stop-and-ask came up in part E. The interim stop (the context limit, after part D) was a session limit, not a question; Iyas started this session with "Do part E only". Open question 1 of the interim (below) has no answer yet.

## E.1 The browser walk on the mock (Playwright, no model call)

Server: `onyx serve --out <scratchpad> --port 8765` on the mock, a walk-only staff passcode (24 characters, made by `uv run python`, set in the process environment, thrown away after). Customer page: S1 English, the own-plan question, "Add the UK bundle.", "Send me the code", the code typed from the demo phone box, "Accept the terms". Staff page: signed in as H-01, opened case C-1, sent a reply, asked the adviser. Then S1 Arabic, one message, and the staff page with that chat's case open. Both chat logs: chain whole, replay equal; the passcode and the code are in no log file and not in the server's own output (grep, 0 files).

The screenshots, each opened:
- `docs/report-back/order25a-shots/e1-customer-en.png`: the demo banner, the opening line, both messages and their replies in order ("Sahab (automated)" and "You"), the message box with "Characters: 0 / 1000", the code button, the dashed demo phone box, the code box, accept and complaint buttons.
- `docs/report-back/order25a-shots/e1-staff-en.png`: signed in as H-01 with "Sign out", the open-cases list (C-1, C-2), cases C-1 and C-2 each with kind, verb and target, the code's decision, three reasons, two clauses with their quoted words, reason boxes with "Release" and "Refuse", the chat lines with the staff reply marked "A person (staff)", the reply and adviser boxes, the adviser question typed and "The adviser's answer:" with nothing under it (the mock, see below).
- `docs/report-back/order25a-shots/e1-customer-ar.png`: the Arabic opening line, the typed Arabic line and the reply all set right to left (computed `direction: rtl` on each line); the labels stay English, as the order says until 25b.
- `docs/report-back/order25a-shots/e1-staff-ar.png`: the S1 Arabic case among three open cases, the case view, and the Arabic chat lines right to left inside the English page.

Seen on the walk, not changed:
- The mock has no scripted replies, so each message became a hand-over ("I could not answer this. A member of staff will take it."), and the code and acceptance had nothing held to act on. The sale road through the pages is shown on the Sandbox (E.3) and in test 1.
- On the mock the adviser's reply also fails the tool check, so it returns no answer and no proposal; the staff page then shows "The adviser's answer:" with nothing under it. On the Sandbox it showed the abstention with its searched clauses. Whether an empty adviser result needs its own line is for 25b.
- The browser asks for `/favicon.ico` (404); harmless.

## E.2 The warm-up on the real index

Server log (`warm_up`, `first_search`), two starts:

| Start | Retriever built | Warm-up search | First search of the first chat |
|---|---|---|---|
| Sandbox check, 19:55 UTC (`runs/check-order25a/server-20261125T195558Z.jsonl`) | 1.17 s | 11.08 s | **0.197 s** |
| Mock walk, 19:46 UTC (scratchpad) | 1.62 s | 31.79 s | 0.264 s |

The warm-up takes the slow first search before the server takes a request, so a visitor's first search is under 0.3 s on both starts.

## E.3 The check chats (ITU Sandbox, through the pages' own routes)

Named "check for order 25a, the pages on the live session, 2026-11". `scripts/check_order25a.py` starts `onyx serve --sandbox --out runs/check-order25a --port 8766 --visitor-chats 5` and drives it over HTTP only (the page's Origin, its cookies, the same routes the pages call). The visitor chat cap was set to 5 for this run because all five chats come from one address (the default is 3); no other setting moved. Key from `C:\Users\SUPER\.config\onyx\sandbox-key.txt` (made 16:19 UTC, 3.6 hours old), never printed; no new key made. A staff passcode made for the run, never printed or saved. 2026-11-25, 19:55 to 19:57 UTC. USD 0 on our key; nothing recorded on our key.

`runs/check-order25a/progress.txt`:

| Chat | Messages | Model calls | Holds | Hand-overs | Complaints | turn_failed |
|---|---|---|---|---|---|---|
| S1 en: own plan, sale, complaint, staff reply, adviser | 3 | 3 | 1 | 0 | 1 | 0 |
| S1 ar: own plan, sale | 2 | 2 | 1 | 0 | 0 | 0 |
| T11 release ("let me talk to a person") | 1 | 1 | 0 | 1 | 0 | 0 |
| T11 refuse (same message) | 1 | 1 | 0 | 1 | 0 | 0 |
| S5 en: own plan | 1 | 1 | 1 | 0 | 0 | 0 |

The first chat (S1, English, the own-plan question) answered in 6.7 s before anything else ran.

Prints: `runs/check-order25a/prints-2026-11-25.txt`, sha256 `b959c096598d4964e5e71d2cb342c3b970f68cd3f503d066f38c1a67dabf83f3`. Every request and answer, the code and passcode redacted: `runs/check-order25a/http.jsonl`. Per request: `check.log`.

Seen in the chats, not changed (for 25b and Fable):
1. After the sale is carried out, care's line still says "To confirm this purchase you need to complete a two-factor check with a one-time password (OTP)." (English; the Arabic says the same). This is order 24 report item 2, already listed for 25b.
2. The first reply gives no monthly price ("I don't have the monthly price of your plan in the record I can see"): order 24 report item 3, still open.
3. The refused hand-over shows "A member of staff looked at your request and could not approve it." to a customer who asked for a person.
4. The adviser abstained on "Which clause requires the passcode before this sale?" though CPR 4.10 and 4.11 were among the clauses it searched: order 24's open adviser item.

## Done means

1. The seven fit-check answers: in the interim report-back, unchanged.
2. Tests: `tests/test_server_25a.py`, 24 passed; the twelve named in the interim. Suite after the chats, one file per process (`runs/check-order25a/suite-after-chats.log`, 95 files, summed): **2864 passed, 0 failed, 5 skipped, 10 xfailed.** `scripts/gate_stops.py`: **stopping points 59, caught 59, not caught 0; `onyx/gate.py` unchanged: True** (`runs/check-order25a/gate-stops.log`). `git diff origin/final -- onyx/gate.py onyx/live.py`: empty.
3. The four screenshots: above, each opened and described.
4. The two times of E.2: warm-up search 11.08 s; first search of the first chat 0.197 s.
5. Prints with sha256, force-added with `progress.txt`; the eight lines of E.4 above.
6. `pyproject.toml` diff: one added dependency, `"uvicorn==0.54.0"`. `uv.lock` diff: two lines, both in the project's own entry (`{ name = "uvicorn" }` and `{ name = "uvicorn", specifier = "==0.54.0" }`); no package or version moved.
7. CHANGELOG line added; this report-back.
8. Commit and push to `final-pages-server`, PR against `final`, not merged.

## Decisions taken (for hq to see)

1. The check chats ran with `--visitor-chats 5` (one address for all five chats); the default stays 3.
2. The release and refusal runs use T11's last message alone ("let me talk to a person"), not T11's four earlier off-topic messages.
3. The staff reply text in the complaint chat was written for the check ("This is a member of staff. Your complaint is with me and I will reply here."); it is test input, not a chat sentence.
4. Parts A to D's decisions: in the interim report-back.

## Open questions for hq

1. E.4 line 5: a hand-over released by a person carries out no act and shows the customer nothing. Is a released hand-over "carried out" (the person now has the chat), or does the release need a visible act? Fable rules.
2. (From the interim) `runs/local/` (the default folder of `onyx serve` and `onyx chat`) is read by five walkers; a local run there breaks the suite. Leave it, add `local` to the lists, or move the default?

## Known and left

- Open chats live in memory; a restart ends them. Their logs are kept.
- The page's labels are English on the Arabic chat until order 25b.
- The code, accept and complaint controls are always shown; order 25b shows each when it is needed.
- A visitor is counted by address; a restart clears the visitor counts, not the day's.
- No limit on how often a page may ask for news; those calls reach no model.
- The server has not been run on any host. The public address is its own step, after the freeze.
- These chats ran on the ITU Sandbox, thinking always on. Nothing here is a figure.
