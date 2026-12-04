"""Final order 71, step 6: the shots, from the mock (in-process server, mock model, a passcode made for tests; no model
call, no spend). SYNTHETIC operator, subscribers and numbers. Writes docs/report-back/order71-shots/*.png and prints one
line per shot with the sideways overflow of the page, the body and the Evidence pane, in pixels.

    uv run --no-project --python .venv/Scripts/python.exe --with playwright==1.57.0 python docs/report-back/order71/shots71.py
"""
from __future__ import annotations

import socket
import tempfile
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "tests")]

import uvicorn  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

import test_fit_screens_65 as fit  # noqa: E402
import test_judges_42 as t42  # noqa: E402
import test_server_25a as t25a  # noqa: E402
from onyx import server  # noqa: E402
from onyx.model import MockModel  # noqa: E402

OUT = REPO / "docs" / "report-back" / "order71-shots"
W71 = t42.W71
SIDEWAYS = """() => {
  const pane = document.getElementById("pane");
  return [Math.max(0, document.documentElement.scrollWidth - innerWidth),
          Math.max(0, document.body.scrollWidth - document.body.clientWidth),
          pane ? Math.max(0, pane.scrollWidth - pane.clientWidth) : 0];
}"""


def start() -> str:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    settings = server.Settings(out=Path(tempfile.mkdtemp(prefix="shots71-")), mode="mock")  # logs outside the repo
    app = server.App(settings, model_factory=lambda: MockModel(fit.reply),
                     build_retriever=lambda: t25a.tls._retriever("4.3", "4.4", "4.10", "4.22.1"), passcode=t25a.PASS)
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", access_log=False))
    threading.Thread(target=srv.run, daemon=True).start()
    for _ in range(100):
        if srv.started:
            break
        time.sleep(0.1)
    return f"http://127.0.0.1:{port}"


def fold(page, name):
    btn = page.locator(".fold-btn", has_text=name).first
    btn.click()
    btn.scroll_into_view_if_needed()
    return btn


def main() -> int:
    base = start()
    OUT.mkdir(parents=True, exist_ok=True)
    shots = [
        ("1-gaps-fold1-more", "/judges/#gaps", [("fold", W71["G0"]), ("more", W71["G3"]), ("top", W71["G0"])]),
        ("2-gaps-fold2", "/judges/#gaps", [("fold", W71["F0"])]),
        ("3-gaps-fold3", "/judges/#gaps", [("fold", W71["H0"])]),
        ("4-ai-off", "/judges/#errors", [("fold", W71["A0"]), ("more", W71["A4"]), ("top", W71["A0"])]),
        ("5-dimensions", "/judges/#standards", [("fold", "All 13 Readiness 2.0 dimensions")]),
        ("6-replay-S2-3", "/replay/#S2-3", []),
        ("7-replay-model-down", "/replay/#model-down-S2", []),
    ]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(fit.CHROME))
        for width, height in ((1920, 1080), (390, 844)):
            for name, path, acts in shots:
                ctx = b.new_context(viewport={"width": width, "height": height}, base_url=base)
                page = ctx.new_page()
                errors = []
                page.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
                page.goto(path, wait_until="networkidle")
                page.evaluate("document.fonts.ready")
                for kind, label in acts:
                    if kind == "fold":
                        fold(page, label)
                    elif kind == "more":
                        page.locator(".more-btn", has_text=label).click()
                    else:
                        page.locator(".fold-btn", has_text=label).first.evaluate("e => e.scrollIntoView()")
                file = OUT / f"{name}-{width}x{height}.png"
                page.screenshot(path=str(file))
                side = page.evaluate(SIDEWAYS)
                print(f"{file.relative_to(REPO).as_posix()}: sideways page {side[0]} px, body {side[1]} px, "
                      f"pane {side[2]} px; console errors and warnings {len(errors)}", flush=True)
                ctx.close()
        b.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
