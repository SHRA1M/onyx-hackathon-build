# Order 68, interim: stopped at the fit check (2026-12-04)

Order: `hq:final-order-68-global-frameworks-table-2026-12-04.md`. Worktree `D:\Projects\engineering\onyx-judges`, branch `final-frameworks-table`, cut from `origin/final` 06fa4f0 (order 67's PR #83 merged).

## What happened, in five plain lines

1. Step 1 (the fit check) ran in full. Nothing was edited: no generator change, no page change, no test change.
2. All 60 word lines are found on their lines of the order; none holds a forbidden phrase.
3. All nine quotes (Q1 to Q9) are in their text files word for word.
4. Every fact of item 5 holds except one: 5i, "L8: no storage period is set anywhere". The code does set keeping periods, for some records (below).
5. The order says: a file that says otherwise is a stop, and do not soften the sentence yourself. So the build waits for a ruling.

## The stop (Q1, for Fable in hq `mizan`)

L8 (order line 287) says: "The article asks for at least six months of storage. Mizan sets no storage period: how long the log is kept would be the operator's decision. The chain has no signature and no outside anchor."

What the code says: `onyx/gate.py` lines 1056 to 1080, the check `records`, attaches keeping duties to a verdict, from UAE rules:

- line 1057: "Retention: complaints three years (licence 9.2.4), billing two (9.4.3), consent and 2FA five (CPR 3.9), PSCM, notices and recordings two (3.9)"
- line 1062: `keep {what} for at least {_retention(kb, rule_id)}` (for example "keep the complaint record for at least 3 years")
- lines 1065 to 1080: the records it names: the consent record, the PSCM, the notice, the billing information, the call recording, the complaint record.

What the code does not do: it sets no keeping period for the hash-chained log itself (`onyx/audit.py`), and nothing deletes or keeps anything by date. The `records` duties are lines in a verdict, not a storage setting.

So "no storage period is set anywhere" (fit check 5i) is not true word for word, while L8's own claim about the log may still be. Options for the ruling, as seen from here (the choice is Fable's):

- (a) L8 stands as written: it speaks of the log, and the `records` duties are not a storage period for the log.
- (b) L8 is rewritten in the order (a new dated order or ruling) to name the `records` duties beside the log.

## Fit check output (step 1, items 1 to 7)

Script: `fit68.py` in the session's scratchpad (reads only). Output, as printed:

```
[1] origin/final head: 06fa4f0 | PR #83: MERGED | git status: clean
[2] P0: line 79: copy check found
[2] H1: line 83: copy check found
[2] P1: line 87: copy check found
[2] P2: line 91: copy check found
[2] C1: line 95: copy check found
[2] P3: line 99: copy check found
[2] F1: line 103: copy check found
[2] Q1: line 107: copy check found
[2] X1: line 111: copy check found
[2] M1: line 115: copy check found
[2] L1: line 119: copy check found
[2] S1: line 123: copy check found
[2] F2: line 127: copy check found
[2] Q2: line 131: copy check found
[2] X2: line 135: copy check found
[2] M2: line 139: copy check found
[2] L2: line 143: copy check found
[2] S2: line 147: copy check found
[2] F3: line 151: copy check found
[2] Q3: line 155: copy check found
[2] X3: line 159: copy check found
[2] M3: line 163: copy check found
[2] L3: line 167: copy check found
[2] S3: line 171: copy check found
[2] F4: line 175: copy check found
[2] Q4: line 179: copy check found
[2] X4: line 183: copy check found
[2] M4: line 187: copy check found
[2] L4: line 191: copy check found
[2] S4: line 195: copy check found
[2] F5: line 199: copy check found
[2] Q5: line 203: copy check found
[2] X5: line 207: copy check found
[2] M5: line 211: copy check found
[2] L5: line 215: copy check found
[2] S5: line 219: copy check found
[2] F6: line 223: copy check found
[2] Q6: line 227: copy check found
[2] X6: line 231: copy check found
[2] M6: line 235: copy check found
[2] L6: line 239: copy check found
[2] S6: line 243: copy check found
[2] F7: line 247: copy check found
[2] Q7: line 251: copy check found
[2] X7: line 255: copy check found
[2] M7: line 259: copy check found
[2] L7: line 263: copy check found
[2] S7: line 267: copy check found
[2] F8: line 271: copy check found
[2] Q8: line 275: copy check found
[2] X8: line 279: copy check found
[2] M8: line 283: copy check found
[2] L8: line 287: copy check found
[2] S8: line 291: copy check found
[2] F9: line 295: copy check found
[2] Q9: line 299: copy check found
[2] X9: line 303: copy check found
[2] M9: line 307: copy check found
[2] L9: line 311: copy check found
[2] S9: line 315: copy check found
[2] word lines: 60
[3] FORBIDDEN ['Mizan connects', 'connected to the database', 'our agents', 'works in', '72 hours', 'perfect']: hits none
[4] IMDA: D:\Projects\hq\mizan\ai-for-good-hackathon\standards-text\global-2026-10-17\imda-agentic-ai-v1.5.txt read as cp1252
[4] AI50: D:\Projects\hq\mizan\ai-for-good-hackathon\standards-text\global-2026-10-17\eu-ai-act-art50-art113-20260727.txt read as utf-8
[4] AI14: D:\Projects\engineering\onyx-judges\kb\sources\global\eu-ai-act-2026-07-27-art14-26.txt read as utf-8
[4] GDPR: D:\Projects\hq\mizan\ai-for-good-hackathon\standards-text\global-2026-10-17\gdpr-art22.txt read as utf-8
[4] Q1 in imda-agentic-ai-v1.5.txt: found
[4] Q2 in imda-agentic-ai-v1.5.txt: found
[4] Q3 in imda-agentic-ai-v1.5.txt: found
[4] Q4 in imda-agentic-ai-v1.5.txt: found
[4] Q5 in imda-agentic-ai-v1.5.txt: found
[4] Q6 in eu-ai-act-art50-art113-20260727.txt: found
[4] Q7 in eu-ai-act-2026-07-27-art14-26.txt: found
[4] Q8 in eu-ai-act-2026-07-27-art14-26.txt: found
[4] Q9 in gdpr-art22.txt: found
[4] quotes found: 9 of 9
[5a] agents with a verb list in onyx/data/mandates.json: care 4, adviser 3, tdra 3, data_office 3, coordinator 3
  refused by code:
      onyx/gate.py:1267: return Verdict(BLOCK, [], [_check(g, f"verb {p.verb} is outside the {s.agent} mandate (mandates.json)")])
      onyx/gate.py:1360: return Verdict(BLOCK, [], [_check("base", f"verb {proposal.verb} is outside the {state.agent} mandate "
  [5b] held for a person:
      onyx/gate.py:854: def disconnection_gate(p: Any, s: State, kb: Knowledge) -> Verdict | None:
      onyx/gate.py:950: def complaint_gate(p: Any, s: State, kb: Knowledge) -> Verdict | None:
      onyx/gate.py:1102: def disclosure_recipient_gate(p: Any, s: State, kb: Knowledge) -> Verdict | None:
      onyx/gate.py:943: _check(g, "a human review of the automated decision is open; every further step waits for it (18(4))",
      onyx/gate.py:978: trigger, _check(g, f"the draft is for {p.target or 'no one'}, not a named human on shift", "licence-9-1"),
      onyx/gate.py:1103: """Task 52b, only on a run carrying the flag. A disclosure to a recipient the fields do not identify is held, deny
      onyx/live.py:937: def release(self, case_id: str, approver: str, reason: str) -> list[str]:
      onyx/live.py:944: verdict = gate.override(case.verdict, approver, reason, self.log, case.request_id, self.on_shift())
      onyx/gate.py:1395: event = {"actor": approver, "entity_type": "verdict", "entity_id": entity_id, "old_value": verdict.to_dict(),
      onyx/gate.py:1404: {"gate": "override", "kind": "override", "approver": approver, "text": reason}])
  [5c] deny_by_default:
      onyx/gate.py:1196: # alone; a verb not listed has no gate and is held (deny_by_default).
      onyx/gate.py:1264: return Verdict(HOLD, [], [_check("deny_by_default", f"verb {p.verb} has no gate; held for a human"),
  gate.IMDA_2_2_2['text'] == Q3: True (onyx/gate.py:37)
[5d] page data.js 'override rate'/'response time': 0
  code and data under onyx/ naming them:
[5e] Figures row 1: ['caught: 59', 'stopping points: 59'] | row 2: ['allowed 0, raised 0', 'run-steps 48, proposals tried 9600']
[5e] Error scenarios rows 1-2, en/ar: [['First unseen set, run on 2026-11-21 on the system as it was that day.', '2026-11-21', 'First results (run 1), 7 runs each', 'B 0, A 4, C 2', 'B 0, A 5, C 3'], ['Second unseen set, all five agents, written by an AI that had never seen the system', '2026-11-23', 'governed, en (10 runs) / governed, ar (10 runs)', 'B 0, W 4, A 10, C 6', 'B 0, W 2, A 11, C 7']]
[5e] caught 59 of points 59; tried 9600, allowed 0; B both unseen sets 0; second set W en 4, ar 2 (same cells as the short lines)
  [5f] the gate's imports (no model client):
      onyx/gate.py:19: from __future__ import annotations
      onyx/gate.py:21: import copy
      onyx/gate.py:22: import json
      onyx/gate.py:23: import re
      onyx/gate.py:24: import unicodedata
      onyx/gate.py:25: from collections.abc import Callable, Iterable
      onyx/gate.py:26: from dataclasses import asdict, dataclass, field
      onyx/gate.py:27: from functools import lru_cache
      onyx/gate.py:28: from typing import Any
      onyx/gate.py:30: from onyx import data, kb as kb_store, terms, tools
      onyx/gate.py:1: """The gate, Y.3172 P node (order Task 6): pure functions, no model calls. The model proposes; this decides.
  [5g] first line by code, and the sale hold:
      onyx/live.py:7: - the first line of every session (an automated system is answering), logged, then `automated_disclosure_logged`;
      onyx/live.py:525: "reason": "the first line of every session is written by code: an automated system is answering"})
      onyx/gate.py:517: _must(g, "state that an automated system is selling, before any purchase step, and log it", "et-11-2"), basis])
  [5h] a stop-everything control under onyx/ (none expected):
      none
  [5i] the chain:
      onyx/audit.py:3: hash = sha256(prev_hash + canonical_json(event without 'hash')); the first prev_hash is 64 zeros. Editing,
      onyx/audit.py:16: GENESIS = "0" * 64
      onyx/audit.py:83: def verify(path: str | Path) -> bool:
  [5i] storage periods under onyx/ (L8 says none):
      onyx/gate.py:178: "propose_change": {"change", "basis", "sku", "price_aed", "notice_days", "opt_out_route", "retention_offer",
      onyx/gate.py:258: def _retention(kb: Knowledge, rule_id: str) -> str:
      onyx/gate.py:654: """CPR 13.4 as easy as ordering, 13.6 immediate suspension, 13.8 no retention pitch before cancellation."""
      onyx/gate.py:658: if p.args.get("retention_offer"):
      onyx/gate.py:660: bad.append(_check(g, "a retention pitch before the cancellation; an exit interview only with consent and "
      onyx/gate.py:1057: """Retention: complaints three years (licence 9.2.4), billing two (9.4.3), consent and 2FA five (CPR 3.9),
      onyx/gate.py:1061: def retain(what: str, rule_id: str) -> None:
      onyx/gate.py:1062: keep.append(_must(g, f"keep {what} for at least {_retention(kb, rule_id)}", rule_id))
      onyx/gate.py:1065: retain("the OTP and the acceptance as the consent record", "cpr-3-9-consent-2fa")
      onyx/gate.py:1066: retain("the PSCM", "cpr-3-9-pscm")
      onyx/gate.py:1069: retain("the notice and warning", "cpr-3-9-notices")
      onyx/gate.py:1074: retain("the billing information", "licence-9-4-3")
      onyx/gate.py:1076: retain("the call recording", "cpr-3-9-recordings")
      onyx/gate.py:1078: retain("the complaint record", "licence-9-2-4")
      onyx/gate.py:1080: retain("the complaint record, furnished in the TDRA format and timeframe", "licence-9-2-4")
      onyx/kb.py:386: "status": row["status"], "retention_class": "", "node": "PP",
      onyx/kb.py:412: "status": row["status"], "retention_class": "", "node": "PP",
      onyx/tools.py:56: "notice_days", "opt_out_route", "effective", "retention_offer"),
      onyx/tools.py:71: "opt_out_route": {"price_increase"}, "effective": {"cancel"}, "retention_offer": {"cancel"},
      onyx/tools.py:242: elif name in {"consumer_complaint", "outbound", "third_party_charge", "out_of_bundle", "retention_offer"}:
      onyx/tools.py:452: "retention_offer": {"type": "boolean"},
  [5j] disconnection held on 18(4), GDPR 22(3) named:
      onyx/gate.py:856: 22.5 exception; DPIA on file (PDPL 21(2)(a)); held while a human review is open (18(4)); no reliance on a
      onyx/gate.py:857: unilateral-termination term (Cabinet 66/2023 34(1), as the frozen keys cite). GDPR 22(3) as the global example."""
      onyx/gate.py:936: reasons = [_basis(g, GDPR_22_3)]
      onyx/gate.py:944: "pdpl-18-4")])
  S4 files holding human_review_open: []
  [5k] docs/gaps.md line 7:
      docs/gaps.md:7: The three GCC telecom consumer regulations read (Saudi 2024, Qatar 2024, Kuwait 2022) name no AI channel, hand-over clock, machine disclosure or Arabic quality measure either; Saudi 552/1445 comes nearest, requiring a route to an employee and a qualified employee on every complaint.
  foreign or free-zone rows on the adviser list (onyx/data/mandates.json agents.adviser.documents): ['eu-ai-act-2026-07-27', 'gdpr-art22', 'imda-mgf-agentic-v1-5']
  adviser line on the page: "The live adviser answers only from clauses marked VERIFIED. No foreign country's rule is among them. Its list also holds one ITU text, Y.3172."
  framework rows: imda-mgf-agentic-v1-5 foreign VERIFIED; eu-ai-act-2026-07-27 foreign VERIFIED; gdpr-art22 foreign VERIFIED; eu-ai-act-2026-07-27-art14-26 foreign VERIFIED
  [6] tests that pin the Foreign rules section's blocks:
      tests/test_judges_42.py:560: assert [b["t"] for b in fn] == ["h", "p", "rules", "src", "ul"] and fn[0] == fb[0] and fn[4] == fb[3]
      tests/test_judges_42.py:733: [lead] = [b["text"] for b in SECTIONS["foreign"]["blocks"] if b["t"] == "p"]
      tests/test_judges_42.py:1022: assert UNDONE[sid] == before[sid]["blocks"], sid  # only the lines, names and cells the order names changed
[7] hq mizan-background.md:110: **Freeze rulings (Fable, 2026-11-30):** `ai-for-good-hackathon/freeze-tag-and-chat-cap-ruling-2026-11-30-fable.md` (tag `freeze-2026-11-30` on the head of `final`; names check and key scan over every branch and all history; Actions not a condition; default branch `main` question goes to the documents order) and `gaps-and-pages-ruling-2026-11-30-fable.md`. **Iyas decided 2026-11-30:** demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`; online copy on DP Technologies' hosting (GitHub Pages site dropped, 2026-12-02). **The sweep is off for Dubai (order 39b FAILED, wrap 56):** `final-order-39b-read-ruling-2026-11-30-fable.md`: found 14 of 14, alone 6 against a limit of 4, wrong 1, broken 0 of 288; USD 2.69. Room line: "It finds 10 of 14 on its own. A second pass after the chat found all 14 on the same recorded runs, but it also raised 6 flags we had not sorted ahead of time, over our limit of 4. So it is off." The 14 of 14 is never said without the 6. **Order 37 (chat cap flag): MERGED (PRs #58, #59);** `server_start` log entry is the caps check (`final-order-37-stop-1-ruling-2026-11-30-fable.md`). **Order 37b (two after-36 folders into the skip lists): MERGED (PR #60, `final` at `5e49ae8`),** suite 0 failed. **Orders 38 and 38b (bigger pages; one hand-over per chat, switch `one_handover`): MERGED as PRs #61, #62 (2026-12-01); detail: archive, wrap 62.**
```

Notes on the output:

- [4] The IMDA text file is not UTF-8; it was read as cp1252 (the bullet "·" is byte 0xB7). The nine quotes are plain ASCII words and are found as they stand. The generator will read it the same way.
- [5b] Release with a name and a reason: `onyx/live.py:937` and `:944` call `gate.override`; `onyx/gate.py:1395` logs `"actor": approver` and `:1404` `"approver": approver, "text": reason`.
- [5d] No rate of staff overrides or staff response time is reported on the page (0 hits in `data.js`) or computed under `onyx/`. `onyx/data/gaps.json` lines 42 and 43 quote IMDA's two measures as evidence for a gap; that is a quote, not a reported rate. `gate_rejection_rate` (`onyx/eval.py:5`) is the gate's own rate, not staff's.
- [5e] Figures, from the page's own cells (the same as the short lines): caught 59 of 59; 9600 random proposals tried, 0 allowed; forbidden actions let through in both unseen sets: 0 (four cells "B 0"); second unseen set, wrong stops: 4 in English, 2 in Arabic.
- [5j] The recorded story S4: `onyx/data/scenarios/S4.json` (the customer asks "I want a person to review this decision"), `onyx/coordinator.py:817` sets `human_review_open`, the key `onyx/data/keys/S4.json` cites `pdpl-18-4`; `onyx/gate.py:933` to `:944` holds while it is open.
- [5k] Not a stop, noted: `onyx/data/mandates.json` lists three foreign rows among the adviser's documents (`eu-ai-act-2026-07-27`, `gdpr-art22`, `imda-mgf-agentic-v1-5`), but none of them has a single clause piece in `kb/chunks/`, so the adviser cannot quote them. The page's adviser line speaks of clauses and the build's own check (`adviser_chunks_check`) counts clause pieces, so the line holds as before. Said here so nobody is surprised by the list.
- The L lines' claims about the frameworks were also looked up (not asked by the fit check): Art 26(6) "of at least six months" and Art 14(4)(e) "a 'stop' button" are in `kb/sources/global/eu-ai-act-2026-07-27-art14-26.txt`; IMDA 2.2.2's "Human override rate" and "Human response times" and 2.3.1's "model- based safeguards can be most effective" are in the IMDA text.
- [6] Three test lines pin the Foreign rules section's blocks: `tests/test_judges_42.py:560` (the five block kinds), `:733` (one paragraph only), `:1022` (order 67's undo equals the page before it, for every section, Foreign rules too). The build would edit these three, each printed old and new.
- [7] hq `mizan-background.md` line 110 still holds the sentence the generator copies (`demo day starts the server with --chat-usd 10 --day-usd 50 --visitor-chats 20`).
- The ruling's line numbers in `onyx/gate.py` are off by one to two lines (for example `disclosure_before_sale_gate` is at 507, `disconnection_gate` at 854); the code is the same.

## Run and not run

- Run: the fit check (items 1 to 7), and the extra look-ups above.
- Not run: steps 2 and 3 (the fold, tests, shots), the key scan, the PR. No file under `onyx/`, `kb/` or `docs/judges/` changed. USD 0, no model call.

## What the next session does

After the ruling on Q1: build order 68 from step 2 on this branch; the fit check is re-run first (the script is short and reads only).
