import os
import subprocess
import sys

from playwright.sync_api import sync_playwright

p = subprocess.Popen(
    [sys.executable, "-m", "synapse", "--demo", "--no-browser"],
    stdout=subprocess.PIPE,
    text=True,
)
try:
    url = p.stdout.readline().split()[0]
    with sync_playwright() as w:
        b = w.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        t = b.new_page()
        errors = []
        t.on("pageerror", lambda e: errors.append(str(e)))
        t.goto(url)
        t.wait_for_selector(".node", timeout=4000)
        t.set_viewport_size({"width": 1440, "height": 1000})
        t.screenshot(path="preview.png", full_page=True)
        assert t.locator(".node").count() == 10
        t.locator(".node circle:nth-of-type(3)").first.click(force=True)
        assert "File inspector" in t.inner_text("#side")
        t.fill("#search", "orders.py")
        t.click("#run")
        assert "4 of 4" in t.inner_text("#status")
        t.click("#reset")
        for i in range(8):
            t.click(f'[data-tab="{i}"]')
        t.click('[data-tab="4"]')
        t.click('[data-history="0"]')
        t.locator("#status").filter(has_text="Replay").wait_for(timeout=4000)
        assert "Replay" in t.inner_text("#status")
        t.click("#tilt")
        t.screenshot(path="orbit.png", full_page=True)
        before = t.locator(".node").last.get_attribute("transform")
        t.mouse.move(300, 500)
        t.mouse.down()
        t.mouse.move(430, 520)
        t.mouse.up()
        assert before != t.locator(".node").last.get_attribute("transform")
        with t.expect_download(timeout=3000) as result:
            t.click("#generate")
        assert "test_baseline" in result.value.path().read_text()
        t.click("#reset")
        assert not errors
        with t.expect_download():
            t.click("#export")
        t.set_viewport_size({"width": 390, "height": 844})
        assert t.evaluate("document.body.scrollWidth") == 390
        b.close()
finally:
    p.terminate()
