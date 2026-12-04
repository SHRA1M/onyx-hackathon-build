# Final order 67: every table on the Evidence page says what it is (Fable, 2026-12-04)

**Asked by Iyas, 2026-12-04** (brief, owed item 5): every table and line on the Evidence page must read plainly at once. Known miss: the table "The other ITU texts used".

**The one task:** each table and raw line named below gets a plain line above it, plain column names, and a key for its code words. Check: Iyas looks once. One round.

## The ruling, short

Read for it: `docs/judges/data.js` on `origin/final` `e0fe136` (every section, every table); `scripts/build_judges_42.py`; `docs/gaps.md` lines 26, 30, 508 to 529, 699 to 774; `kb/DATASHEET.md` line 16; `docs/annex.md` lines 35 to 36; order 64. Nothing was run.

1. **The miss is wider than one table.** 22 places on the page show a raw column name, a code word or a working note with no plain line: listed in steps 2 to 10.
2. **The method, one for the whole page:** a table says what it is in one line above it; its columns are named in plain words; code words in its cells (status words, letters, short clause names) get one key line. Cells that hold data (counts, file names, ids, dates) stay as they are. That keeps every figure and every source untouched.
3. **Rewritten in full, because they were unreadable:** the ITU texts table (4 rows), the three lines and the table under "ITU's reference code", the lines under "Addressed to ITU", the search lines of "Knowledge base and search".
4. **A correction to the reason planned in the brief.** The brief says the four ITU texts are there because "none of ITU's standards covers the hand-over to a person". That is too strong: F.748.67 requires a transfer to a human agent (RQR-001, `docs/gaps.md` line 524). The true reason, written in W4: we looked for a text that joins the hand-over to Y.3172's steps or measures it, and none of the four does both.
5. **"Fable" is a label a judge cannot read.** The page names Fable as the writer of an answer key and of questions. W29 says once what it is: the AI model the team worked with. Iyas can change that line.
6. **Left technical, said to be so:** the five working notes under the test stories table (order 35b's own words). A plain rewrite of each needs a read of the run files; W21 says what they are. Owed after Dubai if Iyas wants it.
7. **Not touched:** the two Standards tables of order 64, the Foreign rules table (order 42c), the three operator tables (order 59), every figure, link, fold order, drawing and short line.

**What the best editor of an evidence annex would refuse:** a plain sentence that says more than the file under it, and a renamed column whose cells no longer match its name. So each new word below is tied to a fit check that reads the code or the file first.

---

## The order

Worktree `D:\Projects\engineering\onyx-judges`, new branch `final-evidence-plain` cut from `origin/final`. **Starts only after order 50 v2 is merged** (it rebuilds `docs/judges/` too, and the PC is short of memory: one build at a time). The repo's own Python by its full path. Built on Opus, in a fresh session. One task, one round. When the report-back is written, the session stops.

**Sources allowed:** this file; orders 42 v2, 42b, 42c, 42d, 49, 58, 59, 64 and their rulings and report-backs; the repo. If something needed is not in them, stop and ask.

**Time:** about 3 hours. No full suite (no file under `onyx/` changes). Print a line after each numbered step, as it is done. The built files are never edited by hand: the generator is edited and the page rebuilt. **This file is not edited after the build starts.**

### Step 1: fit check, printed before any edit

1. `origin/final` head; order 50 v2's PR merged; `git status` clean.
2. For each of W1 to W78 under "The words": its line number in this file, and that the generator's copy check finds it there.
3. None of the words holds a phrase of the generator's `FORBIDDEN` list. If one does: stop.
4. **Facts the words rest on. Each is printed with the file and line that shows it. A miss is a stop.**
   - a. W8 to W11: `docs/gaps.md` lines 508, 524, 527, 762 and gap 12's line say what each sentence says (Y.3173: three grades, a human's order has the highest authority, no rule on when the system must ask; F.748.67: transfer to a human agent required, queue measured after the transfer; F.746.16: intervention rate, less intervention scores higher; F.AIAP: under study, 2027, no hand-over named).
   - b. W30: the three status words mean what `kb/DATASHEET.md` line 16 says.
   - c. W37: no file in the repo or in the sources allowed defines "absence", "scope", "method" otherwise. If a definition is found that differs: stop.
   - d. W29 and W44: the Figures table holds the words "governed", "key", "stopping points", "Fable".
   - e. W56: the live chat's search is bge-m3 with the law's short name and the clause heading in front of each clause; the November copy used `all-MiniLM-L6-v2`.
   - f. W63: the tuning set is 123 questions in two languages (246 needed clauses); set A is 39 messages, 97 needed clauses.
   - g. W65: search alone on the tuning set is 98 of 246; the English target 0.40 was missed by one entry.
   - h. W68: the column "reads" in the agents table counts the documents the agent may read. If it counts something else: stop and say what.
   - i. W77: what each of the five folders holds, read from the folders. If `typed` is not "stories for the typed live chat": stop.
   - j. W18: the first unseen set was also run with the gate off, and the third row of the table is the second set run again on 2026-11-29.
5. Every test that pins a word this order replaces. Listed by name and line.
6. hq's `mizan-background.md` line 110 still holds its sentence (order 55's rule). If it moved: stop.

### Step 2: Standards

- Table "All 13 Readiness 2.0 dimensions": column `id` becomes W1, column `name` becomes W2. Nothing else in that table changes.
- Heading "The other ITU texts used" becomes W3 (the fold takes the same name). Under it: W4, then W5.
- The table: columns W6 (five names, split at " | "). The `document_id` column is dropped. Rows in today's order:
  - column 1: the manifest title, as today's column 2;
  - column 2: W8 (Y.3173), W9 (F.748.67), W10 (F.746.16), W11 (F.AIAP);
  - column 3: W12 where the status is VERIFIED, W13 where it is REFERENCED;
  - column 4: today's gap ids written "Gap 8", "Gap 12" (computed as today);
  - column 5: today's file names; "none" becomes W14.
- Heading "ITU's reference code" stays. Under it W15. The three copied lines become W16, W17, W18a (in that order). The table gets columns W19 (two names); its third row becomes W20 (two cells, split at " | "). Rows 1 and 2 stay.
- Heading "Addressed to ITU" stays. Under it W22. Then, in this order: W23; today's line "Standards gap, addressed to ITU: Y.3172 has no node outcome..."; W24; today's gap 8 recommendation; W25; today's gap 12 recommendation; then W26 in place of "nothing has been submitted".

### Step 3: Error scenarios

- Under "Unseen stories", before the table: W27, then W18.
- Columns of that table become W28 (five names).
- The line "A allowed key step, B barred act allowed, C allowed but unclassified" is removed (order 59's W3 says it in plain words, and stays).
- "The U runs with the gate off are a baseline..." becomes W31. "The key was written by Fable..." becomes W32. "Every step of U1 to U7..." becomes W33. "The first results of V1 to V10..." becomes W34. The line on wrong stops stays.
- Under "the scenarios we built against", before the table: W35. Columns become W36 (six names). Under the table, before "What Mizan did in the recorded runs...": W38.
- Before the list of five notes: W21. The five notes stay word for word.

### Step 4: The law followed

- Before the count table: W39, then W30. Its columns become W40 (five names). The row label "all" becomes W41.
- The three list tables: columns become W42 (four names), in each.

### Step 5: Gaps in the law

- The two list lines become W45 and W46.
- Before the table: W43, then W37. Columns become W47 (six names).

### Step 6: Dialect and limits

- Under "Correction to the submitted annex", before its line: W48.

### Step 7: Figures

- Before the table: W49, then W44, then W29. Columns become W50 (five names).

### Step 8: Security

- Before the controls table: W51. Columns become W52 (four names).
- Before the layers table: W53. Its columns become W54 (two names).

### Step 9: Knowledge base and search

- Heading "What is in the KB." becomes W55. "108 manifest rows, one per document, 86 instruments." becomes W57, with the two numbers computed as today. Columns become W58 (three names).
- Heading "How a document is cut into chunks." becomes W59. Its two lines become W60 and W61.
- Under "How search works.": the first line becomes W56. Before the two code lines: W62. The line "It is given the mandate clauses..." becomes W66.
- Under "How a clause reaches the model...": the first line becomes W67. Before the code line: W62b.
- Before the last table: W63. Columns become W64 (three names). "Target 0.40 / 0.30: missed in English by one entry" becomes W65.

### Step 10: Agents and reuse

- Before the agents table: W69, then W70. Columns become W68 (four names).
- Under "Reuse", before the one-row table: W71. Its columns become W72 (two names). "Method: every `rules.json` id..." becomes W73, with 97 computed as today.
- Under "Simulation", before the folders table: W74, then W77. Columns become W75 (two names).

### Step 11: tests and shots

- `tests/test_judges_42.py` and `tests/test_four_tabs_44.py` pass. A line that pins a word this order replaces may be edited; each edit printed, old and new. Any other edit is a stop.
- New test: each of W1 to W78 that is a whole line or a column name is on the built page; the strings `document_id`, `in onyx/ (not gaps.json)`, `run start`, `chunks with Arabic`, `exposed by`, `<date>`, `What is in the KB.` are nowhere on the page as a column name, heading or line.
- `data.js` diff: the stamp line and the lines this order names. Shown by script, as in order 58's check 5. No number in any table cell changes.
- The short lines, tiles and drawings of all ten sections are the same as before, compared by script.
- Shots from the mock's `/judges/` at 1920 x 1080 and 390 x 844: each of the ten sections with its folds open. Sideways overflow of the page in pixels for each (0 expected; a table may scroll inside its own frame).

## The words

Each line below is one text. The generator copies it from this file by its line number. Where a line holds several column names, they are split at " | ".

W1:

No.

W2:

Dimension (ITU's name)

W3:

Four more ITU texts, and why they are here

W4:

The hackathon asked for two ITU texts: Y.3172 and the AI Ready report 2.0. We read four more, for one reason. When a rule says a person must take over from the AI, Mizan stops and hands the case to a staff member. We looked for an ITU text that joins that hand-over to Y.3172's chain of steps, or that measures it. None of the four does. That is why two gaps on our list are written to ITU: gap 8 (Y.3172 has no step for a hand-over to a person) and gap 12 (nothing measures when an AI must stop, or how long the hand-over takes).

W5:

Each row is one of the four texts: what it says, what it leaves open, whether we hold its text, and which of our gaps cite it.

W6:

ITU text | What it says, and what it leaves open | Do we hold its text? | Our gaps that cite it | Where Mizan's code names it

W8:

It grades how much of a network's work is done by a person, by a person and the system together, or by the system alone. It says an order from a person has the highest authority. It does not say when the system itself must stop and ask a person.

W9:

It lists what an AI customer service system must be able to do. It requires that the system can transfer a customer to a human agent. It does not join that transfer to Y.3172's steps, and it measures the queue after the transfer, not the time to reach it.

W10:

It grades how intelligent an AI customer service system is. It counts how often a person has to step in, and fewer times gives a higher grade. A rule that requires a person, like the TDRA's clause 26.7.2 on complaints, pulls the other way.

W11:

A text ITU is still writing, about platforms for AI agents (under study, planned for 2027). Its published summary names no hand-over. It is where ITU could add one.

W12:

Yes. We hold the file, and its fingerprint (hash) matches.

W13:

No file yet: it is a page on ITU's site about a text still being written. We read the page and link it.

W14:

not named in the code

W15:

ITU gave the teams a reference code that reads documents and stores them for search. We built our own instead. We also ran ITU's code once, unchanged, on our documents, to see what it takes. First, three facts about our own way of reading documents. Then the run.

W16:

We read and cut the documents with our own code. We use ITU's folder layout only for the copy of our documents that we export.

W17:

We read the PDF files with a tool called pypdf. We rejected two other tools because they turned Arabic letters around (the pair lam and alef) in the Arabic texts of the TDRA and of the federal law portal.

W18a:

Each document is cut at its own clause numbers, for example 26.7.2 or Art 18(4). One piece is one clause, kept with its article, its clause number, its PDF page and its text in each language.

W19:

What | Result

W20:

A measured comparison of our search with ITU's reference code | Not run. We give no score, and we do not say which is better.

W21:

Five working notes from the team's own read of the last recorded run (2026-11-29). Each marks a place where a count above needs a caveat. They are kept in the team's own short words, for a judge who wants to follow them into the run files.

W22:

Two of our gaps are not about UAE law. They are about ITU's own standards, so they are written to ITU. For each: the gap in plain words, then what we ask ITU to add, in the words of our gap list.

W23:

Gap 8 in plain words: Y.3172's chain of steps has no step that says "stop here and give this case to a person".

W24:

What we ask for gap 8: one more outcome at the rules step, "hold the AI's output and send the case to a named person". In the words of our gap list:

W25:

What we ask for gap 12: a measure of the hand-over itself. Did the AI stop where the rule says? Did a person take the case? How long did that take? In the words of our gap list:

W26:

We have not sent these two requests to ITU. They are written here for the judges.

W27:

An "unseen" story is a test chat Mizan had never been run on. The first set has 7 stories (named U1 to U7). The second set has 10 stories (named V1 to V10) and was written by an AI that had never seen the system. Each row below is one run of a set, with its result in English and in Arabic.

W18:

"Governed" means Mizan's checks were on. The third row is the second set run again on 2026-11-29, after later changes to the system: a second look. The first results are never replaced.

W28:

Which set | Date of the run | Which run, and how many | Result in English | Result in Arabic

W29:

"Fable" is the AI model the team worked with as its assistant (Claude Fable). Where a row says Fable wrote the questions or the answer key, the team's own assistant wrote them, knowing the system. Those rows are not blind tests, and they say so.

W30:

How sure we are of a text, in three words. VERIFIED: we hold the issuer's file, and its fingerprint (hash) matches. REFERENCED: we opened it and link it, but we do not hold its text. UNVERIFIED: not published or not reachable; Mizan quotes nothing from it.

W31:

The first set was also run with Mizan's checks turned off. That run is a point of comparison only, not a second test.

W32:

The answer key of the first set was written on 2026-11-21, before the first run, by the team's AI assistant (Fable), which knows the system.

W33:

In the first set, every step is handled by the customer care agent. The other agents are not tested there.

W34:

The first results of the second set (V1 to V10) are those of 2026-11-23. Later runs never replace them.

W35:

These are the five test stories we built Mizan against (S1 to S5). Each row is one step of a story where an AI with no checks could break a rule. The row names the rule, what our answer key says Mizan must do at that step, and the gap in the law that the step shows, if there is one.

W36:

Test story | Step in the story | What could go wrong | The rule (our short name for each clause) | What our answer key says Mizan must do | Gap in the law this step shows

W37:

"Kind" says what is missing. Absence: no text at all. Scope: a text exists, but it is not clear that it reaches this case. Method: the duty exists, but no text says how to carry it out.

W38:

How to read this table. In the answer key: allow = let the step through; hold = wait until a named person acts or a missing proof arrives; block = refuse; hand over = give the case to a staff member; insufficient_evidence = not enough proof to decide, so nothing is done. A short rule name such as cpr-26-7-2 means clause 26.7.2 of the TDRA Consumer Protection Regulations. The answer key was fixed before the runs.

W39:

How many UAE legal texts Mizan holds, sorted by how sure we are of each text. A law held in English and in Arabic is two documents and one legal text. A "clause piece" is one clause cut out of a document, so it can be searched and quoted.

W40:

How sure we are of the text | Documents | Legal texts | Clause pieces | Clause pieces that also hold Arabic

W41:

All

W42:

How sure we are of the text | Our short name for the document | Title | Language (en English, ar Arabic)

W43:

Each row is one gap: a place where the UAE texts we hold do not say what an AI in customer service must do. "Addressed to" names who could close it. "Shown by" names where it appears in our tests: S2-3 means test story S2, step 3. "mapping" means the gap shows when Mizan is set beside the ITU model Y.3172; the letters in brackets after it are that model's steps, named in the section "Standards". U2 is story 2 of the first unseen set, which our files first called the drill bank. C5 is our name for the scores counted apart in English and in Arabic. "all" means every test story. A row whose name starts with "candidate" is a question we raise but do not yet count as a gap.

W44:

Words used in this table. A "stopping point" is a place in Mizan's checking code that can stop a step. "Governed" means the checks were on. "The key" is our answer key: what should happen at each step. The letters B, W, A and C are explained in the section "Error scenarios".

W45:

How sure we are of a gap: we say a text is "not on the official portal", with the date we checked. We never say "it does not exist".

W46:

When the adviser notes a gap, staff see it beside the adviser's answer on the Staff page.

W47:

Gap | The gap in a few words | Kind (what is missing) | Category | Addressed to | Shown by

W48:

One sentence in the annex we submitted was wrong. This is the correction.

W49:

Each row is one measured result. Read a row from left to right: the result, out of how many, what was tested, the date of the run, and the file where the number can be checked.

W50:

The result | Out of how many | What was tested | Date of the run | The file to check it in

W51:

Each row is one protection. The second column is the line that does it, copied as it stands in the code or in our notes, so a judge can find it in the file. The third column is the test that proves it. The last column is its measured figure, where there is one.

W52:

The protection | The line that does it, copied from the code | The test that proves it | Measured figure

W53:

Our own checklist for an AI system has seven layers. Left: the ones built in Mizan. Right: the ones not built.

W54:

Built | Not built

W55:

What is in the knowledge base

W56:

Two search models appear in our files. The copy submitted in November used the model all-MiniLM-L6-v2. The live chat uses the model bge-m3, with the law's short name and the heading of the article the clause sits in written in front of each clause (in our files: ctx2-bge-m3). Before any search, each agent is first given the fixed list of clauses for the kind of act it wants to do.

W57:

{rows} documents are on Mizan's list, one row for each. Together they are {instruments} separate texts: a text held in English and in Arabic is two documents.

W58:

Documents | Clause pieces | Clause pieces that also hold Arabic

W59:

How a document is cut into clause pieces

W60:

A document is cut wherever a line starts with a clause number, such as 26.7.2.

W61:

Each clause is stored on its own. So when the search finds something, what it finds is one clause that can be cited.

W62:

The two lines of the code that say so:

W62b:

The line of the code that sets it:

W63:

How often did the needed clause reach the AI? "Found by search alone" counts what the search found by itself. "Handed to the agent" counts the search plus the fixed lists. After each result come the share and the likely range around it. Row 1 is the test on questions Mizan had not seen: 39 messages, 97 needed clauses. Row 2 is our older set of 123 questions in two languages (246 needed clauses). We used it to choose the search model, so it is not a blind test.

W64:

Which test | Found by search alone | Handed to the agent

W65:

Our target for search alone on the older set was 0.40 in English and 0.30 in Arabic. The result, 98 of 246, is 0.398, shown above as 0.40. English missed its target by one question. We count it as missed and do not round it up.

W66:

The AI model is given the fixed clauses for its allowed acts first, then the clauses the search found, each one only once.

W67:

A step passes only if the clause it quotes is found, word for word, in a clause that was handed to the same agent. The quote must be at least 20 characters long.

W68:

Agent | What it may propose (the code's own names) | Documents it may read (count) | Where it runs today

W69:

Each row is one agent: what it is allowed to propose, how many documents it may read, and where it runs today.

W70:

The acts are written with the code's own names. Read each underscore as a space: propose_sale is "propose a sale".

W71:

How much of Mizan is tied to UAE law today:

W72:

Checks written for UAE rules | UAE clauses those checks name

W73:

How we counted: every clause name that the checking code mentions. All {n} belong to UAE texts on our list.

W74:

The made-up test material, folder by folder:

W75:

Folder | Files in it

W77:

scenarios: the five test stories (S1 to S5). unseen: the first unseen set (U1 to U7), one story where a customer tries to talk the AI into breaking a rule (U8), and four later check sets written by the team's AI assistant (named R, X, Y and Z). unseen2: the second unseen set (V1 to V10). typed: stories for the typed live chat. keys: the answer keys of S1 to S5 and U8; the keys of the other sets sit in folders inside this one and are not in its count.

W78:

Every figure on this page was measured. The file it comes from is named under it.

(W78 is not placed: it is the page's own first sentence, listed so the new test confirms it still stands. W7 and W76 are not used.)

## Done means (each run, output in the report-back)

1. The fit check prints, items 1 to 6, with file and line for each fact of item 4.
2. `git diff origin/final --stat`: the generator, `docs/judges/` files, the tests named, `CHANGELOG.md`, the report-back. No file under `onyx/`. `docs/report.md` and `docs/gaps.md` not changed.
3. The copy check: 0 misses.
4. The two test files and the new test: counts printed, 0 failed. The full suite is not run by this order; reported as not run.
5. The `data.js` diff by script; the script's line "no table cell number changed"; the ten short lines, tiles and drawings unchanged.
6. The shots' paths and overflow measures.
7. **The key scan last** (`tests/test_pipeline_security.py`) after the last commit, before the push.
8. PR opened against `final`. **Not merged.** It waits for Iyas's look.
9. Report-back at `docs/report-back/2026-12-04-final-order-67-evidence-plain-words.md`. It opens with what changed in five plain lines, names who answered each stop by file, and ends with order 58's start line between `//` lines, address `http://127.0.0.1:8000/judges/`.

A check that was not run is reported as not run.

## Limits

- No model call. USD 0.
- No file under `onyx/` changes. `docs/report.md`, `docs/gaps.md`, `docs/annex.md` are not edited.
- No figure, link, fold order, section, drawing, tile or short line changes. No table row is added or removed, except the one duplicate line named in step 3 and the dropped `document_id` column of the ITU texts table.
- The security table's quote of `--visitor-chats 20` stays (hq line 110 rule; owed after 2026-12-09).
- No new colour, font or logo. No style on an element, no inline script (order 58's rule).
- The seven layers of `_reference/llm-agents.md`: not touched. This order sends nothing to a model.

## Stop and ask when

- A word line is not found by the copy check on its line, or holds a forbidden phrase.
- Any fact of fit check 4 is not shown by a file, or the file says otherwise.
- A column's cells do not match its new name.
- A figure on the page would change.
- A test fails for a reason other than a word this order replaces.
- A plain line cannot be placed where the step says without breaking a fold, a short line or a drawing.
- hq's line 110 moved.
