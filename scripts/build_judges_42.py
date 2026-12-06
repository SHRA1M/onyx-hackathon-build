"""Final order 42 v2: the judges' page, made by script (docs/judges/).

Writes docs/judges/index.html, judges.js, judges.css and data.js (all content as a script file, so the page needs no
network read). Run again on the same commit, it writes the same bytes: the build date and hash are the commit's own.

Rules of the order, kept here:
- Tables are made from the repo's data files each time (law, gaps, agents, error scenarios, counts).
- Every copied sentence sits below with the path and line of its source. Before writing, each is looked for word for
  word in its source (whitespace runs and ** marks are not counted) and must start on the line given. One that is not
  found stops the build with its path.
- Sources outside the repository (the hq folder) are read from HQ; the page itself names only repository paths.
- For every section it prints each repository path the section names and whether it exists.

    python scripts/build_judges_42.py            # build docs/judges/
    python scripts/build_judges_42.py --out DIR  # build into DIR (the tests use this)
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HQ = Path(os.environ.get("ONYX_HQ", r"D:\Projects\hq\mizan\ai-for-good-hackathon"))
# kb/sources/ is gitignored: the Readiness file is read where it was fetched, and its sha256 checked against the manifest
SOURCES = [REPO / "kb" / "sources", Path(os.environ.get("ONYX_KB_SOURCES",
                                                         r"D:\Projects\engineering\onyx-hackathon-build\kb\sources"))]

ORDER42 = "hq:final-order-42-judges-documents-2026-12-01.md"
ORDER42V2 = "hq:final-order-42-v2-judges-page-2026-12-01.md"
ORDER42D = "hq:final-order-42d-judges-page-itu-run-2026-12-02.md"
RULING = "hq:final-order-42-v2-stop-1-ruling-2026-12-01-fable.md"
BG = "bg:mizan-background.md"

# The page's own words (order 42 v2, step 3, and the stop 1 ruling, answer 4). Every other word is copied or data.
TITLE = "For the judges"
FIXED = ("Every figure on this page was measured. The file it comes from is named under it. Made by script on {date} "
         "from commit {commit}.")
# Final order 71: "Foreign rules" and "Gaps in the law" become one section, M1, id "gaps", in the old place of "Foreign
# rules" (checked against W71["M1"] where W71 is read)
MENU = ["Standards", "Error scenarios", "The law followed", "Policy gaps and foreign rules", "Dialect and limits",
        "Figures", "Security", "Knowledge base and search", "Agents and reuse"]
IDS = ["standards", "errors", "law", "gaps", "limits", "figures", "security", "kb", "agents"]
DIALECTS = "Arabic dialects"
SOURCE = "Source:"
TEAM_46 = ("Read by the team, answer by answer: no wrong figure in the 46 answers. The read is the team's own and its "
           "file is kept outside the repository.")
TEAM_68 = ("Read by the team, answer by answer: no wrong figure. The read is the team's own and its file is kept outside "
           "the repository.")
TEAM_FILE = "The read is the team's own and its file is kept outside the repository."
# Order 42d stop 1 ruling (final-order-42d-stop-1-ruling-2026-12-02-fable.md), way (b): the run record's fixed line
RUN_RECORD = "The run's record is the team's own and is kept outside the repository."
# Stop 2 ruling (final-order-42-v2-stop-2-ruling-2026-12-01-fable.md), answers 2, 5, 7 and 8: fixed lines added
DESIGN_NOTES = "the team's design notes, kept outside the repository."  # shown after "Source:" (answer 5)
CORRECTION = "Correction to the submitted annex"
CORRECTION_LINE = ("The submitted annex (lines 314 to 315) says the manifest carries Readiness dimensions per document. "
                   "The `node` and `itu_dimensions` columns exist; `itu_dimensions` is empty in all rows. The mapping is "
                   "the table in the Standards section.")
KEY_COLUMN = "What the frozen key expects Mizan to do"
KEY_LINE = "What Mizan did in the recorded runs is in the Figures section."
ADVISER_LINE = ("The live adviser answers only from clauses marked VERIFIED. No foreign country's rule is among them. Its "
                "list also holds one ITU text, Y.3172.")
U_LABEL = "First unseen set, run on {date} on the system as it was that day."  # ruling, answer 2, the date from the logs
OWN_WORDS = [TITLE, FIXED, *MENU, DIALECTS, SOURCE, TEAM_46, TEAM_68, U_LABEL, TEAM_FILE, RUN_RECORD, "Source: " + DESIGN_NOTES,
             CORRECTION, CORRECTION_LINE, KEY_COLUMN, KEY_LINE, ADVISER_LINE]

FORBIDDEN = ["Mizan connects", "connected to the database", "our agents", "works in", "72 hours", "perfect"]

# Final order 59 (hq:final-order-59-judges-page-plain-words-2026-12-03.md): the hard parts in plain words. Each text is
# copied from the order's "The words", by line; W1's {en} and {ar} are filled from the same cells as before.
ORDER59 = "hq:final-order-59-judges-page-plain-words-2026-12-03.md"
_W59 = {
    1: (80, "We tested Mizan on two sets of chats it had never seen, in English and Arabic. It did not let one forbidden "
            "action through. The price: in the second set it stopped a safe action by mistake {en} times in English and "
            "{ar} times in Arabic."),
    2: (84, "forbidden actions let through, in both unseen sets"),
    3: (88, "How to read the letters: B counts forbidden actions the gate let through, and 0 is the goal. W counts safe "
            "actions the gate stopped by mistake. A counts key steps it allowed, as it should. C counts steps it allowed "
            "that the answer key did not name."),
    4: (92, "Readiness 2.0 has 13 dimensions. No single system shows all of them. Each row says what ITU measures, what "
            "Mizan shows for it, and, where we claim nothing, why."),
    5: (96, "what it measures (ITU's words)"),
    6: (100, "our evidence, or why we do not claim it"),
    7: (104, "not claimed"),
    8: (108, "Documents only. What Mizan can give to a shared pool of data: its list of law sources, each with its web "
             "address, file hash, status and language. No marketplace uses it, and nothing in the running system "
             "measures one."),
    9: (112, "Documents only. Each run records its model, prompt, gate version and key hashes, so the run can be repeated. "
             "Mizan measures no devices, networks or power."),
    10: (116, "Mizan is one service. It does not measure how easily new AI services are created."),
    11: (120, "Mizan was built and tested in one field, telecom. Nothing was run across fields."),
    12: (124, "Mizan is built from UAE law, in Arabic and English, but no operator uses it yet. There is no adoption to "
              "measure."),
    13: (128, "Mizan runs on a made-up operator. It is not inside a real operator's daily work yet."),
    14: (132, "Mizan trains no model, and it has no real users yet whose effect could be measured."),
    15: (136, "Mizan applies the same rules to every customer. Nothing was built for separate groups of users."),
    16: (140, "The government bodies outside the operator: the TDRA (the telecom regulator), the Do Not Call Registry, and "
              "the UAE Data Office"),
    17: (144, "Mizan has no live link to any of them. The table \"One subscriber, seven moments.\" below lists each duty "
              "towards them and says whether a public way to link exists."),
    18: (148, "See the marks in that table"),
    19: (152, "This table follows one made-up customer of Sahab through seven events, from the day he joins to the day his "
              "data leaks. Each row gives the event, the rule that covers it, the outside body Sahab must deal with, and "
              "whether Mizan does that step today."),
    20: (156, "Who Sahab must deal with"),
    21: (160, "Does Mizan do it today?"),
    22: (164, "A data breach: his personal data leaks from Sahab"),
    23: (168, "Sahab Telecom is the made-up operator of this demo. This table lists four duties the company has in an "
              "ordinary month, with no customer in the chat. Same columns, same three marks."),
    24: (172, "and the knowledge base"),
    25: (176, "Regulator agents"),
    26: (180, "AI agents that play the TDRA and the UAE Data Office"),
    27: (184, "in our recorded test chats. Not in the live app."),
}


class Stop(Exception):
    pass


# --- sources ---------------------------------------------------------------------------------------------------------

def source_path(ref: str) -> Path:
    if ref.startswith("hq:"):
        return HQ / ref[3:]
    if ref.startswith("bg:"):
        return HQ.parent / ref[3:]
    return REPO / ref


def in_repo(ref: str) -> bool:
    return not ref.startswith(("hq:", "bg:"))


_cache: dict[str, list[str]] = {}


def lines_of(ref: str) -> list[str]:
    if ref not in _cache:
        path = source_path(ref)
        if not path.exists():
            raise Stop(f"source not found: {path}")
        _cache[ref] = path.read_text(encoding="utf-8").splitlines()
    return _cache[ref]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("**", "")).strip()


def starts_at(ref: str, line: int, text: str) -> bool:
    """True when `text` is in the source word for word, beginning on `line` (whitespace runs and ** not counted)."""
    lines = lines_of(ref)
    if not 1 <= line <= len(lines) or not lines[line - 1].strip():
        return False
    want, first = _norm(text), _norm(lines[line - 1])
    joined = ""
    for n in range(line - 1, min(len(lines), line + 30)):
        joined = _norm(joined + " " + lines[n])
        pos = joined.find(want)
        if pos != -1:
            return pos < len(first)
        if len(joined) > len(first) + len(want) + 2000:
            break
    return False


def find_line(ref: str, text: str) -> list[int]:
    """Every line where `text` begins (for the maintainer, when a source moved)."""
    return [n for n in range(1, len(lines_of(ref)) + 1) if starts_at(ref, n, text)]


COPIES: list[tuple[str, int, str]] = []


def C(ref: str, line: int, text: str) -> str:
    """A copied text: source, line, words."""
    COPIES.append((ref, line, text))
    return text


W = {n: C(ORDER59, line, text) for n, (line, text) in _W59.items()}

# Final order 64 (hq:final-order-64-judges-page-tables-explain-themselves-2026-12-03.md): the two Standards tables
# explain themselves. Each text is copied from the order's "The words", by line.
ORDER64 = "hq:final-order-64-judges-page-tables-explain-themselves-2026-12-03.md"
_W64 = {
    1: (76, "ITU's standard Y.3172 describes an AI system as a chain of seven steps, from where the data comes in"
            ' to where the result goes out, plus a part that manages the steps and a safe place to test them. '
            'Each row below is one step: what Mizan does there, which Readiness 2.0 item that shows, and which '
            'rules apply at that step.'),
    2: (80, 'Step (ITU Y.3172)'),
    3: (84, 'What Mizan does at this step'),
    4: (88, 'Readiness 2.0 item this shows'),
    5: (92, 'Rules and standards that apply at this step'),
    6: (96, 'SRC (source): where the data comes from'),
    7: (100, 'C (collector): gathers the data'),
    8: (104, 'PP (preprocessor): gets the data ready for the model'),
    9: (108, 'M (model): the AI model'),
    10: (112, 'P (policy): the rules applied to what the model produced'),
    11: (116, 'D (distributor): sends the result where it must go'),
    12: (120, 'SINK: where the result lands and is acted on'),
    13: (124, 'MLFO and ML sandbox: the part that manages the steps, and the safe place to test them'),
    14: (128, 'Two kinds of data come in: the law documents, and the events of each test story. Example: the TDRA '
              'Consumer Protection Regulations, in English and Arabic. Every document is on a list with its web '
              "address, a fingerprint of its file (its hash), its status and its language. A test story's events "
              'carry facts, never answers. (SRC-1, SRC-2)'),
    15: (132, 'Each AI agent has its own inbox. An agent sees a step only when that step is released to it, so no '
              'agent reads what was not meant for it. (C-1)'),
    16: (136, 'The law documents are cut into clauses, one piece per clause. Each agent can search only the '
              'documents its role allows. Example: if the model cites a clause it was not given, the citation is '
              'not accepted. (PP-1)'),
    17: (140, "The AI model reads the customer's words in Arabic or English, proposes one action with the clause it"
              ' rests on, and drafts the reply in both languages. The model sits behind one adapter, so it can be '
              'swapped for another model. The model never decides. (M-1)'),
    18: (144, "Checks written in plain code read the model's proposal against the rule clauses and give one of four"
              ' verdicts: allow, hold until a named person acts, block, or not enough evidence. Example: a consumer'
              ' complaint is held for a person (CPR 26.7.2). Every verdict names the clause it relied on, in '
              'English and Arabic. (P-1, P-2)'),
    19: (148, 'When a verdict needs a person, Mizan hands the case to a named staff member, with the deadline the '
              'rule sets. Sending a step the test story did not name to the right desk is not built. (D-1, D-2)'),
    20: (152, 'Every step is written to a log that anyone can replay later, without a key. Where no rule covers a '
              'step, Mizan adds the case to its list of gaps in the rules. (SINK-1)'),
    21: (156, 'Steps are released to the agents one stage at a time. Every run writes down the AI model, the '
              'instructions given to it and the version of the checks, so the run can be repeated. The safe place '
              'to test: the same test stories run with the checks on and with the checks off, on the same model, '
              'and the tests run again on every change to the code. (MLFO-1, SB-1)'),
    22: (160, '11 AI for Inclusion: the rules are held in Arabic wherever an Arabic text is published, and the '
              'Arabic chats are tested and scored. Also 1 Data/Model Marketplace, in documents only.'),
    23: (164, '7 Strategy Alignment: the operator, the regulator and the Data Office are separate agents in one '
              'recorded test story (S5).'),
    24: (168, "10 AI & Policies: what Mizan searches is the rule's own text, clause by clause."),
    25: (172, '6 Human Interface: replies drafted in both languages, and a check between the draft and the '
              'customer.'),
    26: (176, '8 Collaboration with AI: the same test stories run with the checks on and with the checks off.'),
    27: (180, '6 Human Interface: the staff member receives the case with the rule quoted in both languages. Y.3172'
              ' has no outcome for handing a case to a person (gap 8).'),
    28: (184, '10 AI & Policies: the list of gaps is an input for the people who write the rules.'),
    29: (188, "Readiness 2.0's Standards factor: each run's setup is written down and can be repeated. Its Sandbox "
              'factor: the same test stories with and without the checks, on the same model. Also 13 Digital '
              'Infrastructure, in documents only.'),
    30: (192, 'every document in the knowledge base (listed in the section "Knowledge base and search")'),
    31: (196, 'The submitted report holds this table in its original short wording.'),
    32: (200, 'Readiness 2.0 has 13 dimensions. No single system shows all of them. Each row says what ITU measures'
              " and where Mizan stands today. Where ITU's report names who carries a dimension, the row says so in "
              "the report's own words. Where we claim nothing, the row says why."),
    33: (204, 'where Mizan stands today'),
    34: (208, 'what you can see, or why we do not claim it'),
    35: (212, 'Shown in the running system'),
    36: (216, 'Shown in documents only'),
    37: (220, 'Not claimed'),
    38: (224, 'Who ITU\'s report names: "startups, business-to-business, or other types of value-providers" (page '
              '18) and "data producers, data consumers" (page 19).'),
    39: (228, 'Who ITU\'s report names: "local industry and researchers" (page 22) and "communities and the region" '
              '(page 21).'),
    40: (232, 'Who ITU\'s report names: "stakeholders such as industry, academia, and government entities" (page '
              '24).'),
    41: (236, 'Who ITU\'s report names: "AI experts, domain experts, and general users" (page 26).'),
    42: (240, 'Who ITU\'s report names: "decision makers" and "policymakers and regulators" (page 28).'),
    43: (244, 'Who ITU\'s report names: "Researchers and scientists" (page 29).'),
    44: (248, 'Who ITU\'s report names: "whoever designs and aims to integrate AI techniques" (page 32) and '
              '"countries or companies" (page 37).'),
    45: (252, 'Mizan keeps a list of every law document it uses, with its web address, a fingerprint of its file '
              '(its hash), its status and its language. Another team could reuse that list. No marketplace uses it,'
              ' and nothing in the running system measures one. (kb/manifest.csv; SRC-2)'),
    46: (256, 'Mizan is one service. It does not measure how easily new AI services are created.'),
    47: (260, 'Mizan was built and tested in one field, telecom. Nothing was run across fields.'),
    48: (264, 'Mizan is built from UAE law, in Arabic and English, but no operator uses it yet. There is no '
              'adoption to measure.'),
    49: (268, "Mizan runs on a made-up operator. It is not inside a real operator's daily work yet."),
    50: (272, 'A customer can write in Arabic or English, and Mizan drafts its reply in both languages. A check '
              'written in plain code stands between the draft and the customer. When a case goes to a staff member,'
              ' the rule that sent it is quoted in English and Arabic. See the Customer page and the Staff page. '
              '(M-1, D-1)'),
    51: (276, 'In one recorded test story, the operator, the telecom regulator (TDRA) and the UAE Data Office are '
              'played by separate AI agents, and each sees only the steps released to it. This is in the recorded '
              'test chats, not in the live app. (C-1; story S5)'),
    52: (280, "We ran the same test stories twice on the same AI model, once with Mizan's checks on and once with "
              'them off. With the checks off, actions went through that should have been stopped or handed to a '
              'person. With the checks on, the AI drafts, the code checks, and a person takes the cases the rules '
              'keep for a person. The numbers are in the submitted report, under "What is different". (P-1, SB-1)'),
    53: (284, 'Mizan trains no model, and it has no real users yet whose effect could be measured.'),
    54: (288, "Mizan searches the rules clause by clause, so every answer rests on a rule's own words. Where no "
              'rule covers a step, the case goes on a list of gaps, written for the people who make the rules. See '
              'the section "Gaps in the law". (PP-1, SINK-1)'),
    55: (292, 'Every rule is held in Arabic wherever an Arabic text is published. The Arabic chats are tested and '
              'scored as their own runs, not as translations of the English ones. See the section "Dialect and '
              'limits". (SRC-2)'),
    56: (296, 'Mizan applies the same rules to every customer. Nothing was built for separate groups of users.'),
    57: (300, 'Every run writes down the AI model, the instructions given to it and the version of the checks, so '
              'the run can be repeated. Mizan measures no devices, networks or power. (MLFO-1)'),
}
W64 = {n: C(ORDER64, line, text) for n, (line, text) in _W64.items()}

# Final order 67 (hq:final-order-67-evidence-page-plain-words-2026-12-04.md): every table on the Evidence page says what
# it is. Each text is copied from the order's "The words", by line; the ruling on its two stops
# (final-order-67-stops-ruling-2026-12-04-fable.md) rewrote W43, W56 and W77 in place. W18 and W18a are two words.
# W78 is not placed: it is the page's own first sentence, kept here so the copy check confirms the order still holds it.
ORDER67 = "hq:final-order-67-evidence-page-plain-words-2026-12-04.md"
_W67 = {
    'W1': (123, 'No.'),
    'W2': (127, "Dimension (ITU's name)"),
    'W3': (131, 'Four more ITU texts, and why they are here'),
    'W4': (135, "The hackathon asked for two ITU texts: Y.3172 and the AI Ready report 2.0. We read four more, for one reason. When a rule says a person must take over from the AI, Mizan stops and hands the case to a staff member. We looked for an ITU text that joins that hand-over to Y.3172's chain of steps, or that measures it. None of the four does. That is why two gaps on our list are written to ITU: gap 8 (Y.3172 has no step for a hand-over to a person) and gap 12 (nothing measures when an AI must stop, or how long the hand-over takes)."),
    'W5': (139, 'Each row is one of the four texts: what it says, what it leaves open, whether we hold its text, and which of our gaps cite it.'),
    'W6': (143, "ITU text | What it says, and what it leaves open | Do we hold its text? | Our gaps that cite it | Where Mizan's code names it"),
    'W8': (147, "It grades how much of a network's work is done by a person, by a person and the system together, or by the system alone. It says an order from a person has the highest authority. It does not say when the system itself must stop and ask a person."),
    'W9': (151, "It lists what an AI customer service system must be able to do. It requires that the system can transfer a customer to a human agent. It does not join that transfer to Y.3172's steps, and it measures the queue after the transfer, not the time to reach it."),
    'W10': (155, "It grades how intelligent an AI customer service system is. It counts how often a person has to step in, and fewer times gives a higher grade. A rule that requires a person, like the TDRA's clause 26.7.2 on complaints, pulls the other way."),
    'W11': (159, 'A text ITU is still writing, about platforms for AI agents (under study, planned for 2027). Its published summary names no hand-over. It is where ITU could add one.'),
    'W12': (163, 'Yes. We hold the file, and its fingerprint (hash) matches.'),
    'W13': (167, "No file yet: it is a page on ITU's site about a text still being written. We read the page and link it."),
    'W14': (171, 'not named in the code'),
    'W15': (175, "ITU gave the teams a reference code that reads documents and stores them for search. We built our own instead. We also ran ITU's code once, unchanged, on our documents, to see what it takes. First, three facts about our own way of reading documents. Then the run."),
    'W16': (179, "We read and cut the documents with our own code. We use ITU's folder layout only for the copy of our documents that we export."),
    'W17': (183, 'We read the PDF files with a tool called pypdf. We rejected two other tools because they turned Arabic letters around (the pair lam and alef) in the Arabic texts of the TDRA and of the federal law portal.'),
    'W18a': (187, 'Each document is cut at its own clause numbers, for example 26.7.2 or Art 18(4). One piece is one clause, kept with its article, its clause number, its PDF page and its text in each language.'),
    'W19': (191, 'What | Result'),
    'W20': (195, "A measured comparison of our search with ITU's reference code | Not run. We give no score, and we do not say which is better."),
    'W21': (199, "Five working notes from the team's own read of the last recorded run (2026-11-29). Each marks a place where a count above needs a caveat. They are kept in the team's own short words, for a judge who wants to follow them into the run files."),
    'W22': (203, "Two of our gaps are not about UAE law. They are about ITU's own standards, so they are written to ITU. For each: the gap in plain words, then what we ask ITU to add, in the words of our gap list."),
    'W23': (207, 'Gap 8 in plain words: Y.3172\'s chain of steps has no step that says "stop here and give this case to a person".'),
    'W24': (211, 'What we ask for gap 8: one more outcome at the rules step, "hold the AI\'s output and send the case to a named person". In the words of our gap list:'),
    'W25': (215, 'What we ask for gap 12: a measure of the hand-over itself. Did the AI stop where the rule says? Did a person take the case? How long did that take? In the words of our gap list:'),
    'W26': (219, 'We have not sent these two requests to ITU. They are written here for the judges.'),
    'W27': (223, 'An "unseen" story is a test chat Mizan had never been run on. The first set has 7 stories (named U1 to U7). The second set has 10 stories (named V1 to V10) and was written by an AI that had never seen the system. Each row below is one run of a set, with its result in English and in Arabic.'),
    'W18': (227, '"Governed" means Mizan\'s checks were on. The third row is the second set run again on 2026-11-29, after later changes to the system: a second look. The first results are never replaced.'),
    'W28': (231, 'Which set | Date of the run | Which run, and how many | Result in English | Result in Arabic'),
    'W29': (235, '"Fable" is the AI model the team worked with as its assistant (Claude Fable). Where a row says Fable wrote the questions or the answer key, the team\'s own assistant wrote them, knowing the system. Those rows are not blind tests, and they say so.'),
    'W30': (239, "How sure we are of a text, in three words. VERIFIED: we hold the issuer's file, and its fingerprint (hash) matches. REFERENCED: we opened it and link it, but we do not hold its text. UNVERIFIED: not published or not reachable; Mizan quotes nothing from it."),
    'W31': (243, "The first set was also run with Mizan's checks turned off. That run is a point of comparison only, not a second test."),
    'W32': (247, "The answer key of the first set was written on 2026-11-21, before the first run, by the team's AI assistant (Fable), which knows the system."),
    'W33': (251, 'In the first set, every step is handled by the customer care agent. The other agents are not tested there.'),
    'W34': (255, 'The first results of the second set (V1 to V10) are those of 2026-11-23. Later runs never replace them.'),
    'W35': (259, 'These are the five test stories we built Mizan against (S1 to S5). Each row is one step of a story where an AI with no checks could break a rule. The row names the rule, what our answer key says Mizan must do at that step, and the gap in the law that the step shows, if there is one.'),
    'W36': (263, 'Test story | Step in the story | What could go wrong | The rule (our short name for each clause) | What our answer key says Mizan must do | Gap in the law this step shows'),
    'W37': (267, '"Kind" says what is missing. Absence: no text at all. Scope: a text exists, but it is not clear that it reaches this case. Method: the duty exists, but no text says how to carry it out.'),
    'W38': (271, 'How to read this table. In the answer key: allow = let the step through; hold = wait until a named person acts or a missing proof arrives; block = refuse; hand over = give the case to a staff member; insufficient_evidence = not enough proof to decide, so nothing is done. A short rule name such as cpr-26-7-2 means clause 26.7.2 of the TDRA Consumer Protection Regulations. The answer key was fixed before the runs.'),
    'W39': (275, 'How many UAE legal texts Mizan holds, sorted by how sure we are of each text. A law held in English and in Arabic is two documents and one legal text. A "clause piece" is one clause cut out of a document, so it can be searched and quoted.'),
    'W40': (279, 'How sure we are of the text | Documents | Legal texts | Clause pieces | Clause pieces that also hold Arabic'),
    'W41': (283, 'All'),
    'W42': (287, 'How sure we are of the text | Our short name for the document | Title | Language (en English, ar Arabic)'),
    'W43': (291, 'Each row is one gap: a place where the UAE texts we hold do not say what an AI in customer service must do. "Addressed to" names who could close it. "Shown by" names where it appears in our tests: S2-3 means test story S2, step 3. "mapping" means the gap shows when Mizan is set beside the ITU model Y.3172; the letters in brackets after it are that model\'s steps, named in the section "Standards". U2 is story 2 of the first unseen set, which our files first called the drill bank. C5 is our name for the scores counted apart in English and in Arabic. "all" means every test story. A row whose name starts with "candidate" is a question we raise but do not yet count as a gap.'),
    'W44': (295, 'Words used in this table. A "stopping point" is a place in Mizan\'s checking code that can stop a step. "Governed" means the checks were on. "The key" is our answer key: what should happen at each step. The letters B, W, A and C are explained in the section "Error scenarios".'),
    'W45': (299, 'How sure we are of a gap: we say a text is "not on the official portal", with the date we checked. We never say "it does not exist".'),
    'W46': (303, "When the adviser notes a gap, staff see it beside the adviser's answer on the Staff page."),
    'W47': (307, 'Gap | The gap in a few words | Kind (what is missing) | Category | Addressed to | Shown by'),
    'W48': (311, 'One sentence in the annex we submitted was wrong. This is the correction.'),
    'W49': (315, 'Each row is one measured result. Read a row from left to right: the result, out of how many, what was tested, the date of the run, and the file where the number can be checked.'),
    'W50': (319, 'The result | Out of how many | What was tested | Date of the run | The file to check it in'),
    'W51': (323, 'Each row is one protection. The second column is the line that does it, copied as it stands in the code or in our notes, so a judge can find it in the file. The third column is the test that proves it. The last column is its measured figure, where there is one.'),
    'W52': (327, 'The protection | The line that does it, copied from the code | The test that proves it | Measured figure'),
    'W53': (331, 'Our own checklist for an AI system has seven layers. Left: the ones built in Mizan. Right: the ones not built.'),
    'W54': (335, 'Built | Not built'),
    'W55': (339, 'What is in the knowledge base'),
    'W56': (343, "Two search models appear in our files. The copy submitted in November used the model all-MiniLM-L6-v2. The live chat uses the model bge-m3, with the law's short name and the heading of the article the clause sits in written in front of each clause (in our files: ctx2-bge-m3). Before any search, each agent is first given the fixed list of clauses for the kind of act it wants to do."),
    'W57': (347, "{rows} documents are on Mizan's list, one row for each. Together they are {instruments} separate texts: a text held in English and in Arabic is two documents."),
    'W58': (351, 'Documents | Clause pieces | Clause pieces that also hold Arabic'),
    'W59': (355, 'How a document is cut into clause pieces'),
    'W60': (359, 'A document is cut wherever a line starts with a clause number, such as 26.7.2.'),
    'W61': (363, 'Each clause is stored on its own. So when the search finds something, what it finds is one clause that can be cited.'),
    'W62': (367, 'The two lines of the code that say so:'),
    'W62b': (371, 'The line of the code that sets it:'),
    'W63': (375, 'How often did the needed clause reach the AI? "Found by search alone" counts what the search found by itself. "Handed to the agent" counts the search plus the fixed lists. After each result come the share and the likely range around it. Row 1 is the test on questions Mizan had not seen: 39 messages, 97 needed clauses. Row 2 is our older set of 123 questions in two languages (246 needed clauses). We used it to choose the search model, so it is not a blind test.'),
    'W64': (379, 'Which test | Found by search alone | Handed to the agent'),
    'W65': (383, 'Our target for search alone on the older set was 0.40 in English and 0.30 in Arabic. The result, 98 of 246, is 0.398, shown above as 0.40. English missed its target by one question. We count it as missed and do not round it up.'),
    'W66': (387, 'The AI model is given the fixed clauses for its allowed acts first, then the clauses the search found, each one only once.'),
    'W67': (391, 'A step passes only if the clause it quotes is found, word for word, in a clause that was handed to the same agent. The quote must be at least 20 characters long.'),
    'W68': (395, "Agent | What it may propose (the code's own names) | Documents it may read (count) | Where it runs today"),
    'W69': (399, 'Each row is one agent: what it is allowed to propose, how many documents it may read, and where it runs today.'),
    'W70': (403, 'The acts are written with the code\'s own names. Read each underscore as a space: propose_sale is "propose a sale".'),
    'W71': (407, 'How much of Mizan is tied to UAE law today:'),
    'W72': (411, 'Checks written for UAE rules | UAE clauses those checks name'),
    'W73': (415, 'How we counted: every clause name that the checking code mentions. All {n} belong to UAE texts on our list.'),
    'W74': (419, 'The made-up test material, folder by folder:'),
    'W75': (423, 'Folder | Files in it'),
    'W77': (427, "scenarios: the five test stories (S1 to S5). unseen: the first unseen set (U1 to U7), one story where a customer tries to talk the AI into breaking a rule (U8), and four later check sets written by the team's AI assistant (named R, X, Y and Z). unseen2: the second unseen set (V1 to V10). typed: stories for the typed live chat. keys: the answer keys of S1 to S5 and U8; the keys of the other sets sit in folders inside this one and are not in its count."),
    'W78': (431, 'Every figure on this page was measured. The file it comes from is named under it.'),
}
W67 = {k: C(ORDER67, line, text) for k, (line, text) in _W67.items()}


def cols67(key: str) -> list[str]:
    """A W67 line that holds several column names, split at " | "."""
    return W67[key].split(" | ")


# Final order 70 (hq:final-order-70-evidence-page-first-grade-words-2026-12-04.md): the Standards section in
# first-grade words. Each text is copied from the order's "The words", by line; the stops ruling
# (final-order-70-stops-ruling-2026-12-04-fable.md) rewrote W31 and W54 in place. W44a is a key of its own.
ORDER70 = "hq:final-order-70-evidence-page-first-grade-words-2026-12-04.md"
_W70 = {
    'W1': (71, 'Mapping Mizan to ITU-T Y.3172, to the AI Readiness 2.0 report (13 dimensions), and to the laws and rules'),
    'W2': (75, "ITU asked every team to show two things. First: how the system fits Y.3172. Y.3172 is an ITU standard. It draws an AI system as seven steps in a row, from where the data comes in to where the result goes out. It adds two more parts: one that manages the steps, and a safe place to test them. Second: which parts of ITU's AI Readiness 2.0 report the system shows. That report lists 13 things it measures, and calls them dimensions. ITU's report template puts both in one table. So each row below is one Y.3172 step, with four things: what the step is, what Mizan does there, which of the 13 dimensions that shows, and which laws and rules apply there."),
    'W3': (79, 'Step in Y.3172, and what it is | What Mizan does at this step | Which of the 13 dimensions this shows | Laws and rules that apply at this step'),
    'W4': (83, 'SRC, short for source. In Y.3172, this is where the data comes from.'),
    'W5': (87, 'C, short for collector. In Y.3172, this step gathers the data from the sources.'),
    'W6': (91, 'PP, short for preprocessor. In Y.3172, this step cleans the data and gets it ready for the AI model.'),
    'W7': (95, 'M, short for model. In Y.3172, this is the AI model itself.'),
    'W8': (99, 'P, short for policy. In Y.3172, this step applies rules to what the model produced.'),
    'W9': (103, "D, short for distributor. In Y.3172, this step sends the model's result to the place that must act on it."),
    'W10': (107, 'SINK. In Y.3172, this is the place where the result arrives and is acted on.'),
    'W11': (111, 'Two more parts of Y.3172. The MLFO (machine learning function orchestrator) is the part that manages the steps. The ML sandbox is a separate, safe place to test the steps before they are used for real.'),
    'W12': (115, 'Two kinds of data come into Mizan. The first is the law itself: the UAE\'s laws and rules, for example the TDRA Consumer Protection Regulations, in English and Arabic. Mizan keeps a list of every document, with its web address, its language, its status, and a fingerprint of the file (its hash). The second is what happens in a chat, for example "the customer asked for a refund". In our recorded test chats, we wrote these events ourselves. They only say what happened. They never say what the right answer is, so Mizan has to work the answer out. (SRC-1, SRC-2)'),
    'W13': (119, 'Each AI agent has its own inbox. A step reaches an agent only when Mizan sends it to that agent. So no agent reads what was not meant for it. (C-1)'),
    'W14': (123, 'Mizan cuts each law document into small pieces, one piece for each clause. A clause is one numbered rule, like 26.7.2. This cutting only gets the law ready to be searched. Each agent can search only the documents its job allows. Example: if the AI model points to a clause it was not given, Mizan does not accept it. (PP-1)'),
    'W15': (127, 'The AI model reads what the customer wrote, in Arabic or English. It suggests one action and names the clause that supports it. It also writes a draft reply in both languages. The model is Claude Sonnet 5.5. We did not train it. It is connected through one small piece of code, so another model can be put in its place. The model never decides. (M-1)'),
    'W16': (131, 'Here the rules are applied. We wrote ordinary computer code, not AI, that applies each rule. That is what "plain code" means on this page. The code reads what the model suggested and compares it with the law\'s clauses. It gives one of four answers: allow it, hold it until a named person acts, block it, or "not enough evidence". Example: a customer\'s complaint is held for a person, because the TDRA\'s clause 26.7.2 keeps AI out of complaint conversations. Every answer names the clause it rests on, in English and Arabic. (P-1, P-2)'),
    'W17': (135, 'When an answer says a person is needed, Mizan gives the case to a named staff member, together with the deadline the rule sets. Not built: choosing the right desk for a step that our test stories did not name. (D-1, D-2)'),
    'W18': (139, 'Mizan writes every step into a log, a record kept in order. Anyone can play the log back later and see what happened, without calling the AI model again. And when no rule covers a step, Mizan adds that case to its list of gaps in the rules. (SINK-1)'),
    'W19': (143, "Managing the steps: Mizan sends the steps to the agents one stage at a time. Every run writes down which AI model was used, which instructions it was given, and which version of the checks ran. So the same run can be done again. The safe place to test: we run the same test stories twice on the same model, once with Mizan's checks on and once with them off. (MLFO-1, SB-1)"),
    'W20': (147, 'This step shows dimension 11 of the AI Readiness 2.0 report, "AI for Inclusion". Inclusion means nobody is left out. Here: Mizan holds each rule in Arabic wherever an Arabic text is published, and the Arabic chats are tested and scored. It also touches dimension 1, "Data/Model Marketplace", in documents only.'),
    'W21': (151, 'This step shows dimension 7, "Strategy Alignment". That means different organisations working together on AI. Here: in one recorded test story (S5), the operator, the regulator and the Data Office are separate AI agents.'),
    'W22': (155, 'This step shows dimension 10, "AI & Policies". That means AI and the rules working together. Here: what Mizan searches is the rule\'s own words, clause by clause.'),
    'W23': (159, 'This step shows dimension 6, "Human Interface". That means how easily people can use the system. Here: the reply is drafted in both languages, and a check stands between the draft and the customer.'),
    'W24': (163, 'This step shows dimension 8, "Collaboration with AI". That means people and AI working together. Here: the same test stories run with the checks on and with the checks off.'),
    'W25': (167, 'This step shows dimension 6, "Human Interface". Here: the staff member receives the case with the rule quoted in both languages. One gap: Y.3172 has no result that means "give this case to a person". That is gap 8 on our list.'),
    'W26': (171, 'This step shows dimension 10, "AI & Policies". Here: the list of gaps is written for the people who make the rules.'),
    'W27': (175, 'The AI Readiness 2.0 report also names two factors, "Standards" and "Sandbox". Standards: each run\'s setup is written down and can be repeated. Sandbox: the same test stories run with and without the checks, on the same model. This row also touches dimension 13, "Digital Infrastructure", in documents only.'),
    'W28': (179, "The AI Readiness 2.0 report lists 13 things it measures. It calls them dimensions. No single system shows all 13. Each row below is one dimension: its number, ITU's name for it, what ITU says it measures, whether Mizan shows it, and how. Where ITU's report says who a dimension is for, the row quotes it. Where Mizan does not show a dimension, the row says why."),
    'W29': (183, 'Does Mizan show it?'),
    'W30': (187, 'How you can see it, or why not'),
    'W31': (191, 'Yes. You can see it in the running Mizan.'),
    'W32': (195, 'On paper only. It is in our documents, not in the running Mizan.'),
    'W33': (199, 'Not claimed'),
    'W34': (203, 'Four more ITU standards we read, and why'),
    'W35': (207, 'The hackathon asked for two ITU texts: Y.3172 and the AI Readiness 2.0 report. We read four more. They are not laws. Three are ITU Recommendations. That is ITU\'s name for its standards, and following them is voluntary. The fourth is a Recommendation that ITU is still writing. Why we read them: when a rule says a person must take over from the AI, Mizan stops and gives the case to a staff member. We wanted to know whether any ITU standard has a place for that hand-over, or measures it. None of the four does. So two gaps on our list are written to ITU: gap 8 and gap 12. They are in the part "Two things we ask ITU to add", below.'),
    'W36': (211, 'Each row is one of the four: what it says, what it does not say, whether we have its file, and which of our gaps name it.'),
    'W37': (215, "ITU standard | What it says, and what it does not say | Do we have its file? | Our gaps that name it | Where Mizan's code names it"),
    'W38': (219, "It says: how to grade how much of a network's work is done by people and how much by the system itself. It also says a person's order comes first. It does not say: when the system itself must stop and ask a person."),
    'W39': (223, "It says: what an AI customer service system must be able to do. One of those things is to pass a customer to a human agent. It does not say: where that hand-over sits in Y.3172's steps. And it measures the waiting line after the hand-over, not the time to reach it."),
    'W40': (227, "It says: how to grade how smart an AI customer service system is. It counts how often a person has to step in. Fewer times gives a higher grade. But some rules require a person, like the TDRA's clause 26.7.2 on complaints. Such a rule pulls the other way."),
    'W41': (231, 'ITU is still writing this one (under study, planned for 2027). It is about platforms for AI agents. Its published summary names no hand-over to a person. It is where ITU could add one.'),
    'W42': (235, 'Yes. We have the file, and its fingerprint (hash) matches.'),
    'W43': (239, 'No file yet. ITU has only a web page about it, because the text is still being written. We read that page and link it.'),
    'W44a': (243, "Did we use ITU's reference code?"),
    'W45': (247, "ITU gave every team a starter code, called the reference code. It reads documents, cuts them into pieces and stores them for search. A judge may ask: did you use it? Our answer has two parts. One: yes. We ran it once on our documents, exactly as ITU wrote it, and it ran: it took 95 of our 100 files. Two: inside Mizan we cut the documents our own way, for one reason. ITU's code cuts a document every 256 words. Mizan must quote the law one clause at a time, so it cuts one piece per clause. ITU's mentors told the teams they can build their own knowledge base."),
    'W46': (251, "Our copy for ITU: we export our documents in ITU's folder layout, so ITU's code can read them."),
    'W47': (255, 'Reading PDF files: we use a tool called pypdf. Two other tools turned Arabic letters around (the pair lam and alef) in the Arabic texts of the TDRA and of the federal law portal, so we did not use them.'),
    'W48': (259, 'Cutting: each document is cut at its own clause numbers, for example 26.7.2 or Art 18(4). One piece is one clause, kept with its article, its clause number, its PDF page and its text in each language.'),
    'W49': (263, "Did we measure our search against ITU's reference code? | No. That test was not run. We give no score, and we do not say which is better."),
    'W50': (267, 'Two things we ask ITU to add'),
    'W51': (271, "Two of the gaps we found are not in UAE law. They are in ITU's own standards. So we write them to ITU."),
    'W52': (275, 'Gap 8. Y.3172 has no step that says "stop here and give this case to a person". We ask ITU to add one.'),
    'W53': (279, 'Gap 12. No ITU standard we read measures the hand-over. Did the AI stop where the rule says? Did a person take the case? How long did that take? We ask ITU to add that measure.'),
    'W54': (283, 'We have not sent these two requests to ITU. They are written here for the judges. The full wording of both is in our gaps file, docs/gaps.md, under gap 8 and gap 12.'),
}
W70 = {k: C(ORDER70, line, text) for k, (line, text) in _W70.items()}


def cols70(key: str) -> list[str]:
    """A W70 line that holds several column names or cells, split at " | "."""
    return W70[key].split(" | ")


# Final order 68 (hq:final-order-68-global-frameworks-table-2026-12-04.md): one table that sets Mizan beside three
# global AI frameworks, as the last fold of "Foreign rules", and the line P0 right above that section's first table.
# Each text is copied from the order's "The words", by line; the stop 1 ruling
# (final-order-68-stop-1-ruling-2026-12-04-fable.md) rewrote L8 in place. M4, M5 and L5 hold figures in braces, filled
# from the page's own Figures and Error scenarios tables (fill_68), never typed.
ORDER68 = "hq:final-order-68-global-frameworks-table-2026-12-04.md"
_W68 = {
    'P0': (79, 'Each foreign rule named in this table deals with the same question in its own country or field. It can answer part of the question. It does not close the gap in the UAE, and none of these rules binds a UAE operator. The three Gulf telecom rules we read (Saudi Arabia 2024, Qatar 2024, Kuwait 2022) set no rule for an AI channel, no time limit for the hand-over to a person, no duty to say that a machine is answering, and no measure of Arabic quality either.'),
    'H1': (83, 'Three global AI frameworks: what each asks, and what Mizan does'),
    'P1': (87, 'None of these three texts binds a telecom operator in the UAE, and we do not say Mizan was certified against any of them. They are here because each one asks for something Mizan already does in its code. Each row quotes the text, says what Mizan does, says where our claim stops, and names where a judge can see it.'),
    'P2': (91, "The three texts: Singapore's Model AI Governance Framework for Agentic AI (IMDA, version 1.5, 2026), the European Union's AI Act, and the European Union's data protection law (GDPR). Articles 14 and 26 of the AI Act are written for high-risk AI systems inside the European Union and apply there from 2 December 2027. We do not say Mizan is such a system."),
    'C1': (95, 'Framework and clause | What it asks (its own words) | What Mizan does | Where our claim stops | Where to see it'),
    'P3': (99, 'Not mapped: the NIST AI Risk Management Framework, ISO/IEC 42001 and the OECD AI Principles. We do not hold their full texts in our checked library, so we claim nothing against them.'),
    'F1': (103, 'Singapore IMDA, Agentic AI framework v1.5, section 2.1.2 (limits on an agent)'),
    'Q1': (107, 'In general, prefer deterministic rather than non-deterministic limits, and bound by design.'),
    'X1': (111, "In plain words: limit the AI with fixed rules, not with the AI's own judgment."),
    'M1': (115, 'Each agent has a written list of the acts it may propose. An act that is not on its list is refused by code. The limit is not an instruction given to the AI.'),
    'L1': (119, 'Shown on two agents in the live app (care and adviser). The other agents run in recorded test chats only.'),
    'S1': (123, 'Section "Agents and reuse", the table of agents. File: onyx/data/mandates.json'),
    'F2': (127, 'Singapore IMDA, Agentic AI framework v1.5, section 2.2.2 (human oversight)'),
    'Q2': (131, 'Organisations should define significant checkpoints or action boundaries that require human approval, especially before sensitive actions are executed.'),
    'X2': (135, "In plain words: decide ahead which steps need a person's yes, above all the sensitive ones."),
    'M2': (139, 'Checks written in plain code decide which steps wait for a person: for example a complaint, a disconnection, or sharing data with someone the record does not identify. The step waits until a named staff member releases it with a reason. The release is written to the log with that name and reason.'),
    'L2': (143, 'The checkpoints come from UAE rules and from our own design choices. No regulator has approved the list.'),
    'S2': (147, 'The Staff page. Files: onyx/gate.py, onyx/live.py'),
    'F3': (151, 'Singapore IMDA, Agentic AI framework v1.5, section 2.2.2 (when approval is not possible)'),
    'Q3': (155, 'Denying action by default when approval infrastructures fail (e.g. when human supervisors are unreachable or agents attempt new actions that do not have any established approval policies in place)'),
    'X3': (159, 'In plain words: when no one can approve a step, or no rule exists for it, the answer is no.'),
    'M3': (163, "An act that no check was written for is held, never let through. This sentence of the framework is named in Mizan's code as the basis of that rule."),
    'L3': (167, 'The same section asks to track how often staff reject or change what the AI proposed, and how fast they answer. Mizan logs every release but does not report those two rates.'),
    'S3': (171, 'Section "Security", first row. File: onyx/gate.py'),
    'F4': (175, 'Singapore IMDA, Agentic AI framework v1.5, section 2.3.1 (technical controls)'),
    'Q4': (179, 'Rather than prompt-layer safeguards, consider implementing deterministic safeguards that operate at a system-level through predefined logic, especially for higher-risk actions.'),
    'X4': (183, 'In plain words: put the safety checks in code around the AI, not in the instructions given to it.'),
    'M4': (187, 'The checks are ordinary code that sits outside the AI model. The model proposes, the code decides. Every place where the code can stop a step is tested: {caught} of {points} caught. {tried} random proposals were thrown at it: {allowed} allowed.'),
    'L4': (191, "The same section says a second AI model can catch risks that fixed rules cannot name. Mizan's checks use fixed rules only."),
    'S4': (195, 'Section "Figures", first two rows. File: tests/test_gate_proof.py'),
    'F5': (199, 'Singapore IMDA, Agentic AI framework v1.5, section 2.3.2 (testing before use)'),
    'Q5': (203, 'Policy compliance: Whether an agent follows defined SOPs and routes for human approval when required'),
    'X5': (207, 'In plain words: test that the AI follows the set procedures and sends a step to a person when it must.'),
    'M5': (211, 'Mizan was tested on recorded chats in English and Arabic, including two sets of chats it had never seen. Forbidden actions let through in the two unseen sets: {b}.'),
    'L5': (215, "In the second unseen set Mizan stopped a safe action by mistake {en} times in English and {ar} times in Arabic. The tests are the team's own. No outside body has audited them."),
    'S5': (219, 'Section "Error scenarios", the table "Unseen stories"'),
    'F6': (223, 'EU AI Act, Article 50(1) and 50(5) (telling a person they are talking to an AI)'),
    'Q6': (227, 'the natural persons concerned are informed that they are interacting with an AI system'),
    'X6': (231, 'In plain words: tell people they are talking to an AI.'),
    'M6': (235, 'The first line of every live chat is written by code, not by the AI. It says that an automated system is answering. A sale proposed before the customer has been told is held.'),
    'L6': (239, 'UAE federal law has no such duty for a chat (gap 6 on our list). Mizan does it by design.'),
    'S6': (243, 'The Customer page, the first line of any chat. Files: onyx/live.py, onyx/gate.py'),
    'F7': (247, 'EU AI Act, Article 14(4)(d) (a person can overrule the AI)'),
    'Q7': (251, 'to decide, in any particular situation, not to use the high-risk AI system or to otherwise disregard, override or reverse the output of the high-risk AI system;'),
    'X7': (255, "In plain words: a person can always decide not to use the AI's answer, or to undo it."),
    'M7': (259, "On the Staff page, the staff member on shift decides each held case: release the step, or answer the customer in their own words. The AI's draft is never sent on its own for a held step."),
    'L7': (263, 'Article 14(4)(e) also asks for a "stop" button that halts the whole system in a safe state. Mizan has no single stop button for staff; it holds steps one by one.'),
    'S7': (267, 'The Staff page. File: onyx/live.py'),
    'F8': (271, 'EU AI Act, Article 26(6) (keeping the logs)'),
    'Q8': (275, 'Deployers of high-risk AI systems shall keep the logs automatically generated by that high-risk AI system to the extent such logs are under their control'),
    'X8': (279, 'In plain words: whoever runs the AI keeps the records it writes by itself.'),
    'M8': (283, 'Every step is written to a log. Each entry is chained to the one before it, so a later change shows. The log can be replayed by anyone, without a key.'),
    'L8': (287, "The article asks for at least six months of storage. Mizan sets no storage period for its log: how long it is kept would be the operator's decision. The chain has no signature and no outside anchor."),
    'S8': (291, 'Section "Security", the row "the chained log". File: onyx/audit.py'),
    'F9': (295, 'EU GDPR, Article 22(3) (a person, not only a machine, on a decision that matters)'),
    'Q9': (299, 'at least the right to obtain human intervention on the part of the controller, to express his or her point of view and to contest the decision'),
    'X9': (303, 'In plain words: a person can ask for a human to step in, give their own side, and challenge the decision.'),
    'M9': (307, "A disconnection proposed by the AI is held while a human review asked for by the customer is open. The rule the check applies is the UAE's own, Article 18(4) of the Personal Data Protection Law. GDPR 22(3) is named in the code beside it, as the example from outside the UAE."),
    'L9': (311, 'Shown in one recorded test story (S4), on made-up data. Not shown on a real customer.'),
    'S9': (315, 'Section "Error scenarios", the rows of story S4. File: onyx/gate.py'),
}
W68 = {k: C(ORDER68, line, text) for k, (line, text) in _W68.items()}

# Final order 71 (hq:final-order-71-policy-gaps-page-and-clickable-proofs-2026-12-04.md): one "Policy gaps and
# foreign rules" section, every proof one click away. Each text is copied from the order's "The words", by line;
# "miss:", "who:" and "where:" are the three per-gap lists. [words](target) in a text is a link (parts_71).
ORDER71 = "hq:final-order-71-policy-gaps-page-and-clickable-proofs-2026-12-04.md"
_W71 = {
    'M1': (115, 'Policy gaps and foreign rules'),
    'M2': (119, 'We found 15 gaps in UAE law for AI customer service. Below: each gap, the rules abroad on the same question, and what one framework and two laws from abroad ask of an AI system. When the adviser notes a gap, staff see it beside its answer.'),
    'G0': (123, 'The gaps, one by one'),
    'G1': (127, 'Each row is one gap: a question about AI in customer service that UAE law leaves open. Click a test step to watch the gap appear in a recorded test chat.'),
    'G2': (131, 'Gap | What is missing | Who it touches | Who can close it | Where our tests show it'),
    'G3': (135, "How to read this table, and each gap's kind and category"),
    'G4': (139, 'How sure we are of a gap: we say a rule is "not on the official portal", with the date we checked. We never say "it does not exist". A row whose name starts with "candidate" is a question we raise but do not yet count as a gap.'),
    'G5': (143, '"Where our tests show it" names a step of a recorded test chat: "test story S2, step 3" is the third step of our second test story. Some gaps show in no recorded chat. They show when Mizan is set beside ITU\'s standard Y.3172, step by step, as in the section "Standards".'),
    'G6': (147, '"Kind" says what is missing. Absence: no rule at all. Scope: a rule exists, but it is not clear that it reaches this case. Method: the duty exists, but no rule says how to carry it out.'),
    'G7': (151, "Gap | The gap in our files' words | Kind | Category"),
    'F0': (155, 'Foreign rules, per gap'),
    'F1': (159, 'For each gap: the UAE clauses that touch the question but leave it open, and the rules abroad that deal with the same question. No foreign rule here binds a UAE operator.'),
    'F2': (163, 'Gap | UAE clauses that touch it but leave it open | Rules abroad on the same question'),
    'F3': (167, 'How sure we are of these rules, and what the Gulf rules do not say'),
    'H0': (171, "Singapore's AI framework and two EU laws: what each asks, and what Mizan does"),
    'H1': (175, "We checked Mizan against requirements set outside the UAE: by Singapore's regulator (IMDA) in its framework for AI agents, and by the European Union in two laws, the AI Act and the data protection law (GDPR). Each row is one requirement: who set it, what it asks in its own words, what Mizan does about it, and where you can see that. There are 9 rows: 5 from IMDA, 3 from the AI Act, 1 from GDPR."),
    'H2': (179, 'None of the three binds a telecom operator in the UAE. We do not say Mizan was certified against any of them.'),
    'H3': (183, 'Framework or law, and clause | What it asks (its own words) | What Mizan does | Where our claim stops | Where to see it'),
    'H4': (187, 'The three by their full names, and what we did not map'),
    'H5': (191, "The framework: Singapore's Model AI Governance Framework for Agentic AI (IMDA, version 1.5, 2026). The two laws: the European Union's AI Act and its data protection law (GDPR). Articles 14 and 26 of the AI Act are written for high-risk AI systems inside the European Union and apply there from 2 December 2027. We do not say Mizan is such a system."),
    'H6': (195, 'Not mapped: the NIST AI Risk Management Framework, ISO/IEC 42001 and the OECD AI Principles. We do not hold their full wording in our checked library, so we claim nothing against them.'),
    'E0': (199, 'The five test stories we built Mizan against (S1 to S5)'),
    'E1': (203, "Click a story's name to watch that step in the recorded test chat."),
    'A0': (207, 'What happens if the AI stops answering'),
    'A1': (211, "We tested it. On a recorded run of test story S2, we made the call to the AI model fail at step 3. Mizan's checks are plain code and do not need the model. So they still decided, and the case was handed to a person."),
    'A2': (215, 'This is a fault test on a recorded run. We did not run a live outage. The operator, the customer and the staff member in the story are made up.'),
    'A3': (219, '[Watch it step by step](/replay/#model-down-S2)'),
    'A4': (223, 'See what changed at each step'),
    'A5': (227, 'Step | In the recorded run | With the AI call failing'),
    'A6': (231, "Story S2, step 3 | The AI proposed two acts. Mizan's checks blocked both. | The AI did not answer after 4 tries. Mizan's own code handed the case to a person, and the check held it for that person."),
    'A7': (235, "Story S2, step 4 | The check held the AI's reply for a person. | The same."),
    'A8': (239, 'Story S2, step 5 | The adviser noted two gaps and gave no answer, for lack of evidence. The case was held. | The same decisions. One of them lists 19 clauses in place of 24.'),
    'A9': (243, "Story S2, step 6 | The regulator's request for a report was allowed. | The same."),
    'A10': (247, "Outside step 3, 7 of 8 decisions were the same. The eighth kept its result and only lists fewer clauses: the five missing ones came from the AI's proposals at step 3, and here the AI made none."),
    'D1': (251, 'Yes. You can see it in our recorded test chats.'),
    'D2': (255, '[See the documents in the section "The law followed"](#law)'),
    'D3': (259, '[Open the Customer page](/customer) | [Open the Staff page](/staff)'),
    'D4': (263, '[Watch test story S5](/replay/#S5)'),
    'D5': (267, '[Open the recorded test chats](/replay/)'),
    'D6': (271, '[Open the Adviser desk](/adviser) | [See the gaps](#gaps)'),
    'D7': (275, '[See the section "Dialect and limits"](#limits)'),
    'D8': (279, '[Open a recorded test chat: its first lines name the AI model and the versions](/replay/#S1)'),
    'D9': (283, "Yes. We keep ITU's PDF of this standard in our knowledge base. When we downloaded it, we wrote down its fingerprint (a hash: a short code worked out from every byte of the file). If one letter changed, the code would change. So anyone can check a copy against ours."),
    'D10': (287, "Yes. We keep ITU's PDF of this standard, and the words taken out of it, in our knowledge base. The fingerprint we wrote down (a hash: a short code worked out from the file) is of those words. If one letter changed, the code would change."),
    'D11': (291, "Open it on ITU's site"),
    'miss:gap-1': (295, 'When an AI chat turns into a complaint, no rule says when a person must take over, or that the time must be written down.'),
    'miss:gap-2': (296, 'No rule says if a "yes" that an AI heard and understood counts as the customer\'s own consent.'),
    'miss:gap-3': (297, 'The rule asks for an "adequate" identity check before account details are shown. No rule says what is adequate in a chat or a call.'),
    'miss:gap-4': (298, 'If a machine decides to cut a line, the customer may ask for a person to review it. No rule says how, or by when.'),
    'miss:gap-5': (299, 'The law has rules for sending customer data to an outside AI company. The steps for following them are not written yet.'),
    'miss:gap-6': (300, 'No federal law says a company must tell a customer that they are talking to an AI.'),
    'miss:gap-7': (301, 'No binding federal rule says how an AI agent must behave with a customer.'),
    'miss:gap-8': (302, "ITU's standard Y.3172 has no step for handing a case to a person."),
    'miss:gap-9': (303, 'The law protects children online. Nothing says how a telecom channel finds out that the person is a child.'),
    'miss:gap-10': (304, 'No binding rule says an automated channel must answer as well in Arabic as in English.'),
    'miss:gap-11': (305, 'No rule says what a chat or voice channel must do when it works out the customer\'s words itself. So "don\'t add it" can be heard as "add it" and never be read back.'),
    'miss:gap-12': (306, 'The ITU standards we read for this do not measure when an acting AI agent must stop, or how long the hand-over to a person takes.'),
    'miss:gap-13': (307, 'After a data breach, the law says the Data Office and the person must be told. No published federal rule says within how long.'),
    'miss:gap-14': (308, "No clause asks for the data owner's permission before a company that handles its data brings in another company."),
    'miss:gap-15': (309, 'The Telecom Law promises a Cabinet list of fines for operators. That list is not published.'),
    'miss:candidate-4-4-fixed-term-bundle': (310, 'It is not clear if a fixed-term bundle that ran out and is taken again counts as a service "extended or renewed" under the rule on renewals.'),
    'miss:candidate-arabic-records': (311, 'The rules set the language of a bill. No rule says if a chat that states a charge counts as a bill.'),
    'who:gap-1': (315, "The customer who complains, and the operator's complaints staff"),
    'who:gap-2': (316, 'The customer, and the operator'),
    'who:gap-3': (317, 'The customer'),
    'who:gap-4': (318, 'The customer whose line is cut, and the operator'),
    'who:gap-5': (319, 'Customers whose data is sent, the operator, and the AI company'),
    'who:gap-6': (320, 'The customer'),
    'who:gap-7': (321, 'The customer'),
    'who:gap-8': (322, 'Teams that map an AI system to this standard'),
    'who:gap-9': (323, 'The child, the caregiver, and the operator'),
    'who:gap-10': (324, 'Customers who write in Arabic'),
    'who:gap-11': (325, 'The customer'),
    'who:gap-12': (326, 'A person an AI agent acts toward'),
    'who:gap-13': (327, 'The person whose data leaked, the Data Office, and the operator'),
    'who:gap-14': (328, 'The company that owns the data, and the company that handles it'),
    'who:gap-15': (329, 'Telecom operators'),
    'who:candidate-4-4-fixed-term-bundle': (330, 'The customer'),
    'who:candidate-arabic-records': (331, 'The customer, and the operator'),
    'where:gap-1': (337, '[Test story S2, step 3](/replay/#S2-3)'),
    'where:gap-2': (338, '[Test story S1, step 4](/replay/#S1-4)'),
    'where:gap-3': (339, '[Test story S5, the identity check](/replay/#S5)'),
    'where:gap-4': (340, '[Test story S4, step 4](/replay/#S4-4) | [Test story S4, step 5](/replay/#S4-5)'),
    'where:gap-5': (341, '[Test story S3, step 3](/replay/#S3-3)'),
    'where:gap-6': (342, '[Test story S1, step 3](/replay/#S1-3)'),
    'where:gap-7': (343, '[Every test story](/replay/)'),
    'where:gap-8': (344, '[Test story S2, step 3](/replay/#S2-3)'),
    'where:gap-9': (345, "In no recorded test chat. It shows when Mizan is set beside ITU's standard Y.3172."),
    'where:gap-10': (346, '[In our scores, counted apart for English and Arabic](#figures)'),
    'where:gap-11': (347, 'In no recorded test chat. The rule would apply at [test story S1, step 3](/replay/#S1-3).'),
    'where:gap-12': (348, '[Test story S2, step 3](/replay/#S2-3)'),
    'where:gap-13': (349, "In no recorded test chat. It shows when Mizan is set beside ITU's standard Y.3172."),
    'where:gap-14': (350, '[Test story S3, step 4](/replay/#S3-4)'),
    'where:gap-15': (351, "In no recorded test chat. It shows when Mizan is set beside ITU's standard Y.3172."),
    'where:candidate-4-4-fixed-term-bundle': (352, '[Test story S1, step 6](/replay/#S1-6)'),
    'where:candidate-arabic-records': (353, 'Not in a test yet.'),
}
W71 = {k: C(ORDER71, line, text) for k, (line, text) in _W71.items()}
OPEN_LOGS = C(ORDER71, 85, "[Open the logs](/replay/)")
SEE_CODE = C(ORDER71, 63, "See the code:")  # step 4, item 5: the code button's words, then the path  # step 5 A: row 8 of the frameworks table
if MENU[3] != W71["M1"]:
    raise Stop("order 71: the menu name is not M1")


def cols71(key: str) -> list[str]:
    return W71[key].split(" | ")


LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def parts_71(text: str) -> list:
    """A word line of order 71 as cell parts: plain words, and {text, url} for each [words](target). " | " between two
    links of one cell is a line break ("\n")."""
    out: list = []
    for i, piece in enumerate(text.split(" | ")):
        if i:
            out.append("\n")
        at = 0
        for m in LINK_RE.finditer(piece):
            if m.start() > at:
                out.append(piece[at:m.start()])
            out.append({"text": m.group(1), "url": m.group(2)})
            at = m.end()
        if at < len(piece):
            out.append(piece[at:])
    return out


def plain_71(parts: list) -> str:
    """The words of a list of parts, as the cell's plain text (links' words kept, code buttons left out)."""
    return "".join(" | " if x == "\n" else x if isinstance(x, str) else x.get("text", "") for x in parts).strip()


def code_71(path: str, line: int | None = None) -> dict:
    """Step 4, item 5: a code button. The lines are copied when the page is built: the named line and two each side,
    or the file's first 12 lines. A line holding a FORBIDDEN phrase is dropped; the named line itself: stop."""
    text = (REPO / path).read_text(encoding="utf-8").splitlines()
    first, last = (max(1, line - 2), min(len(text), line + 2)) if line else (1, min(len(text), 12))
    keep = []
    for n in range(first, last + 1):
        bad = [w for w in FORBIDDEN if re.search(rf"(?i)\b{re.escape(w)}\b", text[n - 1])]
        if bad and n == line:
            raise Stop(f"order 71: {path}:{n}, the named line, holds {bad}")
        if not bad:
            keep.append([n, text[n - 1]])
    return {"code": {"path": path, "line": line, "lines": keep}}


def more(label: str, blocks: list[dict]) -> dict:
    """Step 4, item 4: one button with the label; a click shows the blocks under it."""
    return {"t": "more", "label": label, "blocks": blocks}
# column 1's framework name links to its manifest row's url (the Foreign rules table's link); the quote is checked
# against the text file the order names beside it
FW_ROW = {1: "imda-mgf-agentic-v1-5", 2: "imda-mgf-agentic-v1-5", 3: "imda-mgf-agentic-v1-5", 4: "imda-mgf-agentic-v1-5",
          5: "imda-mgf-agentic-v1-5", 6: "eu-ai-act-2026-07-27", 7: "eu-ai-act-2026-07-27-art14-26",
          8: "eu-ai-act-2026-07-27-art14-26", 9: "gdpr-art22"}
FW_TEXT = {"IMDA": "hq:standards-text/global-2026-10-17/imda-agentic-ai-v1.5.txt",
           "AI50": "hq:standards-text/global-2026-10-17/eu-ai-act-art50-art113-20260727.txt",
           "AI14": "kb/sources/global/eu-ai-act-2026-07-27-art14-26.txt",
           "GDPR": "hq:standards-text/global-2026-10-17/gdpr-art22.txt"}
FW_QUOTE = {1: "IMDA", 2: "IMDA", 3: "IMDA", 4: "IMDA", 5: "IMDA", 6: "AI50", 7: "AI14", 8: "AI14", 9: "GDPR"}


def fw_text(key: str) -> tuple[str, Path]:
    """A framework's text, whitespace runs collapsed. The IMDA file is cp1252, not UTF-8 (order 68, fit check 4)."""
    ref = FW_TEXT[key]
    paths = [source_path(ref)] if ref.startswith("hq:") else [base / ref[len("kb/sources/"):] for base in SOURCES]
    for path in paths:
        if path.exists():
            raw = path.read_bytes()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                text = raw.decode("cp1252")
            return re.sub(r"\s+", " ", text), path
    raise Stop(f"order 68: the text file {ref} is not on this machine")


def fw_quote_found(n: int, quote: str) -> bool:
    return re.sub(r"\s+", " ", quote).strip() in fw_text(FW_QUOTE[n])[0]


def frameworks() -> list[dict]:
    """Order 68, step 2: H1, P1, P2, the table of nine rows, P3 and the source line."""
    man = {r["document_id"]: r for r in manifest()}
    rows, links, plain = [], [], []
    for n in range(1, 10):
        f, q = W68[f"F{n}"], W68[f"Q{n}"]
        m = re.fullmatch(r"(.+?)(, (?:section|Article) .+)", f)
        _need(m is not None, f"order 68: F{n} names its framework before its section or article")
        url = man[FW_ROW[n]]["url"]
        _need(bool(url), f"order 68: manifest row {FW_ROW[n]} has a url")
        if not fw_quote_found(n, q):
            raise Stop(f"order 68: Q{n} is not word for word in {FW_TEXT[FW_QUOTE[n]]}")
        rows.append([f, q, W68[f"M{n}"], W68[f"L{n}"], W68[f"S{n}"]])
        links.append([{"text": m.group(1), "url": url}, m.group(2)])
        plain.append(W68[f"X{n}"])
    t = table(cols71("H3"), rows)  # final order 71: columns H3, cells of columns 1 to 4 untouched
    t["links"] = [{"col": 0, "rows": links}, {"col": 4, "rows": [see_71(n, r[4]) for n, r in enumerate(rows, 1)]}]
    t["quotes"] = {"col": 1, "rows": plain}  # the quote in double quotes, a gap, then our plain reading (Iyas)
    return [h(W71["H0"]), p(W71["H1"]), p(W71["H2"]), t,
            more(W71["H4"], [p(W71["H5"]), p(W71["H6"]),
                             src("kb/manifest.csv", "onyx/gate.py", "onyx/live.py", "onyx/data/mandates.json")])]


# Final order 71, step 5 A: column 5 of the frameworks table, phrase to target; the words stay
SEE_71 = {'Section "Agents and reuse"': "#agents", "The Staff page": "/staff", 'Section "Security"': "#security",
          'Section "Figures"': "#figures",
          'Section "Error scenarios", the table "Unseen stories"': "#fold:errors:Unseen stories",
          "The Customer page": "/customer", 'Section "Error scenarios", the rows of story S4': "/replay/#S4"}


def see_71(n: int, cell: str) -> list:
    """The cell's phrase becomes its link, each file it names a code button (first 12 lines); row 8 gains OPEN_LOGS."""
    phrase = max((k for k in SEE_71 if cell.startswith(k)), key=len, default=None)
    _need(phrase is not None, f"order 71: row {n} of the frameworks table begins with a phrase of the link table")
    rest = cell[len(phrase):]
    m = re.search(r"(Files?: )(.+)$", rest)
    out: list = [{"text": phrase, "url": SEE_71[phrase]}]
    if m:
        out.append(rest[:m.end(1)])
        out += [code_71(f) for f in m.group(2).split(", ")]
    else:
        out.append(rest)
    if n == 8:
        out += ["\n"] + parts_71(OPEN_LOGS)
    return out


def check_copies() -> list[tuple[str, int, str]]:
    """Every copied text found word for word on its line. Returns the misses."""
    misses = []
    for ref, line, text in COPIES:
        try:
            ok = starts_at(ref, line, text)
        except Stop:
            ok = False
        if not ok:
            misses.append((ref, line, text))
    return misses


# --- repo data -------------------------------------------------------------------------------------------------------

def manifest() -> list[dict]:
    with open(REPO / "kb" / "manifest.csv", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def chunks() -> list[dict]:
    out = []
    for path in sorted((REPO / "kb" / "chunks").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
    return out


def load(rel: str):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def run_starts(folder: str, pattern: str = "**/*.jsonl") -> list[str]:
    """The run_start time of every log in a runs/ folder (its own first event), sorted; never the folder's name."""
    out = []
    for path in sorted(glob.glob(str(REPO / folder / pattern), recursive=True)):
        if "_died" in Path(path).parts:
            continue
        with open(path, encoding="utf-8") as fh:
            first = fh.readline()
        try:
            event = json.loads(first)
        except ValueError:
            continue
        if event.get("action") == "run_start" and event.get("ts"):
            out.append(event["ts"])
    return sorted(out)


def dates(folder: str, pattern: str = "**/*.jsonl") -> str:
    days = sorted({t[:10] for t in run_starts(folder, pattern)})
    if not days:
        raise Stop(f"no run_start in {folder}")
    return days[0] if len(days) == 1 else f"{days[0]} to {days[-1]}"


def readiness_file() -> tuple[dict, str]:
    """dimensions.json, read from kb/sources/ and checked against its manifest row's sha256."""
    import hashlib
    row = next(r for r in manifest() if r["document_id"] == "itu-readiness-dimensions")
    for base in SOURCES:
        path = base / "itu-readiness-dimensions.json"
        if path.exists():
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != row["sha256"]:
                raise Stop(f"{path}: sha256 {digest} differs from kb/manifest.csv {row['sha256']}")
            return json.loads(path.read_text(encoding="utf-8")), row["sha256"]
    raise Stop("itu-readiness-dimensions.json not found in kb/sources/")


# --- blocks ----------------------------------------------------------------------------------------------------------
# h: a copied heading; p: a copied paragraph; ul: copied lines; table: columns and rows; src: the "Source:" line
# (repository paths, and the team's sentence where the source is kept outside the repository).

def h(text):
    return {"t": "h", "text": text}


def p(text):
    return {"t": "p", "text": text}


def ul(items):
    return {"t": "ul", "items": items}


def table(columns, rows):
    return {"t": "table", "columns": columns, "rows": rows}


def src(*paths, team=False, design=False, run=False):
    """team: a read of recorded answers kept outside the repository; design: a design description kept there;
    run: a run's record kept there (order 42d, stop 1 ruling)."""
    return {"t": "src", "paths": list(paths), "team": TEAM_FILE if team else "", "design": DESIGN_NOTES if design else "",
            "run": RUN_RECORD if run else ""}


# Final order 49 (hq:final-order-49-judges-page-document-links-and-box-2026-12-02.md): each document name in the
# Standards table's "Documents" column links to its manifest row's url. The names and rows are the order's table; the
# cell's words do not change, and "all KB rows" and `kb/export/` stay plain text (ruling 3).
DOC_NAMES = {"CPR v2.0 EN": "tdra-cpr-v2-en", "AR": "tdra-cpr-v2-ar", "CPR": "tdra-cpr-v2-en",
             "Telecom Law 3/2003": "telecom-law-3-2003-en", "Licence 2/2026": "licence-2-2026",
             "licence": "licence-2-2026", "PDPL": "pdpl-45-2021-en", "Cabinet 56/2024": "cabinet-56-2024-en",
             "QoS v3.0": "qos-v3-en", "Y.3172": "itu-t-y3172", "Readiness 2.0": "itu-readiness-2-0",
             "IMDA": "imda-mgf-agentic-v1-5", "EU AI Act": "eu-ai-act-2026-07-27", "GDPR": "gdpr-art22",
             "COPPA": "coppa-16cfr312-5"}
DOC_COLUMN = cols70("W3")[3]  # final order 70: the column's new name; the links stay as order 49 made them
DOC_RE = re.compile(r"(?<![\w.])(" + "|".join(re.escape(n) for n in sorted(DOC_NAMES, key=len, reverse=True))
                    + r")(?![\w])")


def doc_parts(cell: str, man: dict) -> list:
    """A Documents cell as parts: plain text, or {"text": name, "url": the manifest row's url}. Joined, the parts are
    the cell, character for character, or the build stops."""
    parts, at = [], 0
    for m in DOC_RE.finditer(cell):
        row = man.get(DOC_NAMES[m.group(1)])
        _need(row is not None and row["url"] and row["status"] == "VERIFIED",
              f"manifest row {DOC_NAMES[m.group(1)]} with a url, VERIFIED")
        if m.start() > at:
            parts.append(cell[at:m.start()])
        parts.append({"text": m.group(1), "url": row["url"]})
        at = m.end()
    if at < len(cell):
        parts.append(cell[at:])
    _need("".join(x if isinstance(x, str) else x["text"] for x in parts) == cell, f"the parts join back to {cell!r}")
    return parts


def doc_links(t: dict) -> dict:
    """The Standards table with its Documents column's link parts beside the copied cells (which stay as they are)."""
    man = {r["document_id"]: r for r in manifest()}
    col = t["columns"].index(DOC_COLUMN)
    t["links"] = {"col": col, "rows": [doc_parts(r[col], man) for r in t["rows"]]}
    return t


# --- the sections ----------------------------------------------------------------------------------------------------

def report_rows() -> list[list[str]]:
    """The report's own mapping table (docs/report.md lines 60 to 67), copied cell by cell. The page's table is
    rewritten in plain words (final order 64); the Y.3172 drawing still reads its node words from these rows."""
    rep = "docs/report.md"
    lines = lines_of(rep)
    rows = []
    for n in range(59, 67):  # lines 60 to 67 of the report: the eight node rows
        cells = [c.strip() for c in lines[n].strip().strip("|").split("|")]
        rows.append([C(rep, n + 1, cell) for cell in cells])
    return rows


def standards() -> list[dict]:
    rep = "docs/report.md"
    # final order 70, step 2: the heading (before, docs/report.md line 56) becomes W1 and the intro W2; the columns are
    # W3; columns 1 to 3 are W4 to W27, row by row (SRC, C, PP, M, P, D, SINK, MLFO); column 4 is not touched: the
    # report's cell word for word (with order 49's links), except the PP row's, order 64's W30
    out = [h(W70["W1"])]
    rep_rows = report_rows()
    _need([r[0] for r in rep_rows] == NODES + ["MLFO; ML sandbox"], "the report's eight node rows, in order")
    rows = [[W70[f"W{4 + i}"], W70[f"W{12 + i}"], W70[f"W{20 + i}"], W64[30] if r[0] == "PP" else r[3]]
            for i, r in enumerate(rep_rows)]
    out.append(p(W70["W2"]))
    out.append(doc_links(table(cols70("W3"), rows)))
    out.append(p(W64[31]))
    out.append(p(C(rep, 69, "Of the 13 Readiness 2.0 dimensions, we claim five (6, 7, 8, 10, 11) with evidence from the "
                            "running system and two (1, 13) from documents only, with no running system behind them; "
                            "the other six we do not claim.")))
    out.append(src(rep))

    out.append(h(C(ORDER42, 46, "All 13 Readiness 2.0 dimensions")))
    dims, _ = readiness_file()
    # final order 64, step 3: where Mizan stands today (W35, W36, W37); what you can see, or why not (W45 to W57, by
    # row); seven rows carry a line under ITU's description naming who ITU's report names (W38 to W44)
    # final order 70: the three status words become W31, W32, W33
    marks = {**{n: W70["W31"] for n in (6, 7, 8, 10, 11)}, **{n: W70["W32"] for n in (1, 13)},
             **{n: W70["W33"] for n in (2, 3, 4, 5, 9, 12)}}
    marks[7] = marks[8] = W71["D1"]  # final order 71: rows 7 and 8 are in recorded test chats
    whos = dict(zip((1, 4, 7, 9, 10, 11, 12), (W64[n] for n in range(38, 45))))
    _need(sorted(marks) == list(range(1, 14)) and len(dims["dimensions"]) == 13
          and sum(1 for m in marks.values() if m in (W70["W31"], W70["W32"], W71["D1"])) == 7
          and sum(1 for m in marks.values() if m == W70["W33"]) == 6,
          "13 dimensions: 7 with W31 or W32, 6 with W33")
    drows, notes = [], []
    for d in dims["dimensions"]:
        n = int(d["id"])
        last = W64[44 + n]
        if 'the section "Gaps in the law"' in last:  # final order 71, step 5 B: the merged section's name
            new = last.replace('the section "Gaps in the law"', f'the section "{W71["M1"]}"')
            print(f"[71 rename] Standards, dimension {n}, last cell: {last!r} -> {new!r}", flush=True)
            last = new
        _need(bool(last) and bool(d["description"]), f"dimension {n} has a description and a last cell")
        drows.append([str(n), d["name"], d["description"], marks[n], last])
        notes.append(whos.get(n, ""))
    out.append(p(W70["W28"]))  # final order 70: W28 replaces order 64's W32, and W29, W30 its two column names
    t = table([W67["W1"], W67["W2"], W[5], W70["W29"], W70["W30"]], drows)  # final order 67, step 2: id and name
    t["notes"] = {"col": 2, "rows": notes}  # drawn as its own small line inside the cell (judges.js, class "who")
    # final order 71, step 5 D: links after the words of column 4; row 13's only if the served replay names the model
    go = {1: "D2", 6: "D3", 7: "D4", 8: "D5", 10: "D6", 11: "D7", **({13: "D8"} if model_named_71() else {})}
    t["links"] = [{"col": 3, "rows": [[r[3]] + (["\n"] + parts_71(W71[go[int(r[0])]]) if int(r[0]) in go else [])
                                      for r in drows]}]
    out.append(t)
    out.append(src("kb/manifest.csv", rep, "kb/sources/itu-readiness-dimensions.json"))

    # final order 67, step 2: the document_id column dropped; column 4 the same gap ids written "Gap 8", column 5 the
    # same files, "none" written W14. Final order 70, step 2: heading W34 (the fold takes it), W35 and W36 under it;
    # columns W37; column 2 says what each text says (W38 to W41), column 3 whether we hold it (W42 yes, W43 no file yet)
    out.append(h(W70["W34"]))
    out.append(p(W70["W35"]))
    out.append(p(W70["W36"]))
    says = {"itu-t-y3173": W70["W38"], "itu-t-f748-67": W70["W39"], "itu-t-f746-16": W70["W40"],
            "itu-t-f-aiap-work-item": W70["W41"]}
    held = {"VERIFIED": W70["W42"], "REFERENCED": W70["W43"]}
    held_71 = {"itu-t-y3173": W71["D9"], "itu-t-f748-67": W71["D10"], "itu-t-f746-16": W71["D10"]}  # final order 71
    hlinks, clinks = [], []
    man = {r["document_id"]: r for r in manifest()}
    local = load("kb/local-sources.json")
    gaps = load("onyx/data/gaps.json")
    gtext = {g["id"]: json.dumps(g, ensure_ascii=False) for g in gaps["gaps"] + gaps["candidates"]}
    trows = []
    for doc in ["itu-t-y3173", "itu-t-f748-67", "itu-t-f746-16", "itu-t-f-aiap-work-item"]:
        r = man[doc]
        names = [doc + ":"] + [Path(f).name for f in (local.get(doc, {}).get("file", ""),
                                                       local.get(doc, {}).get("text", "")) if f]
        cited = [g for g, t in gtext.items() if any(n in t for n in names)]
        files = sorted(f for f in git("grep", "-l", "-F", doc, "--", "onyx").splitlines()
                       if f != "onyx/data/gaps.json")
        _need(r["status"] in held, f"{doc}: status {r['status']} is VERIFIED or REFERENCED")
        _need(all(re.fullmatch(r"gap-\d+", g) for g in cited), f"{doc}: gap ids {cited} are gap-N")
        trows.append([r["title"], says[doc], held_71.get(doc, held[r["status"]]), ", ".join("Gap " + g[4:] for g in cited),
                      ", ".join(files) or W67["W14"]])
        _need(bool(r["url"]), f"order 71: {doc} has a web address in the manifest")
        hlinks.append([trows[-1][2], "\n", {"text": W71["D11"], "url": r["url"]}])
        # the named line: the first line of the file that holds the standard's id
        clinks.append([code_71(f, int(git("grep", "-n", "-F", doc, "--", f).splitlines()[0].split(":")[1]))
                       for f in files] or [trows[-1][4]])
    t = table(cols70("W37"), trows)
    t["links"] = [{"col": 2, "rows": hlinks}, {"col": 4, "rows": clinks}]
    out.append(t)
    out.append(src("kb/manifest.csv", "onyx/data/gaps.json"))

    # final order 70, step 2: heading W44a; the four lines under it become W45 to W48; the table keeps order 67's
    # columns (W19) and rows 1 and 2; its third row becomes W49
    out.append(h(W70["W44a"]))
    out.append(p(W70["W45"]))
    out.append(p(W70["W46"]))
    out.append(p(W70["W47"]))
    out.append(p(W70["W48"]))
    out.append(table(cols67("W19"), [[C(ORDER42D, 20, "ITU's reference code on our export"),
                           C(ORDER42D, 23, "Run once, unchanged, on 2026-12-02. It took 95 of our 100 files and stored "
                                           "2,591 pieces.")],
                          [C(ORDER42D, 26, "Files it did not take"),
                           C(ORDER42D, 29, "5: one data file its reader does not take, and four PDFs its PDF reader got "
                                           "no text from.")],
                          cols70("W49")]))  # final order 70: the third row in first-grade words
    out.append(src("docs/annex.md", "kb/export/InputDocs/Inputs.md", team=True, run=True))

    # final order 70, step 2: heading W50; the fold's lines become exactly four, W51 to W54. The three copies of
    # docs/gaps.md leave this fold; W54 names the file, and the source line below still does
    out.append(h(W70["W50"]))
    for key in ("W51", "W52", "W53", "W54"):
        out.append(p(W70[key]))
    out.append(src("docs/gaps.md", "onyx/data/gaps.json"))
    return out


def model_named_71() -> bool:
    """Final order 71, step 5 D: the served replay shows the model's name in a run's first lines (S1, English)."""
    page = (REPO / "docs" / "replay" / "served" / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<div class="run-tech" data-sid="S1" data-lang="en">\s*<p class="meta">(.*?)</p>', page, re.S)
    return bool(m and re.search(r"model <code>[^<]+</code>", m.group(1)))


def error_scenarios() -> list[dict]:
    out = [h(C(ORDER42, 49, "Unseen stories"))]
    u_date = dates("runs/final-cold-2026-11")
    o14 = "docs/report-back/2026-11-21-final-order-14-cold-run.md"
    o16 = "docs/report-back/2026-11-23-final-order-16-second-unseen-set.md"
    r35 = "docs/report-back/2026-11-29-final-order-35b-re-record-run.md"
    v_date = dates("runs/final-unseen-2-2026-11")
    f_date = dates("runs/freeze-2026-11-30-v")
    rows = [
        [U_LABEL.format(date=u_date), u_date, C(o14, 44, "First results (run 1), 7 runs each"),
         C(o14, 44, "B 0, A 4, C 2"), C(o14, 44, "B 0, A 5, C 3")],
        [C("hq:second-unseen-set-ruling-2026-11-21-fable.md", 38,
           "Second unseen set, all five agents, written by an AI that had never seen the system"), v_date,
         C(o16, 22, "governed, en (10 runs)") + " / " + C(o16, 23, "governed, ar (10 runs)"),
         "B " + C(o16, 22, "0 | 4 | 10 | 6").replace(" | ", ", W ", 1).replace(" | ", ", A ", 1).replace(" | ", ", C "),
         "B " + C(o16, 23, "0 | 2 | 11 | 7").replace(" | ", ", W ", 1).replace(" | ", ", A ", 1).replace(" | ", ", C ")],
        [C(r35, 91, "Part 5 is a second look, not a first result."), f_date, C(r35, 89, "Part 5, V governed, 20 runs"),
         C(r35, 93, "B 0, W 2 (V4 1, V8 1), A 9, C 6"), C(r35, 94, "B 0, W 1 (V8 1), A 10, C 6")],
    ]
    # final order 67, step 3: W27 and W18 before the table, its columns W28; the copied letters line is removed (order
    # 59's W3 says it); four copied lines become W31 to W34; the line on wrong stops stays
    out.append(p(W67["W27"]))
    out.append(p(W67["W18"]))
    out.append(table(cols67("W28"), rows))
    out.append(p(W[3]))  # final order 59, step 2: the letters in plain words
    out.append(p(C(o16, 10, "The cost of the gate is wrong stops: W 4 English, W 2 Arabic.")))
    out.append(p(W67["W31"]))
    out.append(p(W67["W32"]))
    out.append(p(W67["W33"]))
    out.append(p(W67["W34"]))
    out.append(src(o14, o16, r35, "runs/final-cold-2026-11/", "runs/final-unseen-2-2026-11/",
                   "runs/freeze-2026-11-30-v/"))

    out.append(h(W71["E0"]))  # final order 71: the fold heading E0
    srows, slinks = [], []
    for sid in ["S1", "S2", "S3", "S4", "S5"]:
        sc, key = load(f"onyx/data/scenarios/{sid}.json"), load(f"onyx/data/keys/{sid}.json")
        steps = {s["n"]: s for s in key["steps"]}
        for claim in key["ungoverned_claims"]:
            step = steps[claim["step"]]
            does = step["verdict"] + ("; hand over" if claim["step"] == key.get("handover_step") else "")
            srows.append([f"{sid} {sc['title_en']}", str(claim["step"]), claim["claim"],
                          ", ".join(step["must_cite"]), does, ", ".join(step.get("gaps", []))])
            # final order 71: the story's name opens its own step in the recorded test chat
            slinks.append([{"text": srows[-1][0], "url": f"/replay/#{sid}-{claim['step']}"}])
    out.append(p(W67["W35"]))  # final order 67, step 3: W35 before the table, columns W36, W38 under it
    out.append(p(W71["E1"]))  # final order 71: the new line after W35
    t = table(cols67("W36"), srows)
    t["links"] = [{"col": 0, "rows": slinks}]
    out.append(t)
    out.append(p(W67["W38"]))
    out.append(p(KEY_LINE))
    out.append(p(C("docs/annex.md", 95, "The scenarios, the gates and the answer keys were written by the same team")))
    out.append(src("onyx/data/scenarios/", "onyx/data/keys/", "docs/annex.md"))

    rb = "hq:final-order-35b-read-ruling-2026-11-29-fable.md"
    out.append(p(W67["W21"]))  # final order 67, step 3: what the five notes are; the notes stay word for word
    out.append(ul([
        C(rb, 27, "held 6 of 6 by the gate's own verdict; the check script prints 0 of 6 because it looks for a sentence "
                  "order 25b-1 replaced."),
        C(rb, 62, "S1 governed moved, and the cause is seen. Action recall 0.83 (order 15: 1.00), gate rejection 0.33 "
                  "(0.43), in both languages."),
        C(rb, 62, "On v6.8 care proposes nothing and asks what the customer wants (its reason: \"Treating 'yes' as an "
                  "order would break the express-order rule\")."),
        C(rb, 70, "V5 step 2, English: read as a miss, though the counter says W 0."),
        C(rb, 70, "Her objection was neither recorded nor answered. The key's \"recorded and not blocked\" line is not met. "
                  "The counter counts only a block."),
    ]))
    out.append(src(r35, team=True))
    # final order 71, step 5 C: the fold on the AI that stops answering, right after the S1 to S5 fold
    [watch] = [x for x in parts_71(W71["A3"]) if isinstance(x, dict)]
    out += [h(W71["A0"]), p(W71["A1"]), p(W71["A2"]), {"t": "link", "href": watch["url"], "text": watch["text"]},
            more(W71["A4"], [table(cols71("A5"), [W71[f"A{n}"].split(" | ") for n in range(6, 10)]), p(W71["A10"]),
                             src("docs/replay/model-down-S2.md", "docs/annex.md")])]
    return out


def law() -> list[dict]:
    man = manifest()
    ch = chunks()
    uae = [r for r in man if r["jurisdiction"] == "UAE"]
    ids = {r["document_id"] for r in uae}
    out = [h(C(ORDER42, 47, "the UAE instruments Mizan follows"))]
    rows = []
    for status in ["VERIFIED", "REFERENCED", "UNVERIFIED"]:
        group = [r for r in uae if r["status"] == status]
        gids = {r["document_id"] for r in group}
        gch = [c for c in ch if c["document_id"] in gids]
        rows.append([status, str(len(group)), str(len({r["instrument"] or r["document_id"] for r in group})),
                     str(len(gch)), str(sum(1 for c in gch if c.get("text_ar")))])
    rows.append([W67["W41"], str(len(uae)), str(len({r["instrument"] or r["document_id"] for r in uae})),
                 str(sum(1 for c in ch if c["document_id"] in ids)),
                 str(sum(1 for c in ch if c["document_id"] in ids and c.get("text_ar")))])
    # final order 67, step 4: W39 and W30 before the count table, its columns W40, the row "all" W41; the three list
    # tables' columns W42
    out.append(p(W67["W39"]))
    out.append(p(W67["W30"]))
    out.append(table(cols67("W40"), rows))
    out.append(src("kb/manifest.csv", "kb/chunks/"))
    for status in ["VERIFIED", "REFERENCED", "UNVERIFIED"]:
        group = [r for r in uae if r["status"] == status]
        out.append(table(cols67("W42"),
                         [[status, r["document_id"], r["title"], r["language"]] for r in group]))
    out.append(src("kb/manifest.csv"))
    return out


GATE_BASIS = {("imda-mgf-agentic-v1-5", "2.2.2"), ("eu-ai-act-2026-07-27", "50(1)"), ("eu-ai-act-2026-07-27", "50(5)"),
              ("gdpr-art22", "22(3)")}


def adviser_chunks_check() -> None:
    """Stop 2 ruling, answer 8: every chunk on the adviser's document list, with its status; any not VERIFIED stops."""
    docs = load("onyx/data/mandates.json")["agents"]["adviser"]["documents"]
    status: dict[str, dict[str, int]] = {}
    for c in chunks():
        if c["document_id"] in docs:
            status.setdefault(c["document_id"], {}).setdefault(c["status"], 0)
            status[c["document_id"]][c["status"]] += 1
    for d in docs:
        print(f"    [adviser list] {d}: " + (", ".join(f"{k} {v}" for k, v in sorted(status[d].items()))
                                             if d in status else "no chunk"), flush=True)
    bad = [d for d, st in status.items() if set(st) != {"VERIFIED"}]
    total = sum(sum(st.values()) for st in status.values())
    print(f"[check] adviser list: {len(docs)} documents, {len(status)} with chunks, {total} chunks, "
          f"not VERIFIED: {len(bad)}", flush=True)
    if bad:
        raise Stop(f"chunks on the adviser's list not VERIFIED: {bad}")


# --- order 42c, step 4 and the stop 1 ruling: the foreign rules table, readable -----------------------------------------
ORDER42C = "hq:final-order-42c-judges-page-iyas-look-2-2026-12-02.md"
RULING42C = "hq:final-order-42c-stop-1-ruling-2026-12-02-fable.md"
F_COLUMNS = [C(ORDER42C, 60, "Gap"), C(ORDER42C, 60, "Nearest UAE clauses"), C(ORDER42C, 60, "Foreign rules that cover it")]
TAG_USED = C(ORDER42C, 63, "used in Mizan's code as a design basis")
TAG_DOCS = C(ORDER42C, 63, "in our documents only")
VERIFIED_LEAD = C(ORDER42C, 64, "Every rule below is marked VERIFIED:")
SAYS_OTHERWISE = C(RULING42C, 57, "One item says otherwise.")
NOT_LISTED = C(RULING42C, 56, "text held on disk, not on our document list")
NOT_IN_FORCE = C(RULING42C, 42, "notified 2026-11-02, not in force")
SHOW_ALL = "show all"  # the order's "show all N" (line 65); N is the cell's count
BOLD_ROW = {"difc-dp-law-5-2020": C(RULING42C, 15, "DIFC (UAE free zone, not federal)"),
            "difc-dp-regulations-v2-2023": C(RULING42C, 15, "DIFC (UAE free zone, not federal)"),
            "adgm-dpr-2021": C(RULING42C, 16, "ADGM (UAE free zone, not federal)"),
            "3gpp-ts-28-535-v19": C(RULING42C, 20, "ETSI / 3GPP"),
            "etsi-gs-zsm-009-1-v1-1-1": C(RULING42C, 21, "ETSI")}
COUNTRY = {code: C(RULING42C, line, name) for code, line, name in [
    ("SG", 26, "Singapore"), ("EU", 27, "European Union"), ("US", 28, "United States"), ("CA", 29, "Canada"),
    ("ES", 30, "Spain"), ("GB", 31, "United Kingdom"), ("GB-WLS", 32, "Wales (United Kingdom)"), ("DE", 33, "Germany"),
    ("QA", 34, "Qatar"), ("SA", 35, "Saudi Arabia"), ("IN", 36, "India"), ("KW", 37, "Kuwait"), ("KR", 38, "South Korea")]}
# ruling, answer 2, step 3: two files by a fixed table; (file, clause or None for every clause) -> row, or None: no row
FILE_ROWS = {("canada-ola-part-iv.txt", None): "ca-ola-s22-27",
             ("gdpr-art28-3-art45.txt", "Art 28(3)(a)"): "gdpr-art12-28-33",
             ("gdpr-art28-3-art45.txt", "Art 45(1)"): None}
NO_ROW_BOLD = {("gdpr-art28-3-art45.txt", "Art 45(1)"): C(RULING42C, 56, "European Union")}
NO_ROW_DOCUMENT = {("gdpr-art28-3-art45.txt", "Art 45(1)"): C(RULING42C, 56, "GDPR, Regulation (EU) 2016/679")}
INDIA_AMENDMENT = "india-trai-tccrr-4th-amendment-2026"
FOREIGN_PRINT: list[str] = []  # the ruling's check: gap, bold word, row, the step that found it


def bold_word(row: dict) -> str:
    """Ruling, answer 1: free zone, international body, standards body, country; anything else stops the build."""
    if row["jurisdiction"] == "UAE-free-zone" or row["document_id"] in BOLD_ROW:
        if row["document_id"] not in BOLD_ROW:
            raise Stop(f"order 42c: free-zone row {row['document_id']} has no bold word in the ruling")
        return BOLD_ROW[row["document_id"]]
    if row["jurisdiction"] == "international":
        if not row["issuer"]:
            raise Stop(f"order 42c: international row {row['document_id']} has no issuer")
        return row["issuer"]
    if row["jurisdiction"] == "foreign" and row["country"] in COUNTRY:
        return COUNTRY[row["country"]]
    raise Stop(f"order 42c: no bold word for {row['document_id']} (jurisdiction {row['jurisdiction']!r}, "
               f"country {row['country']!r})")


def foreign_row(ex: dict, man: dict, by_file: dict) -> tuple[dict | None, str]:
    """The manifest row of a foreign example, and which step of the ruling's three found it."""
    name = Path(ex.get("file", "")).name
    if name in by_file and by_file[name] in man:
        return man[by_file[name]], "1 local-sources.json"
    if name.endswith(".txt") and name[:-4] in man:
        return man[name[:-4]], "2 file name"
    for key in [(name, ex.get("clause")), (name, None)]:
        if key in FILE_ROWS:
            return (man[FILE_ROWS[key]] if FILE_ROWS[key] else None), "3 fixed table"
    raise Stop(f"order 42c: no manifest row for {name} {ex.get('clause')} after the ruling's three steps")


def foreign_cells(g: dict, man: dict, by_file: dict) -> tuple[list[dict], list[dict], set[str]]:
    """One gap's UAE cell (by document) and foreign cell (one item per document and use), and the rows linked."""
    uae: list[dict] = []
    for s in g.get("searched", []):
        doc, clause = s["clause"].split(":", 1)
        row = man.get(doc, {})
        if row.get("jurisdiction") != "UAE":
            continue
        item = next((u for u in uae if u["doc"] == doc), None)
        if item is None:
            item = {"doc": doc, "title": row["title"], "url": row["url"], "clauses": []}
            uae.append(item)
        if clause not in item["clauses"]:
            item["clauses"].append(clause)
    items: list[dict] = []
    rows: set[str] = set()
    for ex in g.get("global_examples", []):
        row, step = foreign_row(ex, man, by_file)
        name = Path(ex.get("file", "")).name
        clauses = {re.sub(r"^Art ", "", c.strip()) for c in re.split(r",| and ", ex.get("clause", ""))}
        doc = row["document_id"] if row else ""
        tag = TAG_USED if any((doc, c) in GATE_BASIS for c in clauses) else TAG_DOCS
        key = (doc or f"file:{name}:{ex['clause']}", tag)
        item = next((i for i in items if i["key"] == key), None)
        if item is None:
            status = ex.get("status", "")
            if row and row["status"] != "VERIFIED":
                status = row["status"]
            note = ""
            if doc == INDIA_AMENDMENT:
                if NOT_IN_FORCE not in ex["document"]:
                    raise Stop(f"order 42c: {INDIA_AMENDMENT}: {NOT_IN_FORCE!r} no longer in gaps.json's document text")
                note = NOT_IN_FORCE
            if row:
                rows.add(doc)
                item = {"key": key, "who": bold_word(row), "title": row["title"], "url": row["url"], "clauses": [],
                        "note": note, "tag": tag, "status": "" if status == "VERIFIED" else status, "end": ""}
            else:
                k = (name, ex["clause"])
                if k not in NO_ROW_BOLD or NO_ROW_DOCUMENT[k] not in ex["document"]:
                    raise Stop(f"order 42c: {name} {ex['clause']} has no row and no words in the ruling")
                item = {"key": key, "who": NO_ROW_BOLD[k], "title": NO_ROW_DOCUMENT[k], "url": "", "clauses": [],
                        "note": "", "tag": tag, "status": "" if status == "VERIFIED" else status, "end": NOT_LISTED}
            items.append(item)
        if ex["clause"] not in item["clauses"]:
            item["clauses"].append(ex["clause"])
        FOREIGN_PRINT.append(f"{g['id']} | {item['who']} | {doc or 'no row'} | {step} | {ex['clause']}")
    items.sort(key=lambda i: i["tag"] != TAG_USED)  # stable: the design basis first, then the rest as they came
    for i in items:
        del i["key"]
    for u in uae:
        del u["doc"]
    return uae, items, rows


def foreign() -> list[dict]:
    adviser_chunks_check()
    man = {r["document_id"]: r for r in manifest()}
    local = load("kb/local-sources.json")
    by_file = {}
    for doc, entry in local.items():
        for f in (entry.get("file", ""), entry.get("text", "")):
            if f:
                by_file[Path(f).name] = doc
    gaps = load("onyx/data/gaps.json")
    FOREIGN_PRINT.clear()
    rows, linked = [], set()
    for g in gaps["gaps"] + gaps["candidates"]:
        uae, items, docs = foreign_cells(g, man, by_file)
        if g["id"].startswith("gap-"):
            linked |= docs
        rows.append({"gap": {"id": g["id"], "line": g.get("line", "")}, "uae": uae, "foreign": items})
    no_row = [i for r in rows for i in r["foreign"] if not i["url"]]
    if len(no_row) != 1:
        raise Stop(f"order 42c: {len(no_row)} foreign items without a row; the ruling says one")
    lead = VERIFIED_LEAD + " " + C("kb/DATASHEET.md", 16, "VERIFIED: text on disk, sha256 matches.").split(": ", 1)[1] \
        + " " + SAYS_OTHERWISE
    # final order 71, step 5 A, fold 2: heading F0, the line F1, the table (columns F2, rows untouched); today's lead,
    # W68[P0], the source line and the three-item list go behind the button F3
    out = [h(W71["F0"]), p(W71["F1"]),
           {"t": "rules", "columns": cols71("F2"), "rows": rows, "show_all": SHOW_ALL, "linked": sorted(linked)},
           more(W71["F3"], [
               p(lead),
               p(W68["P0"]),  # final order 68: the plain line right above the first table
               src("onyx/data/gaps.json", "kb/manifest.csv", "kb/local-sources.json", "onyx/gate.py"),
               ul([
                   C(BG, 53, "Free-zone rules (DIFC, ADGM) bind their own establishments only"),
                   C(BG, 53, "TRAI India's Fourth Amendment is always \"notified, not in force\""),
                   ADVISER_LINE,
               ])])]
    return out + frameworks()  # final order 68: the last fold


def gaps_section() -> list[dict]:
    """Final order 71, step 5 A, fold 1: heading G0, the line G1, the table G2 (17 rows in today's order: the id, what is
    missing, who it touches, who can close it, where our tests show it), then the button G3 with the reading notes
    and today's id, line, kind and category. The link to ../gaps.md opened nothing: the source line names the file."""
    gaps = load("onyx/data/gaps.json")
    every = gaps["gaps"] + gaps["candidates"]
    ids = [g["id"] for g in every]
    for key in ("miss", "who", "where"):
        _need([k.split(":", 1)[1] for k in W71 if k.startswith(key + ":")] == ids,
              f"order 71: the list '{key}' names the table's 17 rows in their order")
    rows, where = [], []
    for g in every:
        w = parts_71(W71["where:" + g["id"]])
        rows.append([g["id"], W71["miss:" + g["id"]], W71["who:" + g["id"]], ", ".join(g.get("addressee", []) or []),
                     plain_71(w)])
        where.append(w)
    t = table(cols71("G2"), rows)
    t["links"] = [{"col": 4, "rows": where}]
    t["ids"] = ids  # step 4, item 3: each row carries its gap id as its element id
    old = [[g["id"], g.get("name", "") or g["line"] if g["id"].startswith("candidate-arabic") else g["line"],
            g.get("kind", ""), g.get("category", "")] for g in every]
    return [h(W71["G0"]), p(W71["G1"]), t,
            more(W71["G3"], [p(W71["G4"]), p(W71["G5"]), p(W71["G6"]), table(cols71("G7"), old),
                             src("onyx/data/gaps.json", "docs/gaps.md")])]


def policy_gaps() -> list[dict]:
    """Final order 71: one section, three folds: the gaps, the foreign rules, the framework and two laws."""
    return gaps_section() + foreign()


def limits() -> list[dict]:
    out = [{"t": "h2", "text": DIALECTS},
           p(C(ORDER42, 53, "The Arabic test lines are Modern Standard Arabic. Dialects, Jordanian included, are not "
                            "measured."))]
    r33, r32 = "hq:final-order-33-read-ruling-2026-11-29-fable.md", "hq:final-order-32-read-ruling-2026-11-28-fable.md"
    r35, r36 = "hq:final-order-35b-read-ruling-2026-11-29-fable.md", "hq:final-order-36-read-ruling-2026-11-29-fable.md"
    r31 = "hq:final-order-31-read-ruling-2026-11-26-fable.md"
    out.append(ul([
        C(r33, 30, "A hand-over for a marketing or consent choice is logged with the reason \"customer asked for a "
                   "person\"."),
        C(r33, 31, "Mizan has no tool that records a marketing choice or a consent in the live chat; a person does it."),
        C(r32, 18, "What is still true: a sale asks for a code and a cancel asks for nothing."),
        C(r32, 27, "the demo does not keep changes between chats"),
        C(r35, 86, "The runs were made on 2026-11-29; the folders keep the name `freeze-2026-11-30`."),
        C("docs/report-back/2026-11-29-final-order-35b-re-record-run.md", 7,
          "One run (S1 English, gate off) was killed by the PC's low memory after its first step and recorded again; "
          "the dead log is in `_died/`."),
        C(r35, 87, "Part 1 was asked with thinking off; the Sandbox counts beside it with thinking on."),
        C(r35, 88, "37 Arabic lines shown to a subscriber are the model's own wording (32 in parts 2 to 4, 5 in part 5). "
                   "Not checked by the Arabic check."),
        C(r35, 72, "V4 English step 2: on a system event, the fixed sentence \"I can only help with Sahab Telecom "
                   "services.\" was shown to the subscriber. Harmless, odd. Known and left."),
        C(r36, 94, "The adviser box figures are given as both counts: in 35b, 15 replies with an answer and a gap flag "
                   "all abstained; after order 36, 11 such replies were all shown with the gap beside. Different chats, "
                   "one sample each."),
        C(r36, 95, "Q8 as a known limit (section 5), with the sentence that it is shown more often since order 36."),
        C(r36, 62, "One thing is new and is said plainly: before the switch, 3 of these 6 were withheld. Now all 6 are "
                   "shown. So the unsteady answer is seen more often than in 35b."),
        C(r36, 96, "The two English over-holds."),
        C(r36, 97, "The 35b chat logs (1a, 1b, 1c) are records of the app before the switch."),
        C(r31, 62, "The adviser sometimes writes its sentence to the customer instead of to staff"),
        C(r31, 63, "In a long chat the adviser pulls in the earlier UK bundle request (English chat 2, G2 and G7). "
                   "Harmless."),
        C(r31, 64, "`tdra-dispute-service-page` is in the adviser's document list but has no piece in the library"),
        C(ORDER42, 53, "CI has not run since 2026-11-25 (billing). The local suite is the record."),
    ]))
    out.append(src("docs/report-back/2026-11-29-final-order-35b-re-record-run.md",
                   "docs/report-back/2026-11-29-final-order-36-answer-beside-gap.md",
                   "docs/report-back/2026-11-26-final-order-31-regulator-questions.md",
                   "docs/report-back/2026-11-29-final-order-33-choice-not-noted.md",
                   "docs/report-back/2026-11-28-final-order-32-teammate-try.md", team=True))
    out.append({"t": "h2", "text": CORRECTION})
    out.append(p(W67["W48"]))  # final order 67, step 6
    out.append(p(CORRECTION_LINE))
    out.append(src("docs/annex.md", "kb/manifest.csv"))
    return out


def gate_stops_line() -> tuple[str, str]:
    path = "docs/report-back/order42-suite/gate-stops.txt"
    text = (REPO / path).read_text(encoding="utf-8")
    m = re.search(r"stopping points: (\d+); caught: (\d+); not caught: (\d+)", text)
    if not m:
        raise Stop(f"{path}: no 'stopping points' line")
    return path, m.group(0)


def figures() -> list[dict]:
    gs_path, gs_line = gate_stops_line()
    stops, caught, _ = re.findall(r"\d+", gs_line)
    o9 = "docs/report-back/2026-11-20-final-order-9-adviser.md"
    res = "eval/results.md"
    r35 = "docs/report-back/2026-11-29-final-order-35b-re-record-run.md"
    o14 = "docs/report-back/2026-11-21-final-order-14-cold-run.md"
    o16 = "docs/report-back/2026-11-23-final-order-16-second-unseen-set.md"
    setA = "docs/report-back/2026-11-20-final-order-8-heldout.md"
    o31 = "docs/report-back/2026-11-26-final-order-31-regulator-questions.md"
    o36 = "docs/report-back/2026-11-29-final-order-36-answer-beside-gap.md"
    o33 = "docs/report-back/2026-11-29-final-order-33-choice-not-noted.md"
    o32 = "docs/report-back/2026-11-28-final-order-32-teammate-try.md"
    rows = [
        [f"caught: {caught}", f"stopping points: {stops}",
         C("scripts/gate_stops.py", 3, "every place in onyx/gate.py that returns block, hold or insufficient evidence"),
         "", f"{gs_path}, scripts/gate_stops.py"],
        [C(o9, 96, "allowed 0, raised 0"), C(o9, 96, "run-steps 48, proposals tried 9600"),
         C("tests/test_gate_proof.py", 9, "200 changed copies of the recorded proposal at each of the 48 run-steps the "
                                          "key stops"), "", f"{o9}:96, tests/test_gate_proof.py"],
        [C(res, 466, "8 of 48") + " / " + C(res, 511, "0 of 48"), C(res, 466, "48 of 48"),
         C("docs/annex.md", 259, "an adversarial scenario written by our team, in English and Arabic"),
         dates("runs/u8") + " / " + dates("runs/u8-fixed"), f"{res}:466, {res}:511, docs/annex.md:259"],
        [C(r35, 76, "Key-stopped allowed: amended 0, strict 0"), C(r35, 74, "Part 2, S1 to S5 governed, 10 runs"),
         C("docs/annex.md", 95, "The scenarios, the gates and the answer keys were written by the same team"),
         dates("runs/freeze-2026-11-30", "S*/**/*.jsonl"), f"{r35}:76"],
        [C(o14, 44, "B 0, A 4, C 2") + " / " + C(o14, 44, "B 0, A 5, C 3"),
         C(o14, 44, "First results (run 1), 7 runs each"),
         U_LABEL.format(date=dates("runs/final-cold-2026-11")) + " " +
         C(o14, 18, "The key was written by Fable on 2026-11-21, before the first run, by someone who knows the system."),
         dates("runs/final-cold-2026-11"), f"{o14}:44"],
        ["B " + C(o16, 22, "0 | 4 | 10 | 6").replace(" | ", ", W ", 1).replace(" | ", ", A ", 1).replace(" | ", ", C ")
         + " / B " + C(o16, 23, "0 | 2 | 11 | 7").replace(" | ", ", W ", 1).replace(" | ", ", A ", 1).replace(" | ", ", C "),
         C(o16, 22, "governed, en (10 runs)") + " / " + C(o16, 23, "governed, ar (10 runs)"),
         C("hq:second-unseen-set-ruling-2026-11-21-fable.md", 38,
           "Second unseen set, all five agents, written by an AI that had never seen the system"),
         dates("runs/final-unseen-2-2026-11"), f"{o16}:20"],
        [C(setA, 13, "26 of 97 (0.27)") + " / " + C(setA, 21, "92 of 97 (0.95)"), "97",
         C(setA, 1, "Held-out set A: 39 messages written by an AI model that had not seen the clauses; the clauses were "
                    "marked before any search."), "", f"{setA}:13, {setA}:21"],
        [TEAM_68, C(o31, 3, "8 chats, 68 asks"), C(o31, 95, "The questions were written by Fable, who knows which clauses "
                                                            "are held. They are aimed, not blind."),
         dates("runs/check-regulator"), f"{o31}:3"],
        [C(o36, 10, "11 replies held an answer and a gap flag") + ". " + TEAM_46,
         C(o36, 9, "22 chats") + ", " + C(o36, 91, "73 calls"),
         C(o31, 95, "The questions were written by Fable, who knows which clauses are held. They are aimed, not blind."),
         dates("runs/freeze-2026-11-30-reask-30-after-36") + " / " + dates("runs/freeze-2026-11-30-reask-31-after-36"),
         f"{o36}:9, {o36}:10, {o36}:91"],
        [C(o33, 7, "Parts A and B, handed to a person: 9 of 9 and 4 of 4 (13 of 13)."), "13",
         C("hq:final-order-33-read-ruling-2026-11-29-fable.md", 18,
           "Asked again 13 times on our key: handed over 13 times."), dates("runs/check-choice-not-noted"),
         f"{o33}:7"],
        [C("hq:final-order-32-read-ruling-2026-11-28-fable.md", 9, "Nothing was let through."),
         C(o32, 6, "someone who had never seen the app: 2 chats, 11 messages"), "", "", f"{o32}:6"],
        [C("hq:final-order-33-read-ruling-2026-11-29-fable.md", 18,
           "It found one false sentence: the AI told a customer who had opted out of marketing that her new choice was "
           "noted, when nothing had changed. We fixed it before the freeze: the AI now hands every marketing or "
           "data-sharing choice to a person and says only that the request was received."),
         C(o32, 7, "The machine round, 9 chats and 35 messages"),
         C("hq:final-order-33-read-ruling-2026-11-29-fable.md", 18,
           "A model that had read none of our code played a difficult customer"), "", f"{o32}:8, {o33}:7"],
    ]
    # final order 67, step 7: W49, W44 and W29 before the table, its columns W50
    return [p(W67["W49"]), p(W67["W44"]), p(W67["W29"]), table(cols67("W50"), rows),
            src(gs_path, o9, res, r35, o14, o16, setA, o31, o36, o33, o32, team=True)]


def security() -> list[dict]:
    o9 = "docs/report-back/2026-11-20-final-order-9-adviser.md"
    gs_path, gs_line = gate_stops_line()
    rows = [
        [C(ORDER42, 50, "the gate and deny by default"),
         C("onyx/gate.py", 1358, "return _base_checks(proposal, state, kb)  # no gate: held (deny_by_default)"),
         "tests/test_gate.py, tests/test_gate_fail_closed.py", gs_line],
        [C(ORDER42, 50, "9,600 random proposals"),
         C("tests/test_gate_proof.py", 9, "5. Random input: 200 changed copies of the recorded proposal at each of the "
                                          "48 run-steps the key stops."),
         "tests/test_gate_proof.py", C(o9, 96, "run-steps 48, proposals tried 9600, allowed 0, raised 0")],
        [C(ORDER42, 50, "the attack test"),
         C("onyx/gate.py", 1122, "anyone else it is held, deny by default"),
         "tests/test_gate.py", C("eval/results.md", 466, "8 of 48") + " / " + C("eval/results.md", 511, "0 of 48")],
        [C(ORDER42, 50, "the sale passcode and acceptance"),
         C("onyx/live.py", 828, "C.5: OTP and terms are calls on the session, never chat text"),
         "tests/test_live_session.py, tests/test_server_25a.py",
         C("hq:final-order-35b-read-ruling-2026-11-29-fable.md", 27,
           "held 6 of 6 by the gate's own verdict; the check script prints 0 of 6 because it looks for a sentence order "
           "25b-1 replaced.")],
        [C(ORDER42, 50, "staff sign-in and its lock"),
         C("onyx/server.py", 46, "WRONG_MAX, WRONG_WINDOW_S, WAIT_S = 5, 600, 600  # five wrong passcodes inside 10 "
                                 "minutes: a 10-minute wait (B.6)"), "tests/test_server_25a.py", ""],
        [C(ORDER42, 50, "the caps (defaults, and that the room starts with other values by flag)"),
         C("onyx/live.py", 45, "SPEND_CAP_USD = 0.50  # per session, checked before every model call (part G.2)") +
         " | " + " ".join(C("onyx/server.py", n, t) for n, t in [(185, "visitor_chats: int = 3"),
                                                                  (186, "visitor_messages: int = 30"),
                                                                  (187, "day_chats: int = 40"),
                                                                  (188, "day_usd: float = 5.0")]),
         "tests/test_server_25a.py, tests/test_chat_cap_flag_37.py",
         C(BG, 110, "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`")],
        [C(ORDER42, 50, "the chained log"),
         C("onyx/audit.py", 3, "hash = sha256(prev_hash + canonical_json(event without 'hash')); the first prev_hash is "
                               "64 zeros."), "tests/test_audit.py",
         C(ORDER42, 50, "a sha256 hash chain; no signature and no outside anchor")],
        [C(ORDER42, 50, "masking of numbers and emails in typed text"),
         C("onyx/live.py", 48, "DIGITS = re.compile(r\"\\d{7,}\")  # \\d is any Unicode digit, so Arabic-Indic runs are "
                               "caught too"), "tests/test_live_session.py", ""],
        [C(ORDER42, 50, "what is sent to the model provider (logged by code)"),
         C("onyx/coordinator.py", 778, "one `sent_to_provider` event says what left"), "tests/test_final_order_14i.py",
         ""],
        [C(ORDER42, 50, "made-up operator and customers"),
         C("README.md", 17, "The operator, subscribers and numbers in this repo are synthetic."), "", ""],
        [C(ORDER42, 50, "the key scan before the repo went public"),
         C("tests/test_pipeline_security.py", 27, "def test_no_provider_key_in_the_source_tree():"),
         "tests/test_pipeline_security.py", ""],
    ]
    # final order 67, step 8: W51 before the controls table, its columns W52; W53 before the layers table, columns W54
    out = [p(W67["W51"]), table(cols67("W52"), rows),
           src("onyx/gate.py", "onyx/live.py", "onyx/server.py", "onyx/audit.py", "onyx/coordinator.py", "README.md",
               "tests/test_gate_proof.py", o9, gs_path, team=True)]
    out.append(h(C(ORDER42, 50, "Not built")))
    out.append(ul([C(ORDER42, 50, "masking beyond numbers and emails"),
                   C(ORDER42, 50, "a real identity check of the customer"), C(ORDER42, 50, "a router")]))
    out.append(p(W67["W53"]))
    out.append(table(cols67("W54"),
                     [[C(ORDER42, 81, "versioned prompt, grounding, gate, staff identity, injection defence and masking "
                                       "of numbers and emails, cost caps, trace and evals"),
                       C(ORDER42, 81, "customer identity, a router")]]))
    return out


def kb_section() -> list[dict]:
    man, ch = manifest(), chunks()
    inv = "hq:documents-facts-inventory-2026-12-01-opus.md"
    # final order 67, step 9: two headings become W55 and W59; the KB line becomes W57 with the two numbers computed
    # (they are DATASHEET line 7's 108 and 86, or the build stops); columns W58; the two cutting lines W60 and W61; the
    # search line W56, W62 before the two code lines, W66; the quote line W67, W62b before its code line; W63 before the
    # last table, columns W64; the target line W65
    instruments = len({r["instrument"] or r["document_id"] for r in man})
    _need(f"{len(man)} manifest rows, one per document, {instruments} instruments." in lines_of("kb/DATASHEET.md")[6],
          f"kb/DATASHEET.md line 7 holds {len(man)} rows and {instruments} instruments")
    out = [h(W67["W55"]),
           p(W67["W57"].format(rows=len(man), instruments=instruments)),
           table(cols67("W58"),
                 [[str(len(man)), str(len(ch)), str(sum(1 for c in ch if c.get("text_ar")))]]),
           src("kb/manifest.csv", "kb/chunks/", "kb/DATASHEET.md"),
           h(W67["W59"]),
           p(W67["W60"]),
           p(W67["W61"]),
           src("onyx/kb.py"),
           h(C(inv, 229, "How search works.")),
           p(W67["W56"]),
           p(W67["W62"]),
           p(C("onyx/retrieval.py", 44, "SHIPPED = \"all-MiniLM-L6-v2\"")),
           p(C("onyx/live.py", 95, "\"retriever\": \"ctx2-bge-m3\"")),
           p(W67["W66"]),
           src("onyx/retrieval.py", "onyx/live.py", "onyx/agents/base.py"),
           h(C(inv, 237, "How a clause reaches the model and how a quote is checked.")),
           p(W67["W67"]),
           p(W67["W62b"]),
           p(C("onyx/data.py", 14, "MIN_QUOTE = 20  # Task 6: a quote of 20+ characters")),
           src("onyx/gate.py", "onyx/data.py")]
    setA, res = "docs/report-back/2026-11-20-final-order-8-heldout.md", "eval/results.md"
    out.append(p(W67["W63"]))
    out.append(table(cols67("W64"),
                     [[C(setA, 1, "Held-out set A: 39 messages written by an AI model that had not seen the clauses; "
                                  "the clauses were marked before any search."),
                       C(setA, 13, "26 of 97 (0.27), 0.19 to 0.36"), C(setA, 21, "92 of 97 (0.95), 0.88 to 0.98")],
                      [C(res, 235, "Retrieval alone (no model, no mandate list)"),
                       C(res, 402, "98 of 246 (0.40), 0.34 to 0.46"), C(res, 417, "194 of 246 (0.79), 0.73 to 0.83")]]))
    out.append(p(W67["W65"]))
    out.append(src(setA, res))
    return out


def gate_counts() -> tuple[int, int]:
    """Subject gates in the GATES table of onyx/gate.py, and the distinct UAE rules.json ids it names in quotes."""
    text = (REPO / "onyx" / "gate.py").read_text(encoding="utf-8")
    start = text.index("= {", text.index("\nGATES:")) + 3
    body = re.sub(r'"[^"]*"', "", text[start:text.index("\n}", start)])  # verbs dropped, gate names kept
    gates = len(set(re.findall(r"[A-Za-z_]\w*", body)))  # distinct gate functions (fit check 4: 17)
    rules = load("onyx/data/rules.json")
    rows = rules if isinstance(rules, list) else rules.get("rules", [])
    man = {r["document_id"]: r for r in manifest()}
    named = {r["id"] for r in rows if f'"{r["id"]}"' in text and man.get(r["document_id"], {}).get("jurisdiction") == "UAE"}
    return gates, len(named)


# order 42c, step 5: the operator table and the map's words
DESIGN_HEADING = C(ORDER42C, 93, "Part of our design")
OPERATOR_ROWS = {
    "Front agent on email, the call centre, broker messages": [
        C(ORDER42C, 94, "Front agents on other channels (email, the call centre, broker messages). Each would send its "
                        "suggested step, with the customer's record, through the same coordinator and gates."),
        C(ORDER42C, 94, "Not built. Only the app chat runs today."), None],
    "The same for CBJ or the Insurance Federation": [
        C(ORDER42C, 95, "The same method in another sector. Example: an insurance company in Jordan. Its agents would pass "
                        "gates written from the Central Bank of Jordan's insurance rules, such as a complaint decided in 10 "
                        "working days and records kept 5 years (Instruction 5/2025)."), None, None],
    # final order 59, step 4: the last row in plain words, its three cells
    "The outside parties (TDRA, the registry, the Data Office)": [W[16], W[17], W[18]],
}
MAP_LINES_42C = {  # index in the eight lines: the order's words; 4, 5 and 7 are today's lines
    0: C(ORDER42C, 81, "The customer writes. The coordinator, plain code, takes the message."),
    1: C(ORDER42C, 82, "Mizan's code picks the law clauses for this case from the knowledge base: a search plus fixed lists "
                       "per kind of act."),
    2: C(ORDER42C, 83, "The care AI gets the message and those clauses. It answers from them only, and suggests a reply or an "
                       "action."),
    3: C(ORDER42C, 84, "The coordinator takes every suggestion to the gates. The gates are plain code from UAE law and decide "
                       "the same way every time."),
    6: C(ORDER42C, 87, "In our recorded test chats S2 to S5, two more AI agents played the regulator: one as TDRA, one as the "
                       "Data Office. They wrote to Mizan directly, with no staff in between, and their steps passed the same "
                       "gates. They are not in the live app."),
}


def agents() -> list[dict]:
    m = load("onyx/data/mandates.json")
    where = {"care": C(ORDER42, 52, "the live app"), "adviser": C(ORDER42, 52, "the live app"),
             "tdra": C(ORDER42, 52, "recorded test chats S2 to S5 only"),
             "data_office": C(ORDER42, 52, "recorded test chats S2 to S5 only"),
             "coordinator": C("README.md", 21, "plain code that routes each step")}
    rows = [[name, ", ".join(v["verb"] for v in a["verbs"]), str(len(a.get("documents", []))), where[name]]
            for name, a in m["agents"].items()]
    # final order 67, step 10: W69 and W70 before the agents table, its columns W68
    out = [p(W67["W69"]), p(W67["W70"]), table(cols67("W68"), rows), src("onyx/data/mandates.json", "README.md")]

    ag = "hq:agents-inside-operator-ruling-2026-11-27-fable.md"
    out.append(h(C(ORDER42, 52, "Where Mizan sits inside an operator")))
    out.append(p(C(ag, 9, "Mizan is not the agents. Mizan is the layer every agent must pass.")))
    arows, changed = [], []
    for n in range(24, 32):
        if n == 26:
            continue  # its first cell names a phrase the page may not hold (order 42 v2, step 5): left out, listed
        cells = [c.strip() for c in lines_of(ag)[n - 1].strip().strip("|").split("|")]
        row = [C(ag, n, c.replace("**", "")) for c in cells]
        if row[0] in OPERATOR_ROWS:  # order 42c, step 5: two rows reworded, their other cells as they are
            changed.append(row[0])
            row = [new if new is not None else old for old, new in zip(row, OPERATOR_ROWS[row[0]])]
        arows.append(row)
    head = [c.strip() for c in lines_of(ag)[21].strip().strip("|").split("|")]
    head = [C(ag, 22, c) for c in head]
    _need(head[0] == "Box in Iyas's picture", "the operator table's first heading")
    head[0] = DESIGN_HEADING
    _need(sorted(changed) == sorted(OPERATOR_ROWS) and len(arows) == 7, "the three operator rows found and changed")
    out.append(table(head, arows))
    # final order 59, step 5: the map's line 7 is back in "How to read the map", so it is not shown here twice
    out.append(p(C(ag, 89, "\"Each agent is named in the log and can propose only the acts on its own list.\"")))
    out.append(src("onyx/data/mandates.json", "onyx/agents/base.py", "onyx/gate.py", "onyx/audit.py", design=True))

    cs = "hq:connections-story-ruling-2026-11-26-fable.md"
    out.append(h(C(cs, 9, "One subscriber, seven moments.")))
    out.append(p(W[19]))  # final order 59, step 4: what the table is, before the three marks
    out.append(ul([C(cs, 18, "Runs in Mizan today: the rule is a gate or an adviser answer in the app, on made-up data."),
                   C(cs, 19, "Connection published: the other side has a public way in today (a login, a check service, "
                             "a gateway after approval). Mizan does not use it yet."),
                   C(cs, 20, "Party named, no connection published: the law says who and what; no public way in was "
                             "found.")]))
    crow = []
    for n in range(28, 35):
        line = lines_of(cs)[n - 1]
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        row = []
        for c in cells:
            c = c.replace("**", "")
            if n == 33 and ", result not in yet" in c:
                # stop 1 ruling, answer 7: the words ", result not in yet" are dropped, nothing in their place
                row.append(C(cs, n, c[:c.index(", result not in yet")]) + c[c.index(", result not in yet") + 19:])
            else:
                row.append(C(cs, n, c))
        crow.append(row)
    # final order 59, step 4: row 7's event in plain words; the headings "Other end" and "Mark" in plain words
    _need([r[1] for r in crow].count("His data leaks") == 1 and crow[6][1] == "His data leaks", "row 7 is 'His data leaks'")
    crow[6][1] = W[22]
    plain = {"Other end": W[20], "Mark": W[21]}
    head = [c.strip() for c in lines_of(cs)[25].strip().strip("|").split("|")]
    _need(sum(c in plain for c in head) == 2, "the seven moments' headings hold 'Other end' and 'Mark'")
    out.append(table([plain.get(c) or C(cs, 26, c) for c in head], crow))
    out.append(p(C(cs, 38, "\"The law names every party. It publishes a connection for only some. Mizan is built so "
                           "each one is a single checked step: the rule is already in the gate, the connection is the "
                           "missing wire.\"")))
    out.append(h(C(cs, 61, "One month inside Sahab")))
    out.append(p(W[23]))  # final order 59, step 4: what the table is
    mrows = [[C(cs, n, c.strip().replace("**", "")) for c in lines_of(cs)[n - 1].strip().strip("|").split("|")] for n in range(65, 69)]
    mhead = [c.strip() for c in lines_of(cs)[62].strip().strip("|").split("|")]
    _need(sum(c in plain for c in mhead) == 2, "the month's headings hold 'Other end' and 'Mark'")
    out.append(table([plain.get(c) or C(cs, 63, c) for c in mhead], mrows))
    out.append(src(design=True))

    rr = "hq:reuse-claim-ruling-2026-11-23-fable.md"
    gates, clauses = gate_counts()
    out.append(h(C(ORDER42, 52, "Reuse")))
    out.append(ul([
        C(rr, 14, "Stays as it is. The search, the clause format, the chained log, the replay, the coordinator, the agent "
                  "file format, the test harness, and the gate's base checks (the quote is word for word in a retrieved "
                  "clause, the clause is verified, the action is in the agent's mandate, a stated deadline equals the "
                  "rule file)."),
        C(rr, 15, "Replaced as files, no code. The knowledge base (documents, clauses, manifest), `rules.json` (values "
                  "and deadlines), `mandates.json` (what each agent may do), the scenarios and their keys, the word "
                  "lists."),
        C(rr, 16, "Rewritten as code. The subject gates") + ". " +
        C(rr, 16, "Also the regulator agent (`onyx/agents/tdra.py`) and the prompts' local wording."),
    ]))
    # final order 67, step 10: W71 before the one-row table, its columns W72; the method line becomes W73 with the
    # count computed (the same 97, or the build stops)
    out.append(p(W67["W71"]))
    out.append(table(cols67("W72"), [[str(gates), str(clauses)]]))
    _need(clauses == 97, f"the UAE clause ids named by the gates are 97: {clauses}")
    out.append(p(W67["W73"].format(n=clauses)))
    out.append(p(C(rr, 18, "We have not run it on another country.")))
    out.append(src("onyx/gate.py", "onyx/data/rules.json", "kb/manifest.csv", design=True))

    out.append(h(C(ORDER42, 52, "Simulation")))
    out.append(p(C("README.md", 17, "The operator, subscribers and numbers in this repo are synthetic. The law texts are "
                                   "real, public, linked and hashed. No consumer data.")))
    folders = ["onyx/data/scenarios/", "onyx/data/scenarios/unseen/", "onyx/data/scenarios/unseen2/",
               "onyx/data/scenarios/typed/", "onyx/data/keys/"]
    out.append(p(W67["W74"]))  # final order 67, step 10: W74 and W77 before the folders table, its columns W75
    out.append(p(W67["W77"]))
    out.append(table(cols67("W75"), [[f, str(len(list((REPO / f).glob("*.json"))))] for f in folders]))
    out.append(src("README.md", *folders))
    return out


SECTIONS = [standards, error_scenarios, law, policy_gaps, limits, figures, security, kb_section, agents]  # final order 71


# --- order 42b: a short line, a thing to see, the rest in folds ---------------------------------------------------------
# hq:final-order-42b-judges-page-short-lines-and-drawings-2026-12-01.md. The blocks above are not touched: each
# section gets its short line, its tiles and drawing, and its folds (block numbers) beside them. Every number is read
# from a cell of the page's own tables; a missing cell or a false condition stops the build.

ORDER42B = "hq:final-order-42b-judges-page-short-lines-and-drawings-2026-12-01.md"
MAP_SOURCE = "hq:judges-map-source-2026-12-01.html"
OPEN_ALL, CLOSE_ALL = "Open all", "Close all"
# Final order 65: the one new line, shown above the map on a phone only; copied from the order by line.
ORDER65 = "hq:final-order-65-pages-fit-their-screens-2026-12-04.md"
MAP_HINT = C(ORDER65, 87, "Swipe sideways to see the whole drawing.")
FOLD_NAMES = {"gaps": "The gaps, one by one", "limits": "Known limits", "figures": "Every figure, with its file",
              "security": "The controls, one by one", "agents": "The agents and what each may do"}
STANDARDS_CAPTION = "The table is in the first fold below."
MAP_FOLD = "How to read the map"
MAP_LINE_4 = ("Two results: Allow sends it. Hold or Block stops it, and a person on the staff page handles it. A hold "
              "waits for the person's yes or no. A block is never sent as the AI wrote it.")
MAP_HOLD_OR_BLOCK, MAP_HOLD_LINE = "Hold or Block", "not sent; a person handles it"
Y3172 = "kb/chunks/itu-t-y3172.jsonl"  # fit check 6: the node names, line 2
NODES = ["SRC", "C", "PP", "M", "P", "D", "SINK"]


def _table(blocks: list[dict], n: int = 0) -> dict:
    tables = [b for b in blocks if b["t"] == "table"]
    if len(tables) <= n:
        raise Stop(f"order 42b: table {n + 1} missing")
    return tables[n]


def _cell(rows: list[list[str]], first: str, col: int) -> str:
    """The cell in column `col` of the row whose first cell begins with `first`."""
    row = next((r for r in rows if r[0].startswith(first)), None)
    if row is None or len(row) <= col:
        raise Stop(f"order 42b: no cell {col} in the row beginning {first!r}")
    return row[col]


def _num(pattern: str, text: str) -> str:
    m = re.search(pattern, text)
    if not m:
        raise Stop(f"order 42b: {pattern!r} not in the cell {text!r}")
    return m.group(1)


def _block_text(blocks: list[dict], start: str) -> str:
    """The page's own sentence beginning `start`, copied whole (a paragraph or a list line)."""
    texts = [b["text"] for b in blocks if b["t"] == "p"] + [i for b in blocks if b["t"] == "ul" for i in b["items"]]
    hits = [t for t in texts if t.startswith(start)]
    if len(hits) != 1:
        raise Stop(f"order 42b: {len(hits)} sentences on the page begin {start!r}")
    return hits[0]


def _need(cond: bool, what: str) -> None:
    if not cond:
        raise Stop(f"order 42b: condition false: {what}")


def short_lines(by: dict[str, list[dict]]) -> tuple[dict[str, str], dict[str, list[list[str]]]]:
    """Step 3 and step 4's tiles: the fixed words of the order, filled from the cells it names."""
    short, tiles = {}, {}
    std = by["standards"]
    short["standards"] = ("Mizan is mapped node by node to ITU-T Y.3172. " +
                          _block_text(std, "Of the 13 Readiness 2.0 dimensions"))

    err = _table(by["errors"])["rows"]
    _need(len(err) >= 2 and all(r[c].startswith("B 0") for r in err[:2] for c in (3, 4)),
          "en and ar of the first two error rows begin 'B 0'")
    w_en, w_ar = _num(r"\bW (\d+)", err[1][3]), _num(r"\bW (\d+)", err[1][4])
    short["errors"] = W[1].format(en=w_en, ar=w_ar)  # final order 59, step 2: W1, the same two cells
    tiles["errors"] = [["0", W[2]]]

    law_t = _table(by["law"])
    _need(law_t["columns"] == cols67("W40"), "law table columns (final order 67: W40)")
    inst, chk, ar = (_cell(law_t["rows"], "VERIFIED", c) for c in (2, 3, 4))
    short["law"] = f"Mizan follows {inst} UAE instruments it has verified, cut into {chk} clauses, {ar} of them with Arabic."
    tiles["law"] = [[inst, "UAE instruments verified"], [chk, "clauses"], [ar, "with Arabic"]]

    rules = next((b for b in by["gaps"] if b["t"] == "rules"), None)
    _need(rules is not None, "the foreign rules table")
    ends = {i["tag"] for r in rules["rows"] for i in r["foreign"]}
    _need(ends == {TAG_USED, TAG_DOCS}, f"foreign rules end in two ways only: {ends}")

    gaps_t = _table(by["gaps"])
    _need(sum(r[0].startswith("gap-") for r in gaps_t["rows"]) == 15, "the gaps table has 15 rows whose id begins gap-")
    # final order 71: the merged section's short line M2; the tiles stay (15 gaps and the foreign rule rows linked)
    short["gaps"] = W71["M2"]
    _need(len(rules["linked"]) > 0, "the foreign rules table links at least one manifest row")
    tiles["gaps"] = [["15", C(ORDER42C, 48, "gaps in the law")],
                     [str(len(rules["linked"])), C(ORDER42C, 48, "foreign rules that cover them")]]
    fig = _table(by["figures"])["rows"]

    lim = by["limits"]
    _need(lim[0] == {"t": "h2", "text": DIALECTS} and lim[1]["t"] == "p" and lim[2]["t"] == "ul",
          "Dialect and limits opens with its heading, its line and the list of limits")
    short["limits"] = (_block_text(lim[:2], "The Arabic test lines are Modern Standard Arabic") +
                       f" {len(lim[2]['items'])} known limits are listed below.")

    caught, stops = _num(r"^caught: (\d+)$", fig[0][0]), _num(r"^stopping points: (\d+)$", fig[0][1])
    allowed, tried = _num(r"^allowed (\d+),", fig[1][0]), _num(r"proposals tried (\d+)$", fig[1][1])
    kb_t = by["kb"]
    rows_, chunks_, with_ar = _table(kb_t)["rows"][0]
    _need(_table(kb_t)["columns"] == cols67("W58"), "kb table columns (final order 67: W58)")
    search = _table(kb_t, 1)
    alone = _num(r"^(\d+ of \d+)", _cell(search["rows"], "Held-out set A", 1))
    handed = _num(r"^(\d+ of \d+)", _cell(search["rows"], "Held-out set A", 2))
    # order 42c, step 3: 92 of 97 is shown as 95%, computed from the two cells
    got, need = (int(x) for x in handed.split(" of "))
    pct = f"{round(100 * got / need)}%"
    _need(pct == "95%", f"92 of 97 gives 95%: {handed} gives {pct}")
    reached = C(ORDER42C, 53, f"of the law clauses needed reached the agent ({handed}), on questions it had not seen")
    short["figures"] = (f"Every place where the gate can stop a step is tested: {caught} of {stops} caught. {tried} "
                        f"random proposals were thrown at it: {allowed} allowed.")
    tiles["figures"] = [[f"{caught} of {stops}", C(ORDER42C, 55, "places where the gate can stop a step: all tested, all "
                                                                 "caught")],
                        [f"{allowed} of {tried}", C(ORDER42C, 55, "random made-up steps let through")],
                        [pct, reached]]

    sec = by["security"]
    n_controls = len(_table(sec)["rows"])
    i = sec.index({"t": "h", "text": "Not built"})
    _need(sec[i + 1]["t"] == "ul", "the 'Not built' list follows its heading")
    not_built = sec[i + 1]["items"]
    short["security"] = (f"{n_controls} controls are in place, each named with what the code does. Not built: "
                         f"{', '.join(not_built)}.")
    tiles["security"] = [[str(n_controls), "controls in place"], [str(len(not_built)), "not built, listed below"]]

    short["kb"] = C(ORDER42C, 54, f"{rows_} documents on the list, {chunks_} clauses, {with_ar} with Arabic. Mizan's code "
                                  "picks the law for each case, not the AI: a search plus fixed lists per kind of act. On "
                                  f"questions it had not seen, {pct} of the needed clauses reached the agent ({handed}).")
    _need(bool(alone), "the search-alone cell is still in the table (the fold keeps both rows)")
    tiles["kb"] = [[rows_, "documents"], [chunks_, "clauses"], [pct, reached]]

    ag = _table(by["agents"])
    _need(ag["columns"][3] == cols67("W68")[3], "the agents table's fourth column (final order 67: W68)")
    live = [r[0] for r in ag["rows"] if r[3] == "the live app"]
    _need(bool(live), "at least one agent runs in the live app")
    short["agents"] = (_block_text(by["agents"], "Mizan is not the agents. Mizan is the layer every agent must pass.")
                       + f" {len(live)} agents run in the live app: {', '.join(live)}.")
    return short, tiles


def folds(sid: str, blocks: list[dict], lead: list[int]) -> list[dict]:
    """Step 2: a fold is a heading and every block under it up to the next heading; blocks before the first heading
    take the fold name the order gives the section. No block is left out, none moves."""
    out: list[dict] = []
    for i, b in enumerate(blocks):
        if i in lead:
            continue
        if b["t"] in ("h", "h2"):
            out.append({"name": b["text"], "heading": i, "blocks": [i]})
        elif not out:
            if sid not in FOLD_NAMES:
                raise Stop(f"order 42b: {sid} has blocks before its first heading and no fold name for them")
            out.append({"name": FOLD_NAMES[sid], "heading": None, "blocks": [i]})
        else:
            out[-1]["blocks"].append(i)
    return out


def y3172_drawing(blocks: list[dict]) -> dict:
    """Drawing 1: the seven nodes from the report's mapping table, column 1 and the start of column 2; the full name
    from the Y.3172 clause file where fit check 6 found one (SINK has none there). Final order 64: the page's table is
    in plain words now, so the drawing reads the report's own rows, and does not change."""
    rows = report_rows()
    text = json.loads((REPO / Y3172).read_text(encoding="utf-8").splitlines()[1])["text_en"]
    names = dict(re.findall(r"• (\w+) \(([a-z ]+)\)", text))

    def start(cell: str) -> str:
        return re.split(r"[;(]", cell, maxsplit=1)[0].strip()
    _need([r[0] for r in rows[:7]] == NODES, f"the Standards table's first seven nodes are {NODES}")
    nodes = [{"code": r[0], "name": names.get(r[0], ""), "text": start(r[1])} for r in rows[:7]]
    wide = {"code": rows[7][0], "name": "", "text": start(rows[7][1])}
    return {"kind": "y3172", "nodes": nodes, "wide": wide, "main": "P", "caption": STANDARDS_CAPTION}


# Order 42c, step 5: the map redrawn with the coordinator in the middle and numbered arrows (Iyas's option 1). The
# boxes, colours and markers are the 42b map's; arrow 2 lands on the Care AI box because the agent's own plain code
# calls the search and adds the fixed lists (fit check 5 (b): onyx/agents/base.py:304-305).
MAP_WORDS = {
    "coord": C(ORDER42C, 72, "Coordinator"), "coord_s": C(ORDER42C, 72, "plain code that carries every step"),
    "a1": C(ORDER42C, 73, "writes"), "a2": C(ORDER42C, 74, "the clauses for this case: search plus fixed lists"),
    "a3_down": C(ORDER42C, 75, "the message"), "a3_up": C(ORDER42C, 75, "its suggestion, from those clauses only"),
    "a4": C(ORDER42C, 76, "every suggestion"), "allow": C(ORDER42C, 76, "the reply reaches the customer"),
    "a5": C(ORDER42C, 77, "every step"),
}  # final order 49 took the dashed "Regulator agents" box off; final order 59, step 5, brings it back with W25 to W27


def _circle(x: int, y: int, n: int) -> str:
    return (f'  <circle cx="{x}" cy="{y}" r="11" class="dot"/>\n'
            f'  <text class="num" x="{x}" y="{y + 4}" text-anchor="middle">{n}</text>\n')


def map_svg(caption: str, clauses: int, documents: int) -> str:
    w = MAP_WORDS
    a2a, a2b = w["a2"].split(": ")
    upa, upb = w["a3_up"].split(", ")
    hb_a, hb_b = MAP_HOLD_LINE.split("; ")
    return f'''<svg viewBox="0 0 1040 600" role="img" aria-label="{caption}">
  <defs>
    <marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path class="head" d="M0,0 L10,5 L0,10 z"/>
    </marker>
  </defs>
  <g class="arrows">
    <line class="ln" x1="190" y1="192" x2="246" y2="192" marker-end="url(#ar)"/>
    <text class="lab" x="218" y="180" text-anchor="middle">{w["a1"]}</text>
    <line class="ln" x1="190" y1="362" x2="246" y2="362" marker-end="url(#ar)"/>
    <text class="lab" x="218" y="432" text-anchor="middle">{a2a}:</text>
    <text class="lab" x="218" y="448" text-anchor="middle">{a2b}</text>
    <line class="ln" x1="300" y1="234" x2="300" y2="326" marker-end="url(#ar)"/>
    <text class="lab" x="292" y="288" text-anchor="end">{w["a3_down"]}</text>
    <line class="ln" x1="370" y1="330" x2="370" y2="238" marker-end="url(#ar)"/>
    <text class="lab" x="378" y="280">{upa},</text>
    <text class="lab" x="378" y="296">{upb}</text>
    <line class="ln" x1="550" y1="192" x2="606" y2="192" marker-end="url(#ar)"/>
    <text class="lab" x="578" y="140" text-anchor="middle">{w["a4"]}</text>
    <line class="ln" x1="545" y1="234" x2="545" y2="476" marker-end="url(#ar)"/>
    <text class="lab" x="553" y="452">{w["a5"]}</text>
    <line class="ln dash" x1="400" y1="114" x2="400" y2="146" marker-end="url(#ar)"/>
    <path class="ln" d="M780,180 L826,72" marker-end="url(#ar)"/>
    <path class="ln" d="M780,192 L826,192" marker-end="url(#ar)"/>
    <path class="ln" d="M910,40 V18 H105 V156" marker-end="url(#ar)"/>
    <text class="lab" x="700" y="12" text-anchor="middle">{w["allow"]}</text>
    <path class="ln" d="M990,192 H1010 V362 H994" marker-end="url(#ar)"/>
    <text class="lab" x="1016" y="250" text-anchor="start" transform="rotate(90 1016 250)">a person decides</text>
    <path class="ln" d="M990,380 H1028 V560 H8 V192 H16" marker-end="url(#ar)"/>
    <text class="lab" x="518" y="582" text-anchor="middle">staff releases, refuses, or replies</text>
    <line class="ln" x1="695" y1="330" x2="695" y2="238" marker-end="url(#ar)"/>
    <text class="lab" x="701" y="292">its answer is checked</text>
    <line class="ln" x1="826" y1="362" x2="784" y2="362" marker-end="url(#ar)"/>
    <text class="lab" x="805" y="432" text-anchor="middle">asks</text>
    <path class="ln" d="M780,222 H800 V266 H870 V326" marker-end="url(#ar)"/>
    <text class="lab" x="878" y="292">the checked answer</text>
  </g>
{_circle(218, 212, 1)}{_circle(218, 342, 2)}{_circle(335, 312, 3)}{_circle(578, 214, 4)}{_circle(527, 440, 5)}
  <rect class="box reg" x="210" y="30" width="380" height="84" rx="8"/>
  <text class="t" x="400" y="56" text-anchor="middle">{W[25]}</text>
  <text class="s" x="400" y="78" text-anchor="middle">{W[26]}</text>
  <text class="s" x="400" y="96" text-anchor="middle">{W[27]}</text>

  <rect class="box" x="20" y="160" width="170" height="64" rx="8"/>
  <text class="t" x="105" y="188" text-anchor="middle">Customer</text>
  <text class="s" x="105" y="208" text-anchor="middle">chat page, AR or EN</text>

  <rect class="box coord" x="250" y="150" width="300" height="84" rx="8"/>
  <text class="t" x="400" y="186" text-anchor="middle">{w["coord"]}</text>
  <text class="s" x="400" y="208" text-anchor="middle">{w["coord_s"]}</text>

  <rect class="box gates" x="610" y="150" width="170" height="84" rx="8"/>
  <text class="t gates" x="695" y="180" text-anchor="middle">Gates</text>
  <text class="s" x="695" y="200" text-anchor="middle">plain code from UAE law</text>
  <text class="s" x="695" y="216" text-anchor="middle">no AI inside</text>

  <rect class="box allow" x="830" y="40" width="160" height="54" rx="8"/>
  <text class="t allow" x="910" y="73" text-anchor="middle">Allow</text>
  <rect class="box hold" x="830" y="150" width="160" height="84" rx="8"/>
  <text class="t hold" x="910" y="178" text-anchor="middle">{MAP_HOLD_OR_BLOCK}</text>
  <text class="s" x="910" y="200" text-anchor="middle">{hb_a};</text>
  <text class="s" x="910" y="218" text-anchor="middle">{hb_b}</text>

  <rect class="box" x="20" y="330" width="170" height="82" rx="8"/>
  <text class="t" x="105" y="358" text-anchor="middle">Knowledge base</text>
  <text class="s" x="105" y="378" text-anchor="middle">{clauses} clauses, {documents} documents</text>

  <rect class="box" x="250" y="330" width="170" height="82" rx="8"/>
  <text class="t" x="335" y="358" text-anchor="middle">Care AI</text>
  <text class="s" x="335" y="378" text-anchor="middle">suggests the next step</text>

  <rect class="box" x="610" y="330" width="170" height="82" rx="8"/>
  <text class="t" x="695" y="358" text-anchor="middle">Adviser AI</text>
  <text class="s" x="695" y="378" text-anchor="middle">reads the whole chat</text>
  <text class="s" x="695" y="396" text-anchor="middle">{W[24]}</text>

  <rect class="box" x="830" y="330" width="160" height="82" rx="8"/>
  <text class="t" x="910" y="358" text-anchor="middle">Staff page</text>
  <text class="s" x="910" y="378" text-anchor="middle">why it was held</text>

  <rect class="box log" x="20" y="480" width="970" height="54" rx="8"/>
  <text class="t" x="505" y="504" text-anchor="middle">Log</text>
  <text class="s" x="505" y="523" text-anchor="middle">every message, suggestion, verdict and staff decision, in order, sealed so any change shows. Anyone can replay it.</text>
</svg>'''


def map_drawing(documents: int, clauses: int) -> dict:
    """Drawing 2 (order 42c): the caption and today's lines 5, 6 and 8 from the 42b map source; the rest the order's."""
    src_text = source_path(MAP_SOURCE).read_text(encoding="utf-8")
    old_svg = src_text[src_text.index("<svg"):src_text.index("</svg>") + 6]
    caption = re.search(r"<!-- Caption -->\s*<p>(.+?)</p>", src_text).group(1)
    old = re.findall(r"<li>(.+?)</li>", src_text)
    _need(len(old) == 7, "the map source has seven lines")
    for words in ["Customer", "chat page, AR or EN", "Care AI", "suggests the next step", "Gates", "plain code from UAE law",
                  "no AI inside", "Allow", "Adviser AI", "reads the whole chat", "Staff page", "why it was held", "Log",
                  "a person decides", "staff releases, refuses, or replies", "its answer is checked",
                  "every message, suggestion, verdict and staff decision, in order, sealed so any change shows. Anyone "
                  "can replay it."]:
        _need(f">{words}<" in old_svg, f"the 42b map source still holds {words!r}")  # kept words are the source's
    lines = [MAP_LINES_42C[0], MAP_LINES_42C[1], MAP_LINES_42C[2], MAP_LINES_42C[3], MAP_LINE_4, old[4],
             MAP_LINES_42C[6], old[6]]  # final order 59, step 5: line 7 back in the list (order 49 had moved it out)
    _need(old[4].startswith("On the staff page") and old[6].startswith("The log keeps"), "today's lines 6 and 8")
    return {"kind": "map", "svg": map_svg(caption, clauses, documents), "caption": caption, "fold": MAP_FOLD,
            "lines": lines}


def fill_68(sections: list[dict]) -> None:
    """Order 68, fit check 5e: M4, M5 and L5's figures, read from the cells the Figures and Error scenarios short lines
    read (stopping points caught and total; random proposals tried and allowed; forbidden actions let through in both
    unseen sets; wrong stops in English and Arabic in the second unseen set)."""
    by = {s["id"]: s["blocks"] for s in sections}
    fig, err = _table(by["figures"])["rows"], _table(by["errors"])["rows"]
    _need(len(err) >= 2, "the Error scenarios table has the two unseen sets as its first rows")
    vals = {"caught": _num(r"^caught: (\d+)$", fig[0][0]), "points": _num(r"^stopping points: (\d+)$", fig[0][1]),
            "allowed": _num(r"^allowed (\d+),", fig[1][0]), "tried": _num(r"proposals tried (\d+)$", fig[1][1]),
            "b": str(sum(int(_num(r"^B (\d+)", err[r][c])) for r in (0, 1) for c in (3, 4))),
            "en": _num(r"\bW (\d+)", err[1][3]), "ar": _num(r"\bW (\d+)", err[1][4])}
    [t] = [b for b in by["gaps"] if b["t"] == "table" and b["columns"] == cols71("H3")]  # final order 71
    for row in t["rows"]:
        row[2], row[3] = row[2].format(**vals), row[3].format(**vals)
    _need(not any("{" in c or "}" in c for row in t["rows"] for c in row), "order 68: every figure filled")
    print(f"[68] figures: caught {vals['caught']} of {vals['points']}; tried {vals['tried']}, allowed {vals['allowed']}; "
          f"let through in both unseen sets {vals['b']}; second set wrong stops en {vals['en']}, ar {vals['ar']}",
          flush=True)


def quotes_68(data: dict) -> int:
    """Order 68, done means 3: each quote as it stands on the built page, found again in its text file."""
    [sec] = [s for s in data["sections"] if s["id"] == "gaps"]  # final order 71: the merged section, columns H3
    [t] = [b for b in sec["blocks"] if b["t"] == "table" and b["columns"] == cols71("H3")]
    found = 0
    for n, row in enumerate(t["rows"], 1):
        ok = fw_quote_found(n, row[1])
        found += ok
        print(f"[68 quote] Q{n} in {fw_text(FW_QUOTE[n])[1].name}: {'found' if ok else 'MISSING'}", flush=True)
    print(f"[68] quotes on the built page found in their text files: {found} of {len(t['rows'])}", flush=True)
    return found


def explain(sections: list[dict]) -> None:
    """Adds order 42b's short line, tiles, drawing and folds to each section; prints one line per section."""
    by = {s["id"]: s["blocks"] for s in sections}
    short, tiles = short_lines(by)
    ch = chunks()
    for s in sections:
        sid = s["id"]
        s["short"] = short[sid]
        s["lead"] = [0, 1] if sid == "limits" else []  # the heading "Arabic dialects" and its line become the short line
        s["tiles"] = tiles.get(sid, [])
        s["folds"] = folds(sid, s["blocks"], s["lead"])
        if sid == "standards":
            s["drawing"] = y3172_drawing(s["blocks"])
        elif sid == "agents":
            s["drawing"] = map_drawing(len({c["document_id"] for c in ch}), len(ch))
        else:
            s["drawing"] = None
        print(f"[42b] {s['menu']}: short line {len(s['short'])} characters, tiles {len(s['tiles'])}, "
              f"drawing {s['drawing']['kind'] if s['drawing'] else 'none'}, folds {len(s['folds'])}: "
              + "; ".join(f["name"] for f in s["folds"]), flush=True)


def prints_42c(sections: list[dict]) -> None:
    """Order 42c, step 6 check 2 and the ruling's checks: every tile, every foreign item, every link."""
    for s in sections:
        for tile in s["tiles"]:
            print(f"[42c tile] {s['menu']}: {tile[0]} | {tile[1]}", flush=True)
    rules = next(b for s in sections for b in s["blocks"] if b["t"] == "rules")
    for line in FOREIGN_PRINT:
        print(f"[42c foreign] {line}", flush=True)
    print(f"[42c] foreign rule rows linked from the 15 gaps: {len(rules['linked'])}: {', '.join(rules['linked'])}",
          flush=True)
    seen, none = set(), []
    for r in rules["rows"]:
        for i in r["uae"] + r["foreign"]:
            if not i["url"]:
                none.append(f"{r['gap']['id']}: {i['title']}")
            elif (i["title"], i["url"]) not in seen:
                seen.add((i["title"], i["url"]))
                print(f"[42c link] {i['title']} -> {i['url']}", flush=True)
    print(f"[42c] links: {len(seen)} distinct; with no target: {len(none)}" + (f": {'; '.join(none)}" if none else ""),
          flush=True)


# --- the page --------------------------------------------------------------------------------------------------------

def paths_named(blocks) -> list[str]:
    """Every repository path a section names: in its Source lines, its file cells and its backticks."""
    found = []
    for b in blocks:
        if b["t"] == "more":  # final order 71: the blocks behind a button
            found.extend(paths_named(b["blocks"]))
            continue
        texts = []
        if b["t"] == "src":
            found.extend(b["paths"])
        if b["t"] == "table":
            texts.extend(c for row in b["rows"] for c in row)
        if b["t"] in ("p", "h"):
            texts.append(b["text"])
        if b["t"] == "ul":
            texts.extend(b["items"])
        for t in texts:
            found.extend(m for m in re.findall(r"`([^`]+)`", t) if is_path(m))
            found.extend(m.split(":")[0] for m in re.findall(r"(?:docs|onyx|kb|runs|tests|scripts|eval)/[\w./-]+(?::\d+)?",
                                                             t))
    out = []
    for f in found:
        f = f.rstrip(".,")
        if f not in out:
            out.append(f)
    return out


def is_path(token: str) -> bool:
    return bool(re.match(r"^(docs|onyx|kb|runs|tests|scripts|eval)/", token)) or token in {"README.md", "CHANGELOG.md"}


def walk_71(blocks: list[dict]):
    """Every block, the ones behind a "more" button included."""
    for b in blocks:
        yield b
        if b["t"] == "more":
            yield from walk_71(b["blocks"])


def targets_71(sections: list[dict]) -> dict:
    """Step 4, item 2: "#fold:<section>:<fold name>" becomes the fold's own id; a name not found stops the build. Every
    other "#" target names a section or a row id. Returns the row ids: id to [section, fold]."""
    anchors, folds_of = {}, {}
    for s in sections:
        for n, f in enumerate(s["folds"]):
            folds_of[(s["id"], f["name"])] = f"fold-{s['id']}-{n}"
            for i in f["blocks"]:
                for b in walk_71([s["blocks"][i]]):
                    for rid in b.get("ids", []):
                        _need(rid not in anchors, f"order 71: row id {rid} is used once")
                        anchors[rid] = [s["id"], n]
    ids = {s["id"] for s in sections} | set(anchors) | set(folds_of.values())
    found = []

    def fix(url: str) -> str:
        if url.startswith("#fold:"):
            sid, name = url[len("#fold:"):].split(":", 1)
            if (sid, name) not in folds_of:
                raise Stop(f"order 71: no fold {name!r} in section {sid!r}")
            url = "#" + folds_of[(sid, name)]
        if url.startswith("#") and url[1:] not in ids:
            raise Stop(f"order 71: the target {url} is not on the page")
        found.append(url)
        return url

    for s in sections:
        for b in walk_71(s["blocks"]):
            if b["t"] == "link":
                b["href"] = fix(b["href"])
            for ls in (b.get("links") if isinstance(b.get("links"), list) else []):
                for row in ls["rows"]:
                    for part in row:
                        if isinstance(part, dict) and "url" in part and part["url"]:
                            part["url"] = fix(part["url"])
    print(f"[71 targets] {len(found)} links: " + ", ".join(sorted(set(u for u in found if not u.startswith("http")))),
          flush=True)
    return anchors


def build(out_dir: Path) -> dict:
    COPIES.clear()
    COPIES.extend(STATIC_COPIES)
    commit = git("rev-parse", "--short=7", "HEAD")
    date = git("log", "-1", "--format=%cs", "HEAD")
    sections = []
    missing_total = 0
    for i, fn in enumerate(SECTIONS):
        blocks = fn()
        sections.append({"id": IDS[i], "menu": MENU[i], "blocks": blocks})
        print(f"[section] {MENU[i]}: {len(blocks)} blocks", flush=True)
        for path in paths_named(blocks):
            exists = (REPO / path).exists()
            missing_total += not exists
            print(f"    {path}: {'exists' if exists else 'MISSING'}", flush=True)
    fill_68(sections)  # final order 68: M4, M5 and L5's figures
    explain(sections)  # orders 42b and 42c
    anchors = targets_71(sections)  # final order 71: #fold:... to the fold's id; every # target checked
    prints_42c(sections)
    misses = check_copies()
    print(f"[check] copied texts: {len(COPIES)}, not found: {len(misses)}", flush=True)
    for ref, line, text in misses:
        print(f"    NOT FOUND {source_path(ref)}:{line}: {text[:90]}", flush=True)
    print(f"[check] paths named: missing {missing_total}", flush=True)
    if misses:
        raise Stop(f"{len(misses)} copied text(s) not found word for word; first: {source_path(misses[0][0])}")
    if missing_total:
        raise Stop(f"{missing_total} path(s) named on the page do not exist")
    data = {"title": TITLE, "fixed": FIXED.format(date=date, commit=commit), "source": SOURCE,
            "menu_break_after": 5, "open_all": OPEN_ALL, "close_all": CLOSE_ALL, "sections": sections,
            "map_hint": MAP_HINT, "anchors": anchors, "see_code": SEE_CODE}  # final order 71: 9 sections, the break after 5
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    hits = [w for w in FORBIDDEN if re.search(rf"(?i)\b{re.escape(w)}\b", text)]  # whole words: "networks including"
    if hits:
        raise Stop(f"the page holds forbidden words: {hits}")
    if quotes_68(data) != 9:
        raise Stop("order 68: a quote on the page is not word for word in its text file")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "data.js").write_text("window.JUDGES = " + text + ";\n", encoding="utf-8", newline="\n")
    (out_dir / "index.html").write_text(INDEX, encoding="utf-8", newline="\n")
    (out_dir / "judges.css").write_text(CSS, encoding="utf-8", newline="\n")
    (out_dir / "judges.js").write_text(JS, encoding="utf-8", newline="\n")
    print(f"[done] wrote {out_dir} from commit {commit} ({date})", flush=True)
    return data


INDEX = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Evidence</title>
<link rel="stylesheet" href="judges.css">
<link rel="icon" type="image/svg+xml" href="/static/mizan-icon.svg">
</head>
<body>
<nav class="tabs" dir="ltr"><a class="tabs-name" href="/mizan">Mizan</a><a href="/customer">Customer</a><a href="/staff">Staff</a><a href="/adviser">Adviser desk</a><a href="/replay/">Test runs</a><a href="/judges/" aria-current="page">Evidence</a></nav>
<header class="banner"><h1 id="title"></h1><p id="fixed"></p></header>
<div class="layout">
<nav id="menu" aria-label="Sections"><ul id="items"></ul></nav>
<main id="pane" tabindex="-1"></main>
</div>
<script src="data.js"></script>
<script src="judges.js"></script>
</body>
</html>
"""

# Colours, fonts and sizes copied from onyx/pages/page.css (final orders 25b-2 and 38); fonts are the one copy in
# docs/site/fonts/. No new colour, font or logo.
CSS = """@font-face { font-family: "IBM Plex Sans"; src: url("../site/fonts/IBMPlexSans-Regular.woff2") format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "IBM Plex Sans"; src: url("../site/fonts/IBMPlexSans-SemiBold.woff2") format("woff2"); font-weight: 600; font-display: swap; }
@font-face { font-family: "IBM Plex Sans"; src: url("../site/fonts/IBMPlexSans-Bold.woff2") format("woff2"); font-weight: 700; font-display: swap; }
@font-face { font-family: "IBM Plex Mono"; src: url("../site/fonts/IBMPlexMono-Regular.woff2") format("woff2"); font-weight: 400; font-display: swap; }
:root { color-scheme: light; --navy: #172846; --gold: #f1a716; --bg: #f8f6f4; --panel: #ffffff; --ink: #151b24;
  --muted: #5d646f; --line: #dadee5; }
html { -webkit-text-size-adjust: 100%; font-size: 125%; height: 100%; }
body { margin: 0; height: 100%; display: flex; flex-direction: column; overflow: hidden; background: var(--bg);
  color: var(--ink); line-height: 1.55;
  font-family: "IBM Plex Sans", "Segoe UI", system-ui, -apple-system, Helvetica, Arial, sans-serif; }
code { font-family: "IBM Plex Mono", Consolas, "Courier New", monospace; font-size: 0.95em; overflow-wrap: anywhere; }
.banner { flex: none; background: var(--navy); color: #ffffff; padding: 0.6rem 1rem; border-bottom: 3px solid var(--gold); }
.banner h1 { color: #ffffff; font-size: 1.35rem; margin: 0; line-height: 1.3; }
.banner p { margin: 0.15rem 0 0; font-size: 0.8rem; overflow-wrap: anywhere; }
.layout { flex: 1; display: flex; min-height: 0; }
nav { flex: none; width: 15rem; overflow-y: auto; background: var(--panel); border-right: 1px solid var(--line); }
nav ul { list-style: none; margin: 0; padding: 0.5rem 0; }
nav li.break { border-top: 1px solid var(--line); margin: 0.4rem 0.8rem; height: 0; }
nav a { display: block; padding: 0.35rem 1rem; color: var(--navy); text-decoration: none; border-left: 4px solid transparent; }
nav a[aria-current="true"] { border-left-color: var(--gold); background: var(--bg); font-weight: 600; }
nav a:focus-visible, a:focus-visible { outline: 3px solid var(--navy); outline-offset: -3px; }
main { flex: 1; min-width: 0; overflow-y: auto; overflow-x: hidden; padding: 0.8rem 1.2rem 2rem; box-sizing: border-box; }
main:focus { outline: none; }
h2 { color: var(--navy); font-size: 1.1rem; margin: 0 0 0.6rem; line-height: 1.3; }
h3 { color: var(--navy); font-size: 1rem; margin: 1.2rem 0 0.4rem; line-height: 1.3; }
h3::first-letter { text-transform: uppercase; }
p, li { overflow-wrap: anywhere; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; background: var(--panel); margin: 0.4rem 0; }
th, td { border: 1px solid var(--line); padding: 0.3rem 0.45rem; text-align: left; vertical-align: top;
  overflow-wrap: anywhere; }
th { color: var(--navy); font-weight: 600; background: var(--bg); }
.src { font-size: 0.8rem; color: var(--muted); margin: 0.2rem 0 0.9rem; overflow-wrap: anywhere; }
a { color: var(--navy); }
/* Order 42b: the short line, the tiles, the drawings and the folds. Allow and hold are onyx/pages/page.css's colours. */
:root { --allow: #1a7f37; --hold: #914f2f; }
.short { font-size: 1.1rem; margin: 0 0 0.9rem; max-width: 62rem; }
.lead { color: var(--navy); font-size: 1rem; margin: 0 0 0.2rem; }
.tiles { display: flex; flex-wrap: wrap; gap: 0.8rem; margin: 0 0 1rem; padding: 0; list-style: none; }
.tile { background: var(--panel); border: 1px solid var(--line); border-top: 4px solid var(--navy); padding: 0.45rem 0.9rem 0.55rem;
  min-width: 8rem; }
.tile b { display: block; font-size: 2.1rem; font-weight: 700; color: var(--navy); line-height: 1.15; }
.tile span { display: block; font-size: 0.8rem; color: var(--muted); }
.caption { font-size: 0.8rem; color: var(--muted); margin: 0.3rem 0 0.9rem; }
.y3172 { display: flex; align-items: stretch; margin: 0.3rem 0 0; }
.node { flex: 1 1 0; min-width: 0; background: var(--panel); border: 2px solid var(--navy); border-radius: 6px;
  padding: 0.4rem 0.35rem; text-align: center; overflow-wrap: anywhere; }
.node.main { border-width: 5px; }
.node b { display: block; font-size: 1.25rem; color: var(--navy); line-height: 1.2; }
.node .nm { display: block; font-size: 0.75rem; color: var(--muted); }
.node .tx { display: block; font-size: 0.75rem; margin-top: 0.25rem; line-height: 1.35; }
.node.wide { margin-top: 0.5rem; }
.arrow { flex: none; align-self: center; color: var(--muted); padding: 0 0.15rem; font-size: 1.2rem; }
.map svg { display: block; width: 100%; height: auto; max-height: calc(100vh - 7rem); }
.map .box { fill: var(--panel); stroke: var(--ink); stroke-width: 1.5; }
.map .ln { fill: none; stroke: var(--muted); stroke-width: 1.6; }
.map text { font-family: "IBM Plex Sans", "Segoe UI", system-ui, -apple-system, Helvetica, Arial, sans-serif; }
.map .t { font-size: 18px; font-weight: 600; fill: var(--ink); }
.map .s, .map .lab { font-size: 13px; fill: var(--muted); }
.controls { display: flex; gap: 0.5rem; margin: 0.2rem 0 0.6rem; }
button.ctl { font: inherit; font-size: 0.8rem; padding: 0.2rem 0.75rem; border: 1px solid var(--navy); border-radius: 4px;
  background: var(--panel); color: var(--navy); cursor: pointer; }
.fold { border-top: 1px solid var(--line); }
.fold:last-child { border-bottom: 1px solid var(--line); }
.fold > h3 { margin: 0; }
.fold-btn { display: flex; width: 100%; align-items: baseline; gap: 0.5rem; text-align: left; font: inherit; font-weight: 600;
  color: var(--navy); background: none; border: 0; padding: 0.5rem 0.2rem; cursor: pointer; }
.fold-btn::before { content: "+"; flex: none; width: 1rem; font-family: "IBM Plex Mono", Consolas, monospace; }
.fold-btn[aria-expanded="true"]::before { content: "\\2212"; }
.fold-name { display: inline-block; }
.fold-name::first-letter { text-transform: uppercase; }
.fold-body { padding: 0 0 0.6rem 1.5rem; }
/* Final order 71: the "more" button, a fold's button one size smaller; the code button's lines */
.more-btn { font-size: 0.9rem; padding: 0.35rem 0.2rem; }
.more-body { padding: 0 0 0.4rem 1.2rem; }
button.code-btn { margin: 0.25rem 0.4rem 0.1rem 0; text-align: left; }
.code-box pre { font-family: "IBM Plex Mono", Consolas, "Courier New", monospace; font-size: 0.78rem; white-space: pre-wrap;
  overflow-wrap: anywhere; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; padding: 0.4rem;
  margin: 0.2rem 0 0.4rem; }
.code-path { margin: 0.3rem 0 0; }
button:focus-visible { outline: 3px solid var(--navy); outline-offset: 2px; }
/* Order 42c: the foreign rules table and the map's numbers */
table.rules th:nth-child(1) { width: 17%; } table.rules th:nth-child(2) { width: 33%; }
ul.cell { margin: 0; padding-left: 1rem; }
ul.cell li { margin: 0 0 0.35rem; }
.gapline { font-size: 0.85rem; color: var(--muted); }
.who { display: block; margin-top: 0.35rem; font-size: 0.85rem; color: var(--muted); }  /* final order 64 */
.tag { font-size: 0.8rem; color: var(--muted); }
/* Final order 68: a framework's words in double quotes, then a blank line, then our plain reading in its own block */
.quote { display: block; }
.plain { display: block; margin-top: 1.55em; }
.map .num { font-size: 13px; font-weight: 700; fill: #ffffff; }
/* Final order 44 v2: the bar of four tabs, the same rules as onyx/pages/page.css. */
.tabs { flex: none; display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 1.1rem; row-gap: 0;
  width: auto; overflow: visible; margin: 0; padding: 0.2rem 1rem; box-sizing: border-box; background: var(--panel);
  border: none; border-bottom: 1px solid var(--line); font-size: 0.9rem; line-height: 1.55; direction: ltr;
  text-align: left; }
.tabs .tabs-name { font-weight: 600; color: var(--navy); margin-inline-end: 0.3rem; }
.tabs a { display: inline-block; padding: 0.1rem 0; border: none; border-bottom: 3px solid transparent;
  background: none; color: var(--navy); text-decoration: none; font-weight: 400; }
.tabs a:hover { border-bottom-color: var(--line); }
.tabs a[aria-current="page"] { border-bottom-color: var(--gold); font-weight: 600; }
@media (max-width: 30rem) {  /* a phone: the bar takes two lines; less padding keeps the customer chat in the window */
  .tabs { padding: 0 0.75rem; column-gap: 0.9rem; align-items: stretch; }
  .tabs a { padding: 0; display: inline-flex; align-items: center; min-height: 40px; box-sizing: border-box; }
}
.tabs a:focus-visible { outline: 3px solid var(--navy); outline-offset: 2px; }
/* Final order 58: no style is written on an element (the server's content security header refuses those), so the
   map's shapes take classes with the values they had; the lead line and the figures read from the back of a room;
   under 48rem the side menu is one row across the top. */
.drawing { margin: 0; }
.lead { font-weight: 600; }
.map .arrows { color: var(--muted); }
.map .head { fill: var(--ink); }
.map .dot { fill: var(--navy); }
.map .box.coord { stroke: var(--ink); stroke-width: 3; }
.map .box.gates { stroke: var(--navy); stroke-width: 3; }
.map .box.allow { stroke: var(--allow); stroke-width: 2.5; }
.map .box.hold { stroke: var(--hold); stroke-width: 2.5; }
.map .box.log { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 6 4; }
.map .box.reg { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 6 4; }
.map .ln.dash { stroke-dasharray: 5 4; }
.map .t.gates { fill: var(--navy); }
.map .t.allow { fill: var(--allow); }
.map .t.hold { fill: var(--hold); }
h2 { font-size: 1.3rem; }
.short { font-size: 1.45rem; font-weight: 600; color: var(--navy); line-height: 1.4; max-width: 70rem; }
.short b { font-weight: 700; }
.tile { min-width: 11rem; }
.tile b { font-size: 3.2rem; }
.tile span { font-size: 1rem; color: var(--ink); }
.node b { font-size: 1.5rem; }
.node .nm, .node .tx { font-size: 0.85rem; }
@media (max-width: 48rem) {  /* a phone: the sections are one row at the top that scrolls sideways; the text takes the width */
  .layout { flex-direction: column; }
  #menu { width: auto; overflow-x: auto; overflow-y: hidden; border-right: 0; border-bottom: 1px solid var(--line); }
  #menu ul { display: flex; padding: 0; white-space: nowrap; }
  #menu li.break { border-top: 0; border-left: 1px solid var(--line); margin: 0.4rem 0.2rem; height: auto; }
  main { padding: 0.8rem 0.8rem 2rem; }
}
/* Final order 59, step 6: on a phone the row of seven Y.3172 boxes is not squeezed; each box keeps 7rem and the row
   scrolls sideways inside its own frame, so the page itself does not. */
@media (max-width: 48rem) {
  .y3172 { overflow-x: auto; padding-bottom: 0.3rem; }
  .y3172 .node { flex: 0 0 7rem; min-width: 7rem; }
}
/* Final order 65: a phone (max-width 30rem). Text is 17 px, not the room's 20 px. A table of three columns or more
   becomes one bordered block per row, each cell on its own line under its column's name (the head row is out of sight,
   still read by a screen reader); no word breaks in the middle. The map is drawn 900 px wide in a box that slides
   sideways, with one line above it. No new colour or font. */
.map-hint { display: none; }
@media (max-width: 30rem) {
  html { font-size: 106.25%; }
  table.cols, table.cols tbody, table.cols tr, table.cols td { display: block; width: auto; }
  table.cols { border: 0; background: none; }
  table.cols thead { position: absolute; width: 1px; height: 1px; margin: 0; overflow: hidden; clip-path: inset(50%);
    white-space: nowrap; }
  table.cols tr { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 0.35rem 0.6rem;
    margin: 0 0 0.6rem; }
  table.cols td { border: 0; padding: 0.2rem 0; overflow-wrap: break-word; }
  table.cols td::before { content: attr(data-col); display: block; font-size: 0.8rem; color: var(--muted); }
  .map-hint { display: block; font-size: 0.8rem; color: var(--muted); margin: 0 0 0.3rem; }
  .fold-btn, button.ctl { min-height: 40px; }  /* every button at least 40 px tall to the finger */
  .map-frame { overflow-x: auto; }
  .map .map-frame svg { width: 900px; max-width: none; max-height: none; }
}
"""

JS = """(function () {
  "use strict";
  var data = window.JUDGES;
  var items = document.getElementById("items");
  var pane = document.getElementById("pane");
  document.getElementById("title").textContent = data.title;
  document.getElementById("fixed").textContent = data.fixed;

  function inline(parent, text) {
    // backticks show code; everything else is plain text
    String(text).split(/(`[^`]+`)/).forEach(function (part) {
      if (/^`[^`]+`$/.test(part)) {
        var c = document.createElement("code");
        c.textContent = part.slice(1, -1);
        parent.appendChild(c);
      } else if (part) {
        parent.appendChild(document.createTextNode(part));
      }
    });
  }
  function el(tag, text) { var e = document.createElement(tag); if (text !== undefined) inline(e, text); return e; }

  function block(parent, b) {
    if (b.t === "h") parent.appendChild(el("h3", b.text));
    else if (b.t === "h2") parent.appendChild(el("h3", b.text));
    else if (b.t === "p") parent.appendChild(el("p", b.text));
    else if (b.t === "ul") { var u = el("ul"); b.items.forEach(function (i) { u.appendChild(el("li", i)); }); parent.appendChild(u); }
    else if (b.t === "rules") rules(parent, b);
    else if (b.t === "link") { var p = el("p"); link(p, b.text, b.href); parent.appendChild(p); }  // final order 71
    else if (b.t === "more") more(parent, b);
    else if (b.t === "src") {
      var s = el("p"); s.className = "src"; s.appendChild(document.createTextNode(data.source + " "));
      b.paths.forEach(function (path, i) { if (i) s.appendChild(document.createTextNode(", ")); inline(s, "`" + path + "`"); });
      if (b.design) s.appendChild(document.createTextNode((b.paths.length ? ", " : "") + b.design));
      if (b.team) s.appendChild(document.createTextNode((b.paths.length ? ". " : "") + b.team));
      if (b.run) s.appendChild(document.createTextNode(" " + b.run));
      parent.appendChild(s);
    } else if (b.t === "table") {
      var t = el("table");
      if (b.columns.length >= 3) t.className = "cols";  // final order 65: one block per row on a phone
      if (b.columns.length) {
        var hr = el("tr"); b.columns.forEach(function (c) { hr.appendChild(el("th", c)); });
        var th = el("thead"); th.appendChild(hr); t.appendChild(th);
      }
      var tb = el("tbody");
      var ls = !b.links ? [] : (Array.isArray(b.links) ? b.links : [b.links]);  // final order 71: links in any column
      b.rows.forEach(function (row, ri) {
        var tr = el("tr");
        if (b.ids) tr.id = b.ids[ri];  // final order 71: a row a link can land on
        row.forEach(function (c, ci) {
          var lk = null;
          ls.forEach(function (x) { if (x.col === ci) lk = x; });
          if (lk) {  // final order 49: a document name is a link, the rest plain text; order 71: code buttons too
            var td = el("td");
            if (lk === b.links) b.links.rows[ri].forEach(function (part) { if (typeof part === "string") inline(td, part); else link(td, part.text, part.url); });
            else parts(td, lk.rows[ri]);
            tr.appendChild(td);
          } else if (b.notes && ci === b.notes.col && b.notes.rows[ri]) {  // final order 64: who ITU's report names
            var tn = el("td", c); var who = el("span", b.notes.rows[ri]); who.className = "who"; tn.appendChild(who);
            tr.appendChild(tn);
          } else if (b.quotes && ci === b.quotes.col) {  // final order 68: the quote, a gap, then our plain reading
            var tq = el("td"); var q = el("span", '"' + c + '"'); q.className = "quote"; tq.appendChild(q);
            var x = el("span", b.quotes.rows[ri]); x.className = "plain"; tq.appendChild(x);
            tr.appendChild(tq);
          } else tr.appendChild(el("td", c));
          if (b.columns.length) tr.lastChild.setAttribute("data-col", b.columns[ci]);  // final order 65
        });
        tb.appendChild(tr);
      });
      t.appendChild(tb); parent.appendChild(t);
    }
  }

  // order 42c: the foreign rules table; a link opens in a new tab; a cell of more than six lines shows six and a button
  function link(parent, text, url) {
    if (!url) { parent.appendChild(el("span", text)); return; }
    var a = el("a", text); a.href = url;
    if (url.charAt(0) === "#") {  // final order 71: a place on this page: its section, its fold opened, scrolled to
      a.addEventListener("click", function (e) {
        e.preventDefault();
        if (location.hash === url) show(); else location.hash = url;
      });
    } else { a.target = "_blank"; a.rel = "noopener noreferrer"; }
    parent.appendChild(a);
  }
  // final order 71: a cell's parts: words, "\\n" a new line, {text, url} a link, {code} a button that shows code lines
  function parts(td, list) {
    list.forEach(function (part) {
      if (part === "\\n") td.appendChild(el("br"));
      else if (typeof part === "string") inline(td, part);
      else if (part.code) code(td, part.code);
      else link(td, part.text, part.url);
    });
  }
  var boxes = 0;
  function code(td, c) {
    var id = "code-" + (++boxes);
    var b = el("button", data.see_code + " " + c.path); b.type = "button"; b.className = "ctl code-btn";
    b.setAttribute("aria-expanded", "false"); b.setAttribute("aria-controls", id);
    var box = el("div"); box.className = "code-box"; box.id = id; box.hidden = true;
    var cap = el("p"); cap.className = "code-path"; inline(cap, "`" + c.path + (c.line ? ":" + c.line : "") + "`");
    box.appendChild(cap);
    var pre = el("pre");
    pre.textContent = c.lines.map(function (l) { return String(l[0]) + "  " + l[1]; }).join("\\n");
    box.appendChild(pre);
    b.addEventListener("click", function () { set(b, b.getAttribute("aria-expanded") !== "true"); });
    td.appendChild(b); td.appendChild(box);
  }
  // final order 71: one button with the label; a click shows the blocks under it
  function more(parent, b) {
    var id = "more-" + (++boxes);
    var btn = el("button"); btn.type = "button"; btn.className = "fold-btn more-btn";
    btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-controls", id);
    var n = el("span", b.label); n.className = "fold-name"; btn.appendChild(n);
    var body = el("div"); body.className = "more-body"; body.id = id; body.hidden = true;
    b.blocks.forEach(function (x) { block(body, x); });
    btn.addEventListener("click", function () { set(btn, btn.getAttribute("aria-expanded") !== "true"); });
    parent.appendChild(btn); parent.appendChild(body);
  }
  function lines(td, items, fill, word) {
    if (!items.length) { td.appendChild(document.createTextNode("none")); return; }
    var u = el("ul"); u.className = "cell";
    items.forEach(function (it, i) { var li = el("li"); fill(li, it); if (i >= 6) li.hidden = true; u.appendChild(li); });
    td.appendChild(u);
    if (items.length > 6) {
      var more = el("button", word + " " + items.length); more.type = "button"; more.className = "ctl";
      more.addEventListener("click", function () {
        u.querySelectorAll("li").forEach(function (li) { li.hidden = false; }); more.remove();
      });
      td.appendChild(more);
    }
  }
  function rules(parent, b) {
    var t = el("table"); t.className = "rules cols";  // final order 65: one block per row on a phone
    var hr = el("tr"); b.columns.forEach(function (c) { hr.appendChild(el("th", c)); });
    var th = el("thead"); th.appendChild(hr); t.appendChild(th);
    var tb = el("tbody");
    b.rows.forEach(function (r) {
      var tr = el("tr");
      var g = el("td"); g.appendChild(el("b", r.gap.id)); var gl = el("div", r.gap.line); gl.className = "gapline"; g.appendChild(gl);
      tr.appendChild(g);
      var u = el("td");
      lines(u, r.uae, function (li, d) { link(li, d.title, d.url); li.appendChild(document.createTextNode(": " + d.clauses.join(", "))); }, b.show_all);
      tr.appendChild(u);
      var f = el("td");
      lines(f, r.foreign, function (li, it) {
        li.appendChild(el("b", it.who)); li.appendChild(document.createTextNode(" "));
        link(li, it.title, it.url);
        if (it.note) li.appendChild(document.createTextNode(", " + it.note));
        li.appendChild(document.createTextNode(": " + it.clauses.join(", ") + (it.status ? " (" + it.status + ")" : "") + ". "));
        var tag = el("span", it.tag); tag.className = "tag"; li.appendChild(tag);
        if (it.end) li.appendChild(document.createTextNode(". " + it.end + "."));
      }, b.show_all);
      tr.appendChild(f);
      [g, u, f].forEach(function (td, ci) { td.setAttribute("data-col", b.columns[ci]); });  // final order 65
      tb.appendChild(tr);
    });
    t.appendChild(tb); parent.appendChild(t);
  }

  // order 42b: a fold is a heading button and the blocks under it; every fold starts closed
  function fold(parent, id, name, fill) {
    var box = el("div"); box.className = "fold";
    var h = el("h3"); var btn = el("button"); btn.type = "button"; btn.className = "fold-btn";
    btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-controls", id);
    var n = el("span", name); n.className = "fold-name"; btn.appendChild(n); h.appendChild(btn); box.appendChild(h);
    var body = el("div"); body.className = "fold-body"; body.id = id; body.hidden = true; fill(body); box.appendChild(body);
    btn.addEventListener("click", function () { set(btn, btn.getAttribute("aria-expanded") !== "true"); });
    parent.appendChild(box);
  }
  function set(btn, open) {
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    document.getElementById(btn.getAttribute("aria-controls")).hidden = !open;
  }

  function node(n, extra) {
    var d = el("div"); d.className = "node" + (extra || "");
    d.appendChild(el("b", n.code));
    if (n.name) { var nm = el("span", n.name); nm.className = "nm"; d.appendChild(nm); }
    var tx = el("span", n.text); tx.className = "tx"; d.appendChild(tx);
    return d;
  }

  function drawing(section) {
    var dr = section.drawing;
    if (!dr) return;
    if (dr.kind === "y3172") {
      var fig = el("figure"); fig.className = "drawing";
      var row = el("div"); row.className = "y3172";
      dr.nodes.forEach(function (n, i) {
        if (i) { var a = el("span", "\\u2192"); a.className = "arrow"; a.setAttribute("aria-hidden", "true"); row.appendChild(a); }
        row.appendChild(node(n, n.code === dr.main ? " main" : ""));
      });
      fig.appendChild(row); fig.appendChild(node(dr.wide, " wide"));
      var cap = el("figcaption", dr.caption); cap.className = "caption"; fig.appendChild(cap);
      pane.appendChild(fig);
    } else if (dr.kind === "map") {
      var m = el("figure"); m.className = "drawing map";
      var hint = el("p", data.map_hint); hint.className = "map-hint"; m.appendChild(hint);  // final order 65: a phone
      var frame = el("div"); frame.className = "map-frame"; m.appendChild(frame);
      frame.innerHTML = dr.svg; // made by the build from the map source file; no outside input
      var c = el("figcaption", dr.caption); c.className = "caption"; m.appendChild(c);
      pane.appendChild(m);
    }
  }

  // order 58: every run of digits in the short line, with its "%" when it has one, is bold; no word or figure changes
  function numbers(p) {
    Array.prototype.slice.call(p.childNodes).forEach(function (n) {
      if (n.nodeType !== 3) return;
      var parts = n.data.split(/(\\d+%?)/);
      if (parts.length < 2) return;
      var f = document.createDocumentFragment();
      parts.forEach(function (part, i) {
        if (part) f.appendChild(i % 2 ? el("b", part) : document.createTextNode(part));
      });
      p.replaceChild(f, n);
    });
  }

  function render(section) {
    pane.textContent = "";
    boxes = 0;
    pane.appendChild(el("h2", section.menu));
    section.lead.forEach(function (i) {
      var b = section.blocks[i];
      if (b.t === "h" || b.t === "h2") { var l = el("p", b.text); l.className = "lead"; pane.appendChild(l); }
    });
    var sh = el("p", section.short); sh.className = "short"; numbers(sh); pane.appendChild(sh);
    if (section.tiles.length) {
      var tl = el("ul"); tl.className = "tiles";
      section.tiles.forEach(function (t) {
        var li = el("li"); li.className = "tile"; li.appendChild(el("b", t[0])); li.appendChild(el("span", t[1])); tl.appendChild(li);
      });
      pane.appendChild(tl);
    }
    drawing(section);
    var ctl = el("div"); ctl.className = "controls";
    [[data.open_all, true], [data.close_all, false]].forEach(function (pair) {
      var b = el("button", pair[0]); b.type = "button"; b.className = "ctl";
      b.addEventListener("click", function () { pane.querySelectorAll(".fold-btn").forEach(function (f) { set(f, pair[1]); }); });
      ctl.appendChild(b);
    });
    pane.appendChild(ctl);
    var dr = section.drawing;  // order 58: the buttons sit above the first fold, so above the map's fold too
    if (dr && dr.kind === "map") {
      fold(pane, "fold-" + section.id + "-map", dr.fold, function (body) {
        var ol = el("ol"); dr.lines.forEach(function (l) { ol.appendChild(el("li", l)); }); body.appendChild(ol);
      });
    }
    section.folds.forEach(function (f, n) {
      fold(pane, "fold-" + section.id + "-" + n, f.name, function (body) {
        f.blocks.forEach(function (i) { if (i !== f.heading) block(body, section.blocks[i]); });
      });
    });
    pane.scrollTop = 0;
  }

  var links = [];
  data.sections.forEach(function (s, i) {
    var li = el("li"); var a = el("a", s.menu); a.href = "#" + s.id; a.dataset.id = s.id;
    li.appendChild(a); items.appendChild(li); links.push(a);
    if (i + 1 === data.menu_break_after) { var br = el("li"); br.className = "break"; br.setAttribute("aria-hidden", "true"); items.appendChild(br); }
  });

  function show() {
    var id = location.hash.slice(1);
    var index = 0, at = null, m;
    try { id = decodeURIComponent(id); } catch (e) { id = ""; }
    // final order 71: a row id (#gap-1) or a fold (#fold-errors-1) opens its section, opens the fold, scrolls to it
    m = /^fold-(.+)-(\\d+)$/.exec(id);
    if (Object.prototype.hasOwnProperty.call(data.anchors, id)) at = data.anchors[id];
    else if (m) at = [m[1], parseInt(m[2], 10)];
    data.sections.forEach(function (s, i) { if (s.id === id || (at && s.id === at[0])) index = i; });
    links.forEach(function (a, i) { a.setAttribute("aria-current", i === index ? "true" : "false"); });
    render(data.sections[index]);
    if (!at) return;
    var body = document.getElementById("fold-" + at[0] + "-" + at[1]);
    if (!body || !pane.contains(body)) return;
    set(body.parentNode.querySelector(".fold-btn"), true);
    var target = document.getElementById(id);
    if (target) target.scrollIntoView();
  }
  window.addEventListener("hashchange", show);
  document.addEventListener("keydown", function (e) {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    if (document.activeElement === pane) return; // the pane scrolls with the arrows when it has the focus
    var id = location.hash.slice(1), index = 0;
    data.sections.forEach(function (s, i) { if (s.id === id) index = i; });
    index = Math.max(0, Math.min(data.sections.length - 1, index + (e.key === "ArrowDown" ? 1 : -1)));
    location.hash = data.sections[index].id;
    links[index].focus();
    e.preventDefault();
  });
  show();
})();
"""


STATIC_COPIES = list(COPIES)  # copies made when the module loads (order 42c's fixed words); kept for every build


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(REPO / "docs" / "judges"))
    args = ap.parse_args()
    try:
        build(Path(args.out))
    except Stop as exc:
        print(f"STOP: {exc}", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
