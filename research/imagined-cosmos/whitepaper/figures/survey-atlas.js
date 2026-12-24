/* The acoustic shell is a schematic. The distance plot uses the released summary likelihood. */
function createSurveyAtlas(study, canvas, companions) {
  "use strict";
  const $ = id => document.getElementById(id);
  const labels = {DV_over_rs:"Dᵥ / r_d", DM_over_rs:"Dₘ / r_d", DH_over_rs:"Dₕ / r_d"};
  const longNames = {DV_over_rs:"Volume-averaged distance", DM_over_rs:"Transverse distance", DH_over_rs:"Radial Hubble distance"};
  const tint = {paper:"#f3eddd",muted:"#a9bac7",gold:"#f1bd73",blue:"#80d8dd",violet:"#b5a7e9"};
  const data = study.observations.map((point, i) => {
    const group = study.constant.findIndex(f => f.rows.includes(i));
    const c = study.constant[group], h = study.variants["0.5"].folds[group], j = c.rows.indexOf(i);
    return {...point, group, reference:c.mean[j], octic:h.mean[j], referenceSD:c.predictive_sd[j],
            octicSD:h.predictive_sd[j], short:labels[point.kind], label:longNames[point.kind]};
  });
  const clamp = v => Math.max(0,Math.min(1,v));
  function smooth(a,b,x) { const f=clamp((x-a)/(b-a)); return f*f*(3-2*f); }
  let chosen = 1, holdSelection = false, hits = [];
  const shell = Array.from({length:1150}, (_,i) => {
    const y = 1 - 2*(i+.5)/1150, phi=i*Math.PI*(3-Math.sqrt(5));
    const r=Math.sqrt(1-y*y);
    return [r*Math.cos(phi),y,r*Math.sin(phi),Math.sin(i*520.71)*.5+.5];
  });
  const options = $("measure-select");
  function number(x){return x.toFixed(3);}
  function metric(text){return document.createTextNode(text);}
  function cell(row, value, tag="td") {const c=document.createElement(tag);c.append(metric(value));row.append(c);return c;}
  data.forEach((point,i)=>{
    options.add(new Option("z "+point.z.toFixed(3)+" · "+point.label,i));
    const tr=document.createElement("tr");
    cell(tr,point.z.toFixed(3),"th").scope="row";
    cell(tr,point.label);cell(tr,number(point.value)+" ± "+number(point.sigma));
    cell(tr,number(point.reference)+" ± "+number(point.referenceSD));
    cell(tr,number(point.octic)+" ± "+number(point.octicSD));$("measure-rows").append(tr);
  });
  companions.growth.forEach(row=>{
    const tr=document.createElement("tr");cell(tr,row.tracer,"th");cell(tr,row.z.toFixed(3));
    cell(tr,row.value.toFixed(4)+" ± "+row.sigma.toFixed(4));$("growth-rows").append(tr);
  });
  companions.cmb.forEach(row=>{
    const tr=document.createElement("tr");cell(tr,row.name,"th");
    cell(tr,row.value.toPrecision(6)+" ± "+row.sigma.toPrecision(3));$("cmb-rows").append(tr);
  });
  $("sn-surveys").textContent=companions.sn.map(s=>s.name+" · "+s.count+" "+(s.binned?"published bins":"selected entries")+" ("+s.knots+" interpolation nodes)").join(". ")+".";
  const future=companions.forecast.variants["0.5"], target=future.reduce((a,b)=>a.bits_1pct>b.bits_1pct?a:b);
  const match=companions.response.variants["0.5"];
  const matrix=$("cov-table");
  const head=matrix.createTHead().insertRow();cell(head,"i","th");
  data.forEach((_,i)=>cell(head,String(i+1),"th").scope="col");
  const body=matrix.createTBody();
  study.covariance.forEach((row,i)=>{
    const tr=body.insertRow();cell(tr,String(i+1),"th").scope="row";
    row.forEach((v,j)=>{
      const corr=v/(data[i].sigma*data[j].sigma);
      const td=cell(tr,v===0?"0":v.toPrecision(3));td.title=data[i].label+" × "+data[j].label+"; correlation "+corr.toFixed(3);
      td.style.backgroundColor=corr<0?"rgba(196,151,230,"+Math.abs(corr)*.42+")":"rgba(74,167,171,"+Math.abs(corr)*.43+")";
    });
  });
  const dialog=$("measurement-ledger");
  $("open-ledger").addEventListener("click",()=>dialog.showModal());
  $("dismiss-ledger").addEventListener("click",()=>dialog.close());
  options.value=String(chosen);
  function select(i,user=false){chosen=i;options.value=String(i);if(user)holdSelection=true;}
  function automatic(f) {return [1,2,3,5,7,9,11,12][Math.min(7,Math.floor(clamp((f-260)/88)*8))];}
  function selected(f){return data[holdSelection?chosen:automatic(f)];}
  function tones(f){
    if(f<=200)return null;
    if(f>=452){
      const ratio=match.reference_with_response.at(-1)/match.octic_GR.at(-1);
      return [220*Math.pow(2,Math.log(ratio)/Math.log(1.10)),220];
    }
    if(f>=400){return [target.constant_mean_ratio,target.octic_mean_ratio].map(q=>220*Math.pow(2,Math.log(q)/Math.log(1.10)));}
    const p=selected(f), blend=smooth(202,240,f);
    // 10% above equality moves one octave. The opening model clock fades into the comparison.
    return [p.reference,p.octic].map(v=>220*Math.pow(2,Math.log(v/p.value)/Math.log(1.1)*blend));
  }
  function attach(seek,redraw){
    options.addEventListener("change",()=>{select(Number(options.value),true);seek(312);});
    $("survey-jump").addEventListener("click",()=>{holdSelection=false;seek(279);});
    $("response-jump").addEventListener("click",()=>seek(486));
    $("growth-jump").addEventListener("click",()=>seek(431));
    $("origin-jump").addEventListener("click",()=>{holdSelection=false;seek(0);});
    canvas.addEventListener("click",e=>{
      const r=canvas.getBoundingClientRect();
      const near=hits.map(pt=>[Math.hypot(e.clientX-r.left-pt.x,e.clientY-r.top-pt.y),pt.i]).sort((a,b)=>a[0]-b[0])[0];
      if(near&&near[0]<22){select(near[1],true);redraw();}
    });
  }
  function canvasText(ctx,x,y,s,size,col,align="left",serif=false){
    ctx.fillStyle=col;ctx.font=(serif?"":"500 ")+size+"px "+(serif?"Georgia, serif":"system-ui, sans-serif");
    ctx.textAlign=align;ctx.fillText(s,x,y);ctx.textAlign="left";
  }
  function line(c,points,color,width=1,dash=[]){
    c.save();c.strokeStyle=color;c.lineWidth=width;c.setLineDash(dash);c.beginPath();
    points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.stroke();c.restore();
  }
  function ellipse(c,x,y,rx,ry,angle,color,from=0,to=2*Math.PI,weight=1){
    c.beginPath();c.ellipse(x,y,Math.max(.1,rx),Math.max(.1,ry),angle,from,to);c.strokeStyle=color;c.lineWidth=weight;c.stroke();
  }
  function wave(c,w,h,f,alpha){
    const small=w<760, ux=small?w*.53:w*.714, uy=small?h*.31:h*.417;
    const size=Math.min(small?w*.32:w*.166, h*.23);
    const time=(f-200)/44, tilt=.48+.10*Math.sin(time*2), angle=-.34+.22*Math.min(1,time);
    const ca=Math.cos(angle), sa=Math.sin(angle);
    const project=(x,y,z)=>[ux+size*(x*ca-(y*tilt+.82*z)*sa),uy+size*(x*sa+(y*tilt+.82*z)*ca)];
    c.save();c.globalAlpha*=alpha;
    const halo=c.createRadialGradient(ux,uy,0,ux,uy,size*1.45);
    halo.addColorStop(0,"#143648");halo.addColorStop(.7,"#122336");halo.addColorStop(1,"rgba(7,15,27,0)");
    c.fillStyle=halo;c.fillRect(ux-size*1.5,uy-size*1.5,size*3,size*3);
    for(let k=0;k<6;k++){
      const pulse=.30+((time*.30+k/6)%1)*.98;
      ellipse(c,ux,uy,size*pulse,size*pulse*.48,angle,"rgba(118,204,214,"+((1-(pulse-.30)/.98)*.62)+")");
    }
    for(let j=-2;j<=2;j++){
      const yy=j/3,r=Math.sqrt(1-yy*yy), p=project(0,yy,0);
      ellipse(c,p[0],p[1],size*r,size*r*.82,angle,"rgba(117,190,206,.25)");
    }
    shell.forEach(([x,y,z,l])=>{
      const u=time*.21, px=x*Math.cos(u)+z*Math.sin(u), pz=-x*Math.sin(u)+z*Math.cos(u);
      const pt=project(px,y,pz), depth=y*.82-pz*tilt;
      const dense=(.5+.5*Math.sin(8*px+4*pz+1.8*Math.sin(9*y)))**3;
      c.fillStyle=depth>.06?(dense>.65?tint.gold:tint.blue):"#547887";
      c.globalAlpha=alpha*((depth>.06?.43:.10)+.52*dense)*(.35+.65*l);
      c.beginPath();c.arc(pt[0],pt[1],(.55+1.55*dense)*(w>1100?1.15:1),0,Math.PI*2);c.fill();
    });
    c.globalAlpha=alpha;
    const a=project(-.91,.06,.15),b=project(.91,.06,.15);
    line(c,[a,b],tint.gold,1.25,[3,4]);
    [a,b].forEach(p=>{ellipse(c,p[0],p[1],3.2,3.2,0,tint.gold,0,Math.PI*2,1.5);});
    canvasText(c,ux,uy+size*1.20,"ACOUSTIC SHELL  /  SCHEMATIC",small?10:12,tint.muted,"center");
    c.restore();
  }
  function plot(c,w,h,f,opacity){
    const mobile=w<760, left=mobile?w*.115:w*.50, right=w*(mobile?.946:.945);
    const top=h*(mobile?.182:.252), bottom=h*(mobile?.435:.585), mid=(top+bottom)/2;
    const y=q=>mid-q*(bottom-top)/6;
    const xx=z=>left+(right-left)*z/2.48;
    const fnt=mobile?10:12;
    c.save();c.globalAlpha=opacity;
    canvasText(c,left,top-26,"DISTANCE RESIDUAL  /  MEASURED σ",fnt,tint.paper);
    [-2,0,2].forEach(t=>{
      line(c,[[left,y(t)],[right,y(t)]],t===0?"#d7b47a":"#374651",t===0?1.25:1,t===0?[5,4]:[]);
      canvasText(c,left-7,y(t)+3,(t>0?"+":"")+t,fnt,tint.muted,"right");
    });
    [0,.5,1,1.5,2].forEach(t=>{line(c,[[xx(t),bottom],[xx(t),bottom+3]],"#8ea6aa");canvasText(c,xx(t),bottom+16,String(t),fnt,tint.muted,"center");});
    canvasText(c,right,bottom+16,"z",fnt,tint.paper);
    const pts=[];
    data.forEach((p,i)=>{
      const ix=study.constant[p.group].rows.indexOf(i), n=study.constant[p.group].rows.length;
      const x=xx(p.z)+(ix-(n-1)/2)*(mobile?5:7);
      const rel=(p.value-p.reference)/p.sigma, model=(p.octic-p.reference)/p.sigma, active=p===selected(f);
      const appear=smooth(254+i*.72,268+i*.72,f);
      c.save();c.globalAlpha=opacity*appear;
      const color=active?tint.paper:"#a2b9c0";
      line(c,[[x,y(rel-1)],[x,y(rel+1)]],color,active?1.8:1);
      line(c,[[x-3,y(rel+1)],[x+3,y(rel+1)]],color);line(c,[[x-3,y(rel-1)],[x+3,y(rel-1)]],color);
      c.fillStyle=color;c.beginPath();c.arc(x,y(rel),active?4.3:2.6,0,Math.PI*2);c.fill();
      if(active)ellipse(c,x,y(rel),8.5,8.5,0,tint.gold);
      line(c,[[x-3,y(model)+.2],[x,y(model)-3],[x+3,y(model)+.2],[x,y(model)+3],[x-3,y(model)+.2]],tint.blue,1.35);
      c.restore();pts.push({x,y:y(rel),i});
    });
    hits=pts;
    canvasText(c,left,bottom+36,"● DESI ±1σ",fnt,tint.paper);
    canvasText(c,left+(right-left)*.32,bottom+36,"– –  constant",fnt,tint.gold);
    canvasText(c,left+(right-left)*.68,bottom+36,"◇  octic",fnt,tint.blue);
    c.restore();
  }
  function verdict(c,w,h,f,opacity){
    const mobile=w<760, l=mobile?w*.10:w*.50, r=w*.94;
    const top=h*(mobile?.210:.265), bottom=h*(mobile?.432:.566), axis=l+.54*(r-l);
    const scale=(r-l)*.43, fnt=mobile?10:12;
    c.save();c.globalAlpha=opacity;
    canvasText(c,l,top-26,"CHANGE IN SUMMED PREDICTIVE LOG SCORE",fnt,tint.paper);
    line(c,[[axis,top-8],[axis,bottom]],"#71838c",1,[2,4]);
    const rows=[["0.25",.25],["0.5",.50],["1.0",1.00]];
    rows.forEach(([key,amplitude],i)=>{
      const raw=study.variants[key].sum_delta, width=raw*scale;
      const yy=top+(bottom-top)*(.16+i*.31);
      canvasText(c,l,yy-7,"β ≤ "+amplitude.toFixed(2),fnt,tint.muted);
      line(c,[[axis-1,yy],[axis+width*smooth(338+3*i,363+3*i,f),yy]],raw<0?tint.gold:tint.blue,3);
      const x=axis+width;
      c.beginPath();c.arc(x,yy,3.3,0,2*Math.PI);c.fillStyle=raw<0?tint.gold:tint.blue;c.fill();
      canvasText(c,x+(raw<0?-7:7),yy+4,(raw>0?"+":"")+raw.toFixed(2),fnt,tint.paper,raw<0?"right":"left");
    });
    canvasText(c,l,bottom+19,"← Constant density",fnt,tint.gold);
    canvasText(c,r,bottom+19,"Octic hypothesis →",fnt,tint.blue,"right");c.restore();
  }
  function flightPaths(c,w,h,f){
    const morph=smooth(237,275,f), weight=Math.sin(Math.PI*morph);
    if(weight<.002)return;
    const mobile=w<760, l=mobile?w*.115:w*.50, r=w*(mobile?.946:.945);
    const top=h*(mobile?.182:.252), bottom=h*(mobile?.435:.585), mid=(top+bottom)/2;
    const cx=mobile?w*.53:w*.714, cy=h*(mobile?.31:.417);
    const rad=Math.min(mobile?w*.32:w*.166,h*.23);
    data.forEach((p,i)=>{
      const angle=i*2*Math.PI/13-.5, x0=cx+rad*Math.cos(angle),y0=cy+.47*rad*Math.sin(angle);
      const rows=study.constant[p.group].rows, dx=(rows.indexOf(i)-(rows.length-1)/2)*(mobile?5:7);
      const x1=l+(r-l)*p.z/2.48+dx,y1=mid-(p.value-p.reference)/p.sigma*(bottom-top)/6;
      const t=morph, a=1-t, kx=(x0+x1)/2+rad*.25,ky=Math.min(y0,y1)-rad*.65;
      const x=a*a*x0+2*a*t*kx+t*t*x1, y=a*a*y0+2*a*t*ky+t*t*y1;
      c.save();c.globalAlpha=weight*.2;c.strokeStyle=tint.gold;c.beginPath();c.moveTo(x0,y0);c.quadraticCurveTo(kx,ky,x1,y1);c.stroke();
      c.globalAlpha=weight*.95;c.fillStyle=i%2?tint.gold:tint.blue;c.beginPath();c.arc(x,y,mobile?2.2:3.3,0,2*Math.PI);c.fill();c.restore();
    });
  }
  function prospect(c,w,h,f,alpha){
    const mobile=w<760,l=w*(mobile?.11:.50),r=w*.94,top=h*(mobile?.205:.26),bottom=h*(mobile?.425:.57);
    const xf=z=>l+(r-l)*(z-.27)/1.78, yf=b=>bottom-(bottom-top)*b/.4, fs=mobile?10:12;
    c.save();c.globalAlpha=alpha;canvasText(c,l,top-24,"EXPECTED INFORMATION FROM GROWTH  /  BITS",fs,tint.paper);
    [0,.2,.4].forEach(v=>{line(c,[[l,yf(v)],[r,yf(v)]],"#384751");canvasText(c,l-6,yf(v)+3,v.toFixed(1),fs,tint.muted,"right");});
    for(const [key,col,dash] of [["bits_1pct",tint.blue,[]],["bits_2pct",tint.gold,[4,3]]]){
      const pts=future.map(row=>[xf(row.z),yf(row[key])]);line(c,pts,col,1.7,dash);
      pts.forEach(([x,y])=>{c.fillStyle=col;c.beginPath();c.arc(x,y,3.0,0,2*Math.PI);c.fill();});
    }
    future.forEach((row,i)=>{if(!mobile||i%2===0||i===5)canvasText(c,xf(row.z),bottom+18,row.z.toFixed(2),fs,tint.muted,"center");});
    canvasText(c,l,bottom+39,"1% ratio precision",fs,tint.blue);
    canvasText(c,r,bottom+39,"2% ratio precision",fs,tint.gold,"right");
    const x=xf(target.z), y=yf(target.bits_1pct);
    ellipse(c,x,y,7.5,7.5,0,tint.paper);
    c.restore();
  }
  function response(c,w,h,alpha){
    const mobile=w<760,l=w*(mobile?.11:.50),r=w*.94,top=h*(mobile?.20:.255),bottom=h*(mobile?.435:.565);
    const xf=z=>l+(r-l)*(z-.27)/1.78,yf=v=>bottom-(bottom-top)*(v-.69)/.39,fs=mobile?10:12;
    c.save();c.globalAlpha=alpha;canvasText(c,l,top-22,"GROWTH RELATIVE TO REDSHIFT 0.10",fs,tint.paper);
    [.7,.8,.9,1].forEach(v=>{line(c,[[l,yf(v)],[r,yf(v)]],"#384751");canvasText(c,l-7,yf(v)+3,v.toFixed(1),fs,tint.muted,"right");});
    [[match.octic_GR,tint.blue,[]],[match.reference_with_response,tint.gold,[4,3]]].forEach(([series,col,dash])=>{
      const pts=series.map((v,i)=>[xf(future[i].z),yf(v)]);line(c,pts,col,2,dash);
      pts.forEach(([x,y])=>{c.fillStyle=col;c.beginPath();c.arc(x,y,3,0,2*Math.PI);c.fill();});
    });
    ellipse(c,xf(.35),yf(match.anchor_mean),7.5,7.5,0,tint.paper);
    future.forEach((row,i)=>{if(!mobile||i%2===0||i===5)canvasText(c,xf(row.z),bottom+18,row.z.toFixed(2),fs,tint.muted,"center");});
    canvasText(c,l,bottom+39,"– –  Matched gravity",fs,tint.gold);
    canvasText(c,r,bottom+39,"Octic in GR",fs,tint.blue,"right");c.restore();
  }
  function draw(c,w,h,f){
    hits=[];
    document.querySelector("main").classList.toggle("in-survey",f>200);
    document.querySelector("main").classList.toggle("origin",f<=32);
    if(f<=200)return;
    const fade=smooth(200,219,f), grid=smooth(249,273,f);
    c.save();c.globalAlpha=fade*.985;
    const bg=c.createLinearGradient(0,0,w,h);bg.addColorStop(0,"#111825");bg.addColorStop(.48,"#061421");bg.addColorStop(1,"#091119");
    c.fillStyle=bg;c.fillRect(0,0,w,h);
    c.globalAlpha=fade;
    const layers=5;
    for(let j=0;j<layers;j++){
      const points=Array.from({length:28},(_,k)=>{
        const x=k*w/27;return [x,h*(.17+.093*j)+Math.sin(k*.30+j+f*.006)*h*.028+Math.sin(k*.91-j)*h*.009];
      });line(c,points,"rgba(101,163,185,.075)");
    }
    const shellOpacity=(1-grid)*fade;
    if(shellOpacity>.006)wave(c,w,h,f,shellOpacity);
    const finish=smooth(334,353,f);
    if(grid*(1-finish)>.004)plot(c,w,h,f,grid*fade*(1-finish));
    const final=smooth(391,407,f);
    if(finish*(1-final)>.004)verdict(c,w,h,f,finish*fade*(1-final));
    const challenge=smooth(447,464,f);
    if(final*(1-challenge)>.004)prospect(c,w,h,f,final*fade*(1-challenge));
    if(challenge>.004)response(c,w,h,challenge*fade);
    flightPaths(c,w,h,f);
    c.restore();
    const p=selected(f);if(!holdSelection)select(data.indexOf(p));
    const phase=f<251?0:f<345?1:2;
    $("chapter").textContent=["04  /  THE ACOUSTIC RULER","05  /  PREDICT A MISSING SLICE","06  /  WHAT THE DATA ALLOW"][phase];
    $("title").textContent=["A ripple becomes a ruler","Read the missing distance","The verdict changes"][phase];
    $("story-caption").textContent=[
      "An early sound wave left a preferred separation in galaxy clustering. DESI measures its apparent size across and along our line of sight.",
      "We withheld one redshift slice at a time. Each symbol compares a released distance with a prediction made using the other six slices.",
      "Allow the hypothesis a wider range of shapes and the ordering reverses. These distances leave the cause of acceleration open."
    ][phase];
    $("model-tag").textContent="DESI DR2 · "+p.label;
    $("epoch").textContent="Redshift  "+p.z.toFixed(3);
    $("separation").textContent=p.short+"  "+number(p.value)+" ± "+number(p.sigma);
    $("survey-detail").textContent="Left out at z "+p.z.toFixed(3)+"  ·  Constant "+number(p.reference)+" ± "+number(p.referenceSD)+
      "  ·  Octic "+number(p.octic)+" ± "+number(p.octicSD)+"  (predictive 1σ)";
    if(f>=400){
      $("chapter").textContent="07  /  A TEST STILL TO COME";
      $("title").textContent="Watch the structure grow";
      $("story-caption").textContent="Galaxy motions can trace how structure grows. Of six candidate redshifts, 0.35 best separates our two predictions relative to 0.10, assuming general relativity and smooth dark energy.";
      $("model-tag").textContent="Independent growth forecast";
      $("epoch").textContent="Redshifts 0.35 / 0.10";
      $("separation").textContent="Growth ratio  "+target.constant_mean_ratio.toFixed(3)+" / "+target.octic_mean_ratio.toFixed(3);
      $("survey-detail").textContent="Constant / octic · 1% ratio precision · "+target.bits_1pct.toFixed(3)+" bit of expected information";
    }
    if(f>=452){
      $("chapter").textContent="08  /  TEST THE GRAVITY ASSUMPTION";
      $("title").textContent="One redshift can agree";
      $("story-caption").textContent="Changing how strongly matter clusters matches the same mean growth at 0.35. At redshift 2 the predictions separate again. Measuring both would test what a single slice leaves open.";
      $("model-tag").textContent="Matched-gravity forecast";
      $("epoch").textContent="Redshifts 2.00 / 0.10";
      $("separation").textContent="Growth ratio  "+match.reference_with_response.at(-1).toFixed(3)+" / "+match.octic_GR.at(-1).toFixed(3);
      $("survey-detail").textContent="Effective gravity / octic in GR · same mean at 0.35 · both are predictions";
    }
    $("timeline").setAttribute("aria-valuetext",$("chapter").textContent+", "+$("epoch").textContent);
  }
  return {draw,tones,attach};
}
