"""Exercise the posted and extracted player, calibrated gauge, both choices and accessibility."""

from pathlib import Path
from tempfile import TemporaryDirectory
import os, zipfile
from playwright.sync_api import sync_playwright
from test_unstruck_browser import server


def proof(page, url, offline=False):
    page.goto(url, wait_until="domcontentloaded")
    v = page.locator("#film")
    page.wait_for_function('document.querySelector("video").videoWidth===3840')
    v.evaluate('v=>{v.textTracks[0].mode="hidden";v.play();}')
    page.wait_for_function('document.querySelector("video").currentTime>.15')
    assert not v.evaluate("v=>v.muted")
    v.evaluate("v=>{v.currentTime=56.41}")
    page.wait_for_selector("#ruler:not([hidden])")
    assert v.evaluate("v=>v.paused")
    values = []
    for key in ["data", "A", "B"]:
        page.locator(f'button[data-snap="{key}"]').click()
        values.append(page.locator("#reading").inner_text())
    assert (
        "17.3507" in values[0] and "17.4794" in values[1] and "17.4672" in values[2]
    ), values
    slider = page.locator("#distance")
    slider.focus()
    old = slider.input_value()
    slider.press("ArrowLeft")
    assert slider.input_value() != old
    page.locator('#first-options [data-vote="A"]').click()
    v.evaluate("v=>{v.currentTime=132.51}")
    page.wait_for_selector("#again:not([hidden])")
    assert "Universe A" in page.locator("#prior").inner_text()
    page.locator('#second-options [data-vote="Open"]').click()
    page.locator("#edition").select_option("same-note-720p.mp4")
    page.wait_for_function('document.querySelector("video").videoWidth===1280')
    page.wait_for_function('document.querySelector("video").currentTime>132')
    v.evaluate('v=>{v.textTracks[0].mode="showing";v.currentTime=166.65;v.play()}')
    page.wait_for_selector("#summary:not([hidden])", timeout=18000)
    assert (
        "Universe A" in page.locator("#receipt").inner_text()
        and "Too close to tell" in page.locator("#receipt").inner_text()
    )
    page.wait_for_function(
        'document.querySelector("video").textTracks[0].cues?.length===23'
    )
    page.locator("#reset").click()
    page.wait_for_function('document.querySelector("video").currentTime<3')
    print(
        ("OFFLINE" if offline else "HTTP"),
        "23 native cues, UHD and mobile, measured slider, A/B snap, keyboard adjustment, both votes, restart, unmuted playback",
        flush=True,
    )


def run(root, out):
    with server((root / "public").resolve()) as origin, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ["FILM_CHROMIUM"],
            args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"],
        )
        page = browser.new_page(viewport={"width": 1400, "height": 930})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        proof(page, origin + "same-note.html")
        page.set_viewport_size({"width": 360, "height": 760})
        page.locator("#ruler-open").click()
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        page.screenshot(path=str(out / "proof/mobile-ruler.png"))
        with TemporaryDirectory() as folder:
            d = Path(folder)
            with zipfile.ZipFile(root / "public/same-note-screening.zip") as f:
                assert all(Path(n).name == n for n in f.namelist())
                f.extractall(d)
            offline = browser.new_context(offline=True)
            tab = offline.new_page()
            tab.on("pageerror", lambda e: errs.append(str(e)))
            proof(tab, (d / "same-note.html").as_uri(), True)
            offline.close()
        assert not errs, errs
        browser.close()


if __name__ == "__main__":
    import sys

    run(*map(Path, sys.argv[1:]))
