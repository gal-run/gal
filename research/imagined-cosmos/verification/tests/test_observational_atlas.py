"""Exercise the real WebGL sky, linked views, survey filters and measurement inspector."""

import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
import os


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("public", type=Path)
    ap.add_argument("--shot", type=Path)
    a = ap.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("FILM_CHROMIUM"),
            args=[
                "--no-sandbox",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        page = browser.new_page(
            viewport={"width": 1440, "height": 900}, device_scale_factor=1
        )
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((a.public.resolve() / "observational-atlas.html").as_uri())
        page.wait_for_function(
            "document.querySelector('#orb').dataset.sightlines > 1000"
        )
        canvas = page.locator("#orb")
        pixels = canvas.evaluate(
            """c=>{const g=c.getContext('webgl');if(!g)return 0;const a=new Uint8Array(c.width*c.height*4);g.readPixels(0,0,c.width,c.height,g.RGBA,g.UNSIGNED_BYTE,a);let n=0;for(let i=3;i<a.length;i+=4)if(a[i]>5)n++;return n;}"""
        )
        assert pixels > 70000, pixels
        if a.shot:
            page.screenshot(path=str(a.shot), type="jpeg", quality=88)
        assert (
            "13.5876" in page.locator("#value").inner_text()
            and "Held-out" in page.locator("#coord").inner_text()
        )
        orig = canvas.get_attribute("data-rotation")
        canvas.press("ArrowRight")
        assert orig != canvas.get_attribute("data-rotation")
        page.locator("#probe").select_option("pantheonplus")
        assert "RA " in page.locator("#coord").inner_text()
        page.locator("#rowdetail summary").click()
        assert "zHDERR" in page.locator("#rawrow").inner_text()
        page.locator("#probe").select_option("desdovekie")
        assert canvas.get_attribute("data-sightlines") == "0"
        page.locator("#search").fill("no object with this id")
        assert "No matching" in page.locator("#value").inner_text()
        page.locator("#probe").select_option("union3")
        assert page.locator("#row option").count() == 22
        page.locator("#probe").select_option("shear")
        assert (
            page.locator("#row option").count() == 227
            and "arcmin" in page.locator("#coord").inner_text()
        )
        page.locator("#probe").select_option("camTE")
        assert page.locator("#row option").count() == 1971
        page.locator("#probe").select_option("growthModel")
        assert "forecast" in page.locator("#use").inner_text().lower()
        page.locator("#probe").select_option("bao")
        page.locator("#zmax").fill("0.3")
        page.locator("#zmax").press("Tab")
        assert page.locator("#row option").count() == 1
        page.locator("#skyMode").click()
        box = canvas.bounding_box()
        canvas.click(position={"x": box["width"] * 0.55, "y": box["height"] * 0.47})
        assert "RA " in page.locator("#skyread").inner_text()
        page.locator("#radial").select_option("linear")
        assert "Linear" in page.locator("#geometry").inner_text()
        for entry in ["condensate-expansion-3d.html", "cosmic-flight.html"]:
            page.goto((a.public.resolve() / entry).as_uri())
            page.locator('a[href="#observations"]').click()
            frame = page.frame_locator("#observations iframe")
            frame.locator("#probe").select_option("lens4")
            assert frame.locator("#row option").count() == 9
            page.locator('#observations a[href="#"]').click()
            assert not page.locator("#observations").is_visible()
        page.goto((a.public.resolve() / "observational-atlas.html").as_uri())
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_function("document.documentElement.scrollWidth<=innerWidth")
        assert not errors, errors
        print(
            "Real WebGL pixels",
            pixels,
            "both in-model entry points, seven layer families, redshift controls, sky picking, predicted values, catalog search and mobile width verified.",
        )
        browser.close()


if __name__ == "__main__":
    main()
