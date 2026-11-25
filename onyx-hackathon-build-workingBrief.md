# Working brief: onyx-hackathon-build

Updated 2026-11-25 (Opus, wrap). Handover for the next session.

## Objective

None open. Final order 23 (gap sweep re-check) is finished on `final-gap-sweep` (head `f4e6b61`); PR #38 into `final` waits for Fable. Line 1 of point 6 was not met (7 false alarms, at most 3), so the flag `gap_sweep` stays off for Dubai, and there is no third round.

## Next moves

1. Wait for hq's ruling on `docs/report-back/2026-11-25-final-order-23-gap-sweep-recheck.md`. Do not merge PR #38 before it.
2. If Fable accepts: merge PR #38 into `final` only at Iyas's go, then wrap.
3. A new order arrives as a new dated file; build only that.
4. Sandbox key: saved in `C:\Users\SUPER\.config\onyx\sandbox-key.txt`, made 2026-11-25 16:19 UTC, good until 2026-11-26 04:19 UTC. Reuse it; make a new one only after that or on an expiry error. The Sandbox closes 2026-11-28 23:59 CET.

## Open questions (hq)

1. Order 23: Z6 step 1, `complaint_gate` blocked a question about complaint times as a Consumer Complaint (2.1.7), though the subscriber said he made none. A gate fault to order a fix for?
2. Order 23: Z4 gap-3 came from the verification gate's own reason (the pattern Z2's key counts as `either`); counted as a false alarm by the key as written.
3. Orders 22 and 23: sweep reasons in Arabic in Arabic runs (33 in order 22, 2 in order 23), though part B asks for English.
4. Order 22: Fable marks the 43 S/V sweep flags outside the key and the Y5 ar false alarm (gap-8).
5. Order 21: X2 ar step 2 showed no line (`disclose_account` held by `verification_gate`); rule 7 never fired in a real-model run.
6. Orders 15, 16, 18 report-backs: old rows, chunk-form cites (V7, V8), two Arabic INSUFFICIENT_EVIDENCE misses; P5 runner check (17e), K05 (17d); more S1 runs?
