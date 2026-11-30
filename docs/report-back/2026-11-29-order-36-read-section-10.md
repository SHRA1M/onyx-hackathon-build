# Report-back: order 36 read, section 10 (2026-11-29)

Answers `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-36-read-ruling-2026-11-29-fable.md`, section 10. Built on Opus. No model call, nothing changed under `onyx/`, no test edited, no Arabic written.

## What was done

1. **Push and PR.** Branch `final-answer-beside-gap` pushed (it was 4 commits ahead, not 3: the wrap commit `cc63289` came after the read). PR #54 opened into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/54
2. **The held-answer shot (section 6).** `docs/report-back/order36-shots/staff-adviser-held-en.png`, made by the new `scripts/walk_held_answer_36.py` on the mock, from the recorded English L1 reply (`runs/freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261130T000021Z-8a68f4f9.jsonl`, step `chat-S1-2`), the way `scripts/walk_beside_gap_36.py` made print 8. One line added to the order 36 report-back (item 9).
3. **What the page shows.** The sentence, under the line "Held by code for a person. Read the reason below and check the answer against the quoted clause before you rely on it.", with the clause `tdra-cpr-v2-en:26.16.1`, its quote, and under "What the code found": "the message promises 3 days; no cited rule states it; held for a person". The answer is not hidden, not shown as passed, and there is no error. The section 6 condition for the tag is met.
4. **Merge: not done.** The `gh pr merge 54 --merge` call was refused by this session's permission check. The merge waits for Iyas to do it or allow it.

## Things to know

- CI "reproduce" shows red on PR #54. The job never started: "recent account payments have failed or your spending limit needs to be increased". This is the GitHub billing block that has stopped Actions since 2026-11-25 (background, traps). `final` shows the same failure. It says nothing about the code.
- The first run of the script failed: the page's security rule (CSP, no `unsafe-eval`) blocks Playwright's `wait_for_function`. Changed to a plain selector wait; the second run worked.

## Open for hq

None from this task. The tag and the steps after it follow the freeze rulings already written.
