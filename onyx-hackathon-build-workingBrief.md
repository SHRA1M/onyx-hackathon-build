# Working brief: onyx-hackathon-build

Updated 2026-11-29 (Opus, wrap, on `final-choice-not-noted`). Handover for the next session.

## Objective

None open here. Final order 33 with amendment 1 is finished: report-back `docs/report-back/2026-11-29-final-order-33-choice-not-noted.md`. PR #50 into `final` is open, not merged.

## Where it stands

- Care prompt v6.8 is the live default. 17 chats on our key, USD 1.39: every count met the bar.
- For Fable: the 13 hidden care messages (A1 chat 1 names 'consent to share your number with partner banks'), and the C2 terms sentence.

## Next moves

1. Wait for hq: Fable reads the report and rules on PR #50.
2. Build only from that new order. Do not merge PR #50 before then.

## Notes

- The Sandbox is closed. Model calls now go on our key (`.env`), each with a cost estimate and Iyas's go.
- Run the full suite in foreground chunks; a background run is stopped when memory is low.
