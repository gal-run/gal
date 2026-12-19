"""Exercise the actual delivered audio graph and three-dimensional flight with Chromium."""
from pathlib import Path
import hashlib
import json
import sys
from playwright.sync_api import sync_playwright

root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2])
capture="""
const connect = AudioNode.prototype.connect;
AudioNode.prototype.connect = function(target, ...rest) {
  const result=connect.call(this,target,...rest);
  if(target===this.context.destination) {
    const split=this.context.createChannelSplitter(2);
    connect.call(this,split);
    window.channels=[0,1].map(i=>{
      const a=this.context.createAnalyser();a.fftSize=8192;a.smoothingTimeConstant=0;
      connect.call(split,a,i,0);return a;
    });
    window.audioStream=this.context.createMediaStreamDestination();connect.call(this,window.audioStream);
  }
  return result;
};
window.levels=()=>window.channels.map(a=>{
  const samples=new Float32Array(a.fftSize),bins=new Float32Array(a.frequencyBinCount);
  a.getFloatTimeDomainData(samples);a.getFloatFrequencyData(bins);
  let peak=0;for(let i=1;i<bins.length;i++)if(bins[i]>bins[peak])peak=i;
  let sum=0;for(const v of samples)sum+=v*v;
  return [Math.sqrt(sum/samples.length),peak*a.context.sampleRate/a.fftSize];
});
"""
with sync_playwright() as p:
    browser=p.chromium.launch(args=["--no-sandbox","--enable-webgl","--use-gl=angle",
                                     "--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    page=browser.new_page(viewport={"width":1100,"height":640})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.add_init_script(capture)
    page.goto((root/"cosmic-flight.html").as_uri())
    assert page.title().startswith("Across the cosmic web")
    assert page.evaluate("typeof window.channels === 'undefined'")
    page.screenshot(path=out/"close.png")
    page.locator("#play").click()
    page.wait_for_function("window.channels && document.querySelector('#sound').getAttribute('aria-pressed')==='true'")
    page.wait_for_timeout(450)
    start=page.evaluate("levels()")
    assert all(0.012<rms<0.4 and 92<hz<142 for rms,hz in start),start
    page.locator("#play").click()
    page.wait_for_timeout(560)
    quiet=page.evaluate("levels()")
    assert max(v[0] for v in quiet)<0.0003,quiet
    page.locator("#timeline").fill("200")
    page.wait_for_timeout(155)
    late=page.evaluate("levels()")
    assert 290<late[0][1]<335 and 390<late[1][1]<455,late
    assert page.locator("#separation").inner_text().endswith("2.839×")
    page.locator("#branch").select_option("1")
    assert page.locator("#separation").inner_text().endswith("3.861×")
    page.screenshot(path=out/"web.png")
    page.locator("#sound").click()
    page.wait_for_timeout(560)
    assert max(v[0] for v in page.evaluate("levels()"))<0.0003
    page.locator("#timeline").fill("80")
    page.locator("#play").click()
    assert page.locator("#sound").get_attribute("aria-pressed")=="false"
    page.wait_for_timeout(350)
    assert max(v[0] for v in page.evaluate("levels()"))<0.0003
    page.locator("#play").click()
    page.set_viewport_size({"width":375,"height":724})
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert page.locator("#play").is_visible()
    page.locator("#level").fill("0")
    page.locator("#sound").click()
    page.locator("#play").click()
    page.wait_for_timeout(500)
    assert max(v[0] for v in page.evaluate("levels()"))<0.0003
    page.goto((root/"condensate-expansion-3d.html").as_uri())
    page.locator("[data-sound]").click()
    page.locator("[data-play]").click()
    page.wait_for_timeout(400)
    original=page.evaluate("levels()")
    assert min(v[0] for v in original)>.01
    page.locator("[data-play]").click()
    page.wait_for_timeout(560)
    assert max(v[0] for v in page.evaluate("levels()"))<.0003
    assert not errors,errors
    browser.close()
    report={"early_stereo_rms_hz":start,"late_stereo_rms_hz":late,"paused_rms_hz":quiet,
            "figure1_stereo_rms_hz":original,"mobile_overflow":False,"browser_errors":errors}
    (out/"sound-test.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))
