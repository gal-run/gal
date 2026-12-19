"""Verify real media playback, paired-field inspection, render comparison and file access."""

import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

folder = Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.environ.get("FILM_CHROMIUM"), args=["--no-sandbox"]
    )
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((folder / "observatory.html").as_uri())
    page.wait_for_function("film.videoWidth === 1920 && film.readyState >= 2")
    assert page.locator("video").evaluate(
        "v=>[v.videoWidth,v.videoHeight,v.duration]"
    ) == [1920, 1080, 56]
    page.locator("#start").click()
    page.wait_for_function("film.currentTime>.25 && !film.paused")
    page.locator("#start").click()
    page.locator("#inspect").click()
    page.locator("#redshift").press("End")
    assert (
        "0.7502" in page.locator("#readout").inner_text()
        and "0.7126" in page.locator("#readout").inner_text()
    )
    page.locator("#chapter").select_option("37.2")
    page.wait_for_function("!film.seeking && Math.abs(film.currentTime-37.2)<.05")
    page.locator("#comparison summary").click()
    for name, w in [("matter", 1920), ("ring", 2240)]:
        page.locator("#pair-kind").select_option(name)
        page.wait_for_function(
            "w=>document.querySelector('#pair-one').naturalWidth===w && document.querySelector('#pair-two').naturalWidth===w",
            arg=w,
        )
        page.locator("#wipe").press("End")
        assert (
            page.locator("#pair-pictures").evaluate(
                "p=>p.style.getPropertyValue('--wipe')"
            )
            == "100%"
        )
        page.locator("#wipe").press("Home")
        assert page.locator("#wipe-value").inner_text() == "0%"
    for ext in (".blend", ".vti", ".pvsm", ".png"):
        href = page.locator(f'#comparison a[href$="{ext}"]').get_attribute("href")
        assert (folder / href).stat().st_size > 100000
    page.locator("#chapter").select_option("0")
    page.wait_for_function("!film.seeking && film.currentTime < 0.05")
    page.locator("video").evaluate("v => { v.playbackRate = 4; }")
    page.locator("#start").click()
    page.wait_for_function(
        "film.currentTime > 48 && !film.paused && !film.error", timeout=45000
    )
    page.wait_for_function(
        "film.ended && !film.error && film.currentTime === film.duration", timeout=20000
    )
    print("The browser played through the final scene to its 56-second ended event.")
    page.set_viewport_size({"width": 390, "height": 800})
    page.emulate_media(reduced_motion="reduce")
    assert page.evaluate(
        "document.documentElement.scrollWidth <= innerWidth && film.paused"
    )
    assert not errors, errors
    print(
        "Full HD 56-second playback, all four archive links, keyboard rail and split-image controls and mobile layout verified."
    )
    browser.close()
