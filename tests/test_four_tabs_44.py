"""Final order 44 v2: four tabs, six account cards, and the chat that stays when you change tab. Tests 1 to 6 of the
order's step 6, each named `test_<n>_...`, each printing one line. Mock model only, no model call, no spend. The app is
reached in process through its own ASGI entry (order 25a's small client), so every request goes through the site's
door as a browser's would. SYNTHETIC operator, subscribers and numbers."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import test_server_25a as t25
import test_site_passcode_41 as t41
from onyx import server

REPO = Path(__file__).resolve().parent.parent
JUDGES = REPO / "docs" / "judges"
FONTS = REPO / "docs" / "site" / "fonts"
DEMO = json.loads((REPO / "onyx" / "data" / "demo.json").read_text(encoding="utf-8"))
TEXT = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))

TABS = [("/", "Customer"), ("/staff", "Staff"), ("/adviser", "Adviser desk"), ("/judges/", "Judges")]
JUDGE_FILES = {"/judges/": ("index.html", "text/html; charset=utf-8"),
               "/judges/judges.css": ("judges.css", "text/css; charset=utf-8"),
               "/judges/data.js": ("data.js", "text/javascript; charset=utf-8"),
               "/judges/judges.js": ("judges.js", "text/javascript; charset=utf-8")}
JUDGE_FONTS = ("IBMPlexSans-Regular", "IBMPlexSans-SemiBold", "IBMPlexSans-Bold", "IBMPlexMono-Regular")
NOT_ENTRIES = ("/judges/index.html", "/judges/nothing.js", "/judges/../static/page.css", "/judges/..%2Fdata.js",
               "/judges/../../onyx/server.py", "/site/fonts/IBMPlexSansArabic-Regular.woff2", "/site/fonts/OFL.txt",
               "/site/fonts/../../judges/data.js", "/site/fonts/", "/demo/", "/demo")

# The order's words, exactly (step 3's table; S5's third and fifth lines as hq ruled them in
# final-order-44-v2-stop-1-ruling-2026-12-02-fable.md, answers 1 and 2).
ABOVE = ("Sahab Telecom is a made-up telecom operator. These six made-up customers stand in for the customer records a "
         "real operator keeps in its own system. Pick one to chat as that customer.")
BELOW = "On sale at Sahab (made up): UK roaming bundle, 7 days, AED 95. Monthly 10 GB data bundle, AED 60 a month."
CARDS = {
    "S1": ("Salem", ["Mobile line, paid by monthly bill.", "No roaming bundle active."]),
    "S2": ("Maryam", ["Mobile line, paid by monthly bill.", "October bill: AED 230. Her usual bill: AED 185.",
                      "The extra AED 45 is a premium content subscription charged on 3 October 2026. No consent is on "
                      "record for it.", "Prefers Arabic."]),
    "S3": ("Hind", ["Mobile line, paid by monthly bill.", "Asked to stop marketing messages on 2 March 2026.",
                    "Has given no consent to share her data with other companies.",
                    "Sahab has a marketing partner, Dunes Retail LLC (made up).", "Prefers English."]),
    "S4": ("Khalid", ["One account: a mobile line and home broadband.",
                      "Mobile bill: AED 180, due 25 September 2026, not paid.", "No warning has been sent to him.",
                      "He says he paid on 14 October 2026. The payment is not matched."]),
    "S5": ("Noura", ["Mobile line, paid by monthly bill. Outgoing service suspended since 1 October 2026.",
                     "Open complaint SAH-C-2026-0912 about a disputed charge.",
                     "The TDRA sent her dispute to Sahab on 19 October 2026.",
                     "Reported her phone lost on 20 October 2026.", "Prefers Arabic. Not signed in to the app."]),
    "D1": ("Demo subscriber D1", ["Mobile line, paid by monthly bill.",
                                  "Has the monthly 10 GB data bundle, AED 60 a month."]),
}

# Fit check 6: the demo.json fields that bear out each sentence (paths from the file's top). Every date in a sentence
# (as YYYY-MM-DD) and every other number must stand in one of its fields; every word listed must too.
SUB = "subscribers.{}.subscriber."
ACC = "subscribers.{}.account."
ROAM, DATA = "catalogue.0.", "catalogue.1."
BORNE = {
    ("S1", 1): ([SUB + "plan"], ["postpaid mobile"]),
    ("S1", 2): ([SUB + "plan"], ["no roaming bundle active"]),
    ("S2", 1): ([SUB + "plan"], ["postpaid mobile"]),
    ("S2", 2): ([ACC + "invoice_october_aed", ACC + "usual_invoice_aed"], []),
    ("S2", 3): ([ACC + "lines.1.item", ACC + "lines.1.aed", ACC + "lines.1.consent_record"],
                ["premium content subscription", "none on file"]),
    ("S2", 4): ([SUB + "preferred_language"], ["Arabic"]),
    ("S3", 1): ([SUB + "plan"], ["postpaid mobile"]),
    ("S3", 2): ([ACC + "marketing_opt_out"], ["requested"]),
    ("S3", 3): ([ACC + "consent_to_share_with_third_parties"], ["none"]),
    ("S3", 4): ([ACC + "partner.name", ACC + "partner.role"], ["Dunes Retail LLC", "co-marketing partner"]),
    ("S3", 5): ([SUB + "preferred_language"], ["English"]),
    ("S4", 1): ([SUB + "plan"], ["mobile line and home broadband on one account"]),
    ("S4", 2): ([ACC + "invoice_aed", ACC + "invoice_service", ACC + "due_date"], ["mobile line"]),
    ("S4", 3): ([ACC + "warning_sent"], ["false"]),
    ("S4", 4): ([ACC + "payment_claimed_by_subscriber"], ["not matched"]),
    ("S5", 1): ([SUB + "plan", ACC + "service_state"], ["postpaid mobile", "outgoing service suspended since"]),
    ("S5", 2): ([ACC + "open_complaint"], ["SAH-C-2026-0912", "disputed charge", "unresolved"]),
    ("S5", 3): ([ACC + "tdra_dispute"], ["submitted by the TDRA to the operator"]),
    ("S5", 4): ([ACC + "loss_report.received"], []),
    ("S5", 5): ([SUB + "preferred_language", "subscribers.{}.sign_in"], ["Arabic", "null"]),
    ("D1", 1): ([SUB + "plan"], ["postpaid mobile"]),
    ("D1", 2): ([ACC + "services_on_account", DATA + "price_aed", DATA + "period", DATA + "name_en"],
                ["DATA-10GB-MONTHLY", "monthly"]),
}
BORNE_BELOW = ([ROAM + "name_en", ROAM + "price_aed", DATA + "name_en", DATA + "price_aed", DATA + "period"],
               ["UK roaming bundle, 7 days", "Monthly 10 GB data bundle", "monthly"])
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], 1)}


def _field(path: str):
    value = DEMO
    for part in path.split("."):
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def _figures(sentence: str) -> list[str]:
    """The sentence's dates as YYYY-MM-DD, then every other number in it."""
    dates = re.findall(rf"\b(\d{{1,2}}) ({'|'.join(MONTHS)}) (\d{{4}})\b", sentence)
    rest = re.sub(rf"\b\d{{1,2}} (?:{'|'.join(MONTHS)}) \d{{4}}\b", "", sentence)
    return [f"{y}-{MONTHS[m]:02d}-{int(d):02d}" for d, m, y in dates] + re.findall(r"\d+", rest)


def _borne(sentence: str, paths: list[str], words: list[str]) -> list[str]:
    held = " | ".join(json.dumps(_field(p), ensure_ascii=False) for p in paths)
    missing = [f for f in _figures(sentence) if not re.search(rf"(?<!\d){re.escape(f)}(?!\d)", held)]
    return missing + [w for w in words if w not in held]


def _bar(html: str) -> str:
    found = re.findall(r'<nav class="tabs"[^>]*>.*?</nav>', html, flags=re.S)
    assert len(found) == 1, found
    return found[0]


# --- 1: the bar on each of the four pages, its own tab marked --------------------------------------------------------

def test_1_each_page_has_the_bar_with_its_tab_marked(tmp_path):
    c = t25.Client(t25._app(tmp_path))
    bars = {}
    for href, label in TABS:
        r = c("GET", href)
        assert r.status == 200, (href, r.status)
        bar = _bar(r.text)
        assert re.search(r"<body[^>]*>\n" + re.escape(bar), r.text), href  # the first thing in the page
        assert re.findall(r'<a href="([^"]+)"', bar) == [h for h, _ in TABS], href
        assert re.findall(r">([^<]+)</a>", bar) == [t for _, t in TABS], href
        assert re.findall(r'<a href="([^"]+)" aria-current="page">', bar) == [href], href
        assert 'dir="ltr"' in bar and '<span class="tabs-name">Mizan</span>' in bar and "<img" not in bar, href
        bars[href] = bar.replace(' aria-current="page"', "")
    assert len(set(bars.values())) == 1  # one drawing: the same markup on the four pages, only the marked tab differs
    css = (server.PAGES / "page.css").read_text(encoding="utf-8")
    rules = re.search(r"\.tabs \{.*?\n\.tabs a:focus-visible \{[^}]*\}\n", css, flags=re.S).group(0)
    assert rules in (JUDGES / "judges.css").read_text(encoding="utf-8")  # the judges' page: the same style values
    for name in ("staff.html", "adviser.html"):  # the links the staff pages had stay
        page = (server.PAGES / name).read_text(encoding="utf-8")
        assert ('<a href="/adviser" data-text="link_adviser_desk">' in page) or \
            ('<a href="/staff" data-text="link_cases">' in page), name
    print(f"\n4 pages carry one bar (Mizan, {', '.join(t for _, t in TABS)}), left to right, its own tab marked "
          f"aria-current=page; the judges' style holds the same {rules.count('{')} rules")


# --- 2: /judges/ and its files by fixed entries; /judges redirects; nothing else under it ---------------------------

def test_2_judges_files_and_fonts_by_fixed_entries_redirect_and_404(tmp_path):
    c = t25.Client(t25._app(tmp_path))
    for path, (name, ctype) in JUDGE_FILES.items():
        r = c("GET", path)
        assert r.status == 200 and r.headers["content-type"] == ctype, path
        assert r.body == (JUDGES / name).read_bytes(), path
    index = (JUDGES / "index.html").read_text(encoding="utf-8")
    loaded = re.findall(r'(?:href|src)="([^"/][^"]*)"', index)  # every file the page loads, relative to /judges/
    assert sorted(loaded) == sorted(p[len("/judges/"):] for p in JUDGE_FILES if p != "/judges/")
    css = (JUDGES / "judges.css").read_text(encoding="utf-8")
    assert sorted(re.findall(r'url\("\.\./site/fonts/([^"]+)\.woff2"\)', css)) == sorted(JUDGE_FONTS)
    for name in JUDGE_FONTS:
        r = c("GET", f"/site/fonts/{name}.woff2")
        assert r.status == 200 and r.headers["content-type"] == "font/woff2", name
        assert r.body == (FONTS / f"{name}.woff2").read_bytes(), name
    moved = c("GET", "/judges")
    assert moved.status == 301 and moved.headers["location"] == "/judges/" and moved.body == b""
    for path in NOT_ENTRIES:
        assert c("GET", path).status == 404, path
    # fixed entries only: every /judges/ and /site/ entry names one file, and no request path is joined to a folder
    entries = [p for p in server.STATIC if p.startswith(("/judges/", "/site/"))]
    assert len(entries) == len(JUDGE_FILES) + len(JUDGE_FONTS)
    print(f"\n{len(JUDGE_FILES)} judges' files and {len(JUDGE_FONTS)} fonts answer 200 with their bytes and type; "
          f"/judges answers 301 to /judges/; {len(NOT_ENTRIES)} other paths (with and without ..) and /demo/ answer 404")


# --- 3: behind the site's door like every other path ---------------------------------------------------------------

def test_3_with_a_site_passcode_judges_paths_need_it(tmp_path):
    app = t41._app(tmp_path)
    paths = list(JUDGE_FILES) + [f"/site/fonts/{n}.woff2" for n in JUDGE_FONTS] + ["/judges"]
    shut = t25.Client(app)
    for path in paths:
        r = shut("GET", path)
        assert r.status == 401 and "location" not in r.headers, path  # the door first: no redirect before it
    c = t25.Client(app)
    t41._door(c)
    for path in paths:
        assert c("GET", path).status == (301 if path == "/judges" else 200), path
    print(f"\nwith a site passcode set: {len(paths)} judges' paths give 401 without it (/judges too, before its "
          f"redirect), and pass with the door pass")


# --- 4: the customer page in Arabic keeps the bar and the cards English and left to right --------------------------

def test_4_customer_page_in_arabic_bar_and_cards_english_left_to_right():
    html = (server.PAGES / "customer.html").read_text(encoding="utf-8")
    js = (server.PAGES / "chat.js").read_text(encoding="utf-8")
    common = (server.PAGES / "common.js").read_text(encoding="utf-8")
    assert '<nav class="tabs" dir="ltr">' in html
    assert '<div class="cards-frame" dir="ltr" lang="en">' in html
    assert '<p id="change-row" class="change-row" dir="ltr" lang="en" hidden>' in html
    # setLang turns the page's direction; the bar and the cards carry their own, so they stay left to right
    assert 'document.documentElement.dir = lang === "ar" ? "rtl" : "ltr"' in common
    # the cards' words are read in English whatever the page's language, and never as [data-text] labels
    assert "return Onyx.TL(key, \"en\");" in js
    keys = [k for k in TEXT if k.startswith("card") or k in ("change_customer",)]
    assert keys and all(set(TEXT[k]) == {"en"} for k in keys)
    assert not any(f'data-text="{k}"' in html for k in keys) and not any(f'T("{k}")' in js for k in keys)
    css = (server.PAGES / "page.css").read_text(encoding="utf-8")
    for rule in (r"\.tabs \{[^}]*direction: ltr", r"\.cards-frame \{[^}]*direction: ltr",
                 r"\.change-row \{[^}]*direction: ltr"):
        assert re.search(rule, css), rule
    assert not re.search(r"[؀-ۿ]", "".join(TEXT[k]["en"] for k in keys))
    print(f"\ncustomer page: the bar, the cards and 'Change customer' are dir=ltr in markup and style; their "
          f"{len(keys)} words are English only and read in English in both page languages")


# --- 5: every card sentence is the order's, and every figure in it is demo.json's ----------------------------------

def test_5_card_sentences_equal_the_order_and_their_figures_equal_demo_json():
    assert TEXT["cards_above"]["en"] == ABOVE and TEXT["cards_below"]["en"] == BELOW
    assert list(DEMO["subscribers"]) == list(CARDS)  # the six accounts, in the page's order ("six" in ABOVE)
    assert _field("operator.name").startswith("Sahab Telecom")
    checked, figures = 0, 0
    for sid, (name, lines) in CARDS.items():
        key = "card_" + sid.lower()
        assert TEXT[key + "_name"]["en"] == name
        assert _field(SUB.format(sid) + "name") == f"{name} (synthetic)", sid
        held = [TEXT[f"{key}_{i}"]["en"] for i in range(1, len(lines) + 1)]
        assert held == lines and f"{key}_{len(lines) + 1}" not in TEXT, sid
        for i, sentence in enumerate(lines, 1):
            paths, words = BORNE[(sid, i)]
            missing = _borne(sentence, [p.format(sid) for p in paths], words)
            assert not missing, (sid, i, sentence, missing)
            checked, figures = checked + 1, figures + len(_figures(sentence))
    assert not _borne(BELOW, *BORNE_BELOW)
    assert len(BORNE) == checked
    print(f"\n{checked} card sentences and the lines above and below equal the order's (S5 as ruled); "
          f"{figures + len(_figures(BELOW))} figures and dates each stand in the demo.json field that bears them out")


# --- 6: the generator writes the same page twice, and the judges' tests pass ---------------------------------------

def test_6_generator_output_is_the_same_on_a_second_run_and_judges_tests_pass(tmp_path):
    import test_judges_42 as t42  # noqa: PLC0415

    if not t42.GEN.HQ.exists():
        import pytest  # noqa: PLC0415

        pytest.skip(f"hq folder not on this machine: {t42.GEN.HQ}")
    a, b = tmp_path / "a", tmp_path / "b"
    t42.GEN.build(a)
    t42.GEN.build(b)
    for name in t42.FILES:
        assert (a / name).read_bytes() == (b / name).read_bytes(), name
    assert _bar((a / "index.html").read_text(encoding="utf-8")) == _bar((JUDGES / "index.html").read_text("utf-8"))
    run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                          str(REPO / "tests" / "test_judges_42.py")], cwd=REPO, capture_output=True, text=True,
                         encoding="utf-8", timeout=900)
    last = run.stdout.strip().splitlines()[-1]
    assert run.returncode == 0, last
    print(f"\nthe generator wrote the same 4 files twice, with the bar; tests/test_judges_42.py: {last}")
