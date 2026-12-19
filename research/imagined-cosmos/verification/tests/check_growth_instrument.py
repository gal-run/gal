"""Exercise the delivered MP4, redshift inspection, source ledger and mobile layout."""

from pathlib import Path
import json
import os
import sys
from playwright.sync_api import sync_playwright

public = Path(sys.argv[1]).resolve()
growth = json.loads(
    (public.parent / "verification/results/growth-response.json").read_text()
)
variant = growth["variants"]["0.5"]
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=os.environ.get("FILM_CHROMIUM"), args=["--no-sandbox"]
    )
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((public / "growth-instrument.html").as_uri())
    video = page.locator("#film")
    page.wait_for_function("film.readyState >= 2 || !!film.error")
    assert video.evaluate(
        "v=>!!v.canPlayType('video/mp4; codecs=\"avc1.42E01E, mp4a.40.2\"')"
    ), "Use an AVC/AAC-capable Chrome build via FILM_CHROMIUM."
    assert video.evaluate("v=>v.videoWidth") == 1440
    assert video.evaluate("v=>[v.videoHeight, v.duration, v.paused]") == [810, 45, True]
    page.locator("#start").click()
    page.wait_for_function("film.currentTime > .30 && !film.paused")
    page.locator("#start").click()
    assert video.evaluate("v=>v.paused")
    for value in ("6.65", "12", "17.1", "23.1", "32.25", "37.4", "0"):
        page.locator("#chapter").select_option(value)
        page.wait_for_function(
            "t => !film.seeking && Math.abs(film.currentTime-t)<.05", arg=float(value)
        )
    page.locator("#inspect").click()
    assert page.locator("#instrument").is_visible()
    for i, z in enumerate(growth["targets"]):
        rail = page.locator("#redshift")
        if z == 2.0:
            rail.press("End")
        else:
            rail.fill(f"{z:g}")
        page.wait_for_function(
            "!film.seeking && film.currentTime >= 23 && film.currentTime < 29"
        )
        value = page.locator("#readout").inner_text()
        for key in ("octic_GR", "reference_with_response"):
            assert f"{variant[key][i]:.4f}" in value, (z, value)
        assert "Computed means" in value and video.evaluate("v=>v.paused")
        time = video.evaluate("v=>v.currentTime")
        u = (time - 23) / 6
        assert abs(0.35 + 1.65 * u * u * (3 - 2 * u) - z) < 0.012, (time, z)
    rail.fill("1.23")
    assert "Linear interpolation" in page.locator("#readout").inner_text()
    page.locator("#chapter").select_option("32.25")
    page.wait_for_function("!film.seeking && Math.abs(film.currentTime-32.25)<.02")
    assert not page.locator("#instrument").is_visible()
    page.locator("summary").click()
    assert page.get_by_role("link", name="Webb image and credit").is_visible()
    assert (
        page.get_by_role("link", name="Watch the full research cut").get_attribute(
            "href"
        )
        == "cosmic-flight-research-cut.mp4"
    )
    page.set_viewport_size({"width": 390, "height": 800})
    page.emulate_media(reduced_motion="reduce")
    page.locator("#inspect").click()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert video.evaluate("v=>v.paused")
    assert not errors, errors
    print(
        "Desktop H.264 playback, seven scene options, six computed redshifts, interpolation, calipers and mobile/reduced-motion inspection verified."
    )
    browser.close()
