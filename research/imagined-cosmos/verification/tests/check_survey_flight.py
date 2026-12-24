"""Check the delivered plot, ledger, redshift selection and accessibility in Chromium."""
from pathlib import Path
import json
import sys

from playwright.sync_api import sync_playwright

public,out=Path(sys.argv[1]).resolve(),Path(sys.argv[2])
with sync_playwright() as p:
    browser=p.chromium.launch(args=["--no-sandbox"])
    page=browser.new_page(viewport={"width":1440,"height":810})
    errors=[];page.on("pageerror",lambda err:errors.append(str(err)))
    page.goto((public/"cosmic-flight.html").as_uri())
    assert page.locator("h1").inner_text()=="I want to solve dark energy from a software perspective"
    assert "happiest moment" in page.locator("#story-caption").inner_text()
    page.wait_for_function("document.getElementById('m74-photo').naturalWidth > 1500")
    assert "Webb" in page.locator("#model-tag").inner_text()
    assert not page.locator("#measure-select").is_visible()
    page.screenshot(path=out/"origin.png",timeout=30000)
    page.locator("#timeline").fill("42")
    assert "Interstellar" in page.locator("#story-caption").inner_text()
    page.locator("#timeline").fill("232")
    assert "ruler" in page.locator("h1").inner_text()
    page.screenshot(path=out/"wave.png")
    page.locator("#survey-jump").click()
    page.locator("#measure-select").select_option("1")
    assert "13.588 ± 0.168" in page.locator("#separation").inner_text()
    assert "0.510" in page.locator("#epoch").inner_text()
    page.screenshot(path=out/"distance.png")
    page.locator("#open-ledger").click()
    assert page.locator("dialog").is_visible()
    assert page.locator("#measure-rows tr").count()==13
    assert page.locator("#cov-table tbody td").count()==169
    assert page.locator("#growth-rows tr").count()==4 and page.locator("#cmb-rows tr").count()==3
    assert "Union3" in page.locator("#sn-surveys").text_content()
    assert page.locator("#measure-rows tr").nth(12).inner_text().find("Transverse")>=0
    page.keyboard.press("Escape")
    assert not page.locator("dialog").is_visible()
    page.locator("#measure-select").select_option("2")
    assert "21.863 ± 0.429" in page.locator("#separation").inner_text()
    page.locator("#timeline").fill("396")
    assert "verdict" in page.locator("h1").inner_text()
    page.screenshot(path=out/"verdict.png")
    page.locator("#growth-jump").click()
    assert "structure grow" in page.locator("h1").inner_text()
    assert "1.067 / 1.046" in page.locator("#separation").inner_text()
    page.screenshot(path=out/"future.png")
    page.locator("#response-jump").click()
    assert "0.713 / 0.750" in page.locator("#separation").inner_text()
    page.screenshot(path=out/"response.png")
    assert not errors, errors
    page.set_viewport_size({"width":390,"height":800})
    page.emulate_media(reduced_motion="reduce")
    page.locator("#survey-jump").click()
    assert page.locator("#play").inner_text()=="Play flight"
    assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
    assert page.locator("#measure-select").is_visible()
    page.screenshot(path=out/"phone.png",full_page=True)
    page.locator("#origin-jump").click()
    assert "software perspective" in page.locator("h1").inner_text()
    browser.close()
    report={"source_rows":13,"growth_measurements":4,"cmb_parameters":3,"future_z":.35,"covariance_cells":169,"checked_z":.51,"mobile_width":390,
            "observed":["13.588 ± 0.168","21.863 ± 0.429"],"errors":errors}
    (out/"survey-browser.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report))
