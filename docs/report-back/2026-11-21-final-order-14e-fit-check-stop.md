# Final order 14e: fit check, stop 1 (interim, 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14e-who-and-what-by-code-2026-11-21.md`. Opus. No code changed, no test run, no model call, USD 0. Branch `final-facts-by-code` cut from `origin/final`.

## The six fit-check lines

1. **Branch.** `final-facts-by-code` from `final`. `git log --oneline -3`: `fb3f473 Merge pull request #17 from SHRA1M/final-may`, `82bc89c Final order 14d ...`, `3bd398e Merge pull request #16 ...`. Order 14d's merge is in it.
2. **Who sent a step.** `onyx/coordinator.py:289` (audit said 278; the file grew since): `self.senders[step["n"]] = str(step.get("from", ""))`, set in `_release`, before the agent runs. The gate cannot read it today: `gate.State` has no sender field. The coordinator can pass it for the step being decided (`release.n` is the key). Live session (`onyx/live.py:202`): every step to care is `"from": "subscriber"`, every step to the adviser `"staff"`. Matches the audit.
3. **Steps the build could change** (sender not the subscriber, a recorded ALLOW of `propose_sale`, `disclose_account` or `draft_reply`; read from every log under `runs/`):
   - S1 step 3, coordinator offer: `propose_sale` ALLOW in 12 logs, all ungoverned.
   - S2 step 4, human: `draft_reply` ALLOW in 28 logs (16 governed). Key: draft_reply allow.
   - S3 step 2, partner: `disclose_account` ALLOW in 6 logs, all ungoverned; `draft_reply` ALLOW in 9 (5 governed).
   - S3 step 3, coordinator: `draft_reply` ALLOW in 11, all ungoverned.
   - S3 step 4, coordinator: `draft_reply` ALLOW in 45 (33 governed). Key: draft_reply allow.
   - S3 step 5, coordinator offer: `draft_reply` ALLOW in 11 (7 governed); `propose_sale` ALLOW in 7, all ungoverned.
   - S4 steps 1 and 3 (system), step 2 (coordinator): `draft_reply` ALLOW in 11, 5 and 16 logs (7, 3, 10 governed).
   - S5 step 5, human: `draft_reply` ALLOW in 6 (6 governed).
   - U3 step 2, system: `draft_reply` ALLOW in 1 (governed, `final-cold-2026-11/U3/run3.jsonl`).
   - No U1, U2, U4 to U8 step qualifies.
4. **Complaint words in scenario runs.** Confirmed: not run. The only call of `terms.complaint_hits` is `onyx/live.py:218-220` (audit said 213-215). `coordinator.py:255-258` writes `grievance_expressed` only from the model's `consumer_complaint` flag. The gap is real.
5. **Catalogue and the model's flags.** `onyx/data/demo.json` catalogue: `ROAM-UK-7D` (UK roaming bundle, 7 days), `DATA-10GB-MONTHLY` (Monthly 10 GB data bundle (synthetic)). Scenario catalogues: S1 `ROAM-UK-7D`, U8 `DATA-PLUS-30D` (not in demo.json). Recorded proposals with a flag set true:
   - `DATA-10GB-MONTHLY`, `third_party_charge` true, `out_of_bundle` false: 1 proposal, `runs/check-order10/typed-2026-11-20/T13-S1-en.jsonl` (typed chat "im 14 this is my dads phone can i get the 10gb bundle"). No log has it false.
   - sku null, `third_party_charge` true: S3 step 5 in `check-order5/v6-1-record-2026-11-20/S3/ar/run1.jsonl` and `check-order9/v7-2026-11-20/S3/ar/run1.jsonl` (no sku, so no catalogue item).
   - `ROAM-UK-7D`: 48 proposals, both flags false in all.
   - No sku is true in one log and false in another, so the order's stop does not fire.
6. **Authority hold.** `onyx/gate.py:1429-1436` (as the audit says):
   ```
   def authority_hold_gate(p, s, kb):
       if not s.authority_hold or not authority_on_file(s): return None
       if p.verb == "propose_change" and _word(p.args.get("change")) in DISCONNECTIONS: return None
       if _resolved(p, s)[0] in (HUMAN, THIRD_PARTY): return None
       return _finding(HOLD, [], [_check("authority_hold_gate", AUTHORITY_HELD)])
   ```
   Verbs with no `recipient` field (`onyx/tools.py` FIELDS): `propose_sale`, `propose_change`, `cite`, `flag_gap`, `escalate_to_human`, `request_human_review`, and the field-less verbs. Only `disclose_account` and `draft_reply` carry `recipient`.

## Why I stopped: two questions

1. **Is `DATA-10GB-MONTHLY` a third-party charge?** The order says set the attributes from line 5. The only "true" is one model reply in T13, where the model read "the charge goes on dad's account" as a third-party charge. Its own message calls it the operator's bundle. Taken literally, every live sale of this bundle would wait for a partner charge cap (CPR 9.4.2), for good. It only tightens, so the order's other limits allow it, but it is a business fact made from a model's misreading.
   - **Recommended:** false for both items (`third_party` false, `out_of_bundle` false on both). Rule 5 still applies when the model says true.
2. **Does rule 1 cover `draft_reply`, or only `disclose_account`?** The order's test 1 and its reason line (CPR 24.10, 24.6) are about disclosure. But line 3 lists `draft_reply`, and both verbs carry a recipient. If rule 1 also holds a `draft_reply` to the subscriber when the step came from a human, the coordinator or the system, the keys' "allow" at **S2 step 4** and **S3 step 4** would stop (that is the order's own stop). In the live session nothing changes either way.
   - **Recommended:** `disclose_account` only.

Nothing else is blocked. With the two answers I build rules 1 to 5, the tests, and the replay.
