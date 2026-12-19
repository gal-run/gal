"""Record the scientific canvas and its chapter text with the live browser's stereo mix."""
import base64
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url = Path(sys.argv[1]).resolve().as_uri()
out = Path(sys.argv[2])
width, height = 1440, 810
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-background-timer-throttling"])
    page = browser.new_page(viewport={"width":width, "height":height}, device_scale_factor=1)
    page.add_init_script("""
      const connect=AudioNode.prototype.connect;
      AudioNode.prototype.connect=function(node,...rest){
        const result=connect.call(this,node,...rest);
        if(node===this.context.destination){
          window.recordAudio=this.context.createMediaStreamDestination();
          connect.call(this,window.recordAudio);
        }
        return result;
      };
    """)
    page.goto(url)
    page.locator("#sound").click()
    page.wait_for_timeout(550)
    page.evaluate("""() => {
      const scene=document.querySelector('canvas'),dest=document.createElement('canvas');
      const w=1440,h=810;dest.width=w;dest.height=h;
      const ctx=dest.getContext('2d',{alpha:false}),stream=dest.captureStream(30);
      stream.addTrack(window.recordAudio.stream.getAudioTracks()[0]);
      const recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8,opus',videoBitsPerSecond:3200000});
      const chunks=[];recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
      window.recorded=new Promise(resolve=>recorder.onstop=()=>{
        const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);
        reader.readAsDataURL(new Blob(chunks,{type:'video/webm'}));
      });
      const text=id=>document.getElementById(id).textContent;
      function wrap(words,x,y,max,dy) {
        let line='';
        for(const word of words.split(/ +/)){
          const next=line?line+' '+word:word;
          if(line&&ctx.measureText(next).width>max){ctx.fillText(line,x,y);line=word;y+=dy;}else line=next;
        }
        if(line)ctx.fillText(line,x,y);
        return y+dy;
      }
      function paint(){
        const frame=Number(document.getElementById('timeline').value);
        const survey=frame>200, opening=frame<33;
        ctx.drawImage(scene,0,0,w,h);
        const grad=ctx.createLinearGradient(0,0,w*.64,0);
        grad.addColorStop(0,'rgba(3,8,17,.74)');grad.addColorStop(.73,'rgba(3,8,17,.24)');grad.addColorStop(1,'rgba(3,8,17,0)');
        ctx.fillStyle=grad;ctx.fillRect(0,0,w*.64,h);
        const foot=ctx.createLinearGradient(0,h*.74,0,h);
        foot.addColorStop(0,'rgba(4,10,20,0)');foot.addColorStop(1,'rgba(4,10,20,.97)');
        ctx.fillStyle=foot;ctx.fillRect(0,h*.74,w,h*.26);
        const pad=72;
        ctx.fillStyle='#eedbc2';ctx.font='500 19px system-ui';ctx.fillText('IMAGINED COSMOS',pad,58);
        ctx.textAlign='right';ctx.fillStyle='#aec3c6';ctx.font='16px system-ui';
        ctx.fillText(frame<55?'WEBB  /  M74':frame>=400?'GROWTH  /  FORECAST':survey?'DESI DR2  /  OBSERVATIONS':'FIGURE 1  /  MODEL SPACE',w-pad,58);ctx.textAlign='left';
        const breaks=[0,33,56,58,136,201,251,345,400,452];
        const last=Math.max(...breaks.filter(v=>v<=frame)), progress=Math.min(1,(frame-last+1)/4);
        ctx.save();ctx.globalAlpha=.35+.65*progress;
        const y=survey?h*.287:opening?h*.37:h*.49;
        ctx.fillStyle='#efc694';ctx.font='500 16px system-ui';ctx.fillText(text('chapter'),pad,y);
        ctx.fillStyle='#fff1dc';ctx.font=(opening?'55':'60')+'px Georgia,serif';
        let next=wrap(text('title'),pad,y+68,survey?575:opening?670:715,65);
        ctx.fillStyle='#d7e0e2';ctx.font='22px system-ui';
        wrap(text('story-caption'),pad,next+1,survey?566:650,32);ctx.restore();
        ctx.fillStyle='#e9c99f';ctx.font='19px system-ui';
        ctx.fillText(text('model-tag')+'     ·     '+text('epoch')+'     ·     '+text('separation'),pad,745);
        if(survey&&frame>258&&frame<340){
          ctx.fillStyle='#bed8d7';ctx.font='16px system-ui';ctx.fillText(text('survey-detail'),pad,712);
        }
        ctx.fillStyle='#465359';ctx.fillRect(pad,773,w-2*pad,1);
        ctx.fillStyle=survey?'#83cbd0':'#eccb9f';ctx.fillRect(pad,772,Math.max(2,(w-2*pad)*frame/510),2);
        if(recorder.state==='recording')requestAnimationFrame(paint);
      }
      recorder.start(1000);paint();window.finishMovie=()=>recorder.stop();
    }""")
    page.locator("#play").click()
    page.wait_for_function("document.querySelector('#play').textContent==='Replay flight'", timeout=95000)
    page.wait_for_timeout(500)
    page.evaluate("finishMovie()")
    raw = base64.b64decode(page.evaluate("recorded"), validate=True)
    (out/"flight.webm").write_bytes(raw)
    print("Recorded", len(raw), "bytes")
    browser.close()
