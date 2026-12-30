"""Check the production-built Circlosion page at phone, tablet and desktop widths.

No tester signup is submitted and no external HTTP service is contacted.
The test routes local built files, including the real video sources.
"""
from pathlib import Path
import mimetypes
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

DIST = Path("dist").resolve()
ARTIFACTS = Path("artifacts/circlosion")
ARTIFACTS.mkdir(parents=True, exist_ok=True)
ORIGIN = "http://circlosion.test"
TARGET = ORIGIN + "/circlosion/"

def handle(route):
    url = urlparse(route.request.url)
    if url.netloc != "circlosion.test":
        route.abort()
        return
    path = url.path.lstrip("/")
    if not path or path.endswith("/"):
        path += "index.html"
    file = DIST / path
    if file.is_file():
        route.fulfill(status=200, content_type=mimetypes.guess_type(str(file))[0]
                      or "application/octet-stream", body=file.read_bytes())
    else:
        route.fulfill(status=404, body="Not found")

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height in [(320, 568), (390, 844), (768, 1024), (1024, 768),
                          (1440, 900), (2560, 1440)]:
        page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
        page.route("**/*", handle)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(TARGET)
        page.evaluate("document.fonts.ready")
        page.locator(".hero-art").scroll_into_view_if_needed()
        page.evaluate("window.scrollTo(0,0)")
        assert page.evaluate("document.documentElement.scrollWidth === document.documentElement.clientWidth"), width
        assert page.locator(".hero-instrument img").evaluate_all(
            "(imgs)=>imgs.every(i=>i.complete&&i.naturalWidth>0)"
        ), width
        assert page.locator('.hero-instrument img, .cache-art img').evaluate_all("""imgs=>imgs.every(i=>{
            const b=i.getBoundingClientRect(), parent=i.parentElement.getBoundingClientRect();
            return Math.abs(b.width-b.height)<1 && b.top>=parent.top-1 &&
              b.bottom<=parent.bottom+1 && b.left>=parent.left-1 && b.right<=parent.right+1;
        })"""), f"Art overlaps nearby copy at {width}"
        assert page.locator('.arena-preview img').evaluate("(i)=>i.complete&&i.naturalWidth>0")
        assert page.locator("h1").inner_text().replace("\n", " ").lower() == "break the orbit."
        assert page.locator("#development").inner_text().lower().find("in development") != -1
        assert "not all in the currently available Play beta yet" in page.locator("#development").inner_text()
        assert page.locator("#arena-loop").evaluate("(e)=>e.paused&&!e.hasAttribute('src')")
        assert page.locator("#gameplay-video").evaluate("(e)=>e.paused")
        assert page.locator("#arena-motion").is_visible()
        assert page.locator("#play-trailer").is_visible()
        cta = page.locator(".actions .button")
        assert cta.evaluate("(e)=>e.getBoundingClientRect().height>=44")
        if width in (390, 1440):
            page.screenshot(path=ARTIFACTS / f"hero-{width}.png")
            page.screenshot(path=ARTIFACTS / f"page-{width}.png", full_page=True)
        cta.click()
        assert page.evaluate("location.hash") == "#beta"
        steps = page.locator(".beta-step-link")
        assert steps.count() == 2
        assert steps.nth(0).get_attribute("href") == "https://groups.google.com/g/circlosion"
        assert steps.nth(1).get_attribute("href") == "https://play.google.com/apps/testing/com.shobyde.circlosion"
        for link in steps.all():
            assert link.evaluate("(e)=>e.getBoundingClientRect().height>=44")
            assert link.get_attribute("rel") == "noopener noreferrer"
        assert "14 consecutive days" in page.locator("#beta").inner_text()
        assert page.locator('#beta a[href="/circlosion/support/"]').count() == 1
        assert page.locator('footer a[href="/circlosion/privacy/"]').count() == 1
        assert page.locator('footer a[href="/circlosion/terms/"]').count() == 1
        assert not errors, errors
        print(f"PASS {width} × {height}: no horizontal overflow; media idle; accessible CTA; exact beta links")
        page.close()

    page = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    page.route("**/*", handle)
    page.goto(TARGET + "#beta")
    assert page.evaluate("location.hash") == "#beta"
    assert page.locator("#beta").evaluate("(e)=>e.getBoundingClientRect().top>=-1 && e.getBoundingClientRect().top<100")
    page.locator("#arena-motion").click()
    assert page.locator("#arena-loop").evaluate("(e)=>e.getAttribute('src')?.endsWith('.mp4')")
    assert page.locator("#gameplay-video source").get_attribute("src").endswith(".mp4")
    print("PASS direct campaign anchor; arena playback source activates only on request")
    browser.close()
