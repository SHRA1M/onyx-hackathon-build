"""Final order 57, step 4: the walk on the mock in one browser tab, and the shots into docs/report-back/order57-shots/ at
1920 x 1080, 1366 x 768 and 390 x 844 with each page's measures. The real server behind order 36's mock
(walk_beside_gap_36.serve): care returns no tool call, so a customer chat is handed to a person and has a case; the
adviser's reply is order 35b's recorded English G1 reply. No model call, no spend; logs go to a folder outside the repo.
SYNTHETIC data. The builder writes no page word and no message: the customer's text is order 27's UK_FIRST, the staff
reply order 46's REPLY, the desk question order 31's G1 (English), each read by code.

    uv run --no-project --python <repo python> --with playwright==1.57.0 python -X utf8 scripts/walk_staff_adviser_57.py \
        --logs <folder outside the repo>

The walk (1366 x 768): Customer, Maryam, start, send (handed over); Staff, sign in: the grid as wide as main; open the
case: three parts; "All cases": the grid again; open it again; the person replies and "Close the case" is reachable;
Adviser desk: the two lines, no visible box, ask one question: an answer with its verdict line; the desk's "Open" on a
customer chat lands on /staff with the case open. Console: only the two messages order 44 v2's stop 2 ruling excused.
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
import regulator_order31 as o31  # noqa: E402
import shots_close_case_46 as s46  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order57-shots"
SIZES = ((1920, 1080), (1366, 768), (390, 844))
PORT = 8857

MEASURE = """() => {
  const d = document.documentElement, q = (s) => document.querySelector(s);
  const h = (s) => { const e = q(s); return e && !e.hidden && e.offsetParent !== null ? Math.round(e.getBoundingClientRect().height) : 0; };
  const w = (s) => { const e = q(s); return e && !e.hidden && e.offsetParent !== null ? Math.round(e.getBoundingClientRect().width) : 0; };
  const main = q('main'), cs = getComputedStyle(main);
  return {window: innerWidth + 'x' + innerHeight, sideways_px: Math.max(0, d.scrollWidth - innerWidth),
          page_h: d.scrollHeight, main_inner_w: Math.round(main.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)),
          cases_panel_w: q('#cases') ? w('#desk > .panel') : 0,
          tiles_across: (() => { const t = [...document.querySelectorAll('#cases li')].map((e) => Math.round(e.getBoundingClientRect().top)); return t.filter((x) => x === t[0]).length; })(),
          staff_thread_px: h('#staff-lines'), desk_thread_px: h('#thread'), desk_chats_w: w('#desk-chats'), ask_w: w('#desk-chat')};
}"""

PARTS = """() => {
  const box = (s) => { const e = document.querySelector(s); if (!e || e.offsetParent === null) return null;
                       const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.width)]; };
  return {cases: box('#desk > .panel'), chat: box('#staff-lines'), reasons: box('#case-details'),
          adviser_box: box('#adviser-form'), case_view: !document.querySelector('#case-view').hidden};
}"""

DESK = """() => {
  const q = (s) => document.querySelector(s), label = q('#subscriber').closest('label').getBoundingClientRect();
  const shown = (s) => { const e = q(s); return !!e && !e.hidden && getComputedStyle(e).display !== 'none'; };
  return {about: shown('#desk-about') ? q('#desk-about').textContent : null,
          empty: shown('#desk-empty') ? q('#desk-empty').textContent : null,
          box_visible_px: [Math.round(label.width), Math.round(label.height)], box_value: q('#subscriber').value,
          answers: document.querySelectorAll('#thread .desk-answer').length,
          verdict_lines: [...document.querySelectorAll('#thread .verdict-line')].map((e) => e.textContent)};
}"""


def walk(logs: Path) -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    errors: list[str] = []
    failed: list[str] = []
    question = o31.items()["G1"]["en"]

    def say(text):
        print(text, flush=True)
        lines.append(text)

    def watch(pg):
        pg.on("console", lambda m: errors.append(f"{m.type}: {m.text} at {m.location.get('url', '').split(str(PORT))[-1]}") if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.on("response", lambda r: failed.append(f"{r.status} {r.url.split(str(PORT))[-1]}") if r.status >= 400 else None)

    def sign_in(pg):
        pg.wait_for_selector("#name option", state="attached")
        pg.select_option("#name", r27.STAFF_C)
        pg.fill("#passcode", w.PASS)
        pg.click("#sign-in-form button[type=submit]")
        pg.wait_for_selector("#who:not([hidden])")

    def customer_case(ctx, subscriber):  # a customer chat handed to a person, through the customer page
        pg = ctx.new_page()
        watch(pg)
        pg.goto(b36.BASE + "/customer")
        pg.wait_for_selector("#cards .card")
        pg.click(f"#cards .card[data-id={subscriber}]")
        pg.click("#start-form button[type=submit]")
        pg.wait_for_selector("#chat:not([hidden])")
        pg.fill("#message", r27.UK_FIRST["en"])
        pg.click("#send")
        pg.wait_for_function(f"() => document.querySelector('#lines').textContent.includes({json.dumps(r27.UK_FIRST['en'][:30])})")
        pg.close()

    b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
    b36.NOW[0] = "en"
    path = b36.RECORDED["en"][1]  # order 35b's recorded English G1 adviser reply, as shots_adviser_desk_40.py loads it
    b36.CALLS["en"] = b36.recorded_calls(path)
    say(f"adviser reply: {path.name} chat-S1-2-adviser: {[n for n, _ in b36.CALLS['en']]}")
    b36.serve(logs)
    base = b36.BASE
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        ctx = browser.new_context(viewport={"width": 1366, "height": 768})
        page = ctx.new_page()
        watch(page)

        def tab(label, ready):
            page.click(f"nav.tabs a:text-is('{label}')")
            page.wait_for_selector(ready, state="attached")

        page.goto(base + "/customer")
        page.wait_for_selector("#cards .card")
        page.click("#cards .card[data-id=S2]")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        page.fill("#message", r27.UK_FIRST["en"])
        page.click("#send")
        page.wait_for_function(f"() => document.querySelector('#lines').textContent.includes({json.dumps(r27.UK_FIRST['en'][:30])})")
        say("1 Customer: picked Maryam (S2), started, sent one message (handed to a person)")

        tab("Staff", "#name option")
        sign_in(page)
        page.wait_for_selector("#cases li")
        m = page.evaluate(MEASURE)
        assert m["cases_panel_w"] == m["main_inner_w"] and m["sideways_px"] == 0, m
        tiles = page.evaluate("() => [...document.querySelectorAll('#cases li strong.case-who')].map((e) => e.textContent)")
        say(f"2 Staff, signed in, no case open: the cases panel {m['cases_panel_w']} px wide, main {m['main_inner_w']} px; "
            f"tiles {tiles}")

        page.locator("#cases li button").last.click()
        page.wait_for_selector("#case-view:not([hidden])")
        page.wait_for_timeout(300)
        parts = page.evaluate(PARTS)
        assert parts["cases"][0] < parts["chat"][0] < parts["reasons"][0], parts
        say(f"3 opened the case: three parts left to right (left x, width): cases {parts['cases']}, chat {parts['chat']}, "
            f"reasons and adviser {parts['reasons']}")

        # Final order 61: click a clause link. The new tab's request is read and stopped (no outside site is loaded);
        # the staff page does not leave /staff.
        outside: list[str] = []

        def stop_outside(route):
            if route.request.url.startswith(base):
                return route.continue_()
            outside.append(route.request.url)
            return route.abort()

        ctx.route("**/*", stop_outside)
        link = page.locator("#case-details .case-law a").first
        link.scroll_into_view_if_needed()
        got = link.evaluate("(a) => ({href: a.getAttribute('href'), title: a.title, target: a.target, rel: a.rel})")
        with ctx.expect_page() as opened:
            link.click()
        tab_opened = opened.value
        tab_opened.wait_for_timeout(500)
        tab_opened.close()
        ctx.unroute("**/*")
        assert got["href"].startswith("https://") and got["target"] == "_blank", got
        assert outside and outside[0] == got["href"].split("#")[0], (outside, got)
        assert page.evaluate("() => location.pathname") == "/staff", page.url
        say(f"3b clicked the clause link {link.text_content()!r} ({got['title']}): a new tab asked for {outside[0]} "
            f"(address {got['href']}, rel {got['rel']!r}); stopped there; the staff page stayed on /staff")

        page.click("#all-cases")
        page.wait_for_selector("#case-view", state="hidden")
        m = page.evaluate(MEASURE)
        assert m["cases_panel_w"] == m["main_inner_w"], m
        say(f"4 \"All cases\": the case view hidden, the grid {m['cases_panel_w']} px wide again (main {m['main_inner_w']})")

        page.locator("#cases li button").last.click()
        page.wait_for_selector("#case-view:not([hidden])")
        page.wait_for_selector("#staff-lines li")
        say("5 opened it again: the case view and its chat are back")

        page.fill("#reply-text", s46.REPLY)
        page.press("#reply-text", "Enter")
        page.wait_for_selector("#case-details form.close-form")
        page.locator("#case-details form.close-form button").scroll_into_view_if_needed()
        reach = page.evaluate("""() => { const b = document.querySelector('#case-details form.close-form button'), r = b.getBoundingClientRect();
          const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          return {in_window: r.top >= 0 && r.bottom <= innerHeight, on_top: top === b || b.contains(top),
                  thread_px: Math.round(document.querySelector('#staff-lines').getBoundingClientRect().height),
                  sideways_px: Math.max(0, document.documentElement.scrollWidth - innerWidth)}; }""")
        assert reach["in_window"] and reach["on_top"] and reach["thread_px"] >= 120 and reach["sideways_px"] == 0, reach
        say(f"6 the person replied; at 1366 x 768 \"Close the case\" is reachable {reach}")

        tab("Adviser desk", "#desk-chat:not([hidden])")
        page.wait_for_selector("#subscriber option", state="attached")
        d = page.evaluate(DESK)
        assert d["about"] and d["empty"] and d["box_visible_px"][0] <= 1 and d["box_visible_px"][1] <= 1, d
        page.fill("#question", question)
        page.click("#ask")
        page.wait_for_selector("#thread .desk-answer")
        d = page.evaluate(DESK)
        assert d["answers"] == 1 and d["verdict_lines"] and d["empty"] is None, d
        say(f"7 Adviser desk: the two lines shown, the box out of sight ({d['box_visible_px']} px, value {d['box_value']}); "
            f"asked G1: one answer, verdict lines {d['verdict_lines']}")

        page.wait_for_selector("#desk-cases li button")
        page.locator("#desk-cases li button").first.click()
        page.wait_for_selector("#case-view:not([hidden])")
        say(f"8 the desk's \"Open\" landed on {page.evaluate('() => location.pathname')} with the case open")
        ctx.close()

        # The shots: each size in a fresh context, two cases waiting.
        for width, height in SIZES:
            size = f"{width}x{height}"
            ctx = browser.new_context(viewport={"width": width, "height": height})
            pg = ctx.new_page()
            watch(pg)

            def shot(name):
                pg.wait_for_timeout(500)
                path = SHOTS / f"{name}-{size}.png"
                pg.screenshot(path=str(path))
                say(f"shot {path.relative_to(REPO).as_posix()}: {json.dumps(pg.evaluate(MEASURE))}")

            customer_case(ctx, "S2")
            customer_case(ctx, "S4")
            pg.goto(base + "/staff")
            sign_in(pg)
            pg.wait_for_function("() => document.querySelectorAll('#cases li').length >= 2")
            shot("staff-no-case")
            pg.locator("#cases li button").last.click()
            pg.wait_for_selector("#case-view:not([hidden])")
            pg.wait_for_selector("#staff-lines li")
            shot("staff-case-open")
            pg.click("nav.tabs a:text-is('Adviser desk')")
            pg.wait_for_selector("#desk-chat:not([hidden])")
            pg.wait_for_selector("#desk-cases li")
            shot("adviser-empty")
            pg.fill("#question", question)
            pg.click("#ask")
            pg.wait_for_selector("#thread .desk-answer")
            shot("adviser-answer")
            ctx.close()
        browser.close()
    say(f"failed loads: {sorted(set(failed))} ({len(failed)} in all)")
    # Excused by order 44 v2's stop 2 ruling: the browser's own ask for /favicon.ico (the site has no icon) and the
    # staff pages' "who is signed in" ask before a sign-in (GET /staff/api/me, 401).
    known = [e for e in errors if e.endswith(" at /favicon.ico") and "404" in e or e.endswith(" at /staff/api/me") and "401" in e]
    other = [e for e in errors if e not in known]
    say(f"console errors: {len(errors)}; excused {len(known)} ({sorted(set(e.split(' at ')[-1] for e in known))}); "
        f"any other: {len(other)} {other}")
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
    print(f"done: the walk passed; 12 shots in {SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
