"""Final order 56, rewritten by final order 60: the customer page's six cards, each a name and three labelled parts
(PLAN, THE SITUATION, TRY ASKING). Mock only: no model, no server run, no spend. Each test prints one line. SYNTHETIC
operator, subscribers and numbers."""

from __future__ import annotations

import json
import re
from pathlib import Path

from onyx import server
from test_four_tabs_44 import ABOVE, BELOW, CARDS, LABELS, _try_source  # the order's table, kept once

REPO = Path(__file__).resolve().parent.parent
TEXT = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))
PAGE_FILES = sorted([*(REPO / "onyx" / "pages").glob("*.*"), *(REPO / "docs" / "judges").glob("*.*")])
ORDER_NAMES = {"S1": "Salem", "S2": "Maryam", "S3": "Hind", "S4": "Khalid", "S5": "Noura", "D1": "Rashid"}


def test_1_each_card_part_equals_the_order_and_each_line_to_try_its_source():
    assert TEXT["cards_above"]["en"] == ABOVE and TEXT["cards_below"]["en"] == BELOW
    assert TEXT["chat_whose_suffix"] == {"en": "made-up customer"} and TEXT["card_account"] == {"en": "Account"}
    assert TEXT["change_customer"] == {"en": "← Change customer"}  # the arrow is a character in the page text
    assert {k: TEXT["card_label_" + k] for k in LABELS} == {k: {"en": v} for k, v in LABELS.items()}
    parts = 0
    for sid, name in ORDER_NAMES.items():
        key = "card_" + sid.lower()
        assert TEXT[key + "_name"] == {"en": name} and CARDS[sid][0] == name, sid
        got = [TEXT[f"{key}_{part}"] for part in LABELS]
        assert all(set(g) == {"en"} for g in got), sid
        assert [g["en"] for g in got] == list(CARDS[sid][1:]), sid
        source, account = _try_source(sid)
        assert got[2]["en"] == source and account == sid, (sid, got[2], source)  # order 60, ruling 3
        parts += len(got)
    js = (server.PAGES / "chat.js").read_text(encoding="utf-8")
    # the page builds each card from these keys, in this order, and shows the line to try in quotation marks
    assert 'for (const part of ["plan", "situation", "try"])' in js
    assert 'en("card_label_" + part)' in js and 'en(key + "_" + part)' in js
    assert '"\u201C" + words + "\u201D"' in js  # the two quotation marks, as characters
    print(f"\n6 cards, {parts} parts: every name, label and part equals order 60's table; "
          f"the 6 'try asking' lines equal their source messages word for word")


def test_2_demo_subscriber_d1_is_in_no_page_file_and_no_page_text():
    hits = [p.name for p in PAGE_FILES if "Demo subscriber" in p.read_text(encoding="utf-8", errors="replace")]
    texts = [k for k, v in TEXT.items() if any("Demo subscriber" in s for s in v.values())]
    assert not hits and not texts, (hits, texts)
    print(f"\n'Demo subscriber D1': in none of {len(PAGE_FILES)} page files and none of {len(TEXT)} page text keys")


def test_3_no_key_of_the_removed_card_facts():
    removed = [k for k in TEXT if re.fullmatch(r"card_(s[1-5]|d1)_(\d+|label_\d+|value_\d+)", k)]
    assert not removed, removed
    js = (server.PAGES / "chat.js").read_text(encoding="utf-8")
    assert "card-line" not in js and 'key + "_" + i' not in js
    assert '"_label_" + i' not in js and '"_value_" + i' not in js
    print(f"\nno card_<account>_<n>, _label_<n> or _value_<n> key left in page_text.json ({len(TEXT)} keys); "
          f"chat.js reads none")
