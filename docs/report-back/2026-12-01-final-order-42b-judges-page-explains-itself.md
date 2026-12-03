# Report-back: final order 42b, the judges' page explains itself (final)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42b-judges-page-short-lines-and-drawings-2026-12-01.md`.
Built on Opus 5.5, 2026-12-02, worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-page`, PR #66, on
head `da130bd`. No model call, USD 0. One round: nothing more changes before Iyas looks.

## In plain words

Each of the ten sections now opens with one short line and, in eight of them, something to look at: number tiles in
six, the Y.3172 row in Standards, the system map in Agents and reuse. Everything the page held before is still there,
word for word and in the same order, behind buttons named by what they hold. All buttons start closed.

## Iyas's three points

1. **A short thing first, a button on everything:** done. Each section: title, short line, tiles or drawing,
   "Open all" / "Close all", then its folds, all closed (`docs/judges/judges.js`, `render` and `fold`).
2. **Something to see in every place:** done where it explains. Tiles in Error scenarios, The law followed, Gaps,
   Figures, Security, Knowledge base; drawings in Standards and Agents. Foreign rules and Dialect and limits have none,
   as the order rules.
3. **The map for the agents:** done. Redrawn in Agents and reuse from `judges-map-source-2026-12-01.html`, with two
   results (Allow; Hold or Block), "Knowledge base", "161 clauses, 21 documents", and the seven lines in the closed fold
   "How to read the map".

## The ten short lines as built

| Section | Short line |
|---|---|
| Standards | Mizan is mapped node by node to ITU-T Y.3172. Of the 13 Readiness 2.0 dimensions, we claim five (6, 7, 8, 10, 11) with evidence from the running system and two (1, 13) from documents only, with no running system behind them; the other six we do not claim. |
| Error scenarios | Two sets of stories Mizan had never seen, in English and Arabic. In both, no barred act was allowed. The cost of the gate is wrong stops: 4 in English and 2 in Arabic, in the second set. |
| The law followed | Mizan follows 36 UAE instruments it has verified, cut into 154 clauses, 77 of them with Arabic. |
| Foreign rules | Where UAE law has a gap, this page names the foreign rule that sits beside it. A foreign rule is a design basis in the code, or in the documents only. The live adviser answers only from clauses marked VERIFIED. No foreign country's rule is among them. Its list also holds one ITU text, Y.3172. |
| Gaps in the law | We found 15 gaps in the law. In our 10 test chats, gaps came up 14 times, and Mizan spotted 10 of them during the chat. |
| Dialect and limits | The Arabic test lines are Modern Standard Arabic. Dialects, Jordanian included, are not measured. 18 known limits are listed below. |
| Figures | Every place where the gate can stop a step is tested: 59 of 59 caught. 9600 random proposals were thrown at it: 0 allowed. |
| Security | 11 controls are in place, each named with what the code does. Not built: masking beyond numbers and emails, a real identity check of the customer, a router. |
| Knowledge base and search | 108 documents on the list, 161 clauses, 77 with Arabic. On questions it had not seen, search alone found 26 of 97; with the fixed lists the AI was handed 92 of 97. |
| Agents and reuse | Mizan is not the agents. Mizan is the layer every agent must pass. 2 agents run in the live app: care, adviser. |

Tiles as built: Error scenarios "0"; The law followed 36, 154, 77; Gaps 15, "10 of 14"; Figures "59 of 59",
"0 of 9600", "92 of 97"; Security 11, 3; Knowledge base 108, 161, "92 of 97".

## Stops and who answered them

No stop arose. Fit check 5 (c) to (i) is yes for every verdict, fit check 4 shows the two endings only, every
condition held, no word outside the order and the source file was needed, and the map is whole at 1366 x 768. The
earlier rulings the page rests on are unchanged: `final-order-42-v2-stop-1-ruling-2026-12-01-fable.md` and
`final-order-42-v2-stop-2-ruling-2026-12-01-fable.md` (hq folder).

## Decisions taken in the build, for hq to confirm or change

1. **"The page's own sentence beginning X, copied whole"** was read as the whole paragraph or list line that begins
   with X. So Foreign rules carries all three sentences of the adviser line, Gaps both sentences, Dialect both. If hq
   meant the first sentence only, three lines get shorter; nothing else moves.
2. **The heading "Arabic dialects"** stays on the page as a bold line just above the short line (not folded, not
   removed), since the order makes it part of the short line and also says nothing is removed.
3. **The map, layout only:** three labels moved so they no longer sit under a box or across a line ("writes",
   "proposes", "clause, page, words"); the Hold or Block box is 20 units taller so its small line fits as two lines
   ("not sent;" / "a person handles it"). The map's spoken label (`aria-label`) is the source's caption. No word changed.
4. **Colours:** allow `#1a7f37` and hold `#914f2f`, the hex values in `onyx/pages/page.css:12`. Its `oklch` override
   for hold (line 17) is not copied, as `judges.css` keeps hex for every colour. No other colour was added. The Gates box
   uses the page's navy where the source had its own accent.
5. **Y.3172 row:** full names come from `kb/chunks/itu-t-y3172.jsonl:2` (source, collector, preprocessor, model, policy,
   distributor). SINK has no name in that form in the repo, so its box shows "SINK" and "log" only; the MLFO box shows
   its code only, the same way.
6. **Numbers as in their cells:** "9600" without a comma, agent names joined by commas ("care, adviser").
7. "Open all" and "Close all" also open and close the map's fold "How to read the map".
8. The arrow keys still move between sections when a fold button has the focus, as in 42 v2 (only the pane itself keeps
   the arrows).
9. The tests were written after the code, not before. A run with two words of the built page changed showed two tests
   failing (`test_the_committed_page_is_what_the_script_writes`, `test_42b_short_lines_and_tiles_equal_the_order_and_their_cells`);
   restored, all pass.
10. The CHANGELOG entry is one line under a new date heading (2026-12-02), so the diff counts four lines.
11. No test of order 42 v2 needed an edit: the blocks are kept as they were, and the new parts sit beside them in
    `data.js` (`short`, `tiles`, `drawing`, `lead`, `folds`).

## Done means

### 1. The seven fit check prints

Script `docs/report-back/order42b-shots/fit_check_42b.py`, output `docs/report-back/order42b-shots/fit-check.txt`, run
before any edit (one print fix rerun before any page edit). Full output at the end of this file. In short:

1. Head `da130bd3761b2df06dd4f3caa17144dcd73042de`, no tracked change; hashes in check 3 below.
2. The outline of the ten sections (printed in full below).
3. Every cell read, with its value (below).
4. Foreign rules endings: "documents only", "used in code as a design basis"; 2 endings. One row
   (`candidate-arabic-records`) holds "none", no foreign rule and so no ending.
5. The map against the repo:
   - (a) four verdicts: allow, hold, block, insufficient_evidence (`onyx/gate.py:32`).
   - (b) 161 chunks, 21 documents with at least one.
   - (c) yes: `onyx/live.py` builds steps for care and adviser only.
   - (d) yes: every proposal, the adviser's too, passes the gate: quote word for word, clause VERIFIED, deadline from
     `rules.json` (`onyx/coordinator.py:1-2`, `onyx/gate.py:3-6`).
   - (e) yes: `onyx/gate.py` imports no model module (`onyx/gate.py:1`, 21 to 30).
   - (f) yes: a hold opens a case (`onyx/live.py:707-708`), and open cases are the staff page's list
     (`onyx/server.py:302`, `:618`).
   - (g) yes: the adviser reads the whole chat (`adviser_reads_all`, `onyx/live.py:91`, `:596-598`), up to 200 messages.
   - (h) hold: yes, fixed sentence, hold case (`onyx/live.py:707-712`, `:550`). block: yes, fixed sentence, block case
     (`:713-719`, `:291`). insufficient_evidence: yes, the same branch as block. Every open case is listed
     (`:1006`, `onyx/pages/staff.js:44`).
   - (i) yes: release and refuse are staff calls on a case, reply on any chat (`onyx/server.py:67`, `:373`, `:389`). Not
     every case gets both buttons: a block has none (`onyx/server.py:637`, `onyx/gate.py:1408`), a sale still waiting for
     the customer's code or acceptance gets refuse only (`:641`), and a hand-over gets none. Those are answered by reply.
6. Y.3172 names: `kb/chunks/itu-t-y3172.jsonl:2` for SRC, C, PP, M, P, D; SINK not found.
7. `onyx/pages/page.css`: allow `#1a7f37` (line 12), hold `#914f2f` (line 12, `oklch(0.5 0.1 45)` at line 17),
   block `#c62828` (line 12).

### 2. `git diff --stat da130bd` (before the commit, report-back not yet written)

```
 CHANGELOG.md                                       |   4 +
 docs/judges/data.js                                | 470 ++++++++++++++++++++-
 docs/judges/judges.css                             |  39 ++
 docs/judges/judges.js                              | 117 ++++-
 .../report-back/order42b-shots/1366-agents-map.png | Bin 0 -> 92463 bytes
 docs/report-back/order42b-shots/1366-agents.png    | Bin 0 -> 96960 bytes
 docs/report-back/order42b-shots/1366-standards.png | Bin 0 -> 94347 bytes
 .../order42b-shots/1920-01-standards.png           | Bin 0 -> 102128 bytes
 docs/report-back/order42b-shots/1920-02-errors.png | Bin 0 -> 64316 bytes
 docs/report-back/order42b-shots/1920-03-law.png    | Bin 0 -> 58890 bytes
 .../report-back/order42b-shots/1920-04-foreign.png | Bin 0 -> 67029 bytes
 docs/report-back/order42b-shots/1920-05-gaps.png   | Bin 0 -> 58074 bytes
 docs/report-back/order42b-shots/1920-06-limits.png | Bin 0 -> 59451 bytes
 .../report-back/order42b-shots/1920-07-figures.png | Bin 0 -> 65592 bytes
 .../order42b-shots/1920-08-security.png            | Bin 0 -> 59501 bytes
 docs/report-back/order42b-shots/1920-09-kb.png     | Bin 0 -> 79372 bytes
 docs/report-back/order42b-shots/1920-10-agents.png | Bin 0 -> 161719 bytes
 .../order42b-shots/1920-figures-open.png           | Bin 0 -> 185091 bytes
 docs/report-back/order42b-shots/fit_check_42b.py   | 158 +++++++
 docs/report-back/order42b-shots/walk_judges_42b.py | 198 +++++++++
 scripts/build_judges_42.py                         | 396 ++++++++++++++++-
 tests/test_judges_42.py                            | 189 +++++++++
 22 files changed, 1515 insertions(+), 56 deletions(-)
```

The commit adds this file and four text logs in `docs/report-back/order42b-shots/` (`fit-check.txt`, `build.txt`,
`tests.txt`, `walk.txt`). Nothing under `onyx/`, `kb/`, `runs/`, `docs/player/`.

### 3. Report, annex and site, before and after: equal

```
before and after
72d5faf09d7ea5f4e38b922ceb064e3ecf98cd3a2a58a67a105355896a41dbf6  docs/report.md
ebe215dbed7728c51b35686fd128544f587314a86f9e52b1025662404c1cf3f4  docs/annex.md
4f8cc694a0b2c7937ce1524a52f236bc12ef22c377f3f82cbfc30411bb119e96  docs/site/index.html
```

### 4. Tests and the build's checks

`PYTHONPATH=. <onyx-hackathon-build .venv python> -m pytest tests/test_judges_42.py -q`: **26 passed** (18 of order 42
v2, 8 new), 0 skipped. Log `docs/report-back/order42b-shots/tests.txt`.

New tests: every block before this order still there, same words, same order, inside a fold (against `da130bd`'s
`data.js`); each short line and tile equals the order's words filled from its cells; the order's new words are in the
order file; a false condition or a missing cell stops the build (five cases); folds start closed and no open state is
kept, no animation; nothing loads from the network; the map has two results and the counted numbers; the drawings hold
no word outside the order, the source file, the Standards table and the Y.3172 clause file. The second build writing
the same bytes and the six forbidden phrases are order 42 v2's tests, still passing; a second build here also gave the
same sha256 for all four page files.

Build (`docs/report-back/order42b-shots/build.txt`):

```
[check] adviser list: 40 documents, 15 with chunks, 143 chunks, not VERIFIED: 0
[check] copied texts: 332, not found: 0
[check] paths named: missing 0
```

### 5. The walk and the shots

Walk `docs/report-back/order42b-shots/walk_judges_42b.py`, log `walk.txt`. Last line:

```
[walk] done: 10 sections by click and by arrow key, every fold opened and closed, Open all and Close all, reload on #gaps kept, network requests outside disk 0, console errors 0, problems 0
```

Also checked in the walk: Enter opens and closes a fold, Space the same; a reload on `#gaps` stays there with all folds
closed; 128 requests, all files on disk.

Shots, `docs/report-back/order42b-shots/`: `1920-01-standards.png` to `1920-10-agents.png` (each section as it opens),
`1920-figures-open.png`, `1366-agents.png`, `1366-standards.png`, and `1366-agents-map.png` (the map scrolled into view:
1017 x 551, inside the pane, no sideways scroll).

### 6. Full suite

Not run, as the order says (nothing under `onyx/` changed).

### 7. Pushed, not merged

Pushed to `final-judges-page` (PR #66). Not merged: it waits for Iyas's look.

## The seven layers

Untouched: this order sends nothing to a model and takes no input that reaches one.

## Fit check output, in full

```
[fit 1] head and tracked changes
    head: da130bd3761b2df06dd4f3caa17144dcd73042de
    tracked changes: none
    sha256 docs/report.md: 72d5faf09d7ea5f4e38b922ceb064e3ecf98cd3a2a58a67a105355896a41dbf6
    sha256 docs/annex.md: ebe215dbed7728c51b35686fd128544f587314a86f9e52b1025662404c1cf3f4
    sha256 docs/site/index.html: 4f8cc694a0b2c7937ce1524a52f236bc12ef22c377f3f82cbfc30411bb119e96
[fit 2] the outline, per section: block number, type, heading
  == Standards
     0 h     Mapping with ITU-T Y.3172, Readiness 2.0 Report, and domain-specific policies
     1 table 
     2 p     
     3 src   
     4 h     All 13 Readiness 2.0 dimensions
     5 table 
     6 src   
     7 h     The other ITU texts used
     8 table 
     9 src   
    10 h     ITU's reference code
    11 p     
    12 p     
    13 p     
    14 table 
    15 src   
    16 h     Addressed to ITU
    17 p     
    18 p     
    19 p     
    20 p     
    21 src   
  == Error scenarios
     0 h     Unseen stories
     1 table 
     2 p     
     3 p     
     4 p     
     5 p     
     6 p     
     7 p     
     8 src   
     9 h     the scenarios we built against
    10 table 
    11 p     
    12 p     
    13 src   
    14 ul    
    15 src   
  == The law followed
     0 h     the UAE instruments Mizan follows
     1 table 
     2 src   
     3 table 
     4 table 
     5 table 
     6 src   
  == Foreign rules
     0 h     Foreign rules, per gap, and where each is used
     1 table 
     2 src   
     3 ul    
  == Gaps in the law
     0 ul    
     1 table 
     2 link  
     3 src   
  == Dialect and limits
     0 h2    Arabic dialects
     1 p     
     2 ul    
     3 src   
     4 h2    Correction to the submitted annex
     5 p     
     6 src   
  == Figures
     0 table 
     1 src   
  == Security
     0 table 
     1 src   
     2 h     Not built
     3 ul    
     4 table 
  == Knowledge base and search
     0 h     What is in the KB.
     1 p     
     2 table 
     3 src   
     4 h     How a document is cut into chunks.
     5 p     
     6 p     
     7 src   
     8 h     How search works.
     9 p     
    10 p     
    11 p     
    12 p     
    13 src   
    14 h     How a clause reaches the model and how a quote is checked.
    15 p     
    16 p     
    17 src   
    18 table 
    19 p     
    20 src   
  == Agents and reuse
     0 table 
     1 src   
     2 h     Where Mizan sits inside an operator
     3 p     
     4 table 
     5 p     
     6 p     
     7 src   
     8 h     One subscriber, seven moments.
     9 ul    
    10 table 
    11 p     
    12 h     One month inside Sahab
    13 table 
    14 src   
    15 h     Reuse
    16 ul    
    17 table 
    18 p     
    19 p     
    20 src   
    21 h     Simulation
    22 p     
    23 table 
    24 src   
[fit 3] the cells the short lines and tiles read
    Error scenarios, first table, row 1: en='B 0, A 4, C 2' ar='B 0, A 5, C 3'
    Error scenarios, first table, row 2: en='B 0, W 4, A 10, C 6' ar='B 0, W 2, A 11, C 7'
    The law followed, first table, row VERIFIED: ['VERIFIED', '53', '36', '154', '77'] columns ['status', 'rows', 'instruments', 'chunks', 'chunks with Arabic']
    Standards sentence: Of the 13 Readiness 2.0 dimensions, we claim five (6, 7, 8, 10, 11) with evidence from the running system and two (1, 13) from documents only, with no running system behind them; the other six we do not claim.
    Foreign rules sentence: The live adviser answers only from clauses marked VERIFIED. No foreign country's rule is among them. Its list also holds one ITU text, Y.3172.
    Gaps sentence: We found 15 gaps in the law. In our 10 test chats, gaps came up 14 times, and Mizan spotted 10 of them during the chat.
    Gaps table: rows 17 of which id begins 'gap-': 15
    Dialect sentence: The Arabic test lines are Modern Standard Arabic. Dialects, Jordanian included, are not measured.
    Known limits list: items 18
    Figures row 1: 'caught: 59' | 'stopping points: 59'
    Figures row 2: 'allowed 0, raised 0' | 'run-steps 48, proposals tried 9600'
    Figures row beginning 'Gaps:': Gaps: 10 of 14 flagged. gap-2 (S1): en not flagged, ar not flagged. gap-6 (S1): en not flagged, ar not flagged.
    Security first table rows: 11
    Security 'Not built' list: ['masking beyond numbers and emails', 'a real identity check of the customer', 'a router']
    KB first table: ['rows', 'chunks', 'chunks with Arabic'] ['108', '161', '77']
    KB second table, row Held-out set A: ['Held-out set A: 39 messages written by an AI model that had ', '26 of 97 (0.27), 0.19 to 0.36', '92 of 97 (0.95), 0.88 to 0.98']
    Agents first table, where it runs: [('care', 'the live app'), ('adviser', 'the live app'), ('tdra', 'recorded test chats S2 to S5 only'), ('data_office', 'recorded test chats S2 to S5 only'), ('coordinator', 'plain code that routes each step')]
    Agents sentence: Mizan is not the agents. Mizan is the layer every agent must pass.
    Standards first table: 'SRC' | 'injects; manifest with URL, hash, status, language (SRC-1, SRC-2)'
    Standards first table: 'C' | 'per-agent inbox, staged release (C-1)'
    Standards first table: 'PP' | 'clause chunks; retrieval limited by role (PP-1)'
    Standards first table: 'M' | 'one adapter, any OpenAI-compatible model (M-1)'
    Standards first table: 'P' | 'plain-code gates reading JSON clause rows (`rules.json`: id, document_id, clause, chunk, quote, quote_ar); four verdicts (P-1, P-2)'
    Standards first table: 'D' | 'hand-over; deadlines; routing not built (D-1, D-2)'
    Standards first table: 'SINK' | 'log; replay; gap register (SINK-1)'
    Standards first table: 'MLFO; ML sandbox' | 'staged release; model, prompt, gate version and key hashes per run (MLFO-1); selftest and suite in CI; the governed-against-ungoverned pair (SB-1)'
[fit 4] Foreign rules: distinct endings of 'where used'
    ending: documents only
    ending: used in code as a design basis
    endings: 2; rows with no foreign rule (cell 'none', no ending): ['candidate-arabic-records']
[fit 5] the map, each claim against the repo
  (a) verdicts gate.py can return: "allow", "hold", "block", "insufficient_evidence"
      onyx/gate.py:32: ALLOW, HOLD, BLOCK, INSUFFICIENT = "allow", "hold", "block", "insufficient_evidence"
      onyx/gate.py:3: decide(proposal, state, kb) -> Verdict{allow|hold|block|insufficient_evidence, clause_ids, reasons[]}. A proposal
  (b) chunks: 161; documents with at least one chunk: 21 -> yes (161)
  (c) yes: the live app (onyx/live.py) builds steps only for ['adviser', 'care']; tdra and data_office are not called
      onyx/live.py:594: def _step(self, to: str, kind: str, text: str) -> dict[str, Any]:
      onyx/live.py:599: return {"n": self.n, "from": "subscriber" if to == "care" else "staff", "to": to, "kind": kind,
      onyx/data/mandates.json 'where it runs' on the page: [('tdra', 'recorded test chats S2 to S5 only'), ('data_office', 'recorded test chats S2 to S5 only')]
  (d) yes: every proposal, the adviser's too, goes to the gate: quote verbatim, clause VERIFIED, deadline from rules.json
      onyx/coordinator.py:1: """The coordinator (order Task 7; Y.3172 D node): releases a scenario's steps in stages, one agent per step, runs
      onyx/coordinator.py:2: the agent, passes every proposal to the gate, and appends each act to the run's hash-chained log.
      onyx/gate.py:3: decide(proposal, state, kb) -> Verdict{allow|hold|block|insufficient_evidence, clause_ids, reasons[]}. A proposal
      onyx/gate.py:4: passes only if its quote (20+ characters) is verbatim in a chunk the proposing agent retrieved, every cited chunk is
      onyx/gate.py:5: VERIFIED, the verb is in the agent's mandate, the inject it answers was released to that agent, any deadline it states
      onyx/gate.py:6: comes from rules.json, and every gate for its verb allows it. The strictest gate decides: block, then hold.
  (e) yes: gate.py imports ['from __future__ import annotations', 'import copy', 'import json', 'import re', 'import unicodedata', 'from collections.abc import Callable, Iterable', 'from dataclasses import asdict, dataclass, field', 'from functools import lru_cache', 'from typing import Any', 'from onyx import data, kb as kb_store, terms, tools']; no model module
      onyx/gate.py:1: """The gate, Y.3172 P node (order Task 6): pure functions, no model calls. The model proposes; this decides.
  (f) yes: a hold opens a case; open cases are the staff page's list
      onyx/live.py:707: elif verdict.verdict == gate.HOLD:
      onyx/live.py:708: self._case("hold", proposal, verdict, request_id, release, given, second_try=second)
      onyx/live.py:998: def open_cases(self) -> list[dict[str, Any]]:
      onyx/server.py:302: "cases": [{**c, **case_controls(c, s)} for c in s.open_cases()],
      onyx/server.py:618: return {"cases": self.open_cases(), "chats": [self.staff_view(c)["id"] for c in self.chats.values()]}
  (g) yes: the adviser is shown the whole chat (adviser_reads_all, on in live; the coordinator keeps the last 200 messages)
      onyx/live.py:91: "adviser_reads_all": True, "adviser_reads_reasons": True,
      onyx/live.py:596: # final order 9, B.2: under adviser_reads_all the adviser is shown the whole chat (the coordinator keeps the
      onyx/live.py:598: reads_all = to == "adviser" and self.coordinator.adviser_reads_all
      onyx/coordinator.py:29: this run's own log (history_lines): each earlier step, each proposal with its verdict, the channel classification, an
  (h) per verdict other than allow, in the live app:
      hold: yes, the customer sees a fixed sentence from onyx/data/live_text.json; a 'hold' case opens
      onyx/live.py:707: elif verdict.verdict == gate.HOLD:
      onyx/live.py:708: self._case("hold", proposal, verdict, request_id, release, given, second_try=second)
      onyx/live.py:709: if self.agreed_sentences:  # final order 25b-1, ruling 2
      onyx/live.py:710: shown.extend(self._held_lines(verdict))
      onyx/live.py:711: else:
      onyx/live.py:712: shown.append(self._say(self._sentence("held", why=self._why(verdict))))
      onyx/live.py:550: return [self._say(self._sentence(name), source=f"onyx/data/live_text.json sentences_v2.{name}")]
      block: yes, the customer sees the fixed 'blocked' sentence; a 'block' case opens
      onyx/live.py:713: else:
      onyx/live.py:714: self._case("block", proposal, verdict, request_id, release, given, second_try=second)
      onyx/live.py:716: shown.append(self._say(self._sentence("blocked", reason=block_reason(verdict, self.lang)),
      onyx/live.py:719: shown.append(self._say(self._sentence("blocked", why=self._why(verdict))))
      onyx/live.py:291: may cite no clause, so code cannot tell which gate blocked from what live.py holds: `general` for every block."""
      insufficient_evidence: yes, it falls to the same else branch as block: fixed sentence, 'block' case
      onyx/live.py:713: else:
      onyx/live.py:714: self._case("block", proposal, verdict, request_id, release, given, second_try=second)
      every open case is on the staff page (open_cases, status open), block cases included:
      onyx/live.py:1006: for c in self.cases if c.status == "open"]
      onyx/pages/staff.js:44: const box = el("article", "case verdict-" + c.verdict);  // 25b-2: the verdict colour
      onyx/pages/staff.js:62: if (c.kind === "block" || c.verdict === "block") return "no_release_block";
  (i) yes: release and refuse are staff calls on a case; reply is a staff call on any chat; a block has no release (gate.override), and a sale waiting for the customer's code is refuse only (ruling 9); a hand-over case has neither button and is answered by reply
      onyx/server.py:67: STAFF_CALLS = ("release", "refuse", "reply", "ask_adviser")
      onyx/server.py:373: if name in {"release", "refuse"}:
      onyx/server.py:387: if len(text) > s.max_chars:
      onyx/server.py:389: call = (lambda: s.staff_reply(who, text))
      onyx/server.py:637: if case["kind"] in {"handover", "complaint"} or case["kind"] == "block" or case["verdict"] == "block":
      onyx/server.py:639: needs = session.sale_needs(case["id"]) if case["verb"] == "propose_sale" else {}
      onyx/server.py:641: return {"can_release": False, "can_refuse": True}
      onyx/server.py:642: return {"can_release": True, "can_refuse": True}
      onyx/live.py:920: def release(self, case_id: str, approver: str, reason: str) -> list[str]:
      onyx/live.py:935: def refuse(self, case_id: str, approver: str, reason: str) -> list[str]:
      onyx/live.py:956: def staff_reply(self, approver: str, text: str) -> list[str]:
      onyx/gate.py:1402: if verdict.verdict == HOLD:
      onyx/gate.py:1408: log.append({**event, "action": "override_refused", "verdict": verdict.verdict,
[fit 6] Y.3172 node names in a tracked file
    SRC: kb/chunks/itu-t-y3172.jsonl:2 (source)
    C: kb/chunks/itu-t-y3172.jsonl:2 (collector)
    PP: kb/chunks/itu-t-y3172.jsonl:2 (preprocessor)
    M: kb/chunks/itu-t-y3172.jsonl:2 (model)
    P: kb/chunks/itu-t-y3172.jsonl:2 (policy)
    D: kb/chunks/itu-t-y3172.jsonl:2 (distributor)
    SINK: not found
[fit 7] onyx/pages/page.css colours for allow, hold, block
    allow: #1a7f37 (onyx/pages/page.css:12)
    hold: #914f2f (onyx/pages/page.css:12)
    hold: oklch(0.5 0.1 45) (onyx/pages/page.css:17)
    block: #c62828 (onyx/pages/page.css:12)
```

//
D:\Projects\engineering\onyx-judges\docs\judges\index.html
//
