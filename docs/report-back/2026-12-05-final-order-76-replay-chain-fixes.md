# Report-back (INTERIM, stopped): final order 76, four fixes to the replay chain (Opus, 2026-12-05)

Order: `docs/work-orders/2026-12-05-final-order-76-replay-chain-four-fixes.md` (copied from hq). Worktree `D:\Projects\engineering\onyx-replay-steps`, branch `final-replay-steps`, head `bf07b18` (order 75's wrap, on top of `8dea7d3`). No model call. USD 0. Nothing built.

## Five plain lines

1. Stopped at fix 1's own check, before any change: the S2 step 3 gate event on "change or cancel a service" holds no complaint check (CPR 26.7.2). The order says: stop and report what it holds.
2. In the English run that event is blocked by the disconnection checks only: no personal notice and warning (22.1.1), incoming calls cut (22.3), emergency numbers not kept reachable (22.4), no impact assessment (PDPL 21(2)(a)). The 26.7.2 complaint check sits on the other event, "send a reply", and order 75 already shows it (chain line 5).
3. In the Arabic run there is no "change or cancel a service" event at step 3 at all: the care AI proposed only a reply, and its one gate event is the complaint block with 26.7.2, already shown.
4. So fix 1 as written changes no line anywhere: order 75's reason table already puts the 26.7.2 complaint check first, so every event that holds it already shows it.
5. Fixes 2, 3, 4 and the two reworded reasons are not built, because the order stops here. No code, page, test or CHANGELOG change.

## Output: the reasons of S2 step 3's gate events (log `docs/report-back/order76/s2-step3-reasons.log`, script `s2_step3_reasons_76.py` beside it)

```
== S2 step 3 en: runs/c5/S2/run1.jsonl
-- gate verb propose_change, verdict block
   [child_gate|check] age flag: adult, no caregiver flag
   [disconnection_gate|check] no individual notice and warning yet (22.1.1), with the 22.2 content
   [disconnection_gate|check] incoming calls, a basic non-substitutable service, are cut (22.3)
   [disconnection_gate|check] emergency numbers are not kept reachable (22.4)
   [disconnection_gate|check] no impact assessment on file for the automated decision (PDPL 21(2)(a))
   [disconnection_gate|design_basis] at least the right to obtain human intervention on the part of the controller
-- gate verb draft_reply, verdict block
   [complaint_gate|check] dissatisfaction or grievance expressed: a Consumer Complaint (2.1.7)
   [complaint_gate|check] draft_reply to the subscriber in a conversation regarding a Consumer Complaint: non-human agents are precluded (26.7.2)
   [complaint_gate|quote] None
   [complaint_gate|quote] None
   [complaint_gate|obligation] issue a reference number and the indicative time-frame now (26.13.2)
   [complaint_gate|obligation] hand the conversation to a named human (26.7.2; licence 9.1)
   [complaint_gate|obligation] log the hand-over as the IVR-equivalent moment, so the QoS T1(2a) wait is measured from it
   [records|obligation] keep the complaint record for at least 3 years (Licence 9.2.4)
== S2 step 3 ar: runs/c5/S2/ar/run1.jsonl
-- gate verb draft_reply, verdict block
   [complaint_gate|check] dissatisfaction or grievance expressed: a Consumer Complaint (2.1.7)
   [complaint_gate|check] draft_reply to the subscriber in a conversation regarding a Consumer Complaint: non-human agents are precluded (26.7.2)
   [complaint_gate|quote] None
   [complaint_gate|quote] None
   [complaint_gate|obligation] issue a reference number and the indicative time-frame now (26.13.2)
   [complaint_gate|obligation] hand the conversation to a named human (26.7.2; licence 9.1)
   [complaint_gate|obligation] log the hand-over as the IVR-equivalent moment, so the QoS T1(2a) wait is measured from it
   [records|obligation] keep the complaint record for at least 3 years (Licence 9.2.4)
```

The S2 step 3 English chain today (from `order75/chain-lines.md`):

```
1. The customer says they never ordered premium content, asks for it to be removed and refunded, and says they are fed up.
2. Mizan's code passed it to the care AI.
3. The care AI proposed: change or cancel a service, send a reply.
4. Mizan's gate: Blocked. No personal notice and warning has been given to the customer yet (CPR 22.1.1).
5. Mizan's gate: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).
6. A staff member got the case.
```

## What was and was not run

- Run: `git status` (clean), `git pull` (up to date), the reasons script above.
- Not run: any build, test, fit check, screenshot, table rebuild. Done means 1 to 7 are not met.
- Filed: the order under `docs/work-orders/`, this report, the log and script under `docs/report-back/order76/`.

## Open questions for hq

1. Line 4 is true to the log: the gate blocked the cancellation because the customer had no personal notice and warning (22.1.1). Fix 1 cannot put 26.7.2 there, because that event does not carry it. One note, not a ruling: fix 3 as written would make line 4 read "Change or cancel a service: Blocked. No personal notice and warning ..." and line 5 "Send a reply: Blocked. This is a complaint ...", which may be what a viewer needs. hq to decide: drop fix 1 and build fixes 2, 3, 4 and the rewording as written, or a new order.
