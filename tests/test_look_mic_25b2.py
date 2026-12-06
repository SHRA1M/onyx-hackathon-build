"""Final order 25b-2 (Fable, 2026-11-27): the look and the mic. A.7 (a) to (c) here, in-process on the mock; A.7 (d),
A.9 and B.7 run in the browser by scripts/walk_look_mic.py. Pages before the order are read from commit dcbbf1e."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

from onyx import server
from test_server_25a import Client, _app

REPO = Path(__file__).resolve().parents[1]
BEFORE = "dcbbf1e"  # origin/final when the order was written
FONTS = ("IBMPlexMono-Regular", "IBMPlexSans-Bold", "IBMPlexSans-Regular", "IBMPlexSans-SemiBold",
         "IBMPlexSansArabic-Bold", "IBMPlexSansArabic-Regular", "IBMPlexSansArabic-SemiBold")
HEADERS_BEFORE = [("content-security-policy", "default-src 'self'; frame-ancestors 'none'"),
                  ("x-frame-options", "DENY"), ("x-content-type-options", "nosniff"),
                  ("referrer-policy", "no-referrer"), ("x-robots-tag", "noindex, nofollow"),
                  ("cache-control", "no-store")]
STRINGS = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-2-strings-2026-11-27-fable.json")
MIC_KEYS = ("mic_start", "mic_stop", "mic_listening", "mic_note", "mic_denied", "mic_nothing")


def _before(name: str) -> str:
    try:
        return subprocess.run(["git", "show", f"{BEFORE}:onyx/pages/{name}"], cwd=REPO, capture_output=True,
                              text=True, encoding="utf-8", check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip(f"commit {BEFORE} not in this clone")


def _ids_and_keys(html: str) -> tuple[set, set]:
    return set(re.findall(r'\bid="([^"]+)"', html)), set(re.findall(r'data-text="([^"]+)"', html))


def test_a7a_each_font_route_answers_woff2_and_other_paths_as_before(tmp_path):
    c = Client(_app(tmp_path))
    for name in FONTS:
        r = c("GET", f"/static/fonts/{name}.woff2")
        assert r.status == 200 and r.headers["content-type"] == "font/woff2", name
        assert r.body == (REPO / "docs" / "site" / "fonts" / f"{name}.woff2").read_bytes(), name
    for path in ("/static/fonts/OFL.txt", "/static/fonts/../page.css", "/static/fonts/IBMPlexSans-Light.woff2",
                 "/static/fonts/", "/docs/site/fonts/IBMPlexSans-Regular.woff2", "/nowhere"):
        assert c("GET", path).status == 404, path
    fonts = [p for p in server.STATIC if p.startswith("/static/fonts/")]
    assert len(fonts) == 7
    print(f"\n7 font routes answer 200 font/woff2 with the bytes of docs/site/fonts/; 6 other paths answer 404")


def test_a7b_the_security_headers_are_equal_to_before_compared_whole(tmp_path):
    assert server.SECURITY_HEADERS == HEADERS_BEFORE
    c = Client(_app(tmp_path))
    for path in ("/customer", "/staff", "/static/page.css", "/static/fonts/IBMPlexSans-Regular.woff2", "/nowhere"):
        got = [(k, v) for k, v in c("GET", path).headers.items() if k in dict(HEADERS_BEFORE)]
        assert sorted(got) == sorted(HEADERS_BEFORE), path
    print(f"\nsecurity headers equal to {BEFORE}'s, whole, on 5 routes")


@pytest.mark.parametrize("name", ["customer.html", "staff.html"])
def test_a7c_every_id_and_data_text_key_before_is_present_after(name):
    ids_before, keys_before = _ids_and_keys(_before(name))
    ids_after, keys_after = _ids_and_keys((server.PAGES / name).read_text(encoding="utf-8"))
    assert ids_before <= ids_after, sorted(ids_before - ids_after)
    assert keys_before <= keys_after, sorted(keys_before - keys_after)
    # final order 57: "All cases"; order 40's link gone. Final order 79: "Open this chat's log"
    extra = set(MIC_KEYS) if name == "customer.html" else {"all_cases", "open_chat_log"}
    assert keys_after - keys_before <= extra, sorted(keys_after - keys_before)
    print(f"\n{name}: {len(ids_before)} ids and {len(keys_before)} data-text keys of {BEFORE} all present; "
          f"new keys {sorted(keys_after - keys_before)}")


def test_the_six_mic_strings_equal_the_strings_file():
    if not STRINGS.exists():
        pytest.skip("strings file not on this machine")
    strings = json.loads(STRINGS.read_text(encoding="utf-8"))["page_text"]
    page_text = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))
    assert tuple(strings) == MIC_KEYS
    for key in MIC_KEYS:
        assert page_text[key] == {"en": strings[key]["en"], "ar": strings[key]["ar"]}, key
    print("\n6 mic strings, en and ar, equal the strings file")
