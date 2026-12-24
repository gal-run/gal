(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const video = byId("film"), chapter = byId("chapters"), gate = byId("gate");
  const answers = [null, null], marks = evidence.choices;
  const names = {A:"Universe A", B:"Universe B", open:"Too close to tell"};
  let blind = false, pending = null, revealed = false, sound = null, soundRun = 0, voices = [];
  function time(t) { const sec = Math.floor(Math.max(0, t)); return Math.floor(sec / 60) + ":" + String(sec % 60).padStart(2,"0"); }
  function play() { const result = video.play(); if (result) result.catch(() => {}); }
  function auditionEnd() {
    soundRun++;
    for (const voice of voices) { try { voice.osc.stop(); } catch (_) {} voice.gain.disconnect(); }
    voices = [];
    document.querySelectorAll("[data-tone]").forEach(b => b.setAttribute("aria-pressed", "false"));
    byId("hearing").textContent = "";byId("gate-listening").textContent="";
  }
  function closeLab() {
    revealed = false; byId("lab").hidden = true; byId("labLink").setAttribute("aria-expanded","false");
    byId("labLink").textContent = "Explore the ending"; auditionEnd();
  }
  function openLab(focus = false) {
    if (!revealed) {
      revealed = true; byId("lab").hidden = false; byId("labLink").setAttribute("aria-expanded","true");
      byId("labLink").textContent = "Close the experiment";
      for (const n of ["fieldA","fieldB"]) { const img=byId(n); if (!img.hasAttribute("src")) img.src=img.dataset.src; }
      updateTone(); compare();
    }
    if (focus) byId("lab-title").focus();
  }
  byId("labLink").onclick = () => { if (revealed) closeLab(); else openLab(true); };
  function reset(mode) {
    blind = mode; pending = null; answers.fill(null); gate.hidden = true; video.controls = true;
    const history=byId("history"); history.textContent="";history.hidden = true; closeLab();
    if (video.readyState && video.currentTime > .05) video.currentTime=0;
    play();
  }
  byId("blind").addEventListener("click",() => reset(true));
  byId("watch").addEventListener("click",() => reset(false));
  byId("full").onclick = () => {
    const stage=byId("stage");
    if(document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else if(stage.requestFullscreen) stage.requestFullscreen().catch(() => {});
    else if(video.webkitEnterFullscreen) video.webkitEnterFullscreen();
  };
  function hold(j) {
    pending = j; video.pause();
    if (document.fullscreenElement === video) document.exitFullscreen().catch(() => {});
    if (video.webkitDisplayingFullscreen && video.webkitExitFullscreen) video.webkitExitFullscreen();
    video.controls=false;
    if(Math.abs(video.currentTime-marks[j]) > .18) video.currentTime=marks[j];
    byId("gate-kicker").textContent=j===0 ? "First choice · distances" : "Second choice · growth";
    byId("gate-title").textContent=j===0 ? "Which universe would you choose?" : "Would you change your mind?";
    byId("gate-copy").textContent=j===0 ?
      "The measured distance is 17.351 ± 0.180. A predicts 17.479 and B predicts 17.467." :
      "Your first answer was “"+names[answers[0]]+"”. Their growth means at z = 2 are 0.750 and 0.713. We still need the measurement.";
    byId("listen-z").value=j===0?"distance":"growth"; updateTone();
    gate.hidden=false; byId("gate-title").focus({preventScroll:true});
  }
  function sync() {
    const t=video.currentTime || 0;
    byId("position").value = time(t)+" / "+time(video.duration || evidence.end);
    let selected=0; for(let i=1;i<chapter.options.length;i++) if(Number(chapter.options[i].value)<=t+.03) selected=i;
    chapter.selectedIndex=selected;
    if(blind && pending===null) {
      const j=marks.findIndex((m,i)=>answers[i]===null && t+.012>=m);
      if(j>=0) { hold(j);return; }
    }
    if(t>=119 && (!blind || answers[1]!==null) && !byId("labLink").dataset.offered) {
      byId("labLink").dataset.offered="yes";
    }
  }
  gate.querySelectorAll("button[data-answer]").forEach(button=>button.addEventListener("click",()=>{
    if(pending===null) return;
    const j=pending; answers[j]=button.dataset.answer; pending=null;
    gate.hidden=true; video.controls=true;
    const h=byId("history");h.hidden=false;h.textContent="First choice · "+names[answers[0]]+(j===1?" · Second choice · "+names[answers[1]]:"");
    video.focus({preventScroll:true}); play();
  }));
  chapter.onchange=()=>{
    if(pending!==null) { gate.querySelector("[data-answer]").focus();return; }
    const target=Number(chapter.value);
    const uncast=marks.findIndex((m,i)=>answers[i]===null && target>=m);
    if(blind && uncast>=0) { hold(uncast);return; }
    video.currentTime=target;sync();if(pending===null)play();
  };
  for(const e of ["loadedmetadata","seeking","seeked","timeupdate","ended"]) video.addEventListener(e,sync);
  video.addEventListener("play",()=>{auditionEnd();if(pending!==null)video.pause();});
  video.addEventListener("ended",()=>openLab(false));
  function wipe() {
    const v=Number(byId("wipe").value);
    byId("fieldA").style.clipPath="inset(0 "+(100-v)+"% 0 0)";byId("seam").style.left=v+"%";
    byId("wipe").setAttribute("aria-valuetext",v+" percent of Universe A visible");
  }
  byId("wipe").addEventListener("input",wipe);wipe();
  function frequencies() {
    const k=byId("listen-z").value;
    const pair=evidence.tones[k];return {A:220*pair[0]/pair[1],B:220};
  }
  function updateTone() {
    const f=frequencies(), delta=Math.abs(f.A-f.B);
    byId("tone-info").textContent="B is tuned to 220 Hz. A is "+f.A.toFixed(2)+" Hz. Their pitch ratio equals their model prediction ratio. Together they beat "+(delta<.005?"less than 0.01":delta.toFixed(2))+" times per second.";
  }
  byId("listen-z").onchange=()=>{auditionEnd();updateTone();};
  byId("quiet").onclick=auditionEnd;
  async function audition(button) {
    auditionEnd(); const which=button.dataset.tone, run=soundRun;
    const Device=window.AudioContext || window.webkitAudioContext;
    if(!Device) {byId("hearing").textContent="Audio synthesis is unavailable in this browser. The frequencies are shown above.";return;}
    if(!sound) sound=new Device();
    try { await sound.resume(); } catch (_) {byId("hearing").textContent="Use the film soundtrack or the frequency readout.";return;}
    if(run!==soundRun)return;
    video.pause();
    const now=sound.currentTime, f=frequencies();
    const keys=which==="both"?["A","B"]:[which];
    for(const key of keys) {
      const osc=sound.createOscillator(),gain=sound.createGain();
      osc.type="sine";osc.frequency.setValueAtTime(f[key],now);
      gain.gain.setValueAtTime(.0001,now);gain.gain.exponentialRampToValueAtTime(.10,now+.09);
      gain.gain.setValueAtTime(.10,now+3.60);gain.gain.exponentialRampToValueAtTime(.0001,now+4);
      osc.connect(gain);gain.connect(sound.destination);osc.start(now);osc.stop(now+4.02);
      voices.push({osc,gain});
    }
    button.setAttribute("aria-pressed","true");
    byId("hearing").textContent=which==="both"?"Sounding both model tones together.":"Sounding Universe "+which+".";
    if(pending!==null)byId("gate-listening").textContent="A "+f.A.toFixed(2)+" Hz · B "+f.B.toFixed(2)+" Hz. Both tones are sounding.";
    window.setTimeout(()=>{if(run===soundRun)auditionEnd();},4070);
  }
  document.querySelectorAll("[data-tone]").forEach(b=>b.addEventListener("click",()=>audition(b)));
  function compare() {
    const z=Number(byId("trial").value), precision=byId("precision").value, bands=evidence.predictive[precision], inside=[];
    byId("trial-number").textContent=z.toFixed(3);
    byId("trial").setAttribute("aria-valuetext","Hypothetical ratio "+z.toFixed(3));
    for(const key of ["A","B"]) {
      const [lo,hi]=bands[key];byId("band"+key).textContent=key+"   "+lo.toFixed(3)+" to "+hi.toFixed(3);
      if(z>=lo && z<=hi)inside.push(key);
    }
    let text;
    if(inside.length===2)text="This hypothetical result falls inside both 95% ranges.";
    else if(inside.length===1)text="This hypothetical result falls inside the range for "+inside[0]+" and outside the other model’s range.";
    else text="This hypothetical result falls outside both 95% ranges. Both versions would face a discrepancy.";
    byId("trial-result").value=text;
  }
  byId("trial").addEventListener("input",compare);byId("precision").addEventListener("change",compare);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)auditionEnd();});
  sync();
})();
