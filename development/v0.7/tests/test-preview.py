"""Browser smoke test for the local documentation UI, without network or playback."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[3]
with sync_playwright() as p:
    executable = os.environ.get("DOT_PREVIEW_CHROMIUM")
    b = p.chromium.launch(**({"executable_path": executable} if executable else {}), args=["--no-sandbox", "--disable-gpu"])
    for width, height in [(360, 800), (480, 800), (1280, 920)]:
        pg = b.new_page(viewport={"width": width, "height": height})
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto((root / "docs/index.html").as_uri())
        assert pg.get_by_role("heading", name="Music", exact=True).is_visible()
        pg.locator("input[type=range]").fill("76")
        assert "76%" in pg.locator("#view").inner_text()
        pg.get_by_role("button", name="Store", exact=True).click()
        pg.get_by_role("button", name="Refresh GitHub catalog").click()
        pg.get_by_role("button", name="DOT Home v0.7 (TEST) · verify APK").click()
        assert pg.locator("dialog").is_visible()
        pg.click("#cancel")
        pg.get_by_role("button", name="Simulate corrupted APK").click()
        assert "Rejected" in pg.locator("#message").inner_text()
        pg.get_by_role("button", name="Download DOT Home v0.7 (TEST)").click()
        pg.click("#install")
        assert "handoff" in pg.locator("#message").inner_text()
        pg.get_by_role("button", name="Device", exact=True).click()
        pg.get_by_role("button", name="Wi-Fi", exact=True).click()
        assert "stock Wi-Fi" in pg.locator("#message").inner_text()
        pg.get_by_role("button", name="Apps", exact=True).click()
        pg.get_by_role("button", name="File Management", exact=True).click()
        assert "File Management" in pg.locator("#message").inner_text()
        assert pg.evaluate("document.documentElement.scrollWidth") <= width
        assert not errors, errors
        pg.get_by_role("button", name="Player", exact=True).click()
        assert pg.locator("input[type=range]").input_value() == "76"
        pg.close()
        print(f"Preview {width}x{height}: PASS")
    b.close()
