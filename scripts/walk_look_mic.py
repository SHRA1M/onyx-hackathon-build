"""Final order 25b-2: the browser walk on the mock. The 25b-1 walk's scripted mock model behind the real server
(onyx/server.py) on 127.0.0.1:8775 (order 32 uses 8000), and Chromium through Playwright, as in
scripts/walk_words_buttons.py. No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data.

    uv run --with playwright==1.57.0 python scripts/walk_look_mic.py --logs <folder outside the repo> [--part a|b|all]

Part a: A.7 (d), the visible words of both pages before (commit dcbbf1e's pages) and after, at the same steps, by code;
A.8, the screenshots into docs/report-back/order25b2-shots/; A.9, the fonts, sideways scroll and policy errors.
Part b: B.7, the seven mic tests, with a stand-in recognition object put on window before the page loads.
Every check prints one flushed line."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import walk_words_buttons as w  # noqa: E402
from onyx import live, server  # noqa: E402
from onyx.model import MockModel  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order25b2-shots"
BEFORE = "dcbbf1e"
PORTS = {"before": 8775, "after": 8776, "mic": 8777}
PASS = w.PASS
H01, H04 = w.H01, w.H04
HANDOVER = [False]  # the walk sets it before a message the mock should answer with a hand-over
MIC_IDS = ("mic", "mic-note", "mic-status")
BAR_WORDS = ["Mizan", "Customer", "Staff", "Adviser desk", "Evidence"]  # final order 44 v2: the bar on every page
CHECKS: list[tuple[str, bool, str]] = []

FAKE = """
window.__recs = [];
class FakeRecognition {
  constructor() { this.lang = ""; this.continuous = null; this.interimResults = null; this.maxAlternatives = null;
    this.started = false; this.stopped = false; window.__recs.push(this); }
  start() { this.started = true; }
  stop() { this.stopped = true; if (this.onend) this.onend({}); }
  abort() { this.stop(); }
}
Object.defineProperty(window, "SpeechRecognition", {value: undefined, configurable: true, writable: true});
Object.defineProperty(window, "webkitSpeechRecognition", {value: FakeRecognition, configurable: true, writable: true});
window.__say = (text) => { const r = window.__recs[window.__recs.length - 1];
  r.onresult({resultIndex: 0, results: [[{transcript: text, confidence: 0.9}]]}); r.onend({}); };
window.__fail = (code) => { const r = window.__recs[window.__recs.length - 1];
  r.onerror({error: code}); r.onend({}); };
"""
NONE = """
Object.defineProperty(window, "SpeechRecognition", {value: undefined, configurable: true, writable: true});
Object.defineProperty(window, "webkitSpeechRecognition", {value: undefined, configurable: true, writable: true});
"""


def check(name: str, ok: bool, detail: str = "") -> None:
    CHECKS.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}", flush=True)


def reply(request_id: str, messages, tools=None):
    if HANDOVER[0] and "-adviser" not in request_id:
        return w._sale(asks_for_person=True)
    return w.reply(request_id, messages, tools)


def serve(logs: Path, port: int) -> None:
    import uvicorn

    settings = server.Settings(out=logs / str(port), mode="mock", visitor_chats=200, visitor_messages=2000,
                               day_chats=2000)
    app = server.App(settings, model_factory=lambda: MockModel(reply), build_retriever=lambda: w.retriever,
                     passcode=PASS)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", access_log=False, lifespan="on")
    threading.Thread(target=uvicorn.Server(config).run, daemon=True).start()
    time.sleep(2)


def pages_before() -> Path:
    folder = Path(tempfile.mkdtemp(prefix="pages-before-"))
    for name in ("customer.html", "staff.html", "page.css", "common.js", "chat.js", "staff.js"):
        data = subprocess.run(["git", "show", f"{BEFORE}:onyx/pages/{name}"], cwd=REPO, capture_output=True,
                              check=True).stdout
        (folder / name).write_bytes(data)
    return folder


VISIBLE_WORDS = """() => {
  const skip = new Set(%s);
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    const text = node.textContent.trim();
    if (!text) continue;
    let p = node.parentElement, inMic = false;
    for (let q = p; q; q = q.parentElement) if (skip.has(q.id)) inMic = true;
    if (inMic || !p.checkVisibility()) continue;
    out.push(text);
  }
  out.push("TITLE " + document.title);
  out.push("OPTIONS " + [...document.querySelectorAll("option")].map((o) => o.textContent).join("|"));
  return out;
}""" % json.dumps(list(MIC_IDS))


def _norm(words: list[str]) -> list[str]:
    return [re.sub(r"\d+", "#", re.sub(r"\s+", " ", t)) for t in words]


def walk_customer(browser, base: str, width: int, lang: str, shots: bool, words: dict, tag: str, console: list):
    """The four moments: before the start; a chat with an answer (the offer); the sale waiting for the code;
    with staff after a hand-over (a staff line shown)."""
    context = browser.new_context(viewport={"width": width, "height": 900})
    page = context.new_page()
    page.on("console", lambda m: console.append(f"{m.type}: {m.text}"))
    page.on("pageerror", lambda e: console.append(f"pageerror: {e}"))
    page.goto(base + "/customer")
    page.wait_for_selector("#subscriber option", state="attached")
    page.select_option("#lang", lang)
    page.wait_for_timeout(300)

    def moment(n, name):
        page.wait_for_timeout(1800)
        words[f"{tag}-customer-{lang}-{width}-{n}"] = _norm(page.evaluate(VISIBLE_WORDS))
        if shots:
            path = SHOTS / f"customer-{width}-{lang}-{n}-{name}.png"
            page.screenshot(path=str(path), full_page=True)
            print(f"shot {path.name}", flush=True)

    moment(1, "start")
    page.select_option("#subscriber", "S1")
    page.click("#start-form button[type=submit]")
    page.wait_for_selector("#chat:not([hidden])")
    typed = "Add the UK bundle." if lang == "en" else w.arabic_input()
    page.fill("#message", typed)
    page.click("#send")
    page.wait_for_selector("#offer:not([hidden])")
    moment(2, "answer-offer")
    page.click("#accept")
    page.wait_for_selector("#code-box:not([hidden])")
    page.wait_for_function("document.querySelector('#phone-code').textContent.match(/^\\d{6}$/)")
    moment(3, "code")
    HANDOVER[0] = True
    page.fill("#message", typed)
    page.click("#send")
    page.wait_for_selector("#complain[hidden]", state="attached", timeout=15000)
    HANDOVER[0] = False
    chat_id = page.evaluate("() => null")
    staff = staff_page(browser, base, H01)
    open_last(staff)
    staff.fill("#reply-text", "Hello, this is a person from the care team (synthetic).")
    staff.click("#reply-form button[type=submit]")
    staff.context.close()
    page.wait_for_selector(".from-staff", timeout=10000)
    moment(4, "with-staff")
    context.close()
    return chat_id


def staff_page(browser, base: str, name: str, width: int = 1280):
    context = browser.new_context(viewport={"width": width, "height": 1000})
    page = context.new_page()
    page.goto(base + "/staff")
    page.wait_for_selector("#name option", state="attached")
    page.select_option("#name", name)
    page.fill("#passcode", PASS)
    page.click("#sign-in-form button[type=submit]")
    page.wait_for_selector("#desk:not([hidden])")
    return page


def open_last(page):
    page.wait_for_timeout(1800)
    page.locator("#cases li button").last.click()
    page.wait_for_selector("#case-view:not([hidden])")


def walk_staff(browser, base: str, shots: bool, words: dict, tag: str, console: list):
    """Sign-in; a case open with a hold; an adviser answer shown (the stubbed held answer of the 25b-1 walk)."""
    context = browser.new_context(viewport={"width": 1280, "height": 1000})
    page = context.new_page()
    page.on("console", lambda m: console.append(f"{m.type}: {m.text}"))
    page.goto(base + "/staff")
    page.wait_for_selector("#name option", state="attached")
    page.wait_for_timeout(500)

    def moment(n, name):
        page.wait_for_timeout(1800)
        words[f"{tag}-staff-{n}"] = _norm(page.evaluate(VISIBLE_WORDS))
        if shots:
            path = SHOTS / f"staff-1280-{n}-{name}.png"
            page.screenshot(path=str(path), full_page=True)
            print(f"shot {path.name}", flush=True)

    moment(1, "sign-in")
    customer = browser.new_context(viewport={"width": 1280, "height": 900}).new_page()
    customer.goto(base + "/customer")
    customer.wait_for_selector("#subscriber option", state="attached")
    customer.select_option("#subscriber", "S5")
    customer.select_option("#lang", "en")
    customer.click("#start-form button[type=submit]")
    customer.wait_for_selector("#chat:not([hidden])")
    customer.fill("#message", "What plan am I on?")
    customer.click("#send")
    customer.wait_for_timeout(1500)
    page.select_option("#name", H04)
    page.fill("#passcode", PASS)
    page.click("#sign-in-form button[type=submit]")
    page.wait_for_selector("#desk:not([hidden])")
    open_last(page)
    moment(2, "case-hold")
    page.fill("#adviser-text", "STUBBED: a held answer for the walk")
    page.click("#adviser-form button[type=submit]")
    page.wait_for_selector("#adviser-answer .adviser-answer")
    moment(3, "adviser-answer")
    customer.context.close()
    context.close()


def part_a(browser, logs: Path) -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)
    words: dict[str, list[str]] = {}
    console_before, console_after = [], []
    live.LiveSession.ask_adviser = w.stubbed(live.LiveSession.ask_adviser)
    after_pages = server.PAGES
    server.PAGES = pages_before()
    serve(logs, PORTS["before"])
    base = f"http://127.0.0.1:{PORTS['before']}"
    for lang in ("en", "ar"):
        walk_customer(browser, base, 1280, lang, False, words, "before", console_before)
    walk_staff(browser, base, False, words, "before", console_before)
    server.PAGES = after_pages
    serve(logs, PORTS["after"])
    base = f"http://127.0.0.1:{PORTS['after']}"
    for lang in ("en", "ar"):
        walk_customer(browser, base, 1280, lang, True, words, "after", console_after)
    walk_staff(browser, base, True, words, "after", console_after)  # same server state as the before pass
    for lang in ("en", "ar"):
        walk_customer(browser, base, 390, lang, True, words, "after", console_after)

    # A.7 (d): the visible words, before and after, at the same steps (the mic's three nodes left out).
    # Final order 44 v2 (stop 2 ruling): the after pages open with the bar's five words; they are left out here.
    for key in sorted(k for k in words if k.startswith("before-")):
        after = key.replace("before-", "after-", 1)
        seen = words[after][len(BAR_WORDS):] if words[after][:len(BAR_WORDS)] == BAR_WORDS else words[after]
        same = words[key] == seen
        diff = "" if same else json.dumps([x for x in seen if x not in words[key]][:5] +
                                          ["MISSING"] + [x for x in words[key] if x not in seen][:5],
                                          ensure_ascii=False)
        check(f"A.7d visible words equal at {key[7:]} ({len(words[key])} text nodes)", same, diff)
    (logs / "visible-words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")

    # A.9: the fonts, sideways scroll at 390, policy errors.
    context = browser.new_context(viewport={"width": 390, "height": 844})
    page = context.new_page()
    errors = []
    page.on("console", lambda m: errors.append(f"{m.type}: {m.text}"))
    page.goto(base + "/customer")
    page.wait_for_selector("#subscriber option", state="attached")
    loaded = page.evaluate("""async () => {
      const sans = await document.fonts.load('16px "IBM Plex Sans"', 'Mizan');
      const arabic = await document.fonts.load('16px "IBM Plex Sans Arabic"', '\\u0645\\u064a\\u0632\\u0627\\u0646');
      const mono = await document.fonts.load('16px "IBM Plex Mono"', '123456');
      return {sans_faces: sans.length, arabic_faces: arabic.length, mono_faces: mono.length,
              sans: document.fonts.check('16px "IBM Plex Sans"'),
              arabic: document.fonts.check('16px "IBM Plex Sans Arabic"')};
    }""")
    check("A.9 document.fonts.check('16px \"IBM Plex Sans\"')", loaded["sans"] and loaded["sans_faces"] > 0,
          json.dumps(loaded))
    check("A.9 document.fonts.check('16px \"IBM Plex Sans Arabic\"')",
          loaded["arabic"] and loaded["arabic_faces"] > 0, json.dumps(loaded))
    scroll = []
    for path, lang in (("/customer", "en"), ("/customer", "ar"), ("/staff", "en")):
        page.goto(base + path)
        page.wait_for_timeout(800)
        if path == "/customer":
            if lang == "ar":  # final order 44 v2: the English chat is kept and comes back; a person changes customer
                page.click("#change")  # waits for "Change customer" to show
                page.wait_for_selector("#start-form:not([hidden])")
            page.select_option("#lang", lang)
            page.select_option("#subscriber", "S1")
            page.click("#start-form button[type=submit]")
            page.wait_for_selector("#chat:not([hidden])")
            page.fill("#message", "Add the UK bundle." if lang == "en" else w.arabic_input())
            page.click("#send")
            page.wait_for_selector("#offer:not([hidden])")
        else:
            page.select_option("#name", H01)
            page.fill("#passcode", PASS)
            page.click("#sign-in-form button[type=submit]")
            page.wait_for_selector("#desk:not([hidden])")
            open_last(page)
        page.wait_for_timeout(1000)
        sizes = page.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        scroll.append((path, lang, sizes))
    check("A.9 no sideways scroll at 390 wide", all(s[0] <= s[1] for _, _, s in scroll), json.dumps(scroll))
    policy = [e for e in errors + console_after if "Content Security Policy" in e or "Refused to" in e]
    check("A.9 no policy error in the console", not policy, json.dumps(policy[:3]))
    context.close()


def part_b(browser, logs: Path) -> None:
    serve(logs, PORTS["mic"])
    base = f"http://127.0.0.1:{PORTS['mic']}"

    def open_chat(lang="en", script=FAKE):
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        context.add_init_script(script)
        page = context.new_page()
        said = []
        page.on("request", lambda r: said.append(r.post_data) if r.url.endswith("/say") else None)
        logs_ = []
        page.on("console", lambda m: logs_.append(m.text))
        page.goto(base + "/customer")
        page.wait_for_selector("#subscriber option", state="attached")
        page.select_option("#lang", lang)
        page.select_option("#subscriber", "S1")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        page.wait_for_timeout(300)
        return context, page, said, logs_

    # 1. No recognition on window: the button, the note and the status are hidden.
    context, page, said, _ = open_chat(script=NONE)
    hidden = page.evaluate("() => ['mic', 'mic-note', 'mic-status'].map((id) => !document.getElementById(id)"
                           ".checkVisibility())")
    check("B.7.1 no recognition: button, note and status hidden", all(hidden), json.dumps(hidden))
    context.close()

    # 2. With the stand-in: lang en-US in English, ar-AE in Arabic; continuous and interimResults off.
    for lang, want in (("en", "en-US"), ("ar", "ar-AE")):
        context, page, said, _ = open_chat(lang)
        shown = page.evaluate("() => [document.getElementById('mic').checkVisibility(), "
                              "document.getElementById('mic-note').checkVisibility()]")
        page.click("#mic")
        rec = page.evaluate("() => { const r = window.__recs[window.__recs.length - 1]; return {lang: r.lang, "
                            "continuous: r.continuous, interim: r.interimResults, max: r.maxAlternatives, "
                            "started: r.started}; }")
        label = page.text_content("#mic")
        status = page.text_content("#mic-status")
        check(f"B.7.2 chat in {lang}: a press starts it with lang {want}",
              all(shown) and rec == {"lang": want, "continuous": False, "interim": False, "max": 1, "started": True},
              json.dumps({"shown": shown, **rec, "label": label.strip(), "status": status}, ensure_ascii=False))
        context.close()

    # 3. A result fills the box exactly; the counter shows its length; no request to the say route.
    context, page, said, _ = open_chat()
    page.click("#mic")
    page.evaluate("() => window.__say('add the UK bundle')")
    page.wait_for_timeout(500)
    box, counter = page.input_value("#message"), page.text_content("#counter")
    check("B.7.3 the result fills the box, the counter follows, no say request",
          box == "add the UK bundle" and counter.startswith(f"{len(box)} /") and said == [],
          json.dumps({"box": box, "counter": counter, "say_requests": len(said)}))

    # 7. Send after a spoken fill makes the same request, with the same body, as the same words typed.
    page.click("#send")
    page.wait_for_timeout(1500)
    page.fill("#message", "add the UK bundle")
    page.click("#send")
    page.wait_for_timeout(1500)
    check("B.7.7 send after a spoken fill equals the same words typed",
          len(said) == 2 and said[0] == said[1], json.dumps(said))
    context.close()

    # 4. The box already holds "Hello": after the same result it holds "Hello add the UK bundle".
    context, page, said, _ = open_chat()
    page.fill("#message", "Hello")
    page.click("#mic")
    page.evaluate("() => window.__say('add the UK bundle')")
    page.wait_for_timeout(300)
    box = page.input_value("#message")
    check("B.7.4 added after one space", box == "Hello add the UK bundle" and said == [], json.dumps(box))
    context.close()

    # 5. not-allowed shows mic_denied, no-speech shows mic_nothing, in the chat's language; the code goes to the
    # console only.
    text = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))
    for lang in ("en", "ar"):
        for code, key in (("not-allowed", "mic_denied"), ("no-speech", "mic_nothing")):
            context, page, said, console = open_chat(lang)
            page.click("#mic")
            page.evaluate(f"() => window.__fail({json.dumps(code)})")
            page.wait_for_timeout(300)
            status = page.text_content("#mic-status")
            body = page.evaluate("() => document.body.innerText")
            ok = status == text[key][lang] and code not in body and any(code in c for c in console)
            check(f"B.7.5 {code} in {lang} shows {key}", ok,
                  json.dumps({"status_equals": status == text[key][lang], "code_on_page": code in body,
                              "code_in_console": any(code in c for c in console)}))
            context.close()

    # 6. A transcript carrying <b>x</b> lands in the box as those characters and is shown as those characters.
    context, page, said, _ = open_chat()
    page.click("#mic")
    page.evaluate("() => window.__say('<b>x</b>')")
    page.wait_for_timeout(300)
    box = page.input_value("#message")
    page.click("#send")
    page.wait_for_selector(".from-customer")
    page.wait_for_timeout(1500)
    shown = page.evaluate("() => [...document.querySelectorAll('.from-customer .said')].map((n) => n.textContent)")
    bold = page.evaluate("() => document.querySelectorAll('#lines b').length")
    check("B.7.6 <b>x</b> stays characters in the box and in the chat",
          box == "<b>x</b>" and "<b>x</b>" in shown and bold == 0,
          json.dumps({"box": box, "shown": shown, "b_elements": bold}))
    context.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", type=Path, required=True, help="a folder outside the repo for the session logs")
    parser.add_argument("--part", choices=("a", "b", "all"), default="all")
    args = parser.parse_args(argv)
    if REPO in args.logs.resolve().parents:
        print("--logs must be outside the repo (runs/local is read by the suite); nothing done")
        return 2
    args.logs.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME))
        if args.part in ("a", "all"):
            part_a(browser, args.logs)
        if args.part in ("b", "all"):
            part_b(browser, args.logs)
        browser.close()
    failed = [c for c in CHECKS if not c[1]]
    print(f"{len(CHECKS) - len(failed)} of {len(CHECKS)} checks passed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
