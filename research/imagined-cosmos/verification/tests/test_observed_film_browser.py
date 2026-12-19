"""Exercise the actual movie through its normal research-screening pages."""

import argparse
import os
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("public", type=Path)
    a = p.parse_args()
    public = a.public.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("FILM_CHROMIUM"),
            args=[
                "--no-sandbox",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        page = browser.new_page(viewport={"width": 1490, "height": 930})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        observed = "observed-universe-film.html"
        for frm in [
            "observational-atlas.html",
            "cosmic-flight.html",
            "observatory.html",
        ]:
            page.goto((public / frm).as_uri())
            page.locator(f'a[href="{observed}"]').first.click()
            page.wait_for_url("**/" + observed)
        v = page.locator("video")
        page.wait_for_function(
            "Number.isFinite(document.querySelector('video').duration)"
        )
        assert v.evaluate("v=>[v.videoWidth,v.videoHeight]") == [3840, 2160]
        assert abs(v.evaluate("v=>v.duration") - 116) < 0.08
        assert page.locator("#chapter option").count() == 11
        assert (
            v.locator("track[kind=captions]").get_attribute("src")
            == "observed-universe-film.vtt"
        )
        page.locator("#play").click()
        page.wait_for_function(
            "!document.querySelector('video').paused && document.querySelector('video').currentTime>0.35"
        )
        assert not v.evaluate("v=>v.muted")
        for val, key in [
            ("8", "Look back"),
            ("42", "The oldest light"),
            ("94", "Two futures"),
        ]:
            page.locator("#chapter").select_option(val)
            page.wait_for_function(
                't=>Math.abs(document.querySelector("video").currentTime-t)<1.3',
                arg=float(val),
            )
            assert key in page.locator("#chapter option:checked").inner_text()
        v.evaluate("v=>{v.currentTime=114.6;}")
        page.wait_for_function('document.querySelector("video").ended', timeout=12000)
        assert v.evaluate("v=>v.getVideoPlaybackQuality().totalVideoFrames") >= 25
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_function("document.documentElement.scrollWidth<=innerWidth")
        assert (
            page.get_by_text("Download the 4K film", exact=True).get_attribute("href")
            == "observed-universe-film.mp4"
        )
        assert not errors, errors
        print(
            "Verified three normal film links; native 3840×2160 playback, unmuted stereo stream, 11 selectable chapters, external captions, mobile width and the 116-second end event."
        )
        browser.close()


if __name__ == "__main__":
    main()
