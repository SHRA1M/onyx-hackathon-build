"""Final order 56: the customer page's six cards, each a name and a short list of labelled facts. Mock only: no model,
no server run, no spend. Each test prints one line. SYNTHETIC operator, subscribers and numbers."""

from __future__ import annotations

import json
import re
from pathlib import Path

from onyx import server
from test_four_tabs_44 import ABOVE, BELOW, CARDS  # the order's table, kept once

REPO = Path(__file__).resolve().parent.parent
TEXT = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))
PAGE_FILES = sorted([*(REPO / "onyx" / "pages").glob("*.*"), *(REPO / "docs" / "judges").glob("*.*")])
ORDER_CARDS = {  # the order's table, as it stands in final-order-56 step 3: account, name, labels in order
    "S1": ("Salem", ["PLAN", "EXTRAS"]),
    "S2": ("Maryam", ["PLAN", "OCTOBER BILL", "THAT SUBSCRIPTION", "LANGUAGE"]),
    "S3": ("Hind", ["PLAN", "MARKETING MESSAGES", "MARKETING CALLS", "SHARING HER DATA WITH OTHER COMPANIES", "LANGUAGE"]),
    "S4": ("Khalid", ["PLAN", "MOBILE BILL", "PAYMENT WARNING", "PAYMENT REPORTED"]),
    "S5": ("Noura", ["PLAN", "SERVICE", "COMPLAINT", "REGULATOR", "PHONE", "LANGUAGE AND SIGN-IN"]),
    "D1": ("Rashid", ["PLAN", "EXTRAS"]),
}


def test_1_each_card_label_and_value_equals_the_order():
    assert TEXT["cards_above"]["en"] == ABOVE and TEXT["cards_below"]["en"] == BELOW
    assert TEXT["chat_whose_suffix"] == {"en": "made-up customer"} and TEXT["card_account"] == {"en": "Account"}
    facts = 0
    for sid, (name, labels) in ORDER_CARDS.items():
        key = "card_" + sid.lower()
        assert TEXT[key + "_name"] == {"en": name}, sid
        got = []
        i = 1
        while f"{key}_label_{i}" in TEXT:
            assert set(TEXT[f"{key}_label_{i}"]) == {"en"} and set(TEXT[f"{key}_value_{i}"]) == {"en"}
            got.append((TEXT[f"{key}_label_{i}"]["en"], TEXT[f"{key}_value_{i}"]["en"]))
            i += 1
        assert f"{key}_value_{i}" not in TEXT, sid
        assert got == CARDS[sid][1] and [label for label, _ in got] == labels and CARDS[sid][0] == name, sid
        facts += len(got)
    js = (server.PAGES / "chat.js").read_text(encoding="utf-8")
    assert 'key + "_label_" + i' in js and 'key + "_value_" + i' in js  # the page builds each card from these keys
    print(f"\n6 cards, {facts} facts: every name, label and value equals order 56's table")


def test_2_demo_subscriber_d1_is_in_no_page_file_and_no_page_text():
    hits = [p.name for p in PAGE_FILES if "Demo subscriber" in p.read_text(encoding="utf-8", errors="replace")]
    texts = [k for k, v in TEXT.items() if any("Demo subscriber" in s for s in v.values())]
    assert not hits and not texts, (hits, texts)
    print(f"\n'Demo subscriber D1': in none of {len(PAGE_FILES)} page files and none of {len(TEXT)} page text keys")


def test_3_no_key_of_the_removed_card_sentences():
    removed = [k for k in TEXT if re.fullmatch(r"card_(s[1-5]|d1)_\d+", k)]
    assert not removed, removed
    js = (server.PAGES / "chat.js").read_text(encoding="utf-8")
    assert "card-line" not in js and 'key + "_" + i' not in js
    print(f"\nno card_<account>_<n> sentence key left in page_text.json ({len(TEXT)} keys); chat.js reads none")
