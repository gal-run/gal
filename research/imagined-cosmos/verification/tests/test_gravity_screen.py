"""Exercise the native second chapter, numerical pitch experiment and disconnected copy."""

import os
import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from test_same_note_browser import server


def check(page, url):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url, wait_until="domcontentloaded")
    page.locator("#afterword-open").click()
    page.wait_for_function("document.getElementById('weight-film').videoWidth===3840")
    page.wait_for_function("document.getElementById('weight-film').currentTime>.1")
    film = page.locator("#weight-film")
    assert abs(film.evaluate("v=>v.duration") - 48) < 0.1
    film.evaluate("v=>{v.textTracks[0].mode='hidden'}")
    page.wait_for_function(
        "document.getElementById('weight-film').textTracks[0].cues?.length>=5"
    )
    for k, expected in (
        ("0.03", "0.739"),
        ("0.05", "0.728"),
        ("0.08", "0.708"),
        ("0.1", "0.696"),
    ):
        page.select_option("#mode-scale", k)
        msg = page.locator("#growth-output").inner_text()
        assert expected in msg and "0.750" in msg, (k, msg)
    page.locator("#tone-b").click()
    page.wait_for_function(
        "document.getElementById('tone-output').textContent.includes('0.942')"
    )
    assert "231.8" in page.locator("#tone-output").inner_text() and film.evaluate(
        "v=>v.paused"
    )
    page.locator("#tone-a").click()
    page.wait_for_function(
        "document.getElementById('tone-output').textContent.includes('1.000')"
    )
    for mode, expected in (
        ("matter", "0.9423"),
        ("tracer", "1.0000 against 1.0000"),
        ("curvature", "-0.64%"),
        ("light", "0.9863"),
        ("survey", "0.0026"),
    ):
        page.select_option("#velocity-mode", mode)
        assert expected in page.locator("#velocity-reading").inner_text()
    assert "-1.61" in page.locator("#velocity-explanation").inner_text()
    for mode, reading in (
        ("act", "0.073"),
        ("volume", "205 nearby long waves"),
        ("paired", "1.0467"),
    ):
        page.select_option("#velocity-mode", mode)
        assert reading in page.locator("#velocity-reading").inner_text()

    page.select_option("#velocity-mode", "overlap")
    assert "9.1%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "calibration")
    assert page.locator("#calibration-control").is_visible()
    for error, prediction in (("0", "3.60"), ("1", "0.83"), ("2", "0.50")):
        page.locator("#calibration-error").fill(error)
        assert prediction in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "quartic")
    assert not page.locator("#calibration-control").is_visible()
    assert "0.99" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "halo")
    assert "0.0232%" in page.locator("#velocity-reading").inner_text()
    assert "0.0366%" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#velocity-mode", "replication")
    assert page.locator("#selection-controls").is_visible()
    assert "0.0253% ± 0.0866%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#simulation-background", "denser")
    assert "0.1157% ± 0.0839%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#simulation-tracer", "subhaloes")
    assert "-1.0375%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "occupation")
    assert not page.locator("#selection-controls").is_visible()
    assert "3.29 percentage points" in page.locator("#velocity-reading").inner_text()
    page.select_option("#simulation-background", "fiducial")
    assert "5.53 percentage points" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "thinning")
    assert not page.locator("#simulation-controls").is_visible()
    assert "0.1113%" in page.locator("#velocity-reading").inner_text()
    assert "0.00095%" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#velocity-mode", "hidden")
    assert page.locator("#redshift-control").is_visible()
    page.locator("#hidden-redshift").fill("1.4")
    assert "0.0000%" in page.locator("#velocity-reading").inner_text()
    page.locator("#hidden-redshift").fill("1.55")
    assert "0.4436%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "redshift-anchor")
    assert page.locator("#anchor-control").is_visible()
    assert "3.426%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#anchor-epochs", "anchor_near_onset")
    assert "0.944%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#anchor-bias", "quartic")
    assert "4.613%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "large-z2-test")
    assert "estimators met the accuracy criterion" in page.locator("#velocity-reading").inner_text()
    assert "0.0366%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "staggered-z2")
    assert page.locator("#staggered-controls").is_visible()
    assert "98.43%" in page.locator("#velocity-reading").inner_text()
    assert "0.0366%" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#staggered-sampling", "first")
    assert "0.01%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#staggered-wave", "0.10")
    assert "100.00%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "staggered-z2-realized")
    assert "of 2 full-volume estimators" in page.locator("#velocity-reading").inner_text()
    assert "262,144" in page.locator("#velocity-explanation").inner_text()
    assert "0.0366%" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#velocity-mode", "joint-halo")
    assert page.locator("#joint-halo-controls").is_visible()
    assert "<0.0001%" in page.locator("#velocity-reading").inner_text()
    assert "10,648" in page.locator("#velocity-explanation").inner_text()
    assert "0.0366%" in page.locator("#velocity-explanation").inner_text()
    assert "0.7142%" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#joint-halo-method", "band")
    assert "0.1553%" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "window-cutoff")
    assert page.locator("#window-cutoff-controls").is_visible()
    assert "10,648" in page.locator("#velocity-explanation").inner_text()
    assert "0.0366%" in page.locator("#velocity-explanation").inner_text()
    assert page.locator("#velocity-reading").inner_text()
    page.select_option("#window-wavelength", "narrow")
    page.select_option("#window-faces", "periodic")
    page.select_option("#window-evidence", "combined")
    assert "known halo response" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#window-phase", "large")
    assert "4,096" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#velocity-mode", "halo-weights")
    assert page.locator("#halo-weight-controls").is_visible()
    assert "6,667" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#halo-weight-rule", "equal")
    assert "698" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#halo-weight-sample", "uniform")
    assert "8,495" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#velocity-mode", "potential-closure")
    assert page.locator("#potential-controls").is_visible()
    assert "0.836 against 1.000" in page.locator("#velocity-reading").inner_text()
    page.select_option("#potential-redshift", "2")
    assert "0.989 against 1.000" in page.locator("#velocity-reading").inner_text()
    page.select_option("#velocity-mode", "time-potential")
    assert page.locator("#clock-experiment-controls").is_visible()
    assert "0.908 against 1.000" in page.locator("#velocity-reading").inner_text()
    before = page.locator("#clock-pair").inner_text()
    side_a = page.locator("#clock-side-a").inner_text()
    page.locator("#clock-radial-speed").evaluate(
        "(input) => {input.value = -input.value; input.dispatchEvent(new Event('input'));}"
    )
    assert before == page.locator("#clock-pair").inner_text()
    assert side_a == page.locator("#clock-side-b").inner_text()
    page.select_option("#clock-survey", "CMASS")
    assert "0.946 against 1.000" in page.locator("#velocity-reading").inner_text()
    assert "1.84%" in page.locator("#velocity-explanation").inner_text()
    page.select_option("#velocity-mode", "nearby-vacuum")
    assert "0.40σ" in page.locator("#velocity-reading").inner_text()
    assert "1.50" in page.locator("#vacuum-current-bound").inner_text()
    page.locator("#vacuum-shift").evaluate(
        "(input) => {input.value = 4; input.dispatchEvent(new Event('input'));}"
    )
    assert "4.00" in page.locator("#vacuum-current-bound").inner_text()
    assert "5.00" in page.locator("#vacuum-current-gr").inner_text()
    page.select_option("#nearby-camera", "optical")
    assert "2.08σ" in page.locator("#velocity-reading").inner_text()
    assert "902" in page.locator("#velocity-explanation").inner_text()
    page.locator("#return-feature").click()
    assert not page.locator("#gravity").is_visible()
    page.select_option("#edition", "same-note-720p.mp4")
    page.locator("#afterword-open").click()
    page.wait_for_function("document.getElementById('weight-film').videoWidth===1280")
    assert page.evaluate("document.getElementById('film').paused")
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors


def run(root, out):
    with server((root / "public").resolve()) as url, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ["FILM_CHROMIUM"],
            args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"],
        )
        page = browser.new_page(viewport={"width": 1400, "height": 950})
        check(page, url + "same-note.html")
        with (
            TemporaryDirectory() as folder,
            zipfile.ZipFile(root / "public/same-note-screening.zip") as f,
        ):
            assert all(Path(n).name == n for n in f.namelist())
            f.extractall(folder)
            ctx = browser.new_context(offline=True)
            check(ctx.new_page(), (Path(folder) / "same-note.html").as_uri())
            ctx.close()
        browser.close()
    print(
        "Live server and disconnected ZIP: 3840/1280 playback, native captions, four scales, measured ratios, two tones and return to feature."
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
