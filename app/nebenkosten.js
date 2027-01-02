// Copyright (C) 2027 riedwetter.com
// SPDX-License-Identifier: GPL-3.0-or-later
// zaehlwerk: Seite zum Eintragen und Auswerten. Anmeldung, Menü und Assistent stehen in verwaltung.js
const CSS=`
:host{display:block;font:16px/1.5 Roboto,system-ui,sans-serif;color-scheme:light;--bg:light-dark(#fff,#161718);--ink:light-dark(#16140d,#eceded);--mut:light-dark(#5f6163,#a9acaf);--line:light-dark(#dcdddf,#383b3e);--band:light-dark(#ffd426,#34383c);--bink:light-dark(#1b1703,#f1f2f3);--card:light-dark(#fff,#1f2123);--cur:light-dark(#257de0,#4c9bef);--prev:light-dark(#b9bbbe,#686c70);--good:light-dark(#08702c,#55c878);--bad:light-dark(#b8231a,#ff8f83);--sel:light-dark(#fff3b8,#2d3033)}
:host([dunkel]){color-scheme:dark}
:host([schema=blau]){--band:light-dark(#cbe2fa,#1f3a52);--bink:light-dark(#0b2a49,#dbedff);--cur:light-dark(#1b66b8,#5aa5f0);--sel:light-dark(#e6f1fc,#26323d)}
:host([schema=gruen]){--band:light-dark(#c9ead4,#213f2f);--bink:light-dark(#0c321e,#d8f3e1);--cur:light-dark(#1c7a49,#45ad78);--sel:light-dark(#e5f5ea,#26352c)}
:host([schema=beere]){--band:light-dark(#f6d2e3,#47273c);--bink:light-dark(#4a0e30,#ffdff0);--cur:light-dark(#a32f6b,#dc6ca5);--sel:light-dark(#fcebf3,#3a2b34)}
*{box-sizing:border-box;min-width:0}
#w{container-type:inline-size;background:var(--bg);color:var(--ink);overflow-x:clip}:host([panel]) #w{min-height:100vh}:host(:not([panel])) #w{border-radius:var(--ha-card-border-radius,12px)}
h1,h2{font-family:inherit;line-height:1.08;margin:0;text-wrap:balance}h2{font-size:30px}
.in{max-width:1240px;margin:auto;padding:0 clamp(16px,3cqw,40px)}section.in{padding-top:44px}
button,select,input{font:inherit;color:inherit}button,select{min-height:44px;cursor:pointer;border-radius:6px}
:focus-visible{outline:3px solid var(--cur);outline-offset:2px}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}.sp{flex:1}.mut{color:var(--mut);font-size:15px}
.ghost,select{background:transparent;border:1.5px solid currentColor;padding:0 14px}select option{color:#16140d;background:#fff}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
[hidden]{display:none!important}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}


#top{background:var(--band);color:var(--bink);padding:28px 0 32px}
#top h1{font-size:clamp(30px,5cqw,44px)}#sub{margin:6px 0 20px;font-size:18px;max-width:60ch}
#cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,255px),1fr));gap:12px;margin:16px 0}
.card{background:var(--card);color:var(--ink);border-radius:10px;padding:14px;display:flex;flex-direction:column;gap:8px}
.card label{font-weight:600;font-size:17px;display:flex;justify-content:space-between;gap:8px;align-items:baseline}.card label span{font-weight:400;font-size:14px;color:var(--mut);white-space:nowrap}
.info{font-size:14px;line-height:1.35;color:var(--mut);margin:-8px 0 -4px;overflow-wrap:anywhere;display:flex;align-items:center;gap:4px}.stift{flex:none;width:44px;min-height:40px;margin:-4px 0;padding:0;border:0;background:none;color:var(--ink);display:grid;place-items:center}.stift:hover{background:var(--sel)}.stift svg{width:20px;height:20px;margin:0;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linejoin:round}.swap p{grid-column:1/-1;margin:0;color:var(--mut)}
.drum{display:flex;gap:2px;background:#0b0b0a;padding:5px;border-radius:5px;align-self:flex-start;font:700 23px/1 Roboto,sans-serif;box-shadow:inset 0 2px 5px #000}
.drum i{font-style:normal;width:21px;padding:6px 0;text-align:center;color:#fff;border-radius:2px;background:linear-gradient(#111,#3b3a37 50%,#111)}
.drum i.d{background:linear-gradient(#7d0f0a,#d3281d 50%,#7d0f0a)}.drum.old i{color:#ffffff8c}
.card input{width:100%;min-height:46px;border:2px solid var(--ink);border-radius:6px;background:transparent;padding:0 12px;font-size:20px;font-weight:600;font-variant-numeric:tabular-nums}
.card input::placeholder{color:var(--mut);font-weight:400;font-size:16px;opacity:1}
.msg{font-size:15px;min-height:2.9em;line-height:1.4}.msg b{font-size:17px}.msg.err{color:var(--bad);font-weight:600}.msg.warn{color:var(--ink)}
.lnk{background:none;border:0;padding:0;text-decoration:underline;text-underline-offset:3px;font-size:14px;color:var(--mut);align-self:flex-start;min-height:32px}
.swap{display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:14px}.swap input{font-size:16px;font-weight:500}.swap label{display:block;font-size:14px;font-weight:500}
#save{background:var(--bink);color:var(--band);border:0;font-weight:700;font-size:18px;padding:0 26px;min-height:50px}#save:disabled{opacity:.45;cursor:default}
.ar{width:44px;padding:0;font-size:20px}#mon{font-weight:600;font-size:17px}


#ov{display:grid;grid-template-columns:minmax(0,1fr);gap:28px;margin-top:20px}@container(min-width:940px){#ov{grid-template-columns:minmax(0,5fr) minmax(0,7fr)}}
#kp button{display:grid;grid-template-columns:minmax(0,1fr) auto 92px;gap:10px;width:100%;align-items:center;text-align:left;background:none;border:0;border-top:1px solid var(--line);border-radius:0;padding:8px 10px}
#kp button:hover,#kp button[aria-pressed=true]{background:var(--sel)}#kp button[aria-pressed=true]{font-weight:600}#kp b{font-size:20px;font-variant-numeric:tabular-nums}#kp small{font-size:14px;color:var(--mut);font-weight:400}
#kp em{font-style:normal;text-align:right;font-weight:600;font-variant-numeric:tabular-nums}.good{color:var(--good)}.bad{color:var(--bad)}
h3{margin:0;font-size:19px}.leg{display:flex;gap:16px;font-size:14px;color:var(--mut)}.leg i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px}
svg{display:block;width:100%;height:250px;margin:6px 0 22px}svg text{font:14px Roboto,sans-serif;fill:var(--mut)}svg .v{fill:var(--ink);font-weight:600}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--bg);border-radius:6px;padding:8px 12px;font-size:14px;z-index:9;white-space:pre-line;max-width:240px}


th,td{padding:9px 10px;text-align:right;border-top:1px solid var(--line);white-space:nowrap}thead th{border:0;font-size:14px;line-height:1.25;vertical-align:bottom;white-space:normal;min-width:84px;color:var(--mut);font-weight:600}
th.name{text-align:left;background:var(--bg);position:sticky;left:0;min-width:104px}tbody tr:hover td{background:var(--sel)}tfoot th,tfoot td{font-weight:700;border-top:2px solid var(--ink)}tfoot tr+tr>*{font-weight:500;border-top:1px solid var(--line)}
.name button{background:none;border:0;padding:0;text-decoration:underline;text-underline-offset:3px;font-weight:600;min-height:28px}
.tabs button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
`;
const HTML=`<div id="w"><div id="dm" role="status" hidden><div class="in row"><span><b>Demo-Modus:</b> Alle Zahlen sind erfunden. Deine echten Daten bleiben unverändert.</span><button type="button" class="ghost" id="dmx">Demo beenden</button></div></div><div id="top"><div class="in">
<div class="row kopf"><h1>zaehlwerk</h1><span class="sp"></span><button type="button" class="ghost ar" id="set" aria-label="Menü öffnen" aria-haspopup="dialog"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6.5h16M4 12h16M4 17.5h16"/></svg></button></div><div id="hz"><span id="hn"></span><label id="hl" class="row" hidden>Haus <select id="hw"></select></label></div><p id="sub" role="status">Werte werden geladen …</p>
<form id="f" hidden><div class="row"><button type="button" class="ghost ar" id="mprev" aria-label="Monat zurück">‹</button><select id="mon" aria-label="Monat der Ablesung"></select><button type="button" class="ghost ar" id="mnext" aria-label="Monat vor">›</button><span id="due"></span></div>
<div id="cards"></div>
<div class="row"><button id="save">Speichern</button><span id="st" role="status"></span><button type="button" class="ghost" id="undo" hidden>Rückgängig</button></div></form>
</div></div>

<div id="stats" hidden>
<section class="in"><div class="row"><h2 id="ovh"></h2><span class="sp"></span><label class="row">Jahr <select id="yr"></select></label><button type="button" class="ghost" id="pdf">PDF-Bericht</button></div>
<div id="ov"><div id="kp"></div><div><h3 id="c1h"></h3><div class="leg" id="leg"></div><svg id="c1" role="img"></svg><h3 id="c2h"></h3><svg id="c2" role="img"></svg></div></div></section>

<section class="in"><div class="row"><h2 id="th"></h2><span class="sp"></span><div class="row tabs"><button class="ghost" id="tv">Verbrauch</button><button class="ghost" id="tz">Zählerstände</button></div></div>
<p class="mut">Zum Korrigieren auf den Monat tippen.</p><div class="scroll"><table id="t1"></table></div><p class="mut" id="tn"></p></section>
<section class="in" style="padding-bottom:56px"><div class="row"><h2>Alle Jahre</h2><span class="sp"></span><button class="ghost" id="csv" hidden>Als CSV sichern</button></div>
<div class="scroll" style="margin-top:14px"><table id="t2"></table></div><p class="mut" id="yn"></p></section>
</div></div><p class="in mut fuss" id="ver"></p><div id="tip" hidden></div>`;
function seite(root,api){
const $=i=>root.getElementById(i),MN=['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'],MS=MN.map(m=>m.slice(0,3));
// t: z = Zählerstand, s = Monatssumme, r = berechnet; g: -1 weniger ist gut, 1 mehr ist gut, 0 neutral
let Z=[],BY={},V=[]; // V: alle Zähler des Hauses, Z: nur die zum Eintragen
function zaehlen(L){V=L.map(q=>{const m3=q.einheit=='m³';return{k:q.id,n:q.name,u:q.einheit,d:m3?3:1,c:q.anzeige??(m3?3:1),g:q.ziel,t:{stand:'z',monat:'s',summe:'r'}[q.art],s:q.art=='monat'?'im Monat':'',plus:q.plus,minus:q.minus,i:[q.nummer&&'Nr. '+q.nummer,q.lieferant].filter(Boolean).join(', ')}});
  Z=V.filter(v=>v.t!='r');BY=Object.fromEntries(Z.map(z=>[z.k,z]))}
const fmt=(v,d,min=0)=>v==null?'':v.toLocaleString('de-DE',{maximumFractionDigits:d,minimumFractionDigits:min});
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const ix=(y,m)=>y*12+m-1,Y=i=>Math.floor(i/12),M=i=>i%12,nm=i=>MN[M(i)]+' '+Y(i);
const last=i=>new Date(Y(i),M(i)+1,0),dt=d=>d.toLocaleDateString('de-DE',{day:'2-digit',month:'2-digit',year:'numeric'});
const num=v=>typeof v=='number'&&isFinite(v)?v:null;

// ---- Rechnen ----
function build(years){ // {2026:{m01:{…}}} -> Stände + Verbräuche
  const R=new Map,C={};
  for(const y in years)for(let m=1;m<=12;m++){const r=years[y]['m'+String(m).padStart(2,'0')];if(r&&Z.some(z=>num(r[z.k])!=null))R.set(ix(+y,m),r)}
  const I=[...R.keys()].sort((a,b)=>a-b);
  for(const z of Z){const c=C[z.k]=new Map;let p=null;for(const i of I){const r=R.get(i),v=num(r[z.k]);if(v==null)continue;
    if(z.t=='s'){c.set(i,{v});continue}
    if(p!=null){const x=r.x&&r.x[z.k],d=x?(x.alt-p.v)+(v-x.neu):v-p.v,n=i-p.i;for(let j=p.i+1;j<=i;j++)c.set(j,{v:d/n,e:n>1})}
    p={i,v}}}
  for(const v of V)if(v.t=='r'){const c=C[v.k]=new Map,T=[...v.plus.map(k=>[C[k],1]),...v.minus.map(k=>[C[k],-1])];
    for(const i of T[0][0].keys())if(T.every(([m])=>m.has(i)))c.set(i,{v:T.reduce((a,[m,f])=>a+f*m.get(i).v,0),e:T.some(([m])=>m.get(i).e)})}
  return{R,I,C}}
function year(k,y,months){let s=0,n=0,e=false,l=-1;for(let m=0;m<12;m++){if(months&&!months.includes(m))continue;const c=D.C[k].get(y*12+m);if(c){s+=c.v;n++;e=e||c.e;l=m}}return n?{s,n,e,l}:null}
function cmp(k,y){const ms=[];for(let m=0;m<12;m++)if(D.C[k].has(y*12+m))ms.push(m);const a=year(k,y),b=year(k,y-1,ms);return a&&b&&b.n==a.n&&b.s>0?{a,b,p:(a.s/b.s-1)*100}:{a}}
function prevOf(k,i){for(let j=i-1;j>i-400;j--){const r=D.R.get(j),v=r&&num(r[k]);if(v!=null)return{i:j,v}}return null}
function parse(s,near){ // "530,594", "20.265", "530.594"
  s=String(s).trim().replace(/[\s']/g,'');if(!s)return null;
  if(s.includes(','))s=s.replace(/\./g,'').replace(',','.');
  else if(/^\d{1,3}(\.\d{3}){2,}$/.test(s))s=s.replace(/\./g,'');
  else if(/^\d{1,3}\.\d{3}$/.test(s)&&near!=null){const a=+s,b=+s.replace('.','');return Math.abs(a-near)<=Math.abs(b-near)?a:b}
  return/^\d*\.?\d+$|^\d+\.$/.test(s)?+s:NaN}

// ---- Zustand ----
let years={},D=build({}),ready=false,cur=null,F={},dirty=false,sel=null,yr=null,mode='v',undo=null,busy=false;
const blank=()=>Object.fromEntries(Z.map(z=>[z.k,{v:'',alt:'',neu:'',sw:false}]));
const io=(v)=>v==null?'':fmt(v,6).replace(/\./g,'');
function load(i){const r=D.R.get(i)||{};F=blank();for(const z of Z){const f=F[z.k],x=r.x&&r.x[z.k];f.v=io(num(r[z.k]));if(x){f.sw=true;f.alt=io(x.alt);f.neu=io(x.neu);f.dat=x.dat}}dirty=false}
const now=()=>{const d=new Date;return ix(d.getFullYear(),d.getMonth()+1)};
function nextDue(){if(!D.I.length)return now()-1;const l=D.I[D.I.length-1],r=D.R.get(l),p=D.R.get(l-1)||{};return Z.some(z=>num(r[z.k])==null&&num(p[z.k])!=null)?l:l+1}

// ---- Eingabe ----
function calc(z){const f=F[z.k],p=z.t=='z'?prevOf(z.k,cur):null,v=parse(f.v,p&&p.v);
  if(v==null)return{p,v};if(Number.isNaN(v))return{p,v:null,err:'Bitte nur eine Zahl eingeben.'};
  if(z.t=='s')return{v,c:v};if(!p)return{p,v};
  if(f.sw){const a=parse(f.alt,p.v),n=parse(f.neu||'0',0);if(a==null||Number.isNaN(a)||Number.isNaN(n))return{p,v,err:'Endstand des alten Zählers fehlt.'};if(a<p.v)return{p,v,err:'Endstand alt ist kleiner als der letzte Stand.'};if(v<n)return{p,v,err:'Neuer Stand ist kleiner als der Startstand.'};return{p,v,c:a-p.v+v-n,x:{alt:a,neu:n,dat:f.dat||null}}}
  if(v<p.v)return{p,v,err:'Kleiner als der letzte Stand. Tippfehler oder Zählerwechsel?'};return{p,v,c:v-p.v}}
function drum(z,v){const[a,b='']=v.toFixed(z.d).split('.');return[...a.padStart(z.d==3?5:6,'0')].map(c=>`<i>${c}</i>`).join('')+(z.d==3?[...b].map(c=>`<i class="d">${c}</i>`).join(''):b&&b!='0'?`<i class="d">${b}</i>`:'')}
function patch(z){const q=calc(z),el=$('c-'+z.k),dr=el.querySelector('.drum'),ms=el.querySelector('.msg'),sh=q.v??(q.p?q.p.v:0);
  dr.innerHTML=drum(z,sh);dr.classList.toggle('old',q.v==null);
  let h='',cl='msg';
  if(q.err){h=q.err;cl+=' err'}
  else if(q.c!=null){const o=D.C[z.k].get(cur-12),hist=[];for(let j=cur-12;j>cur-72;j-=12){const c=D.C[z.k].get(j);if(c)hist.push(c.v)}
    h=z.t=='z'?`Verbrauch <b>${fmt(q.c,z.d)}</b> ${z.u}`:`<b>${fmt(q.c,z.d)}</b> ${z.u}`;
    if(hist.length>1&&z.g&&(q.c>1.6*Math.max(...hist)||q.c<.5*Math.min(...hist)))h+=`<br>Ungewöhnlich: im ${MN[M(cur)]} sonst ${fmt(Math.min(...hist),1)} bis ${fmt(Math.max(...hist),1)}. Bitte prüfen.`;
    else if(o)h+=`<br>Vorjahr ${fmt(o.v,z.d)} ${z.u}`;
    if(q.p&&cur-q.p.i>1)h+=`<br>über ${cur-q.p.i} Monate seit ${nm(q.p.i)}`}
  else if(z.t=='z')h=q.p?`Letzter Stand <b>${fmt(q.p.v,z.d)}</b><br>vom ${dt(last(q.p.i))}`:'Erster Stand, noch kein Verbrauch.';
  else{const o=D.C[z.k].get(cur-12);h='Summe des Monats eintragen.'+(o?`<br>Vorjahr ${fmt(o.v,z.d)} ${z.u}`:'')}
  ms.className=cl;ms.innerHTML=h;if(z.t=='z'){el.querySelector('.swap').hidden=!F[z.k].sw;el.querySelector('.lnk').textContent=F[z.k].sw?'Doch kein Zählerwechsel':'Zähler wurde gewechselt'}
  return q}
function bar(){const Q=Z.map(z=>[z,calc(z)]),e=Q.some(([,q])=>q.err),n=Q.filter(([,q])=>q.v!=null).length;
  $('save').disabled=!ready||busy||e||!n||!dirty;$('save').textContent=busy?'Speichert …':'Speichern';
  if(dirty&&!busy){$('undo').hidden=true;$('st').textContent=`${n} von ${Z.length} ausgefüllt`}}
function form(){
  $('f').hidden=false;const a=Math.min(cur,(D.I.length?D.I[0]:now())-24),b=Math.max(nextDue(),now(),cur);let o='';for(let i=b;i>=a;i--)o+=`<option value="${i}">${nm(i)}</option>`;$('mon').innerHTML=o;$('mon').value=cur;$('mnext').disabled=cur>=b;$('mprev').disabled=cur<=a;
  $('cards').innerHTML=Z.map(z=>`<div class="card" id="c-${z.k}"><label for="i-${z.k}">${esc(z.n)}<span>${z.s?z.s+', ':''}${z.u}</span></label><div class="info"><span>${esc(z.i||'Keine Zählernummer')}</span><button type="button" class="stift" data-stift="${z.k}" aria-label="Zählernummer und Lieferant von ${esc(z.n)} ändern" title="Zählernummer und Lieferant ändern"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l1-4.5L16.5 4a2.1 2.1 0 0 1 3 0l.5.5a2.1 2.1 0 0 1 0 3L8.500 19z M14.500 6l3.500 3.500"/></svg></button></div><div class="drum" aria-hidden="true"></div><input id="i-${z.k}" data-k="${z.k}" data-f="v" inputmode="decimal" autocomplete="off" placeholder="${z.t=='z'?'Neuer Stand':z.u+' im Monat'}"><div class="msg" aria-live="polite"></div>${z.t=='z'?`<div class="swap" hidden><label>Endstand alt<input id="a-${z.k}" data-k="${z.k}" data-f="alt" inputmode="decimal" autocomplete="off"></label><label>Startstand neu<input id="n-${z.k}" data-k="${z.k}" data-f="neu" inputmode="decimal" autocomplete="off" placeholder="0"></label><p>Die neue Zählernummer trägst du oben mit dem Stift ein.</p></div><button type="button" class="lnk" data-sw="${z.k}"></button>`:''}</div>`).join('');
  for(const e of $('cards').querySelectorAll('input'))e.value=F[e.dataset.k][e.dataset.f];
  for(const z of Z)patch(z);head();bar()}
function head(){const has=D.R.has(cur),d=last(cur),t=new Date;t.setHours(0,0,0,0);const n=Math.round((d-t)/864e5);
  $('due').textContent='Stand vom '+dt(d);
  $('sub').textContent=has&&cur!=nextDue()?`${nm(cur)} korrigieren.`:!D.I.length?'Noch keine Werte gespeichert. Trag die ersten Zählerstände ein.':n>0?`Alles eingetragen. Nächste Ablesung am ${dt(d)}.`:`${nm(cur)} ${has?'ist noch nicht vollständig':'fehlt noch'}. Trag die Stände vom Monatsletzten ein, den Rest rechnet die Seite.`}
function go(i,scroll){cur=i;load(i);$('undo').hidden=true;$('st').textContent='';form();if(scroll){$('top').scrollIntoView({behavior:'smooth'});$('i-'+Z[0].k).focus({preventScroll:true})}}

// ---- Auswertung ----
let ro;
function stats(){if(!D.I.length){$('stats').hidden=true;return}$('stats').hidden=false;
  const ys=[...new Set([...Object.values(D.C)].flatMap(c=>[...c.keys()].map(Y)))].sort((a,b)=>b-a);if(!ys.length){$('stats').hidden=true;return}
  if(!ys.includes(yr))yr=ys[0];$('yr').innerHTML=ys.map(y=>`<option>${y}</option>`).join('');$('yr').value=yr;
  const lm=Math.max(...V.map(v=>year(v.k,yr)?.l??-1));$('ovh').textContent=lm<11?`${yr} bis ${MN[lm]}, im Vergleich zum Vorjahr`:`${yr} im Vergleich zum Vorjahr`;
  const av=V.filter(v=>year(v.k,yr));if(!av.some(v=>v.k==sel))sel=av[0].k;
  $('kp').innerHTML=av.map(v=>{const c=cmp(v.k,yr),p=c.p,g=p==null||!v.g||Math.abs(p)<.5?'':(p*v.g>0?'good':'bad');return`<button id="k-${v.k}" data-k="${v.k}" aria-pressed="${v.k==sel}"><span>${esc(v.n)}</span><span><b>${fmt(c.a.s,c.a.s<100?1:0)}</b> <small>${v.u}</small></span><em class="${g}">${p==null?'':(p>0?'▲ +':p<0?'▼ −':'')+fmt(Math.abs(p),1,1)+' %'}</em></button>`}).join('');
  charts();tab1();tab2(ys)}
function charts(){const v=V.find(v=>v.k==sel),a=[],b=[];for(let m=0;m<12;m++){a.push(D.C[sel].get((yr-1)*12+m));b.push(D.C[sel].get(yr*12+m))}
  $('c1h').textContent=`${v.n} pro Monat (${v.u})`;const hp=a.some(Boolean);$('leg').innerHTML=(hp?`<span><i style="background:var(--prev)"></i>${yr-1}</span>`:'')+`<span><i style="background:var(--cur)"></i>${yr}</span>`;
  const S=[{n:yr,c:'var(--cur)',d:b}];if(hp)S.unshift({n:yr-1,c:'var(--prev)',d:a});
  draw($('c1'),MS,S,v,MN);
  const ys=[];for(let y=2013;y<=Math.max(yr,...D.I.map(Y));y++)if(year(sel,y))ys.push(y);
  const P=ys.map(y=>year(sel,y));$('c2h').textContent=`${v.n} pro Jahr (${v.u})`;
  draw($('c2'),ys.map(y=>"’"+String(y).slice(2)),[{n:'Summe',c:'var(--cur)',d:P.map(p=>({v:p.s,e:p.e,part:p.n<12?p.n:0}))}],v,ys.map((y,i)=>P[i].n<12?`${y} (${P[i].n} Monate)`:String(y)),true)}
function draw(svg,L,S,v,full,lab){const W=svg.clientWidth||600,H=250,l=46,b=24,t=22,w=(W-l)/L.length,mx=Math.max(1e-9,...S.flatMap(s=>s.d.map(d=>d?d.v:0)));
  const r=mx/4,e=10**Math.floor(Math.log10(r)),st=[1,2,2.5,5,10].map(x=>x*e).find(x=>x>=r),top=Math.ceil(mx/st)*st,y=q=>H-b-q/top*(H-b-t);let o='';
  for(let q=0;q<=top+st/9;q+=st)o+=`<line x1="${l}" x2="${W}" y1="${y(q)}" y2="${y(q)}" stroke="var(--line)"/><text x="${l-8}" y="${y(q)+5}" text-anchor="end">${fmt(q,2)}</text>`;
  const bw=Math.min(26,(w*.78-2*(S.length-1))/S.length);
  L.forEach((n,i)=>{const x0=l+w*i+(w-bw*S.length-2*(S.length-1))/2;if(w>30||!(i%2))o+=`<text x="${l+w*(i+.5)}" y="${H-5}" text-anchor="middle">${n}</text>`;
    S.forEach((s,j)=>{const d=s.d[i];if(!d||d.v<=0)return;const x=x0+j*(bw+2),yy=y(d.v),h=H-b-yy,R=Math.min(4,h,bw/2);o+=`<path d="M${x} ${H-b}V${yy+R}Q${x} ${yy} ${x+R} ${yy}H${x+bw-R}Q${x+bw} ${yy} ${x+bw} ${yy+R}V${H-b}Z" fill="${s.c}"${d.part?' opacity=".5"':''}/>`;if(lab&&w>44)o+=`<text class="v" x="${x+bw/2}" y="${yy-6}" text-anchor="middle">${fmt(d.v,d.v<100?1:0)}</text>`});
    const tx=full[i]+'\n'+S.map(s=>s.d[i]?`${lab?'':s.n+': '}${fmt(s.d[i].v,v.c)} ${v.u}${s.d[i].e?' (geschätzt verteilt)':''}`:'').filter(Boolean).join('\n');
    o+=`<rect x="${l+w*i}" y="0" width="${w}" height="${H}" fill="transparent" data-t="${esc(tx)}"/>`});
  svg.innerHTML=o;svg.setAttribute('aria-label',`Balkendiagramm ${v.n}, Werte stehen in den Tabellen darunter`)}
function tab1(){const z=mode=='z',K=z?Z.map(q=>({...q,c:q.d})):V,use=K.filter(k=>z?[...Array(12).keys()].some(m=>num(D.R.get(yr*12+m)?.[k.k])!=null):year(k.k,yr));
  $('th').textContent=`${z?'Zählerstände':'Verbrauch'} ${yr}`;$('tv').setAttribute('aria-pressed',!z);$('tz').setAttribute('aria-pressed',z);let est=false;const sw=[];
  let h=`<thead><tr><th class="name">Monat</th>${use.map(k=>`<th>${esc(k.n)}<br>${k.u}</th>`).join('')}</tr></thead><tbody>`;
  for(let m=0;m<12;m++){const i=yr*12+m,r=D.R.get(i);if(!r&&!use.some(k=>!z&&D.C[k.k].has(i)))continue;for(const k in r?.x||{}){const x=r.x[k];if(x&&BY[k])sw.push(`${BY[k].n}: ${x.dat?dt(new Date(x.dat+'T12:00')):nm(i)}, alter Zähler ${fmt(x.alt,3)}, neuer ab ${fmt(x.neu,3)}`)}
    h+=`<tr><th class="name"><button data-i="${i}">${MN[m]}</button></th>${use.map(k=>{if(z)return`<td>${fmt(num(r?.[k.k]),k.c)}</td>`;const c=D.C[k.k].get(i);if(c?.e)est=true;return`<td>${c?(c.e?'≈ ':'')+fmt(c.v,k.c,k.c==3?3:0):''}</td>`}).join('')}</tr>`}
  h+='</tbody>';if(!z)h+=`<tfoot><tr><th class="name">Summe</th>${use.map(k=>`<td>${fmt(year(k.k,yr).s,1,1)}</td>`).join('')}</tr><tr><th class="name">Ø pro Monat</th>${use.map(k=>{const q=year(k.k,yr);return`<td>${fmt(q.s/q.n,1,1)}</td>`}).join('')}</tr></tfoot>`;
  $('t1').innerHTML=h;$('tn').textContent=[sw.length?'Zählerwechsel: '+sw.join('; ')+'.':'',est?'≈ In diesem Zeitraum fehlt eine Ablesung, der Verbrauch ist gleichmäßig auf die Monate verteilt.':''].filter(Boolean).join(' ')}
function tab2(ys){let part=false;$('t2').innerHTML=`<thead><tr><th class="name">Jahr</th>${V.map(k=>`<th>${esc(k.n)}<br>${k.u}</th>`).join('')}</tr></thead><tbody>${ys.map(y=>`<tr><th class="name">${y}</th>${V.map(k=>{const q=year(k.k,y);if(q&&q.n<12)part=true;return`<td>${q?fmt(q.s,1,1)+(q.n<12?' *':''):''}</td>`}).join('')}</tr>`).join('')}</tbody>`;$('yn').textContent=part?'* Nicht alle zwölf Monate vorhanden.':''}
function csv(){const q=v=>v==null?'':String(Math.round(v*1e6)/1e6).replace('.',','),H=['Monat',...Z.map(z=>`${z.t=='z'?'Stand ':''}${z.n} (${z.u})`.replace(/ +/g,' ')),...V.filter(v=>BY[v.k]?.t!='s').map(v=>`Verbrauch ${v.n} (${v.u})`),'Zählerwechsel'],o=[H];
  for(const i of D.I){const r=D.R.get(i);o.push([dt(last(i)),...Z.map(z=>q(num(r[z.k]))),...V.filter(v=>BY[v.k]?.t!='s').map(v=>q(D.C[v.k].get(i)?.v)),Object.entries(r.x||{}).filter(([,x])=>x).map(([k,x])=>`${BY[k]?.n}: alt ${q(x.alt)}, neu ${q(x.neu)}`).join(' / ')])}
  return'\ufeff'+o.map(r=>r.map(c=>/[;"\n]/.test(c)?'"'+c.replace(/"/g,'""')+'"':c).join(';')).join('\r\n')}

// ---- Speichern ----
const write=(i,rec)=>api.setzen(haus.id,Y(i),M(i)+1,rec);
function full(r){const o={x:{}};for(const z of Z){o[z.k]=num(r?.[z.k]);o.x[z.k]=r?.x?.[z.k]||null}return o}
async function save(){if($('save').disabled)return;const i=cur,old=full(D.R.get(i)),r=full({});for(const z of Z){const q=calc(z);r[z.k]=q.v??null;r.x[z.k]=q.x||null}
  busy=true;bar();try{await write(i,r);busy=false;dirty=false;years={...years,[Y(i)]:{...years[Y(i)],['m'+String(M(i)+1).padStart(2,'0')]:r}};D=build(years);yr=Y(i);go(nextDue());stats();undo={i,old};$('st').textContent=nm(i)+' gespeichert.';$('undo').hidden=false}
  catch(e){busy=false;bar();$('st').textContent='Nicht gespeichert, deine Eingaben stehen noch hier. Bitte noch einmal versuchen.'}}
$('f').addEventListener('submit',e=>{e.preventDefault();save()});
$('undo').onclick=async()=>{const u=undo,hid=haus.id;$('undo').hidden=true;try{await write(u.i,u.old);if(hid!=haus.id)return;years={...years,[Y(u.i)]:{...years[Y(u.i)],['m'+String(M(u.i)+1).padStart(2,'0')]:u.old}};D=build(years);go(u.i);stats();$('st').textContent='Zurückgenommen.'}catch{$('undo').hidden=false;$('st').textContent='Rückgängig hat nicht geklappt.'}};
$('cards').addEventListener('input',e=>{const{k,f}=e.target.dataset;if(!k)return;F[k][f]=e.target.value;dirty=true;patch(BY[k]);bar();snap()});
$('cards').addEventListener('keydown',e=>{if(e.key!='Enter'||e.target.tagName!='INPUT')return;const a=[...$('cards').querySelectorAll('input')].filter(x=>x.offsetParent),n=a[a.indexOf(e.target)+1];e.preventDefault();(n||$('save')).focus()});
$('cards').addEventListener('click',e=>{const st=e.target.closest('[data-stift]');if(st)return api.stift(haus.id,st.dataset.stift,st.parentNode);const k=e.target.dataset.sw;if(!k)return;const f=F[k];f.sw=!f.sw;if(!f.sw){f.alt=f.neu='';$('a-'+k).value=$('n-'+k).value='';delete f.dat}dirty=true;patch(BY[k]);bar();if(f.sw)$('a-'+k).focus();snap()});
$('mon').onchange=e=>go(+e.target.value);$('mprev').onclick=()=>go(cur-1);$('mnext').onclick=()=>go(cur+1);
$('yr').onchange=e=>{yr=+e.target.value;stats();snap()};$('kp').onclick=e=>{const b=e.target.closest('button');if(!b)return;sel=b.dataset.k;for(const x of $('kp').children)x.setAttribute('aria-pressed',x==b);charts();snap()};
$('tv').onclick=()=>{mode='v';tab1()};$('tz').onclick=()=>{mode='z';tab1()};$('t1').onclick=e=>{const i=e.target.dataset.i;if(i)go(+i,true)};
for(const s of[$('c1'),$('c2')]){s.onpointermove=s.onpointerdown=e=>{const t=e.target.dataset?.t,T=$('tip');T.hidden=!t;if(t){T.textContent=t;T.style.left=Math.min(e.clientX+14,innerWidth-T.offsetWidth-8)+'px';T.style.top=Math.max(8,e.clientY-T.offsetHeight-12)+'px'}};s.onpointerleave=()=>$('tip').hidden=true}
ro=new ResizeObserver(()=>{if(!$('stats').hidden)charts()});ro.observe($('ov'));
const snap=()=>{};
$('pdf').onclick=()=>api.bericht();$('csv').hidden=false;$('csv').onclick=()=>{const a=document.createElement('a'),u=URL.createObjectURL(new Blob([csv()],{type:'text/csv'}));a.href=u;a.download=`zaehlerstaende-${(haus.name||'haus').toLowerCase().replace(/[^a-z0-9äöüß]+/g,'-')}.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(u),9e3)};
function daten(y){ready=true;if(busy)return;const same=JSON.stringify(y)==JSON.stringify(years);if(same&&cur!=null)return;years=y;D=build(years);
  if(cur==null)cur=nextDue();
  if(!dirty){const m=$('st').textContent,u=$('undo').hidden,a=root.activeElement?.id;load(cur);form();$('st').textContent=m;$('undo').hidden=u;if(a?.match(/^[ian]-/))$(a)?.focus({preventScroll:true})}else{for(const z of Z)patch(z);bar()}
  stats()}
// Haus zeigen. Angefangene Eingaben bleiben beim Wechsel und bei geänderten Zählern erhalten.
let haus={};const entwurf={};
function zeigen(h){
  if(busy&&h.id!=haus.id)return setTimeout(()=>zeigen(h),100);
  if(h.id!=haus.id){if(dirty)entwurf[haus.id]={cur,F};else delete entwurf[haus.id];
    haus=h;zaehlen(h.zaehler);years={};cur=null;yr=null;dirty=false;undo=null;$('undo').hidden=true;$('st').textContent='';$('stats').hidden=true;
    const e=entwurf[h.id];if(e){cur=e.cur;F={...blank(),...e.F};dirty=true;D=build(years);form()}
    daten(h.jahre)}
  else{const neu=JSON.stringify(h.zaehler)!=JSON.stringify(haus.zaehler);haus=h;
    if(neu){zaehlen(h.zaehler);F={...blank(),...F};D=build(years);const m=$('st').textContent;form();$('st').textContent=m;stats()}
    daten(h.jahre)}}
// Für den PDF-Bericht: dieselben Verbräuche wie in der Auswertung
const werte=()=>({haus:haus.name,V,D,jahr:yr});
return{zeigen,werte,leeren(){for(const k in entwurf)delete entwurf[k];haus={};cur=null;dirty=false},fehler(t){$('sub').textContent=t}};
}
