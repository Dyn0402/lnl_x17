(()=>{
"use strict";
window.addEventListener('error',e=>{document.documentElement.setAttribute('data-err',(document.documentElement.getAttribute('data-err')||'')+e.message+' @'+e.lineno+'; ')});
const D=/*DATA*/null;
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const E=D.E, NE=E.length;
const GAS=D.gases; const G={}; GAS.forEach(g=>{G[g.k]=g; g.W={}; for(const k in g.w) g.W[+k]=g.w[k]; g.levels=Object.keys(g.W).map(Number).sort((a,b)=>a-b);});
const FAMS=["Ar/CO₂/iC₄H₁₀","Ar/CO₂","Ar/CH₄/CO₂","Ar/CH₄","Ar/iC₄H₁₀","Ar/CO₂/C₂H₆","CF₄ (reference)"];
const PAL=['#2f6fe4','#e8731a','#12a06b','#d6336c','#8250df','#0f9fb4','#c9961a','#5b6b7b','#d1493f','#8b5e3c'];
const WRAMP=['#12355b','#1f7a8c','#4fa37a','#d9b53f','#e07b39','#c0392b'];
const GAPB=31.3;

/* ---------- numerics ---------- */
function lerpAt(xs,ys,x){ // xs ascending
  if(x<xs[0]||x>xs[xs.length-1]) return null;
  let lo=0,hi=xs.length-1; while(hi-lo>1){const m=(lo+hi)>>1; if(xs[m]<=x) lo=m; else hi=m;}
  const t=(x-xs[lo])/(xs[hi]-xs[lo]||1); return ys[lo]+t*(ys[hi]-ys[lo]);
}
function curve(g,w,m){ // returns {y:[...], interp:bool}
  if(g.W[w]) return {y:g.W[w][m],interp:false};
  const L=g.levels; if(w<=L[0]) return {y:g.W[L[0]][m],interp:true}; if(w>=L[L.length-1]) return {y:g.W[L[L.length-1]][m],interp:true};
  let i=0; while(L[i+1]<w) i++; const a=g.W[L[i]][m], b=g.W[L[i+1]][m], t=(w-L[i])/(L[i+1]-L[i]);
  return {y:a.map((v,j)=>v+t*(b[j]-v)),interp:true};
}
const vAt=(g,w,e)=>lerpAt(E,curve(g,w,0).y,e);
function peakOf(arr){let j=0; for(let i=1;i<arr.length;i++) if(arr[i]>arr[j]) j=i; return j;}
function spreadAt(g,levels,e){ // (max-min)/mean of v over water levels, percent
  const vs=levels.map(w=>vAt(g,w,e)); if(vs.some(v=>v==null)) return null;
  const mx=Math.max(...vs), mn=Math.min(...vs), mean=vs.reduce((a,b)=>a+b,0)/vs.length; return 100*(mx-mn)/mean;
}
function niceTicks(lo,hi,n=6){
  const span=hi-lo, raw=span/n, p=Math.pow(10,Math.floor(Math.log10(raw))), f=raw/p;
  const step=(f<1.5?1:f<3?2:f<7?5:10)*p, out=[]; for(let v=Math.ceil(lo/step-1e-9)*step; v<=hi+1e-9; v+=step) out.push(+v.toFixed(10)); return out;
}
const fmt=(x,d=1)=>x==null?'–':(Math.abs(x)>=100?x.toFixed(0):x.toFixed(d));

/* ---------- chart ---------- */
class Chart{
  constructor(el,{aspect=.55,minH=300,maxH=500,tip,onHover,height,group}={}){
    this.el=el; this.height=height; this.group=group; if(group) group.push(this); this.aspect=aspect; this.minH=minH; this.maxH=maxH; this.tip=tip; this.onHover=onHover; this.spec=null;
    new ResizeObserver(()=>this.draw()).observe(el);
    el.addEventListener('pointermove',e=>this.move(e)); el.addEventListener('pointerleave',()=>this.leave());
  }
  set(spec){this.spec=spec; this.draw();}
  draw(){
    const sp=this.spec, W=this.el.clientWidth; if(!sp||W<60) return;
    const H=this.height?this.height+(sp.hideX?0:42):clamp(W*this.aspect,this.minH,this.maxH), m={l:56,r:16,t:12,b:sp.hideX?6:46}, iw=W-m.l-m.r, ih=H-m.t-m.b;
    const [x0,x1]=sp.xlim,[y0,y1]=sp.ylim, X=x=>m.l+(x-x0)/(x1-x0)*iw, Y=y=>m.t+(1-(y-y0)/(y1-y0))*ih;
    this.sc={X,Y,m,iw,ih,W,H,x0,x1,y0,y1};
    const id='c'+Math.random().toString(36).slice(2,7); let s=`<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><defs><clipPath id="${id}"><rect x="${m.l}" y="${m.t}" width="${iw}" height="${ih}"/></clipPath></defs>`;
    (sp.bands||[]).forEach(b=>{const a=Math.max(b.x0,x0),z=Math.min(b.x1,x1); if(z<=a) return; s+=`<rect x="${X(a)}" y="${m.t}" width="${X(z)-X(a)}" height="${ih}" fill="${b.fill}" opacity="${b.op??.12}"/>`;
      if(b.label) s+=`<text class="bl" x="${X(a)+5}" y="${m.t+13+(b.row||0)*12}">${b.label}</text>`;});
    const xt=sp.xticks||niceTicks(x0,x1,Math.max(3,Math.round(iw/90))), yt=sp.yticks||niceTicks(y0,y1,Math.max(3,Math.round(ih/55)));
    yt.forEach(v=>{s+=`<line x1="${m.l}" x2="${m.l+iw}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--chart-grid)"/><text x="${m.l-8}" y="${Y(v)+4}" text-anchor="end">${+v.toFixed(6)}</text>`});
    xt.forEach(v=>{s+=`<line x1="${X(v)}" x2="${X(v)}" y1="${m.t}" y2="${m.t+ih}" stroke="var(--chart-grid)"/>`+(sp.hideX?'':`<text x="${X(v)}" y="${m.t+ih+17}" text-anchor="middle">${+v.toFixed(6)}</text>`)});
    s+=`<line x1="${m.l}" x2="${m.l+iw}" y1="${m.t+ih}" y2="${m.t+ih}" stroke="var(--muted)"/><line x1="${m.l}" x2="${m.l}" y1="${m.t}" y2="${m.t+ih}" stroke="var(--muted)"/>`;
    (sp.hlines||[]).forEach(h=>{if(h.y<y0||h.y>y1) return; s+=`<line x1="${m.l}" x2="${m.l+iw}" y1="${Y(h.y)}" y2="${Y(h.y)}" stroke="var(--muted)" stroke-dasharray="5 4"/><text class="bl" x="${m.l+iw-4}" y="${Y(h.y)-4}" text-anchor="end">${h.label}</text>`});
    (sp.vlines||[]).forEach(h=>{if(h.x<x0||h.x>x1) return; s+=`<line x1="${X(h.x)}" x2="${X(h.x)}" y1="${m.t}" y2="${m.t+ih}" stroke="var(--muted)" stroke-dasharray="5 4"/><text class="bl" x="${X(h.x)+4}" y="${m.t+ih-6}">${h.label}</text>`});
    s+=`<g clip-path="url(#${id})">`;
    (sp.areas||[]).forEach(a=>{const lo=a.lo.filter(p=>p[1]!=null), hi=a.hi.filter(p=>p[1]!=null); if(lo.length<2) return; s+=`<path d="${lo.map((p,i)=>(i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('')}${hi.slice().reverse().map(p=>'L'+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('')}Z" fill="${a.color}" fill-opacity="${a.op??.2}" stroke="${a.color}" stroke-opacity=".35" stroke-width="1"/>`;});
    (sp.series||[]).forEach(se=>{
      const pts=se.pts.filter(p=>p[1]!=null&&isFinite(p[1]));
      if(pts.length>1) s+=`<path d="${pts.map((p,i)=>(i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('')}" fill="none" stroke="${se.color}" stroke-width="${se.w||2.4}" stroke-linejoin="round" stroke-linecap="round"${se.dash?` stroke-dasharray="${se.dash}"`:''}/>`;
      if(se.markers) pts.forEach(p=>{s+=`<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4.5" fill="${p[2]?'var(--panel)':se.color}" stroke="${se.color}" stroke-width="2"/>`+(p[2]?`<text x="${X(p[0])}" y="${Y(p[1])-9}" text-anchor="middle" fill="${se.color}" style="fill:${se.color}">↑</text>`:'')});
      (se.marks||[]).forEach(p=>{s+=`<path d="M${X(p[0])} ${Y(p[1])-6}l5 6l-5 6l-5 -6z" fill="${se.color}" stroke="var(--panel)" stroke-width="1.5"/>`});
    });
    (sp.points||[]).forEach(p=>{s+=`<circle cx="${X(p.x)}" cy="${Y(p.y)}" r="${p.r||7}" fill="${p.color}" fill-opacity=".82" stroke="var(--panel)" stroke-width="1.5"/>`;
      if(p.text) s+=`<text x="${X(p.x)+(p.r||7)+3}" y="${Y(p.y)+4}" style="font-size:10.5px">${p.text}</text>`});
    s+=`</g><g class="hv"></g>`;
    s+=`<text class="ax" x="${m.l+iw/2}" y="${H-6}" text-anchor="middle">${sp.xlabel||''}</text><text class="ax" transform="translate(14 ${m.t+ih/2}) rotate(-90)" text-anchor="middle">${sp.ylabel||''}</text></svg>`;
    this.el.innerHTML=s;
  }
  rect(){return this.el.getBoundingClientRect();}
  move(e){
    const sp=this.spec,sc=this.sc; if(!sp||!sc) return; const r=this.rect(); const px=e.clientX-r.left, py=e.clientY-r.top;
    if(px<sc.m.l||px>sc.m.l+sc.iw||py<sc.m.t-4||py>sc.m.t+sc.ih+4){this.leave();return;}
    const hv=$('.hv',this.el); let html='', tip='', rows=[], xv=sc.x0+(px-sc.m.l)/sc.iw*(sc.x1-sc.x0);
    if(sp.points&&sp.points.length&&!(sp.series||[]).length){
      let best=null,bd=1e9; sp.points.forEach(p=>{const d=Math.hypot(sc.X(p.x)-px,sc.Y(p.y)-py); if(d<bd){bd=d;best=p;}});
      if(best&&bd<30){html=`<circle cx="${sc.X(best.x)}" cy="${sc.Y(best.y)}" r="${(best.r||7)+4}" fill="none" stroke="${best.color}" stroke-width="2"/>`; tip=best.tip;} else {this.leave();return;}
    } else {
      html=`<line x1="${px}" x2="${px}" y1="${sc.m.t}" y2="${sc.m.t+sc.ih}" stroke="var(--muted)"/>`;
      (sp.series||[]).forEach(se=>{const pts=se.pts.filter(p=>p[1]!=null); const y=lerpAt(pts.map(p=>p[0]),pts.map(p=>p[1]),xv); if(y==null) return;
        rows.push({color:se.color,label:se.label,y,note:se.interpNote}); if(y>=sc.y0&&y<=sc.y1) html+=`<circle cx="${px}" cy="${sc.Y(y)}" r="4" fill="${se.color}" stroke="var(--panel)" stroke-width="1.5"/>`;});
      rows.sort((a,b)=>b.y-a.y);
      const yf=sp.yfmt||(v=>fmt(v));
      tip=`<div class="h">${(sp.xfmt||(v=>fmt(v)))(xv)}</div>`+rows.map(r=>`<div class="r"><i style="background:${r.color}"></i>${r.label}<span>${yf(r.y)}</span></div>`).join('');
      if(this.onHover) this.onHover(xv,rows);
      if(this.group) this.group.forEach(c=>{if(c!==this) c.cross(xv)});
    }
    hv.innerHTML=html;
    if(this.tip){const t=this.tip; t.innerHTML=tip; t.style.display='block'; const tw=t.offsetWidth; let left=px+16; if(left+tw>r.width-4) left=px-tw-16; t.style.left=Math.max(4,left)+'px'; t.style.top=Math.max(4,Math.min(py-10,r.height-t.offsetHeight-4))+'px';}
  }
  leave(){const hv=$('.hv',this.el); if(hv) hv.innerHTML=''; if(this.tip) this.tip.style.display='none'; if(this.onHover) this.onHover(null,[]); if(this.group) this.group.forEach(c=>{if(c!==this) c.clearCross()});}
  clearCross(){const hv=$('.hv',this.el); if(hv) hv.innerHTML='';}
  cross(xv){const sp=this.spec,sc=this.sc; if(!sp||!sc||xv<sc.x0||xv>sc.x1){this.clearCross();return;} const px=sc.X(xv); let h=`<line x1="${px}" x2="${px}" y1="${sc.m.t}" y2="${sc.m.t+sc.ih}" stroke="var(--muted)"/>`;
    (sp.series||[]).forEach(se=>{const pts=se.pts.filter(p=>p[1]!=null); const y=lerpAt(pts.map(p=>p[0]),pts.map(p=>p[1]),xv); if(y!=null&&y>=sc.y0&&y<=sc.y1) h+=`<circle cx="${px}" cy="${sc.Y(y)}" r="4" fill="${se.color}" stroke="var(--panel)" stroke-width="1.5"/>`;}); const hv=$('.hv',this.el); if(hv) hv.innerHTML=h;}
}

/* ---------- gas picker ---------- */
function Picker(host,{keys,sel,max=10,multi=true,presets=[],onChange}){
  const st={sel:[...sel],color:{}};
  const free=()=>PAL.find(c=>!Object.values(st.color).includes(c))||PAL[0];
  st.sel.forEach(k=>{st.color[k]=free()});
  function setSel(list){st.color={}; st.sel=[]; list.forEach(k=>{ if(G[k]&&st.sel.length<max){st.sel.push(k); st.color[k]=free();}}); render(); onChange(st);}
  function toggle(k){
    const i=st.sel.indexOf(k);
    if(!multi){st.sel=[k]; st.color={[k]:PAL[0]};}
    else if(i>=0){st.sel.splice(i,1); delete st.color[k];}
    else{ if(st.sel.length>=max){const d=st.sel.shift(); delete st.color[d];} st.sel.push(k); st.color[k]=free(); }
    render(); onChange(st);
  }
  function render(){
    let h='';
    if(presets.length) h+=`<div class="presets"><span>Presets:</span>`+presets.map((p,i)=>`<button class="pbtn" data-p="${i}">${p.name}</button>`).join('')+`<button class="pbtn" data-p="clear">Clear</button></div>`;
    FAMS.forEach(f=>{const gs=keys.map(k=>G[k]).filter(g=>g.fam===f); if(!gs.length) return;
      h+=`<div class="fam">${f}</div><div class="chips">`+gs.map(g=>{const on=st.sel.includes(g.k), c=st.color[g.k]||'var(--acc)';
        return `<button class="chip" data-k="${g.k}" aria-pressed="${on}" style="--c:${c}"><span class="dot"></span>${g.label.replace(/^[^ ]+ /,'')}${g.margin<0?'<span class="tg f">flammable</span>':''}${g.store?'<span class="tg s">store</span>':''}</button>`}).join('')+`</div>`});
    host.innerHTML=h;
  }
  host.addEventListener('click',e=>{const b=e.target.closest('button'); if(!b) return; if(b.dataset.k) toggle(b.dataset.k); else if(b.dataset.p==='clear') setSel([]); else if(b.dataset.p!=null) setSel(presets[+b.dataset.p].keys);});
  render(); return st;
}
function seg(host,onChange){host.addEventListener('click',e=>{const b=e.target.closest('button'); if(!b||!b.dataset.v) return; $$('button',host).forEach(x=>x.setAttribute('aria-pressed',x===b)); onChange(b.dataset.v);}); }
const NSW='ArCO2Iso_93_5_2', ARCO2='ArCO2_93_7';
const ALLK=GAS.map(g=>g.k);
const lab=k=>G[k].label;

/* ---------- Explorer ---------- */
const EX={mode:'gases',metric:'v',axis:'E',gap:29.6,wi:4,one:NSW,lim:true,peak:true,hov:null};
const WALL=[0,0.1,0.25,0.375,0.5,0.75,1,1.5];
const METRICS={v:{i:0,name:'Drift velocity v',unit:'µm/ns',lab:'Drift velocity v (µm/ns)',f:(v)=>v,dec:1},
  dt:{i:1,name:'D_T',unit:'µm/√cm',lab:'Transverse diffusion D_T (µm/√cm)',f:v=>v,dec:0},
  dl:{i:2,name:'D_L',unit:'µm/√cm',lab:'Longitudinal diffusion D_L (µm/√cm)',f:v=>v,dec:0},
  t:{i:0,name:'Drift time',unit:'µs',lab:`Drift time over B's gap (µs)`,f:v=>v>0?GAPB/v:null,dec:2}};
let exPick, exChart;
function exSeries(){
  const M=METRICS[EX.metric], axV=EX.axis==='V', xf=e=>axV?e*EX.gap/10:e, out=[]; const w=WALL[EX.wi];
  const mk=(label,color,cv,interp,dash)=>{const y=cv.y; const pts=E.map((e,j)=>[xf(e),M.f(y[j])]); const se={label,color,pts,dash,interpNote:interp};
    if(EX.peak&&EX.metric==='v'){const j=peakOf(y); if(j<NE-1) se.marks=[[xf(E[j]),y[j]]];} return se;};
  if(EX.mode==='gases'){ exPick.sel.forEach(k=>{const c=curve(G[k],w,M.i); out.push(mk(lab(k)+(c.interp?' *':''),exPick.color[k],c,c.interp));}); }
  else{ const g=G[EX.one]; g.levels.forEach((lw,i)=>{const c=curve(g,lw,M.i); const col=WRAMP[Math.round(i/(Math.max(1,g.levels.length-1))*(WRAMP.length-1))]; out.push(mk(`${lw} % water`,col,c,false));}); }
  return out;
}
function exRender(){
  const M=METRICS[EX.metric], axV=EX.axis==='V';
  $('#ex-wval').textContent=WALL[EX.wi]+' %'; $('#ex-wbox').style.display=EX.mode==='gases'?'':'none'; $('#ex-onebox').style.display=EX.mode==='water'?'':'none';
  $('#ex-side').style.display=EX.mode==='gases'?'':'none'; $('#ex-chart').closest('.exgrid').style.gridTemplateColumns=EX.mode==='gases'?'':'1fr'; $('#ex-gapbox').style.display=axV?'':'none';
  const series=exSeries(); const x0=axV?300:40, x1=axV?1200:600;
  let ymax=0; series.forEach(se=>se.pts.forEach(p=>{if(p[0]>=x0&&p[0]<=x1&&p[1]!=null) ymax=Math.max(ymax,p[1])}));
  let yl=EX.metric==='t'?4:ymax*1.08||1; const yt=EX.metric==='t'?[0,1,2,3,4]:null;
  const bands=[], hl=[];
  if(EX.lim){ if(axV){bands.push({x0:0,x1:700,fill:'#12a06b',label:'≤ 700 V design limit'},{x0:700,x1:800,fill:'#e8a21a',op:.16,label:'800 V',row:1},{x0:800,x1:1200,fill:'#8250df',op:.07,label:'needs repair / test (to 1200 V)'});}
    else{bands.push({x0:0,x1:224,fill:'#12a06b',label:'reach with 700 V on B (≤ 224 V/cm)'},{x0:224,x1:256,fill:'#e8a21a',op:.18,label:'256',row:1});} }
  if(EX.metric==='v') hl.push({y:16.5,label:'v ≥ 16.5 µm/ns: crosses B within 1.9 µs'}); if(EX.metric==='t') hl.push({y:1.9,label:'1.9 µs = 32 DREAM samples'});
  exChart.set({xlim:[x0,x1],ylim:[0,yl],yticks:yt,bands,hlines:hl,series,xlabel:axV?`Drift voltage (V), gap ${EX.gap} mm`:'Drift field E (V/cm)',ylabel:M.lab,
    xfmt:v=>axV?`${fmt(v,0)} V  (E = ${fmt(v*10/EX.gap,0)} V/cm)`:`${fmt(v,0)} V/cm  (${fmt(v*GAPB/10,0)} V on B)`,yfmt:v=>fmt(v,M.dec)+' '+M.unit});
  exLegend(null,series);
  $('#ex-wnote').textContent=EX.mode==='gases'?'8 levels: 0, 0.1, 0.25, 0.375, 0.5, 0.75, 1, 1.5 %. A * marks a gas that was not simulated at this level.':'';
  $('#ex-foot').textContent=EX.mode==='gases'&&exPick.sel.length===0?'Choose at least one gas above.':'';
}
function exLegend(xv,series,rows){
  const M=METRICS[EX.metric]; const byLabel={}; (rows||[]).forEach(r=>byLabel[r.label]=r.y);
  $('#ex-legend').innerHTML=series.map(se=>`<div><i style="background:${se.color}"></i><span>${se.label}</span><b class="v">${byLabel[se.label]!=null?fmt(byLabel[se.label],M.dec)+' '+M.unit:''}</b></div>`).join('')+(EX.metric==='v'&&EX.peak?`<div><em>◆ marks the maximum of v</em></div>`:'');
}
function initExplorer(){
  exChart=new Chart($('#ex-chart'),{aspect:.62,maxH:560,tip:$('#ex-tip'),onHover:(x,rows)=>exLegend(x,exSeries(),rows)});
  const presets=[{name:'Baseline & backup',keys:[NSW,ARCO2,'ArCO2_92_8']},{name:'Low quencher',keys:['ArIso_98.2_1.8','ArCH4_96_4','ArCO2Iso_96.5_2_1.5','ArCH4CO2_94_4_2']},
    {name:'Store premixes',keys:[NSW,'ArCH4CO2_93_5_2','ArIso_98_2',ARCO2,'ArCO2_92_8']},{name:'Flammable refs',keys:['ArIso_95_5','ArIso_90_10','ArCH4_90_10']},{name:'CF₄ refs',keys:['ArCF4Iso_95_3_2','ArCF4Iso_88_10_2']},
    {name:'More CO₂',keys:[NSW,'ArCO2Iso_90_8_2','ArCO2Iso_88_10_2','ArCO2_93_7','ArCO2_90_10','ArCO2_82_18']}];
  exPick=Picker($('#ex-picker'),{keys:ALLK,sel:[NSW,ARCO2,'ArIso_98.2_1.8','ArCH4_96_4','ArCH4CO2_93_5_2'],presets,onChange:exRender});
  $('#ex-one').innerHTML=GAS.map(g=>`<option value="${g.k}">${g.label}</option>`).join(''); $('#ex-one').value=EX.one;
  $('#ex-one').onchange=e=>{EX.one=e.target.value;exRender()};
  $('#ex-gap').onchange=e=>{EX.gap=+e.target.value;exRender()};
  $('#ex-w').oninput=e=>{EX.wi=+e.target.value;exRender()};
  seg($('#ex-mode'),v=>{EX.mode=v;exRender()}); seg($('#ex-metric'),v=>{EX.metric=v;exRender()}); seg($('#ex-axis'),v=>{EX.axis=v;exRender()});
  $('#ex-lim').onclick=e=>{EX.lim=!EX.lim;e.target.setAttribute('aria-pressed',EX.lim);exRender()}; $('#ex-peak').onclick=e=>{EX.peak=!EX.peak;e.target.setAttribute('aria-pressed',EX.peak);exRender()};
  exRender();
}

/* ---------- Peak vs water ---------- */
let pkPick,pkChart;
function pkRender(){
  const series=pkPick.sel.map(k=>{const g=G[k]; const pts=g.levels.map(w=>{const y=g.W[w][0], j=peakOf(y); return [w,E[j],j>=NE-1]});
    return {label:lab(k),color:pkPick.color[k],pts,markers:true};});
  pkChart.set({xlim:[0,1.5],ylim:[0,620],series,xticks:[0,.25,.5,.75,1,1.25,1.5],xlabel:'Water in the gas (%)',ylabel:'Field of the velocity peak (V/cm)',
    hlines:[{y:224,label:'224 V/cm: 700 V on B'},{y:256,label:'256 V/cm: 800 V on B'}],
    xfmt:v=>fmt(v,2)+' % water',yfmt:v=>fmt(v,0)+' V/cm'});
  $('#pk-legend').innerHTML=series.map(se=>`<div><i style="background:${se.color}"></i><span>${se.label}</span></div>`).join('');
}
function initPeak(){
  pkChart=new Chart($('#pk-chart'),{tip:$('#pk-tip')});
  // the band is drawn by clamping: replace with explicit band
  const presets=[{name:'Table of the study',keys:['ArIso_98.2_1.8','ArCH4_96_4','ArIso_95_5','ArCO2_97_3','ArCO2Iso_96.5_2_1.5','ArCH4CO2_94_4_2',NSW]},{name:'Baseline & backup',keys:[NSW,ARCO2]},{name:'Low quencher',keys:['ArIso_98.2_1.8','ArCH4_96_4']}];
  pkPick=Picker($('#pk-picker'),{keys:ALLK,sel:presets[0].keys,presets,onChange:pkRender}); pkRender();
}

/* ---------- Stability vs diffusion (from ranking) ---------- */
const FAMCOL={"Ar/CO₂/iC₄H₁₀":PAL[0],"Ar/CO₂":PAL[1],"Ar/CH₄/CO₂":PAL[2],"Ar/CH₄":PAL[3],"Ar/iC₄H₁₀":PAL[4],"Ar/CO₂/C₂H₆":PAL[5],"CF₄ (reference)":PAL[7]};
const TD={band:'target',lim:'700'}; const LABELED=new Set(['ArCO2Iso_93_5_2','ArCO2_93_7','ArIso_98.2_1.8','ArCH4_96_4','ArCO2Iso_96.5_2_1.5','ArCH4CO2_94_4_2','ArIso_95_5','ArCF4Iso_95_3_2']); let tdChart;
function tdRender(){
  const pts=[]; GAS.filter(g=>g.rank).forEach(g=>{const p=`${TD.band}_${TD.lim}_`, r=g.rank; const sp=r[p+'spread_pct'], dt=r[p+'DT_um']; if(sp==null||dt==null) return;
    const short=g.label; const fl=g.margin<0;
    pts.push({x:dt,y:sp,color:FAMCOL[g.fam],r:fl?6:8,text:LABELED.has(g.k)?short:'',
      tip:`<div class="h">${g.label}${fl?' (flammable)':''}</div><div class="r">Operating field<span>${fmt(r[p+'E'],0)} V/cm</span></div><div class="r">Voltage on B<span>${fmt(r[p+'V_B'],0)} V</span></div><div class="r">Spread of v<span>${fmt(sp,1)} %</span></div><div class="r">v range<span>${fmt(r[p+'v_min'],1)}–${fmt(r[p+'v_max'],1)} µm/ns</span></div><div class="r">D_T<span>${fmt(dt,0)} µm/√cm</span></div><div class="r">Slowest drift<span>${fmt(r[p+'t_max_ns']/1000,2)} µs</span></div>`});});
  const ym=Math.max(10,...pts.map(p=>p.y))*1.12;
  tdChart.set({xlim:[150,650],ylim:[0,ym],points:pts,xlabel:'Transverse diffusion D_T (µm/√cm)',ylabel:'Spread of v over the water band (%)',
    vlines:[{x:451,label:'D_T × 1.73 = strip pitch (0.78 mm)'}],
    bands:[{x0:150,x1:450,fill:'#12a06b',op:.06,label:'sharper than one strip pitch'}]});
  const fams=[...new Set(pts.map(p=>p.color))]; $('#td-legend').innerHTML=Object.entries(FAMCOL).filter(([f,c])=>fams.includes(c)).map(([f,c])=>`<div><i style="background:${c};height:10px;width:10px;border-radius:50%"></i><span>${f}</span></div>`).join('');
}
function initTd(){ tdChart=new Chart($('#td-chart'),{tip:$('#td-tip'),aspect:.52}); seg($('#td-band'),v=>{TD.band=v;tdRender()}); seg($('#td-lim'),v=>{TD.lim=v;tdRender()}); tdRender(); }

/* ---------- Drift voltage ---------- */
const VS={band:'lo',gap:29.6}; let vsPick,vsChart,vdChart;
const BANDS={lo:[0.1,0.25,0.375,0.5],hi:[0.5,0.75,1.0]};
function vsRender(){
  const levels=BANDS[VS.band], Vs=[]; for(let v=400;v<=1200;v+=20) Vs.push(v);
  const xb=[{x0:0,x1:700,fill:'#12a06b',op:.1,label:'≤ 700 V'},{x0:700,x1:800,fill:'#e8a21a',op:.16,label:''},{x0:800,x1:1200,fill:'#8250df',op:.06,label:'800–1200 V'}];
  const series=[],s2=[];
  vsPick.sel.forEach(k=>{const g=G[k]; if(levels.filter(w=>g.W[w]).length<2) return; const col=vsPick.color[k];
    series.push({label:lab(k),color:col,pts:Vs.map(v=>[v,spreadAt(g,levels.filter(w=>g.W[w]),v*10/VS.gap)])});
    s2.push({label:lab(k),color:col,pts:Vs.map(v=>[v,lerpAt(E,curve(g,0.75,1).y,v*10/VS.gap)])}); });
  const fm=v=>fmt(v,0)+' V';
  vsChart.set({xlim:[400,1200],ylim:[0,60],series,bands:xb,xlabel:'Drift voltage (V)',ylabel:`Spread of v, ${levels[0]} → ${levels[levels.length-1]} % water (%)`,xfmt:fm,yfmt:v=>fmt(v,1)+' %'});
  const m2=Math.max(100,...s2.flatMap(s=>s.pts.map(p=>p[1]||0)))*1.1;
  vdChart.set({xlim:[400,1200],ylim:[0,m2],series:s2,bands:xb,xlabel:'Drift voltage (V)',ylabel:'D_T (µm/√cm)',xfmt:fm,yfmt:v=>fmt(v,0)+' µm/√cm'});
  $('#vs-legend').innerHTML=series.map(se=>`<div><i style="background:${se.color}"></i><span>${se.label}</span></div>`).join('');
}
function initVs(){
  vsChart=new Chart($('#vs-chart'),{tip:$('#vs-tip'),aspect:.8,minH:300}); vdChart=new Chart($('#vd-chart'),{tip:$('#vd-tip'),aspect:.8,minH:300});
  const keys=ALLK.filter(k=>G[k].quench>=3&&G[k].margin>=0&&!/CF4/.test(k)&&G[k].levels.length>5);
  const presets=[{name:'Baseline & backup',keys:[NSW,ARCO2]},{name:'Both store premixes',keys:[NSW,'ArCH4CO2_93_5_2']},{name:'Low quencher',keys:['ArCO2Iso_96.5_2_1.5','ArCH4CO2_94_4_2','ArCO2_97_3']},{name:'More CO₂',keys:[NSW,'ArCO2Iso_90_8_2','ArCO2Iso_88_10_2']}];
  vsPick=Picker($('#vs-picker'),{keys,sel:[NSW,'ArCH4CO2_93_5_2',ARCO2,'ArCO2Iso_96.5_2_1.5'],presets,onChange:vsRender});
  seg($('#vs-band'),v=>{VS.band=v;vsRender()}); $('#vs-gap').onchange=e=>{VS.gap=+e.target.value;vsRender()}; vsRender();
}

/* ---------- Flammability ---------- */
const TCI={ic4h10:3.4,ch4:8.7,c2h6:7.6}, KK={ar:.55,co2:1.5,cf4:2};
const FL={co2:5,ic4h10:2,ch4:0,c2h6:0,cf4:0};
const FLN={co2:['CO₂',0,30],ic4h10:['iC₄H₁₀',0,12],ch4:['CH₄',0,12],c2h6:['C₂H₆',0,12],cf4:['CF₄',0,12]};
function flRender(){
  const sum=Object.values(FL).reduce((a,b)=>a+b,0), ar=Math.max(0,100-sum), c={ar,...FL};
  let lhs=0,rhs=0; for(const k in c){ if(TCI[k]) lhs+=c[k]*(100/TCI[k]-1); if(KK[k]) rhs+=c[k]*KK[k]; }
  const mg=rhs-lhs, ok=mg>=0;
  $$('#fl-sliders .sl[data-k]').forEach(r=>{r.querySelector('output').textContent=FL[r.dataset.k].toFixed(1)+' %'});
  $('#fl-ar').textContent=ar.toFixed(1)+' %';
  const v=$('#fl-verdict'); v.textContent=(ok?'Not flammable in air':'Flammable')+`  (margin ${mg>=0?'+':''}${mg.toFixed(1)})`; v.style.color=ok?'var(--good)':'var(--bad)';
  const g=$('#fl-gauge'); g.style.width=clamp(50+mg/70*50,3,100)+'%'; g.style.background=ok?'var(--good)':'var(--bad)';
  $('#fl-math').innerHTML=`Left side Σ A<sub>i</sub>(100/T<sub>ci</sub> − 1) = <b>${lhs.toFixed(1)}</b>. Right side Σ B<sub>k</sub>K<sub>k</sub> = <b>${rhs.toFixed(1)}</b>. Argon: ${ar.toFixed(1)} %.`+(sum>100?' <b>The fractions add to more than 100 %.</b>':'');
}
function initFl(){
  const host=$('#fl-sliders'); host.innerHTML=`<div class="sl"><span>Ar</span><span class="note">the remainder</span><output id="fl-ar"></output></div>`+Object.keys(FL).map(k=>`<div class="sl" data-k="${k}"><span>${FLN[k][0]}</span><input type="range" min="${FLN[k][1]}" max="${FLN[k][2]}" step="0.1" value="${FL[k]}"><output></output></div>`).join('');
  host.addEventListener('input',e=>{const r=e.target.closest('.sl'); if(!r) return; FL[r.dataset.k]=+e.target.value; flRender();});
  const P=[['NSW 93/5/2',{co2:5,ic4h10:2,ch4:0,c2h6:0,cf4:0}],['Ar/iC₄H₁₀ 98/2',{co2:0,ic4h10:2,ch4:0,c2h6:0,cf4:0}],['Ar/iC₄H₁₀ 98.2/1.8',{co2:0,ic4h10:1.8,ch4:0,c2h6:0,cf4:0}],['P10 Ar/CH₄ 90/10',{co2:0,ic4h10:0,ch4:10,c2h6:0,cf4:0}],['Ar/CH₄/CO₂ 93/5/2',{co2:2,ic4h10:0,ch4:5,c2h6:0,cf4:0}],['Ar/CO₂ 93/7',{co2:7,ic4h10:0,ch4:0,c2h6:0,cf4:0}],['n_TOF 90/10',{co2:0,ic4h10:10,ch4:0,c2h6:0,cf4:0}]];
  $('#fl-presets').insertAdjacentHTML('beforeend',P.map((p,i)=>`<button class="pbtn" data-i="${i}">${p[0]}</button>`).join(''));
  $('#fl-presets').addEventListener('click',e=>{const b=e.target.closest('button'); if(!b) return; Object.assign(FL,P[+b.dataset.i][1]); $$('#fl-sliders .sl[data-k]').forEach(r=>r.querySelector('input').value=FL[r.dataset.k]); flRender();});
  const rows=[...GAS].sort((a,b)=>b.margin-a.margin);
  $('#fl-bars').innerHTML=rows.map(g=>{const w=clamp(Math.abs(g.margin),0,70)/70*100, ok=g.margin>=0;
    return `<div class="bar"><span>${g.label}${g.store?' <em class="note">store</em>':''}</span><div class="tr"><div class="fl" style="width:${Math.max(w,1.5)}%;background:${ok?'var(--good)':'var(--bad)'};opacity:.85"></div></div><span class="val" style="color:${ok?'var(--good)':'var(--bad)'}">${g.margin>0?'+':''}${g.margin}</span></div>`}).join('');
  flRender();
}

/* ---------- Oxygen survival ---------- */
function initO2(){
  const rows=GAS.filter(g=>g.surv!=null).sort((a,b)=>b.surv-a.surv);
  $('#o2-bars').innerHTML=rows.map(g=>`<div class="bar"><span>${g.label}</span><div class="tr"><div class="fl" style="width:${g.surv*100}%;background:linear-gradient(90deg,var(--acc),var(--acc2))"></div></div><span class="val">${(g.surv*100).toFixed(0)} %</span></div>`).join('');
}

/* ---------- tabs, theme, lightbox ---------- */
function initTabs(){
  const host=$('#tabs'), ind=$('#ind'), panels=$$('section.panel');
  panels.forEach((p,i)=>{const b=document.createElement('button'); b.className='tab'; b.role='tab'; b.dataset.id=p.id; b.id='tab-'+p.id; b.setAttribute('aria-controls',p.id); b.innerHTML=`<span class="n">${i+1}</span>${p.dataset.title}`; host.appendChild(b);});
  const inited={};
  function show(id,push){
    if(!document.getElementById(id)) id='overview';
    panels.forEach(p=>p.classList.toggle('on',p.id===id));
    $$('.tab',host).forEach(b=>{const on=b.dataset.id===id; b.setAttribute('aria-selected',on); b.tabIndex=on?0:-1; if(on){ind.style.left=b.offsetLeft+'px'; ind.style.width=b.offsetWidth+'px'; host.scrollTo({left:b.offsetLeft-host.clientWidth/2+b.offsetWidth/2,behavior:'smooth'});}});
    if(push) history.replaceState(null,'','#'+id);
    const navTop=$('nav.tabs').offsetTop; if(push&&window.scrollY>navTop) window.scrollTo({top:navTop,behavior:'instant'});
    requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
    if(!inited[id]){inited[id]=1; ({explorer:initExplorer,compare:initCompare,water:initPeak,diffusion:initTd,voltage:initVs,safety:initFl,air:initO2})[id]?.();}
  }
  host.addEventListener('click',e=>{const b=e.target.closest('.tab'); if(b) show(b.dataset.id,true)});
  host.addEventListener('keydown',e=>{const t=$$('.tab',host), i=t.findIndex(b=>b===document.activeElement); if(i<0) return; let j=null; if(e.key==='ArrowRight') j=(i+1)%t.length; if(e.key==='ArrowLeft') j=(i-1+t.length)%t.length; if(j!=null){e.preventDefault(); t[j].focus(); show(t[j].dataset.id,true);}});
  document.addEventListener('click',e=>{const a=e.target.closest('[data-go]'); if(a){e.preventDefault(); show(a.dataset.go,true);}});
  window.addEventListener('hashchange',()=>show(location.hash.slice(1)));
  window.addEventListener('resize',()=>{const b=$('.tab[aria-selected=true]',host); if(b){ind.style.left=b.offsetLeft+'px'; ind.style.width=b.offsetWidth+'px';}});
  show(location.hash.slice(1)||'overview');
}
function initTheme(){
  const r=document.documentElement; let t=null; try{t=localStorage.getItem('gas-theme')}catch(e){}
  if(!t) t=matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'; r.dataset.theme=t;
  $('#theme').onclick=()=>{r.dataset.theme=r.dataset.theme==='dark'?'light':'dark'; try{localStorage.setItem('gas-theme',r.dataset.theme)}catch(e){} window.dispatchEvent(new Event('resize'));};
}
function initLb(){
  const lb=$('#lb'), im=$('img',lb); document.addEventListener('click',e=>{const f=e.target.closest('figure img'); if(f){im.src=f.src; lb.style.display='flex';} else if(e.target.closest('#lb')) lb.style.display='none';});
  document.addEventListener('keydown',e=>{if(e.key==='Escape') lb.style.display='none'});
}

/* ---------- Compare: stacked panels, shared drift-voltage axis, water band ---------- */
const CP={axis:'V',gap:29.6,lo:0.1,hi:0.5,lim:true,panels:{v:true,dt:true,dl:false,sp:true,t:true}}; let cpPick, cpCharts=[], cpGroup=[], cpData=null;
const CPDEF={v:{lab:'v (µm/ns)',name:'Drift velocity v',unit:'µm/ns',dec:1},dt:{lab:'D_T (µm/√cm)',name:'D_T',unit:'µm/√cm',dec:0},dl:{lab:'D_L (µm/√cm)',name:'D_L',unit:'µm/√cm',dec:0},
  sp:{lab:'Spread of v (%)',name:'Spread of v',unit:'%',dec:1},t:{lab:'Drift time (µs)',name:'Drift time over B',unit:'µs',dec:2}};
function cpSamples(g){const ws=WALL.filter(w=>w>=CP.lo-1e-9&&w<=CP.hi+1e-9); return ws.length?ws:[CP.lo];}
function cpCompute(g){ // per E index: lo, hi, mean of v, dt, dl over the water samples; spread; drift-time band
  const ws=cpSamples(g), cs=[0,1,2].map(m=>ws.map(w=>curve(g,w,m).y)), out={v:[],dt:[],dl:[],sp:[],t:[]};
  for(let j=0;j<NE;j++){
    [['v',0],['dt',1],['dl',2]].forEach(([k,m])=>{const a=cs[m].map(c=>c[j]); out[k].push([Math.min(...a),Math.max(...a),a.reduce((x,y)=>x+y,0)/a.length]);});
    const v=out.v[j]; out.sp.push(v[2]>0?100*(v[1]-v[0])/v[2]:null);
    out.t.push([GAPB/v[1],GAPB/v[0],GAPB/v[2]]);
  }
  return out;
}
function cpX(e){return CP.axis==='V'?e*CP.gap/10:e;}
function cpRender(){
  cpGroup.length=0; const host=$('#cp-stack'); host.innerHTML=''; cpCharts=[];
  const keys=Object.keys(CPDEF).filter(k=>CP.panels[k]); const xr=CP.axis==='V'?[400,1200]:[100,450];
  const data=cpPick.sel.map(k=>({k,g:G[k],d:cpCompute(G[k]),color:cpPick.color[k]})); cpData=data;
  const bands=[]; if(CP.lim){ if(CP.axis==='V') bands.push({x0:0,x1:700,fill:'#12a06b',op:.09},{x0:700,x1:800,fill:'#e8a21a',op:.15},{x0:800,x1:1200,fill:'#8250df',op:.05}); else bands.push({x0:0,x1:224,fill:'#12a06b',op:.09},{x0:224,x1:256,fill:'#e8a21a',op:.15}); }
  keys.forEach((pk,pi)=>{
    const last=pi===keys.length-1; const div=document.createElement('div'); div.className='chartbox'; div.innerHTML='<div class="chart"></div>'; host.appendChild(div);
    const ch=new Chart($('.chart',div),{height:pk==='sp'?150:190,group:cpGroup,onHover:cpReadout}); cpCharts.push(ch);
    const inR=p=>p[0]>=xr[0]&&p[0]<=xr[1]; let areas=[],series=[],hl=[];
    data.forEach(o=>{
      const col=o.color; const idx={v:'v',dt:'dt',dl:'dl',t:'t'}[pk];
      if(pk==='sp'){ series.push({label:o.g.label,color:col,pts:E.map((e,j)=>[cpX(e),o.d.sp[j]])}); }
      else { areas.push({color:col,lo:E.map((e,j)=>[cpX(e),o.d[idx][j][0]]),hi:E.map((e,j)=>[cpX(e),o.d[idx][j][1]])});
             series.push({label:o.g.label,color:col,pts:E.map((e,j)=>[cpX(e),o.d[idx][j][2]])}); }
    });
    let ymax=0; (pk==='sp'?series.map(s=>s.pts):areas.map(a=>a.hi)).forEach(a=>a.forEach(p=>{if(p[1]!=null&&inR(p)) ymax=Math.max(ymax,p[1])}));
    let yl=pk==='sp'?Math.min(60,Math.max(15,ymax*1.1)):pk==='t'?3:Math.max(ymax*1.08,1);
    if(pk==='v') hl.push({y:16.5,label:'16.5 µm/ns'}); if(pk==='t') hl.push({y:1.9,label:'1.9 µs'}); if(pk==='sp') hl.push({y:10,label:'10 %'});
    ch.set({xlim:xr,ylim:[0,yl],series,areas,bands,hlines:hl,hideX:!last,xlabel:last?(CP.axis==='V'?`Drift voltage (V), E = V / ${CP.gap} mm`:'Drift field E (V/cm)'):'',ylabel:CPDEF[pk].lab});
  });
  $('#cp-note').textContent=`Shaded band: the range of each quantity when the water moves between ${CP.lo} and ${CP.hi} %. Line: the mean over that range.`+(CP.lo>=CP.hi?' Choose a wider range to see a band.':'');
  cpReadout(null);
}
function cpReadout(xv){
  const host=$('#cp-read'); if(!cpData) return;
  const keys=Object.keys(CPDEF).filter(k=>CP.panels[k]);
  if(xv==null){host.innerHTML='<p class="note">Hover any panel to read every quantity for every gas at that drift '+(CP.axis==='V'?'voltage':'field')+'.</p>'; return;}
  const eAt=CP.axis==='V'?xv*10/CP.gap:xv;
  const head=`<div class="h2">${CP.axis==='V'?fmt(xv,0)+' V  (E = '+fmt(eAt,0)+' V/cm)':fmt(xv,0)+' V/cm  ('+fmt(eAt*GAPB/10,0)+' V on B)'}</div>`;
  const f=(arr,dec)=>arr==null?'–':(Math.abs(arr[1]-arr[0])<.5*Math.pow(10,-dec)?fmt(arr[2],dec):fmt(arr[0],dec)+'–'+fmt(arr[1],dec));
  const rows=cpData.map(o=>{const at=a=>{const lo=lerpAt(E,a.map(p=>p[0]),eAt),hi=lerpAt(E,a.map(p=>p[1]),eAt),mn=lerpAt(E,a.map(p=>p[2]),eAt); return lo==null?null:[lo,hi,mn];};
    const sp=lerpAt(E,o.d.sp.map(x=>x??0),eAt);
    return `<tr><td><i style="background:${o.color}"></i>${o.g.label}</td>`+keys.map(k=>`<td>${k==='sp'?(sp==null?'–':fmt(sp,1)+' %'):f(at(o.d[k]),CPDEF[k].dec)}</td>`).join('')+'</tr>';}).join('');
  host.innerHTML=head+`<div class="tablewrap"><table class="rd"><thead><tr><th>gas</th>`+keys.map(k=>`<th>${CPDEF[k].name} (${CPDEF[k].unit})</th>`).join('')+`</tr></thead><tbody>${rows}</tbody></table></div>`;
}
function initCompare(){
  const wsel=['#cp-lo','#cp-hi']; wsel.forEach((id,i)=>{$(id).innerHTML=WALL.map(w=>`<option value="${w}">${w} %</option>`).join(''); $(id).value=i?CP.hi:CP.lo;});
  const upd=()=>{CP.lo=+$('#cp-lo').value; CP.hi=+$('#cp-hi').value; if(CP.hi<CP.lo){[CP.lo,CP.hi]=[CP.hi,CP.lo]; $('#cp-lo').value=CP.lo; $('#cp-hi').value=CP.hi;} cpRender();};
  $('#cp-lo').onchange=upd; $('#cp-hi').onchange=upd;
  $('#cp-presets').addEventListener('click',e=>{const b=e.target.closest('button'); if(!b) return; $('#cp-lo').value=b.dataset.lo; $('#cp-hi').value=b.dataset.hi; upd();});
  $('#cp-gap').onchange=e=>{CP.gap=+e.target.value;cpRender()};
  seg($('#cp-axis'),v=>{CP.axis=v; $('#cp-gapbox').style.display=v==='V'?'':'none'; cpRender()});
  $('#cp-lim').onclick=e=>{CP.lim=!CP.lim;e.target.setAttribute('aria-pressed',CP.lim);cpRender()};
  $('#cp-panels').addEventListener('click',e=>{const b=e.target.closest('button'); if(!b) return; const k=b.dataset.k; if(CP.panels[k]&&Object.values(CP.panels).filter(Boolean).length===1) return; CP.panels[k]=!CP.panels[k]; b.setAttribute('aria-pressed',CP.panels[k]); cpRender();});
  const presets=[{name:'Baseline vs backup',keys:[NSW,ARCO2]},{name:'Both store premixes',keys:[NSW,'ArCH4CO2_93_5_2']},{name:'Low quencher',keys:['ArIso_98.2_1.8','ArCH4_96_4','ArCO2Iso_96.5_2_1.5']},{name:'More CO₂',keys:[NSW,'ArCO2Iso_90_8_2','ArCO2_93_7','ArCO2_90_10']}];
  cpPick=Picker($('#cp-picker'),{keys:ALLK,sel:[NSW,ARCO2,'ArCH4CO2_93_5_2'],max:6,presets,onChange:cpRender});
  cpRender();
}

initTheme(); initLb(); initTabs();
})();
