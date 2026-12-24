"""Open the page on a phone and a desktop size, and use every control."""

import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import sync_playwright


def exercise(page, port, width):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(f"http://127.0.0.1:{port}/", wait_until="networkidle")
    page.wait_for_function("document.querySelector('#t-runs').textContent !== '0'")
    page.evaluate("localStorage.clear()")
    page.reload(wait_until="networkidle")
    page.wait_for_function("document.querySelector('#t-runs').textContent !== '0'")
    assert page.inner_text("#dial-value") == "13%"
    page.click("#play")
    runs = page.inner_text("#t-runs")
    page.wait_for_timeout(800)
    assert page.inner_text("#t-runs") == runs, "pause did not stop the replay"
    page.fill("#ratio", "40")
    page.dispatch_event("#ratio", "input")
    assert page.inner_text("#ratio-label") == "40"
    assert page.locator("#drift div").count() == 8
    # The photograph and the typeface come from the site itself.
    assert page.evaluate("document.querySelector('.shot img').naturalWidth") > 0
    assert page.evaluate("document.fonts.check('600 40px BarlowC')")
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    assert not errors, errors


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory="docs")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as http:
        Thread(target=http.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL") or None)
            for width, height in ((390, 844), (1280, 900)):
                tab = browser.new_page(viewport={"width": width, "height": height})
                exercise(tab, http.server_port, width)
                print("passed", width)
                tab.close()
            browser.close()
        http.shutdown()
