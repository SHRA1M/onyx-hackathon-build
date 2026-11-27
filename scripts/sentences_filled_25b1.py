"""Final order 25b-1, part F: the eye-check page for Iyas (his rule 5 on the agreed page), made by code from the repo's
own files: every sentence 1 to 11 filled with made-up values, English then Arabic, right to left, large type; the unit
forms; every Arabic customer-page label beside its English. Each block says whether it was agreed on 2026-11-20 or is
new. Made-up values only: the synthetic operator, a made-up reference, the made-up roster.

    uv run python scripts/sentences_filled_25b1.py [--out runs/check-words-buttons/sentences-filled.html]"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from onyx import live, tools  # noqa: E402

OUT = REPO / "runs" / "check-words-buttons" / "sentences-filled.html"
AGREED = "agreed 2026-11-20"
NEW = "NEW, not yet read by Iyas"
CHANGED = "changed 2026-11-26, not yet read by Iyas"  # order 25b-1b, A.3: sentences 2 to 5
NEW_REPLY = "the reason 'reply' is new in order 25b-1c; its Arabic was read and approved by Iyas 2026-11-26"  # 25b-1d
NEW_GENERAL = "wording of reason 'general' changed in order 25b-1d, picked by Iyas 2026-11-26"  # order 25b-1d
REFERENCE = "SAH-C-2026-0001 (synthetic)"  # made up, in the operator's format (demo.json)
PERSON = tools.demo()["operator"]["human_agents_on_shift"][0]  # S1 has no roster of its own: the operator's first
CSS = """
body { font-family: system-ui, "Segoe UI", Tahoma, sans-serif; margin: 2rem auto; max-width: 60rem; padding: 0 1rem;
       background: #fafaf7; color: #1d1d1b; }
h1 { font-size: 1.6rem; } h2 { font-size: 1.25rem; margin-top: 2rem; border-bottom: 2px solid #1d1d1b; }
.block { background: #fff; border: 1px solid #d6d6d0; border-radius: 8px; padding: 0.8rem 1rem; margin: 0.8rem 0; }
.tag { font-size: 0.85rem; font-weight: 700; padding: 0.1rem 0.5rem; border-radius: 4px; display: inline-block; }
.agreed { background: #e3f1e0; color: #1d5b14; } .new { background: #fde6d8; color: #8b1d12; }
.label { font-size: 0.9rem; color: #55554f; margin-top: 0.4rem; }
.en { font-size: 1.15rem; line-height: 1.6; margin: 0.3rem 0; }
.ar { font-size: 1.6rem; line-height: 1.9; margin: 0.3rem 0; direction: rtl; text-align: right;
      font-family: "Segoe UI", Tahoma, "Noto Naskh Arabic", sans-serif; }
.note { font-size: 0.95rem; background: #fff7d6; border-left: 4px solid #c58a1a; padding: 0.4rem 0.6rem; }
table { border-collapse: collapse; width: 100%; } td, th { border: 1px solid #d6d6d0; padding: 0.4rem 0.6rem; }
td.ar { font-size: 1.4rem; }
"""


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def block(title: str, en: str, ar: str, status: str, note: str = "") -> str:
    tag = f'<span class="tag {"agreed" if status == AGREED else "new"}">{_esc(status)}</span>'
    extra = f'<p class="note">{_esc(note)}</p>' if note else ""
    return (f'<div class="block"><div><strong>{_esc(title)}</strong> {tag}</div>'
            f'<p class="label">English</p><p class="en" dir="ltr">{_esc(en)}</p>'
            f'<p class="label">Arabic</p><p class="ar" dir="rtl" lang="ar">{_esc(ar)}</p>{extra}</div>')


def build() -> str:
    text = live.live_text()
    v2 = text["sentences_v2"]
    parts = ["<h2>The sentences, filled with made-up values</h2>"]
    for name in ("opening", "enter_code", "accept_terms", "needs_approval"):
        s = v2[name]
        parts.append(block(f"Sentence {s['n']} ({name})", s["en"], s["ar"], AGREED if name == "opening" else CHANGED))
    for key, reason in text["block_reasons"].items():
        note = f"The sentence is {AGREED}; the reason '{key}' inside it is {NEW}."
        if key == "reply":  # order 25b-1c, note changed in 25b-1d
            note += " " + NEW_REPLY
        if key == "general":  # order 25b-1d
            note += " " + NEW_GENERAL
        parts.append(block(f"Sentence 5 (blocked), reason '{key}'",
                           v2["blocked"]["en"].format(reason=reason["en"]), v2["blocked"]["ar"].format(reason=reason["ar"]),
                           CHANGED, note=note))
    parts.append(block("Sentence 6 (refused)", v2["refused"]["en"], v2["refused"]["ar"], AGREED))
    rules = {r["id"]: r for r in json.loads((REPO / "onyx" / "data" / "rules.json").read_text(encoding="utf-8"))["rules"]}
    ack, conclude = rules[live.ACK_RULE], rules[live.CONCLUDE_RULE]
    filled = {lang: v2["complaint"][lang].format(ref=live.display_reference(REFERENCE, lang),
                                                 person=live.display_person(PERSON, lang),
                                                 ack=live.unit_text(ack["value"], ack["unit"], lang),
                                                 conclude=live.unit_text(conclude["value"], conclude["unit"], lang))
              for lang in ("en", "ar")}
    parts.append(block("Sentence 7 (complaint), with the S1 values", filled["en"], filled["ar"], AGREED,
                       note=f"The sentence is {AGREED}. Inside the Arabic line, the staff name form and the reference "
                            f"form ({text['people']['roster_ar']}; the suffix{text['people']['reference_suffix_ar']}) "
                            f"are {NEW}. S1's record says the language is unknown, so the chat shows this sentence "
                            "twice: the message's language first, then the other."))
    for name in ("with_staff", "no_reply", "limit"):
        s = v2[name]
        parts.append(block(f"Sentence {s['n']} ({name})", s["en"], s["ar"], AGREED))
    for item in tools.demo()["catalogue"]:
        parts.append(block(f"Sentence 11 (sale done), {item['sku']}", live.sale_done_text(item, "en"),
                           live.sale_done_text(item, "ar"), NEW))
    parts.append("<h2>The unit forms</h2>")
    note = text["unit_forms"]["about"]
    for unit in ("business days", "days"):
        rows = []
        for n in (1, 2, 3, 10, 11, 20):
            status = NEW if unit == "days" or n == 2 else AGREED
            mark = " (see the note)" if unit == "business days" and n == 2 else ""
            rows.append(f'<tr><td>{n}</td><td dir="ltr">{_esc(live.unit_text(n, unit, "en"))}</td>'
                        f'<td class="ar" dir="rtl" lang="ar">{_esc(live.unit_text(n, unit, "ar"))}</td>'
                        f'<td><span class="tag {"agreed" if status == AGREED else "new"}">{_esc(status)}</span>'
                        f'{_esc(mark)}</td></tr>')
        parts.append(f'<div class="block"><strong>{_esc(unit)}</strong><table><tr><th>n</th><th>English</th>'
                     f'<th>Arabic</th><th></th></tr>{"".join(rows)}</table></div>')
    parts.append(f'<p class="note">Note from the strings file: {_esc(note)}</p>')
    parts.append("<h2>The customer page's labels</h2>")
    page = json.loads((REPO / "onyx" / "data" / "page_text.json").read_text(encoding="utf-8"))
    rows = [f'<tr><td><code>{_esc(k)}</code></td><td dir="ltr">{_esc(v["en"])}</td>'
            f'<td class="ar" dir="rtl" lang="ar">{_esc(v["ar"])}</td>'
            f'<td><span class="tag new">{_esc(NEW)}</span></td></tr>' for k, v in page.items() if "ar" in v]
    parts.append(f'<div class="block"><table><tr><th>key</th><th>English</th><th>Arabic</th><th></th></tr>'
                 f'{"".join(rows)}</table></div>')
    head = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Order 25b-1: the sentences, filled (eye check)</title>'
            f'<style>{CSS}</style></head><body>'
            '<h1>Order 25b-1: every customer sentence, filled with made-up values</h1>'
            '<p>For Iyas\'s eye check (his rule 5 on the agreed page of 2026-11-20). Made by code from the repo\'s own '
            'files (onyx/data/live_text.json, page_text.json, rules.json, demo.json); the builder wrote no Arabic. '
            'Synthetic operator, made-up reference and names. Green: agreed on 2026-11-20. Red: new, not yet read by '
            'Iyas.</p>')
    return head + "".join(parts) + "</body></html>\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(build(), encoding="utf-8", newline="\n")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
