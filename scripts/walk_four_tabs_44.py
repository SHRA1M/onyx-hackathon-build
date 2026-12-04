"""Final order 44 v2, step 6: the walk on the mock in one browser tab, through the four tabs, and the shots into
docs/report-back/order44v2-shots/ at 1920 x 1080, 1366 x 768 and 390 x 844 with each page's measures. The real server
behind order 36's mock (walk_beside_gap_36.serve): care returns no tool call, so a customer chat is handed to a person
and has a case. No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data. The builder writes no
page word and no message: the customer's text is order 27's UK_FIRST, the staff reply order 46's REPLY, read by code.

    uv run --no-project --python <repo python> --with playwright==1.57.0 python -X utf8 scripts/walk_four_tabs_44.py \
        --logs <folder outside the repo>

The walk (1366 x 768): Customer, pick Maryam, start, send; Staff, sign in, open the case; Adviser desk and back;
Judges, open two sections; Customer: the chat is there with its message; the person replies on Staff; Customer shows
the reply; "Change customer": the six cards; pick Khalid, start: a new chat. No console error. Then the shots.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import reach_order27 as r27  # noqa: E402
import shots_close_case_46 as s46  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order44v2-shots"
SIZES = ((1920, 1080), (1366, 768), (390, 844))
PORT = 8844

MEASURE = """() => {
  const d = document.documentElement, q = (s) => document.querySelector(s);
  const h = (s) => { const e = q(s); return e && !e.hidden && e.offsetParent !== null ? Math.round(e.getBoundingClientRect().height) : 0; };
  const bar = q('nav.tabs'), r = bar ? bar.getBoundingClientRect() : null;
  const links = bar ? [...bar.querySelectorAll('a, span')] : [];
  const cut = links.filter((e) => { const b = e.getBoundingClientRect(); return b.left < 0 || b.right > innerWidth + 0.5; });
  const rows = [];  // a new line of the bar starts where an item's top is below the last line's bottom
  links.forEach((e) => { const b = e.getBoundingClientRect(); if (!rows.length || b.top >= rows[rows.length - 1]) rows.push(b.bottom); });
  const controls = [...document.querySelectorAll('button, a, textarea, input, select')].filter((e) => {
    const s = getComputedStyle(e), b = e.getBoundingClientRect();
    return b.width > 1 && b.height > 1 && s.visibility !== 'hidden' && !e.closest('[hidden]') && !e.closest('.follows-cards');
  });
  const outside = controls.filter((e) => { const b = e.getBoundingClientRect(); return b.right > innerWidth + 0.5 || b.left < -0.5; })
    .map((e) => e.id || e.className || e.tagName.toLowerCase());
  let without = null, withoutW = null;  // the same page with the bar taken out for a moment: what the bar adds
  if (bar) { bar.style.display = 'none'; without = d.scrollHeight; withoutW = d.scrollWidth; bar.style.display = ''; }
  return {window_w: innerWidth, window_h: innerHeight, page_w: d.scrollWidth, page_h: d.scrollHeight,
          page_h_without_bar: without, page_w_without_bar: withoutW,
          sideways_px: Math.max(0, d.scrollWidth - innerWidth), bar_h: r ? Math.round(r.height) : 0,
          bar_lines: rows.length, bar_cut: cut.length, controls_outside_window: outside,
          thread_px: h('#thread'), staff_lines_px: h('#staff-lines'), floor_6rem_px: Math.round(6 * parseFloat(getComputedStyle(d).fontSize))};
}"""

CUSTOMER = """() => ({address: location.pathname, cards: [...document.querySelectorAll('#cards .card')].map((c) => [c.dataset.id, c.getAttribute('aria-pressed')]),
  chat_shown: !document.querySelector('#chat').hidden, change_shown: !document.querySelector('#change-row').hidden,
  lines: [...document.querySelectorAll('#lines .said')].map((e) => e.textContent.slice(0, 40)),
  kept: sessionStorage.getItem('onyx_chat'), dir: document.documentElement.dir,
  bar_dir: getComputedStyle(document.querySelector('nav.tabs')).direction,
  cards_dir: getComputedStyle(document.querySelector('.cards-frame')).direction,
  marked: document.querySelector('nav.tabs a[aria-current=page]').textContent})"""


def walk(logs: Path) -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    errors: list[str] = []
    failed: list[str] = []

    def say(text):
        print(text, flush=True)
        lines.append(text)

    b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
    b36.serve(logs)
    base = b36.BASE
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        page = browser.new_context(viewport={"width": 1366, "height": 768}).new_page()
        page.on("console", lambda m: errors.append(f"{m.type}: {m.text} at {m.location.get('url', '').split(str(PORT))[-1]}") if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("response", lambda r: failed.append(f"{r.status} {r.url.split(str(PORT))[-1]}") if r.status >= 400 else None)

        def tab(label, ready):
            page.click(f"nav.tabs a:text-is('{label}')")
            page.wait_for_selector(ready, state="attached")

        page.goto(base + "/customer")
        page.wait_for_selector("#cards .card")
        got = page.evaluate(CUSTOMER)
        assert [c[0] for c in got["cards"]] == ["S1", "S2", "S3", "S4", "S5", "D1"] and got["cards"][0][1] == "true", got
        page.click("#cards .card[data-id=S2]")
        assert page.input_value("#subscriber") == "S2"
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        page.fill("#message", r27.UK_FIRST["en"])
        page.click("#send")
        page.wait_for_function(f"() => document.querySelector('#lines').textContent.includes({json.dumps(r27.UK_FIRST['en'][:30])})")
        first = json.loads(page.evaluate(CUSTOMER)["kept"])["id"]
        say(f"1 Customer: picked Maryam (S2), started chat {first[:8]}, sent one message")

        tab("Staff", "#name option")
        page.select_option("#name", r27.STAFF_C)
        page.fill("#passcode", w.PASS)
        page.click("#sign-in-form button[type=submit]")
        page.wait_for_selector("#desk:not([hidden])")
        page.locator("#cases li button").last.click()
        page.wait_for_selector("#case-view:not([hidden])")
        say(f"2 Staff: signed in as {r27.STAFF_C}, opened the case")

        tab("Adviser desk", "#desk-chat:not([hidden])")
        tab("Staff", "#desk:not([hidden])")
        say("3 Adviser desk and back to Staff")

        tab("Evidence", "#items a")
        opened = []
        for section in ("errors", "law"):
            page.click(f"#items a[href='#{section}']")
            page.wait_for_function(f"() => location.hash === '#{section}' && document.querySelector('#pane h2')")
            opened.append(page.inner_text("#pane h2"))
        say(f"4 Judges: opened two sections {opened}")

        tab("Customer", "#chat:not([hidden])")
        page.wait_for_function(f"() => document.querySelector('#lines').textContent.includes({json.dumps(r27.UK_FIRST['en'][:30])})")
        got = page.evaluate(CUSTOMER)
        assert json.loads(got["kept"])["id"] == first and got["change_shown"], got
        say(f"5 Customer: the chat is there with its message, chat {first[:8]}, {len(got['lines'])} lines")

        tab("Staff", "#desk:not([hidden])")
        page.locator("#cases li button").last.click()
        page.wait_for_selector("#case-view:not([hidden])")
        page.fill("#reply-text", s46.REPLY)
        page.press("#reply-text", "Enter")
        page.wait_for_function(f"() => document.querySelector('#staff-lines').textContent.includes({json.dumps(s46.REPLY)})")
        say("6 Staff: the person replied")

        tab("Customer", "#chat:not([hidden])")
        page.wait_for_function(f"() => document.querySelector('#lines').textContent.includes({json.dumps(s46.REPLY)})",
                               timeout=8000)
        say("7 Customer: the reply is shown")

        page.click("#change")
        page.wait_for_selector("#start-form:not([hidden])")
        got = page.evaluate(CUSTOMER)
        assert len(got["cards"]) == 6 and got["kept"] is None and not got["chat_shown"], got
        say("8 Change customer: the six cards, the kept chat forgotten")
        page.click("#cards .card[data-id=S4]")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        got = page.evaluate(CUSTOMER)
        second = json.loads(got["kept"])["id"]
        assert second != first and got["lines"] and r27.UK_FIRST["en"][:30] not in " ".join(got["lines"]), got
        say(f"9 picked Khalid (S4), started: a new chat {second[:8]}")
        page.context.close()

        # The shots: each size in a fresh tab. A customer chat in English and one in Arabic; the staff page with a case.
        for width, height in SIZES:
            size = f"{width}x{height}"
            ctx = browser.new_context(viewport={"width": width, "height": height})
            pg = ctx.new_page()
            pg.on("console", lambda m: errors.append(f"{m.type}: {m.text} at {m.location.get('url', '').split(str(PORT))[-1]}") if m.type == "error" else None)
            pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            pg.on("response", lambda r: failed.append(f"{r.status} {r.url.split(str(PORT))[-1]}") if r.status >= 400 else None)

            def shot(name, check=None):
                pg.wait_for_timeout(500)
                path = SHOTS / f"{name}-{size}.png"
                pg.screenshot(path=str(path))
                extra = f" {json.dumps(pg.evaluate(check), ensure_ascii=False)}" if check else ""
                say(f"shot {path.relative_to(REPO).as_posix()}: measured {json.dumps(pg.evaluate(MEASURE))}{extra}")

            pg.goto(base + "/customer")
            pg.wait_for_selector("#cards .card")
            shot("customer-cards-en")
            pg.select_option("#lang", "ar")
            pg.wait_for_function("() => document.documentElement.dir === 'rtl'")
            shot("customer-cards-ar", "() => ({dir: document.documentElement.dir, bar: getComputedStyle(document.querySelector('nav.tabs')).direction, cards: getComputedStyle(document.querySelector('.cards-frame')).direction})")
            pg.select_option("#lang", "en")
            pg.click("#cards .card[data-id=S2]")
            pg.click("#start-form button[type=submit]")
            pg.wait_for_selector("#chat:not([hidden])")
            pg.fill("#message", r27.UK_FIRST["en"])
            pg.click("#send")
            pg.wait_for_timeout(1500)
            shot("customer-chat")
            pg.click("nav.tabs a:text-is('Staff')")
            pg.wait_for_selector("#name option", state="attached")
            pg.select_option("#name", r27.STAFF_C)
            pg.fill("#passcode", w.PASS)
            pg.click("#sign-in-form button[type=submit]")
            pg.wait_for_selector("#desk:not([hidden])")
            pg.locator("#cases li button").last.click()
            pg.wait_for_selector("#case-view:not([hidden])")
            shot("staff-case-open")
            pg.click("nav.tabs a:text-is('Adviser desk')")
            pg.wait_for_selector("#desk-chat:not([hidden])")
            shot("adviser-desk")
            pg.click("nav.tabs a:text-is('Evidence')")
            pg.wait_for_selector("#items a")
            shot("judges")
            ctx.close()
        browser.close()
    say(f"failed loads: {sorted(set(failed))} ({len(failed)} in all)")
    # Two kinds are on final before this order and not of it: the browser's own ask for /favicon.ico (the site has no
    # icon) and the staff pages' "who is signed in" ask before a sign-in (staff.js and adviser.js, GET /staff/api/me).
    known = [e for e in errors if e.endswith(" at /favicon.ico") and "404" in e or e.endswith(" at /staff/api/me") and "401" in e]
    other = [e for e in errors if e not in known]
    say(f"console errors: {len(errors)}; known from before this order {len(known)} "
        f"({sorted(set(e.split(' at ')[-1] for e in known))}); any other: {len(other)} {other}")
    assert not other, other
    return lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True, help="a folder outside the repo")
    args = parser.parse_args(argv)
    logs = Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    walk(logs)
    print("done: the walk passed through the four tabs; the chat stayed; 18 shots in "
          f"{SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
