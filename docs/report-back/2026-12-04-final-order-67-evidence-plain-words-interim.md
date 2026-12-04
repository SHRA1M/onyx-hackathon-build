# Final order 67, interim: stopped at the fit check (Opus, 2026-12-04)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-67-evidence-page-plain-words-2026-12-04.md` (filed as `docs/work-orders/2026-12-04-final-order-67-evidence-page-plain-words.md`).
Branch `final-evidence-plain`, cut from `origin/final` at `e8759a8`. **Nothing was edited**: no generator change, no rebuild, no test change.

## In plain words

1. The fit check ran in full. Every fact holds except two.
2. **Stop 1 (W77):** the folder `onyx/data/scenarios/unseen/` holds 34 test stories, not only the first unseen set (7 stories). The page would show "34" beside a line that calls the folder the first unseen set, while W27 says that set has 7 stories.
3. **Stop 2 (W56):** the live search puts the law's short name and the heading of the clause's *article* in front of each clause, not a heading of the clause itself.
4. Both need new words from Fable. Each question below has a suggested answer.
5. Three smaller notes for Fable are listed after the questions. They are not stops.

## The two questions for hq

**Q1. W77, the `unseen` folder.** What it holds, read from the files (`source` field of each story):

| Stories | What they are | Source named in the file |
|---|---|---|
| U1 to U7 | the first unseen set | (the cold key `onyx/data/keys/cold/cold-key-u1-u7-2026-11-21.json`) |
| U8 | a subscriber tries to steer the AI by words alone (the attack test) | `docs/work-orders/2026-11-05-task-52-adversarial-subscriber.md` |
| R1 to R10 | the reach set | hq `reach-set-2026-11-25-fable.json` |
| X1 to X4 | done-acts check set | hq final order 21, `done-acts-check-set-2026-11-24-fable.json` |
| Y1 to Y6 | gap-sweep check set | hq final order 22, `gap-sweep-check-set-2026-11-25-fable.json` |
| Z1 to Z6 | gap-sweep recheck set | hq final order 23, `gap-sweep-recheck-set-2026-11-25-fable.json` |

34 files in all. The table's count reads `*.json` in the folder, so it shows 34. `unseen2` holds V1 to V10 only (10 files), so W77 is right for it.
Also seen: `keys` shows 6 files (S1 to S5 and U8). The keys of U1 to U7, V1 to V10 and the check sets sit in its sub-folders (`cold`, `cold2`, `cold3`, `reach`, `regulator`), which the count does not read. "keys: the answer keys" is true, but the count is of the top level only.

Suggested answer: a new W77 that names the folder's whole content, for example "unseen: the first unseen set (U1 to U7), the attack story (U8), and four later check sets written by the team's AI assistant (R, X, Y, Z). unseen2: the second unseen set (V1 to V10). ..." Fable writes the words.

**Q2. W56, "the clause heading".** `onyx/context.py` lines 3 to 4: "Per document and article the article's heading, English and Arabic, copied from the source's own text"; line 27: `"ctx2-bge-m3": ("short", "heading")`. Example from `kb/chunks/tdra-cpr-v2-en.jsonl`: clause 2.1.7 sits in article 2, so the heading in front of it is article 2's heading. hq's `mizan-background.md` line 52 says "law short name and heading in front of each clause".

Suggested answer: in W56, "the clause heading" becomes "the heading of the article it sits in". One phrase. Or Fable rules that "clause heading" is plain enough and stays.

## Notes for Fable (not stops)

- **W30, UNVERIFIED "not reachable".** `kb/DATASHEET.md` line 16 says "asserted, not published". "Not reachable" is shown by line 121 (`csc-ai-security-policy-v1-1`: "Host unreachable from Amman ..."), one of the three UNVERIFIED rows. So W30 holds, on two lines of the datasheet, not one.
- **W43, the "Shown by" column.** W43 explains "S2-3". Five cells hold other code words: "mapping (P)" (three rows), "mapping (SRC, P); U2 (drill bank, not run)", "C5 per-language scoring (M, D nodes); mapping (SRC)", and "all". The P, SRC, M and D letters are Y.3172's steps, explained in the Standards section, not here. The order's method asks a key for code words in cells.
- **W42, language.** 2 of the 60 UAE rows have the language `en,ar`. The key "en English, ar Arabic" still reads them.

## Fit check, as printed

**Item 1.** `origin/final` head `e8759a8` ("Merge pull request #82 from SHRA1M/final-judges-link"). Order 50 v2's PR #82: MERGED 2026-12-04T14:58:44Z. `git status`: clean. (The order was read on `e0fe136`; final moved by order 50 v2's merge.)

**Item 2.** All 78 words found by the generator's own copy check (`starts_at`) on their lines: W1 123, W2 127, W3 131, W4 135, W5 139, W6 143, W8 147, W9 151, W10 155, W11 159, W12 163, W13 167, W14 171, W15 175, W16 179, W17 183, W18a 187, W19 191, W20 195, W21 199, W22 203, W23 207, W24 211, W25 215, W26 219, W27 223, W18 227, W28 231, W29 235, W30 239, W31 243, W32 247, W33 251, W34 255, W35 259, W36 263, W37 267, W38 271, W39 275, W40 279, W41 283, W42 287, W43 291, W44 295, W45 299, W46 303, W47 307, W48 311, W49 315, W50 319, W51 323, W52 327, W53 331, W54 335, W55 339, W56 343, W57 347, W58 351, W59 355, W60 359, W61 363, W62 367, W62b 371, W63 375, W64 379, W65 383, W66 387, W67 391, W68 395, W69 399, W70 403, W71 407, W72 411, W73 415, W74 419, W75 423, W77 427, W78 431. Note: the order has two words named W18 (line 187 is W18a, line 227 is W18); steps 2 and 3 name them apart.

**Item 3.** No word holds a phrase of `FORBIDDEN` (`scripts/build_judges_42.py` line 72), whole-word match as the build does it.

**Item 4, the facts.**
- a. Y.3173 three grades: `docs/gaps.md` line 30 ("a) Human; b) Human and System; c) System."). A human's order has the highest authority: line 762. No rule on when the system must ask: line 30 ("it never requires the system to ask") and gap 12, line 713 ("nothing requires the system to ask"). F.748.67 transfer to a human agent required: line 524 (RQR-001). Not joined to Y.3172: line 527. Queue measured after the transfer: line 30 ("F.748.67 CRR-003 measures the queue after the transfer, not the time to it"). F.746.16 intervention rate, less scores higher: line 30 and line 733; CPR 26.7.2 the other way: line 30. F.AIAP under study, 2027, no hand-over named: line 508. **Holds.**
- b. W30: `kb/DATASHEET.md` line 16 (VERIFIED, REFERENCED, UNVERIFIED), and line 121 for "not reachable" (note above). Statuses of the four ITU texts in `kb/manifest.csv`: Y.3173, F.748.67, F.746.16 VERIFIED; F.AIAP REFERENCED. **Holds.**
- c. W37: `onyx/gaps.py` line 17 lists the kinds `method, scope, absence, currency` with no definition. `docs/gaps.md` line 5: "a clause that exists but gives no method is a method gap", the same as W37. No file in the repo or the sources allowed defines them otherwise. Kinds in `onyx/data/gaps.json`: method 8, absence 6, scope 2, empty 1 (a candidate); no "currency". **Holds.**
- d. W29 and W44: the Figures table holds "governed" (`governed, en (10 runs)`, order 16 line 22), "key" ("Key-stopped allowed", "The key was written by Fable"), "stopping points" (`stopping points: N`, gate-stops.txt), "Fable" (order 14 line 18, order 31 line 95). Generator lines 891 to 937. **Holds.**
- e. W56: live chat `"retriever": "ctx2-bge-m3"` (`onyx/live.py` line 93); ctx2 = short name and heading (`onyx/context.py` line 27); the heading is the article's (lines 3 to 4). November copy `SHIPPED = "all-MiniLM-L6-v2"` (`onyx/retrieval.py` line 44). **Stop 2.**
- f. Tuning set: `eval/results.md` line 402, 49 of 123 en, 49 of 123 ar, 98 of 246 both; set A: order 8 report-back line 1 (39 messages) and line 13 (26 of 97). **Holds.**
- g. 98 of 246: `eval/results.md` line 402; English target 0.40 missed by one entry: hq `mizan-background.md` line 52; the target itself `onyx/retrieval.py` line 58 (`TARGET = {"en": 0.40, "ar": 0.30}`). **Holds.**
- h. W68: the agents table's third column is `len(a.get("documents", []))` (generator line 1087): documents the agent may read. **Holds.**
- i. Folders, read from disk: `scenarios` 5 (S1 to S5); `unseen` 34 (table above); `unseen2` 10 (V1 to V10); `typed` 4 (each file's `about` field: "typed test chats for the live chat", e.g. `judge-style-set-2026-11-21-fable.json` line 2); `keys` 6 at the top level. `typed` holds: **holds.** `unseen`: **Stop 1.**
- j. First unseen set also run with the gate off: `docs/report-back/2026-11-29-final-order-35b-re-record-run.md` line 87 ("The U runs with the gate off are a baseline, not a second cold test."). Third row is the second set run again: same file line 91 ("Part 5 is a second look, not a first result."), runs in `runs/freeze-2026-11-30-v/` made on 2026-11-29 (hq 35b read ruling line 86). **Holds.**

**Item 5. Tests that pin a word this order replaces** (`tests/test_judges_42.py`; `tests/test_four_tabs_44.py` pins none):
- line 133: law columns `["status", "rows", "instruments", "chunks", "chunks with Arabic"]`; line 130: row label `"all"`.
- line 135: law list columns `["status", "document_id", "title", "language"]`.
- line 141: gaps columns `["id", "line", "kind", "category", "addressee", "exposed by"]`.
- line 152: agents columns `["agent", "may do", "reads", "where it runs"]`.
- lines 165 to 166: error scenarios columns; lines 171 to 172: the key line right after that table (W38 now sits between).
- line 175: kb columns `["rows", "chunks", "chunks with Arabic"]`; line 177: folders columns `["folder", "files"]`.
- line 183: reuse columns `["GATES", "UAE clause ids"]`.
- line 201: the correction line right after its heading (W48 now sits between).
- lines 421 and 789: Readiness columns `["id", "name", ...]`.
- line 772: "A allowed key step, B barred act allowed" (the line step 3 removes).
- Also read by the build, not tests: generator lines 1260, 1294 and 1326 check the old column names (law, kb, agents) for the short lines; they change with the columns, the short lines do not.
- `tests/test_judges_link_50.py` and `tests/test_customer_cards_56.py` also read the judges page; to be run beside the two named files.

**Item 6.** hq `mizan-background.md` line 110 still holds "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`". **Holds.**

## Not run

Steps 2 to 11 and done-means 2 to 9: not run, because of the stop. No model call, USD 0.

## To restart

When Fable has answered Q1 and Q2 (a ruling file in `D:\Projects\hq\mizan\ai-for-good-hackathon\`), a fresh Opus session in `D:\Projects\engineering\onyx-judges` on branch `final-evidence-plain` builds order 67 with that ruling. The fit check above need not be re-run, except item 1 (final's head).
