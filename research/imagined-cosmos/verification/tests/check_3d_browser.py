"""Exercise the actual draw calls, controls and software path of the standalone paper demo."""
import hashlib
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url = Path(sys.argv[1]).resolve().as_uri()
out = Path(sys.argv[2])
source = """
window.drawSizes = [];
if (window.WebGL2RenderingContext) {
  const original = WebGL2RenderingContext.prototype.drawArrays;
  WebGL2RenderingContext.prototype.drawArrays = function(mode,first,count) {
    if(mode===this.POINTS) window.drawSizes.push(count);
    return original.call(this,mode,first,count);
  };
}
"""
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--no-sandbox","--enable-webgl","--use-gl=angle",
                                       "--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    record = {}
    for variant, width, scheme in (("webgl",1024,"dark"),("software",360,"light")):
        page=browser.new_page(viewport={"width":width,"height":760},color_scheme=scheme)
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        init=source
        if variant=="software":
            init+="""
const getCtx=HTMLCanvasElement.prototype.getContext;
HTMLCanvasElement.prototype.getContext=function(name,...args){
 if(name==='webgl2'||name==='webgl')return null;
 return getCtx.call(this,name,...args);
};"""
        page.add_init_script(init)
        page.goto(url)
        quality=page.locator("[data-quality]").inner_text()
        assert ("WebGL2" if variant=="webgl" else "software projection") in quality, quality
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.get_by_role("button",name="Initial state").click()
        seps=page.locator('[data-metric="separation"]')
        assert seps.all_inner_texts()==["Separation 1.000×"]*2
        assert page.locator('[data-metric="rate"]').all_inner_texts()==[" · H/Hᵢ 1.000"]*2 or all(
            text.strip()=="· H/Hᵢ 1.000" for text in page.locator('[data-metric="rate"]').all_inner_texts())
        page.get_by_role("button",name="Play",exact=True).click()
        page.wait_for_function("Number(document.querySelector('input').value)>0")
        page.get_by_role("button",name="Pause",exact=True).click()
        page.locator("input").fill("200")
        assert seps.all_inner_texts()==["Separation 2.839×","Separation 3.861×"]
        page.locator("select").select_option("comoving")
        assert seps.all_inner_texts()==["Separation 1.000×"]*2
        page.locator("select").select_option("physical")
        assert seps.all_inner_texts()==["Separation 2.839×","Separation 3.861×"]
        before=page.locator("canvas").first.screenshot()
        page.get_by_role("button",name="Rotate both views right").click()
        after=page.locator("canvas").first.screenshot()
        assert hashlib.sha256(before).digest()!=hashlib.sha256(after).digest()
        box=page.locator("canvas").first.bounding_box()
        page.mouse.move(box["x"]+box["width"]*.45,box["y"]+box["height"]*.5)
        page.mouse.down()
        page.mouse.move(box["x"]+box["width"]*.56,box["y"]+box["height"]*.55,steps=4)
        page.mouse.up()
        assert page.locator("canvas").first.screenshot()!=after
        assert not errors,errors
        points=page.evaluate("Math.max(0,...window.drawSizes)")
        if variant=="webgl":
            assert points==65536 and page.evaluate("window.drawSizes.filter(n=>n===65536).length")>=2
        else:
            assert points==0
        page.screenshot(path=str(out/("scene-"+variant+".png")),full_page=True)
        record[variant]={"browser":browser.version,"reported":quality,"drawn_points_per_webgl_view":points,
                         "end_separations":seps.all_inner_texts(),"rotation_changes_pixels":True,"comoving_invariance":True,
                         "mobile_overflow":False,"javascript_errors":errors}
        page.close()
    browser.close()
(out/"browser-readback.json").write_text(json.dumps(record,indent=2)+"\n")
print(json.dumps(record))
