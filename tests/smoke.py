"""Run from the repository root with Chrome and Playwright installed."""
from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    for file, motion, width in [
        ("index.html", "no-preference", 1280),
        ("index.html", "reduce", 390),
        ("static.html", "reduce", 390),
    ]:
        print(file, motion, width, flush=True)
        page = browser.new_page(reduced_motion=motion, viewport={"width": width, "height": 800})
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(Path(file).resolve().as_uri())
        assert "Alex Reifel" in page.title()
        assert page.locator("article").count() == 4
        for link in page.locator('a[href^="#"]').all():
            target = link.get_attribute("href")
            assert page.locator(target).count() == 1, target
        if file == "index.html":
            page.wait_for_selector("body.enhanced")
            glyphs = page.locator(".lock h1 span")
            assert glyphs.count() == len("Alex Reifel")
            if motion == "no-preference":
                page.wait_for_selector("body.flight")
                for glyph in glyphs.all():
                    assert "rotate(" in glyph.evaluate("el => el.style.transform")
                page.evaluate("window.scrollTo(0, document.querySelector('.journey').offsetHeight - innerHeight)")
            else:
                assert page.locator("body.flight").count() == 0
            page.wait_for_function("""() => document.querySelector('#discipline').style.opacity === '1'
                && [...document.querySelectorAll('.lock h1 span')].every(el =>
                    new DOMMatrix(getComputedStyle(el).transform).isIdentity)""")
        else:
            assert page.locator("script").count() == 0
            assert page.get_by_role("heading", name="Alex Reifel", exact=True).is_visible()
        page.evaluate("window.scrollTo(0,0)")
        page.locator('.upper a').click()
        assert page.url.endswith("#experience")
        for detail in page.locator("article details").all():
            detail.locator("summary").click()
            assert detail.get_attribute("open") is not None
        assert not errors, errors
        page.close()
    browser.close()
