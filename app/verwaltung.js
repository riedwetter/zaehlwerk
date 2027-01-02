// Copyright (C) 2027 riedwetter.com
// SPDX-License-Identifier: GPL-3.0-or-later
// Anmeldung, Menü, Häuser, Zähler und Assistent. Die Auswertung selbst steht in nebenkosten.js
const CSS2=`
.kopf{flex-wrap:nowrap}#set{position:relative;width:48px;height:48px;display:grid;place-items:center}#set.neu::after{content:'';position:absolute;top:5px;right:5px;width:12px;height:12px;border-radius:50%;background:#d3222a;border:2px solid #fff}#set svg{width:26px;height:26px;margin:0;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round}
#hz{margin:4px 0 2px;font-size:18px;font-weight:600}#hz select{max-width:min(70vw,360px)}
#dm{background:var(--ink);color:var(--bg);padding:8px 0;position:sticky;top:0;z-index:2}#dm .row>span{flex:1 1 220px}
.schalter{display:flex;gap:12px;align-items:center;min-height:48px;font-weight:600;font-size:17px;cursor:pointer}.schalter input{appearance:none;flex:none;width:52px;height:30px;margin:0;border-radius:15px;border:2px solid var(--mut);background:radial-gradient(circle at 13px 50%,var(--mut) 9px,transparent 10px);cursor:pointer}.schalter input:checked{border-color:var(--good);background:radial-gradient(circle at 35px 50%,var(--card) 9px,transparent 10px),var(--good)}.schalter input:disabled{opacity:.5}#dlg a{color:inherit;font-weight:600}.abdruck{font:13px/1.5 ui-monospace,monospace;overflow-wrap:anywhere}
.fuss{padding-top:0;padding-bottom:32px}.fuss button{background:none;border:0;padding:0;text-align:left;text-decoration:underline;text-underline-offset:3px}
.rechte{display:block;margin-top:6px;font-size:14px}.rechte a{color:inherit}.kiste .rechte{margin-top:18px;color:var(--mut)}
.platz{height:12px;border-radius:6px;border:1.5px solid var(--mut);overflow:hidden;margin:0 0 6px}.platz i{display:block;height:100%;background:var(--mut)}.platz.knapp i{background:var(--bad)}
.vb{width:34px}#di .row select{margin-bottom:8px}.voll{background:var(--ink);color:var(--bg);border:0;font-weight:700;padding:0 20px}.voll:disabled{opacity:.5}.weg{color:var(--bad)}
.seg button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.farbe{display:flex;align-items:center;gap:8px}.farbe i{width:22px;height:22px;border-radius:50%;border:1.5px solid var(--mut)}
.lief{position:relative;display:block}.lief ul{list-style:none;margin:4px 0 0;padding:4px;max-height:264px;overflow-y:auto;border:1.5px solid var(--mut);border-radius:6px;background:var(--card);font-weight:400}.lief li{padding:9px 8px;border-radius:4px;cursor:pointer;font-size:16px;line-height:1.3;overflow-wrap:anywhere}.lief li small{display:block;font-size:14px;color:var(--mut)}.lief li[aria-selected=true],.lief li[role=option]:hover{background:var(--sel)}.lief li.hin{color:var(--mut);font-size:14px;cursor:default}
.card label .lief{white-space:normal;color:var(--ink);font-size:16px}.card .stamm{font-size:14px}.card .stamm .feld{display:block;font-size:14px;margin-bottom:10px}.card .stamm input{font-size:16px;font-weight:400}.card .stamm .voll,.card .stamm .ghost{min-height:44px}
.feld{display:block;font-weight:600;font-size:15px;margin-bottom:14px}.feld input,.feld select{display:block;width:100%;min-height:46px;margin-top:4px;border:1.5px solid var(--mut);border-radius:6px;background:var(--card);color:var(--ink);padding:0 12px;font-size:16px;font-weight:400}.feld input[type=file]{padding:10px 12px}.feld select:disabled{opacity:.6;cursor:default}
.paar{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:0 14px}
.status:empty{display:none}.status{margin:12px 0 0}.fehler{color:var(--bad);font-weight:600}
.frage{border:2px solid var(--ink);border-radius:8px;padding:14px;margin:14px 0}.frage p{margin:0 0 12px}
.wahl{display:flex;gap:10px;align-items:flex-start;margin:0 0 10px;cursor:pointer}.wahl input,.zw>label input{width:20px;height:20px;margin:2px 0 0;flex:none;accent-color:var(--cur)}
#dlg{border:0;padding:0 24px 24px;margin:0 0 0 auto;width:min(460px,100vw);max-width:none;height:100dvh;max-height:none;overflow-y:auto;background:var(--bg);color:var(--ink)}#dlg::backdrop{background:#0009}
.dkopf{position:sticky;top:0;background:var(--bg);padding:18px 0 12px;z-index:1;flex-wrap:nowrap}.dkopf h2{font-size:24px}#dlg h3{font-size:16px;margin:22px 0 8px}#dlg p{margin:0 0 12px}
.eintrag{display:flex;width:100%;align-items:center;gap:10px;min-height:56px;background:none;border:0;border-top:1px solid var(--line);border-radius:0;padding:8px 4px;text-align:left;font-size:17px;font-weight:600}.eintrag:hover{background:var(--sel)}.eintrag small{margin-left:auto;font-weight:400;color:var(--mut);font-size:14px;text-align:right}.eintrag::after{content:'›';font-size:22px;color:var(--mut)}
.haus{border-top:1px solid var(--line);padding:14px 0}.haus b{font-size:17px}.haus .row{margin-top:10px}.zl{list-style:none;margin:8px 0 0;padding:0 0 0 12px;border-left:3px solid var(--line)}.zl li{display:flex;gap:10px;justify-content:space-between;align-items:baseline;padding:3px 0}.zl span{overflow-wrap:anywhere}.zl small{color:var(--mut);font-size:14px;text-align:right;overflow-wrap:anywhere}
details{border-top:1px solid var(--line)}summary{cursor:pointer;padding:12px 4px;font-weight:600;min-height:46px}summary small{font-weight:400;color:var(--mut);font-size:14px;margin-left:6px}details>div{padding:4px 4px 16px}
#vl .neues{max-height:45vh;overflow-y:auto;margin:0 0 14px}#vl .neues h4:first-child{margin-top:0}#vl h4{margin:16px 0 4px;font-size:15px}#vl h4 span{font-weight:400;color:var(--mut)}#vl ul{margin:0;padding-left:20px}
.tor{min-height:100vh;display:grid;place-items:center;padding:16px;background:var(--band)}.kiste{width:min(400px,100%);background:var(--card);border-radius:12px;padding:28px 24px}.kiste.breit{width:min(620px,100%)}.kiste h1{font-size:30px;margin-bottom:10px}.kiste p{margin:0 0 16px}.kiste .status{margin:0 0 16px}#tk{width:100%;min-height:50px;font-size:17px}
.gross{display:block;width:100%;text-align:left;background:none;border:2px solid var(--ink);border-radius:10px;padding:16px;margin-bottom:12px}.gross:hover{background:var(--sel)}.gross b{display:block;font-size:18px}.gross span{color:var(--mut)}
.zw{border-top:1px solid var(--line);padding:10px 0}.zw>label{display:flex;gap:10px;font-weight:600;cursor:pointer;min-height:30px}.zw>label small{margin-left:auto;font-weight:400;color:var(--mut);font-size:14px}.zw .paar{margin:10px 0 0 30px}.zw .feld{margin-bottom:6px}
.enden{display:flex;gap:10px;margin-top:20px}.enden .voll{margin-left:auto}
`;
const SCHEMEN=[['klassisch','Klassisch','#ffd426','#5b6167'],['blau','Blau','#cbe2fa','#1b66b8'],['gruen','Grün','#c9ead4','#1c7a49'],['beere','Beere','#f6d2e3','#a32f6b']];
const EINH=['m³','kWh','MWh','l','kg'],ARTEN={stand:'Zählerstand',monat:'Monatswert',summe:'Berechnet'};
// Auswahl im Assistenten
const VORLAGEN=[['kw','Kaltwasser','m³'],['ww','Warmwasser','m³'],['wasser','Wasser zusammen (kalt und warm)','m³','summe',-1,['kw','ww']],['haus','Wasser Hauptzähler','m³'],['og','Strom','kWh'],['ges','Strom Hauptzähler','kWh'],['gas','Gas','m³'],['fw','Fernwärme','kWh'],['wp','Wärmepumpe','kWh'],['oel','Heizöl','l','monat'],['wb','Wallbox','kWh','monat',0],['pv','Solarertrag','kWh','monat',1]].map(([id,name,einheit,art='stand',ziel=-1,plus])=>({id,name,einheit,art,ziel,...(plus?{plus,minus:[]}:{})}));
const merken={demo(an){try{if(an!==undefined)an?sessionStorage.setItem('nebenkosten.demo','1'):sessionStorage.removeItem('nebenkosten.demo');return sessionStorage.getItem('nebenkosten.demo')=='1'}catch{return!!an}},lies(k){try{return localStorage.getItem('nebenkosten.'+k)}catch{return null}},setz(k,v){try{v==null?localStorage.removeItem('nebenkosten.'+k):localStorage.setItem('nebenkosten.'+k,v)}catch{}}};
// Baut ein Element; Text wird nie als HTML gelesen
function el(tag,eig={},...kinder){const e=document.createElement(tag);for(const k in eig){const v=eig[k];if(v==null||v===false)continue;if(k in e&&k!='list')e[k]=v;else e.setAttribute(k,v===true?'':v)}e.append(...kinder.filter(k=>k!=null&&k!==false));return e}
const knopf=(text,onclick,klasse='ghost',eig={})=>el('button',{type:'button',className:klasse,textContent:text,onclick,...eig});
const feld=(text,eingabe)=>el('label',{className:'feld'},text,eingabe);
const wahlfeld=(liste,wert,onchange,eig={})=>{const s=el('select',{...eig,onchange:()=>onchange(s.value)},...liste.map(([w,t])=>el('option',{value:w,textContent:t})));s.value=wert;return s};
const neueId=()=>'z'+[...crypto.getRandomValues(new Uint8Array(4))].map(b=>b.toString(16).padStart(2,'0')).join('');
const zeit=d=>{const[t,u]=d.split('T');return t.split('-').reverse().join('.')+(u?`, ${u} Uhr`:'')};
const versionen=L=>L.flatMap(v=>[el('h4',{},v.version+' ',el('span',{textContent:'vom '+zeit(v.datum)})),el('ul',{},...v.punkte.map(p=>el('li',{textContent:p})))]);
const gb=b=>b<1e9?Math.floor(b/1e6).toLocaleString('de-DE')+' MB':(Math.floor(b/1e8)/10).toLocaleString('de-DE',{minimumFractionDigits:1})+' GB';
const platz=s=>{if(!s?.gesamt)return[];const knapp=s.frei<3e8;return[el('h3',{textContent:'Speicherplatz'}),el('div',{className:'platz'+(knapp?' knapp':''),'aria-hidden':'true'},el('i',{style:`width:${Math.min(100,Math.max(1,100-s.frei/s.gesamt*100))}%`})),el('p',{id:'sp',textContent:`${gb(s.frei)} von ${gb(s.gesamt)} frei`}),knapp&&el('p',{className:'fehler',textContent:'Der Speicher ist fast voll. Ohne freien Platz kann zaehlwerk nichts mehr speichern.'})].filter(Boolean)};
const mz=(n,e,m)=>`${n} ${n==1?e:m}`;
function ablesungen(y){const m=[];for(const j in y||{})if(/^\d{4}$/.test(j))for(const k in y[j])if(/^m\d\d$/.test(k)&&y[j][k])m.push(j+k.slice(1));m.sort();const z=x=>x.slice(4)+'/'+x.slice(0,4);return m.length?`${mz(m.length,'Ablesung','Ablesungen')}, ${z(m[0])} bis ${z(m.at(-1))}`:'noch keine Ablesungen'}
// Liest eine Datei und sagt, was drin ist. alt: bis Version 1.1, dort gab es nur ein Haus ohne Namen
async function dateiLesen(f){if(f.size>4.9e6)throw Error('Die Datei ist zu groß.');let j;try{j=JSON.parse(await f.text())}catch{throw Error('Das ist keine zaehlwerk-Datei.')}
  if(j?.format=='nebenkosten'&&Array.isArray(j.haeuser))return{j,name:f.name,alt:false,haeuser:j.haeuser.map(h=>({name:String(h?.name),text:ablesungen(h?.jahre)}))};
  const y=j?.format=='nebenkosten'?j.jahre:j?.key=='nebenkosten'?j.data:j,t=ablesungen(y);if(t=='noch keine Ablesungen')throw Error('Das ist keine zaehlwerk-Datei.');return{j,name:f.name,alt:true,haeuser:[{name:null,text:t}]}}
function dateiWahl(dann){const i=el('input',{type:'file',accept:'.json,application/json',onchange:()=>i.files[0]&&dann(i.files[0])});return i}

// ---- Lieferanten: Liste wird erst beim ersten Suchen geladen ----
const SPARTE={s:'Strom',g:'Gas',w:'Wasser'};
const einfach=t=>t.toLowerCase().replace(/ß/g,'ss').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/([aou])e/g,'$1').replace(/[^a-z0-9]+/g,' ').trim();
let lieferanten=null;
const lieferantenLaden=()=>lieferanten??=fetch('lieferanten.json').then(a=>{if(!a.ok)throw 0;return a.json()}).then(j=>j.liste.map(([name,art,ort])=>({name,art,ort,s:' '+einfach(name),o:' '+einfach(name+' '+ort)}))).catch(()=>{lieferanten=null;return[]});
const sparte=z=>/gas/i.test(z.name)?'g':/wasser/i.test(z.name)?'w':z.einheit=='kWh'||z.einheit=='MWh'?'s':/^m³|^l$/.test(z.einheit)?'w':'';
function lieferantenSuche(liste,text,art){const w=einfach(text).split(' ').filter(Boolean);if(!w.length)return[];
  return liste.filter(l=>w.every(q=>l.o.includes(q))).map(l=>[(!art||l.art.includes(art)?0:!l.art||art=='w'&&/ (stadt|gemeinde|kommunal|kreis)|werke /.test(l.s+' ')?4:8)+(l.s.startsWith(' '+w[0])?0:w.every(q=>l.s.includes(' '+q))?1:w.every(q=>l.o.includes(' '+q))?2:3),l]).sort((a,b)=>a[0]-b[0]||a[1].name.localeCompare(b[1].name,'de')).map(x=>x[1])}
let lnr=0,zeiger=false;
for(const[a,w]of[['pointerdown',true],['pointerup',false],['pointercancel',false]])addEventListener(a,()=>{zeiger=w},true);
// Textfeld mit Vorschlägen. Ein Name, der nicht in der Liste steht, ist auch erlaubt
function lieferantFeld(z,wert,oninput){const id='lf'+ ++lnr,ul=el('ul',{id,role:'listbox','aria-label':'Lieferanten',hidden:true});let treffer=[],an=-1,lauf=0;
  const i=el('input',{value:wert||'',maxLength:100,autocomplete:'off',spellcheck:false,placeholder:'Suchen oder eintippen',role:'combobox','aria-autocomplete':'list','aria-expanded':'false','aria-controls':id});
  const zu=()=>{lauf++;ul.hidden=true;an=-1;i.setAttribute('aria-expanded','false');i.removeAttribute('aria-activedescendant')};
  const nimm=l=>{i.value=l.name;oninput(l.name);zu()};
  const marke=n=>{an=n;[...ul.children].forEach((li,k)=>li.role=='option'&&li.setAttribute('aria-selected',String(k==n)));const li=ul.children[n];if(li){li.scrollIntoView({block:'nearest'});i.setAttribute('aria-activedescendant',li.id)}};
  const suche=async()=>{const n=++lauf,L=await lieferantenLaden();if(n!=lauf)return;if(!i.value.trim()||!L.length)return zu();const alle=lieferantenSuche(L,i.value,sparte(z));treffer=alle.slice(0,40);an=-1;i.removeAttribute('aria-activedescendant');
    ul.replaceChildren(...treffer.map((l,k)=>el('li',{id:id+'-'+k,role:'option','aria-selected':'false',onclick:e=>{e.preventDefault();nimm(l)}},l.name,el('small',{textContent:[[...l.art].map(a=>SPARTE[a]).join(', ')||'Versorger',l.ort].filter(Boolean).join(' in ')}))),
      el('li',{className:'hin',role:'presentation',textContent:!alle.length?'Nicht in der Liste. Der eingetippte Name wird trotzdem gespeichert.':alle.length>40?`${alle.length-40} weitere, bitte genauer suchen.`:'Nicht dabei? Einfach den Namen eintippen.'}));ul.hidden=false;ul.scrollTop=0;i.setAttribute('aria-expanded','true')};
  i.oninput=()=>{oninput(i.value.trim());suche()};// Erst nach dem Loslassen schließen, sonst rutscht der angeklickte Knopf unter dem Zeiger weg
  i.onblur=()=>{const n=lauf,weg=()=>n==lauf&&!i.matches(':focus')&&zu();zeiger?addEventListener('pointerup',()=>setTimeout(weg),{once:true}):setTimeout(weg,200)};ul.onpointerdown=e=>e.pointerType=='mouse'&&e.preventDefault();
  i.onkeydown=e=>{if(e.key=='Escape'&&!ul.hidden){e.preventDefault();e.stopPropagation();zu()}else if((e.key=='ArrowDown'||e.key=='ArrowUp')){e.preventDefault();if(ul.hidden)suche();else if(treffer.length)marke((an+(e.key=='ArrowDown'?1:an<0?0:-1)+treffer.length)%treffer.length)}else if(e.key=='Enter'&&!ul.hidden&&an>=0){e.preventDefault();e.stopPropagation();nimm(treffer[an])}};
  return el('span',{className:'lief'},i,ul)}

const rechte=datum=>el('span',{className:'rechte'},`© ${datum.slice(0,4)} `,el('a',{href:'https://www.riedwetter.com',target:'_blank',rel:'noopener',textContent:'riedwetter.com'}),', Lizenz: ',el('a',{href:'LICENSE',target:'_blank',rel:'noopener',textContent:'GPL-3.0-or-later'}));
const GERUEST=`<div id="tor" class="tor" hidden><form id="tf" class="kiste"><h1>zaehlwerk</h1><p id="tt"></p><label class="feld" id="tbl">Benutzer<input id="tb" autocomplete="username" autocapitalize="none" spellcheck="false" required></label><label class="feld" id="tpl">Passwort<input type="password" id="tp" autocomplete="current-password" required></label>
<div id="tneu" hidden><label class="feld">Neues Passwort, mindestens 8 Zeichen und 1 Sonderzeichen<input type="password" id="tn1" autocomplete="new-password" minlength="8"></label><label class="feld">Neues Passwort wiederholen<input type="password" id="tn2" autocomplete="new-password"></label></div>
<p id="te" class="status fehler" role="alert"></p><button id="tk" class="voll"></button><span id="tr"></span></form></div>
<div id="assi" class="tor" hidden><div class="kiste breit" id="ak"></div></div>
<dialog id="dlg" aria-labelledby="dh"><div class="row dkopf"><button type="button" class="ghost ar" id="dz" aria-label="Zurück">‹</button><h2 id="dh"></h2><span class="sp"></span><button type="button" class="ghost" id="dzu">Schließen</button></div><div id="di"></div></dialog>`;

class Nebenkosten extends HTMLElement{
  connectedCallback(){
    const r=this.attachShadow({mode:'open'});r.innerHTML='<style>'+CSS+CSS2+'</style><div id="app" hidden>'+HTML+'</div>'+GERUEST;
    const $=i=>r.getElementById(i);
    let geladen=null,token=merken.lies('token'),schreibt=0,stand=0,daten=null,hid=merken.lies('haus'),pwAlt=null,wechsel=false,demo=merken.demo();
    const sicht=w=>{for(const i of['app','tor','assi'])$(i).hidden=i!=w};
    const haus=()=>daten?.haeuser.find(h=>h.id==hid)||daten?.haeuser[0];

    // ---- Hell und dunkel ----
    const geraet=matchMedia('(prefers-color-scheme:dark)');let farbe=merken.lies('farbe')||'auto',schema=merken.lies('schema')||'klassisch';
    const faerben=()=>{const d=farbe=='auto'?geraet.matches:farbe=='dunkel';this.toggleAttribute('dunkel',d);this.setAttribute('schema',schema);document.documentElement.style.colorScheme=d?'dark':'light'};
    geraet.onchange=faerben;faerben();

    // ---- Verbindung ----
    const ruf=async(pfad,inhalt)=>{
      let a,j;const h={},post=inhalt!==undefined,roh=inhalt instanceof Blob;if(token)h.Authorization='Bearer '+token;if(demo)h['X-Demo']='1';if(post)h['Content-Type']=roh?'application/zip':'application/json';
      try{a=await fetch('api/'+pfad,{method:post?'POST':'GET',headers:h,cache:'no-store',body:roh?inhalt:post?JSON.stringify(inhalt):undefined});j=await a.json()}catch{throw Error('Der Server ist nicht erreichbar.')}
      if(a.ok)return j;
      if(j.code=='https')location.reload();else if(j.code=='anmelden'){token=null;merken.setz('token',null);torZeigen()}else if(j.code=='wechsel')torZeigen(true);
      throw Error(j.fehler||'Das hat nicht geklappt.')};
    const aendern=async(pfad,inhalt)=>{schreibt++;stand++;try{return await ruf(pfad,inhalt)}finally{schreibt--}};
    const s=seite(r,{bericht:()=>menue('bericht'),
      setzen:(haus,jahr,monat,werte)=>aendern('setzen',{haus,jahr,monat,werte}),
      // Stift auf der Karte: Zählernummer und Lieferant an Ort und Stelle ändern
      stift:(hausId,id,ort)=>{const z=haus().zaehler.find(q=>q.id==id),neu={nummer:z.nummer||'',lieferant:z.lieferant||''},m=meldung(),nr=el('input',{value:neu.nummer,maxLength:100,autocomplete:'off',spellcheck:false,oninput:()=>{neu.nummer=nr.value}});
        const zurueck=()=>r.querySelector(`[data-stift="${id}"]`)?.focus({preventScroll:true});
        const sichern=tun(m,async()=>{await aendern('zaehler',{haus:hausId,zaehler:id,...neu});box.replaceWith(ort);await neuLaden();zurueck()}),ab=()=>{box.replaceWith(ort);zurueck()};
        const box=el('div',{className:'stamm',onkeydown:e=>{if(e.target.tagName!='INPUT')return;e.stopPropagation();if(e.key=='Enter'){e.preventDefault();sichern()}else if(e.key=='Escape')ab()}},feld('Zählernummer',nr),feld('Aktueller Lieferant',lieferantFeld(z,neu.lieferant,w=>{neu.lieferant=w})),el('div',{className:'row'},knopf('Übernehmen',sichern,'voll'),knopf('Abbrechen',ab)),m);
        ort.replaceWith(box);nr.focus({preventScroll:true});nr.select()}});
    const zeigen=()=>{punkt();$('dm').hidden=!demo;const h=haus();if(!h)return assistent();hid=h.id;if(!demo)merken.setz('haus',hid);
      const mehr=daten.haeuser.length>1;$('hl').hidden=!mehr;$('hn').textContent=mehr?'':h.name;$('hw').replaceChildren(...daten.haeuser.map(x=>el('option',{value:x.id,textContent:x.name})));$('hw').value=hid;
      const v=daten.aenderungen[0];$('ver').replaceChildren(geladen&&geladen!=daten.version?knopf(`Version ${daten.version} ist installiert. Seite neu laden`,()=>location.reload()):knopf(`Version ${v.version} vom ${zeit(v.datum)}`,()=>menue('version'),''),rechte(v.datum));
      if($('assi').hidden){sicht('app');s.zeigen(h)}};
    const holen=async()=>{if(!token||schreibt||document.hidden||!$('tor').hidden)return;const n=stand;
      try{const j=await ruf('daten');if(n!=stand||schreibt)return;const erst=!daten;daten=j;geladen??=j.version;if(erst)$('assi').hidden=true;zeigen()}
      catch(x){if(token&&!daten){sicht('app');s.fehler('Die Daten sind gerade nicht erreichbar. Die Seite versucht es weiter.')}}};
    // Punkt am Menü-Symbol, wenn es eine neue Version gibt
    const punkt=()=>{$('set').classList.toggle('neu',!!daten?.update_neu);$('set').setAttribute('aria-label',daten?.update_neu?'Menü öffnen, Update verfügbar':'Menü öffnen')};
    const neuLaden=async()=>{stand++;const j=await ruf('daten');daten=j;zeigen()};
    // ---- Demo: eigene Daten auf dem Server, gilt nur für diesen Tab ----
    const demoSetzen=async an=>{const vorher=demo;if(an)await ruf('demo',{});demo=an;stand++;
      try{const j=await ruf('daten');stand++;daten=j}catch(x){demo=vorher;throw x}
      merken.demo(an);hid=an?null:merken.lies('haus');if($('dlg').open)$('dlg').close();$('assi').hidden=true;zeigen();scrollTo(0,0)};
    $('dmx').onclick=()=>demoSetzen(false).catch(x=>s.fehler(x.message));
    $('hw').onchange=()=>{hid=$('hw').value;zeigen()};

    // ---- Anmeldung ----
    fetch('api/version').then(a=>a.json()).then(v=>$('tr').replaceWith(rechte(v.datum))).catch(()=>{});
    const torZeigen=(w=false)=>{wechsel=w;if($('dlg').open)$('dlg').close();this._vor=$('assi').hidden?'app':'assi';sicht('tor');$('te').textContent='';$('tneu').hidden=!w;$('tbl').hidden=w;$('tb').required=!w;$('tpl').hidden=w&&pwAlt!=null;$('tp').required=!$('tpl').hidden;$('tpl').firstChild.data=w?'Bisheriges Passwort':'Passwort';$('tn1').required=$('tn2').required=w;
      $('tt').textContent=w?'Das ist die erste Anmeldung. Bitte leg jetzt ein eigenes Passwort fest.':'Bitte anmelden.';$('tk').textContent=w?'Passwort festlegen':'Anmelden';$('tp').value=$('tn1').value=$('tn2').value='';(w?$('tpl').hidden?$('tn1'):$('tp'):$('tb').value?$('tp'):$('tb')).focus()};
    const drin=t=>{token=t;merken.setz('token',t)};
    $('tf').onsubmit=async e=>{e.preventDefault();$('te').textContent='';$('tk').disabled=true;
      try{
        if(wechsel){if($('tn1').value!=$('tn2').value)throw Error('Die beiden neuen Passwörter sind verschieden.');
          drin((await ruf('passwort',{alt:pwAlt??$('tp').value,neu:$('tn1').value})).token);pwAlt=null}
        else{const p=$('tp').value,a=await ruf('anmelden',{benutzer:$('tb').value,passwort:p});drin(a.token);if(a.wechsel){pwAlt=p;torZeigen(true);return}}
        $('tp').value=$('tn1').value=$('tn2').value='';sicht(daten&&this._vor=='assi'?'assi':'app');await holen()}
      catch(x){$('te').textContent=x.message}finally{$('tk').disabled=false}};
    const abmelden=async()=>{try{await ruf('abmelden',{})}catch{}token=null;merken.setz('token',null);demo=merken.demo(false);hid=merken.lies('haus');daten=null;s.leeren();$('assi').hidden=true;torZeigen()};

    // ---- Menü ----
    function meldung(){const p=el('p',{className:'status',role:'status'});p.sag=(t,f)=>{p.textContent=t;p.className='status'+(f?' fehler':'')};return p}
    function tun(m,was){return async(...a)=>{m.sag('');try{const t=await was(...a);if(t)m.sag(t)}catch(x){m.sag(x.message,1)}}}
    let seitenName='start',zid=null;const UNTER=['daten','backup','lieferanten','demo','https','passwort','version'];
    const menue=(wo='start')=>{seitenName=wo;const[titel,bauen]=SEITEN[wo];$('dh').textContent=titel;$('dz').hidden=wo=='start';$('di').replaceChildren(...[bauen()].flat());if(!$('dlg').open)$('dlg').showModal();$('dlg').scrollTop=0};
    $('set').onclick=()=>menue();$('dz').onclick=()=>menue(UNTER.includes(seitenName)?'einstellungen':seitenName=='zaehler'?'haeuser':'start');$('dzu').onclick=()=>$('dlg').close();
    $('dlg').onclick=e=>{if(e.target==$('dlg')&&e.clientX<$('dlg').getBoundingClientRect().left)$('dlg').close()};
    const eintrag=(text,wo,klein='')=>el('button',{type:'button',className:'eintrag',onclick:()=>menue(wo)},text,el('small',{textContent:klein}));
    const SEITEN={
      start:['Menü',()=>{const seg=el('div',{className:'row seg',role:'group','aria-label':'Darstellung'});
        for(const[f,t]of[['auto','Wie das Gerät'],['hell','Hell'],['dunkel','Dunkel']])seg.append(knopf(t,()=>{farbe=f;merken.setz('farbe',f=='auto'?null:f);faerben();for(const b of seg.children)b.setAttribute('aria-pressed',b.dataset.f==f)},'ghost',{'aria-pressed':String(f==farbe)}));
        [...seg.children].forEach((b,i)=>b.dataset.f=['auto','hell','dunkel'][i]);
        const sch=el('div',{className:'row seg',role:'group','aria-label':'Farbschema'},...SCHEMEN.map(([k,t,h,d])=>{const b=knopf('',()=>{schema=k;merken.setz('schema',k=='klassisch'?null:k);faerben();for(const q of sch.children)q.setAttribute('aria-pressed',q==b)},'ghost farbe',{'aria-pressed':String(k==schema)});b.append(el('i',{style:`background:linear-gradient(90deg,${h} 50%,${d} 50%)`,'aria-hidden':'true'}),t);return b}));
        return[eintrag('Häuser und Zähler','haeuser',mz(daten.haeuser.length,'Haus','Häuser')),eintrag('Einstellungen','einstellungen',demo?'Demo läuft':daten.freigabe_fehler?'Backup prüfen':daten.update_neu?'Update verfügbar':''),el('h3',{textContent:'Darstellung'}),seg,el('h3',{textContent:'Farbschema'}),sch,el('p',{className:'mut',style:'margin-top:10px',textContent:'Gilt für dieses Gerät, hell und dunkel.'}),el('h3'),knopf('Abmelden',abmelden)]}],
      einstellungen:['Einstellungen',()=>[eintrag('Export und Import','daten'),eintrag('Backup','backup',!daten.backup_an?'aus':daten.freigabe_fehler?'Freigabe prüfen':'automatisch'),eintrag('Lieferantenliste','lieferanten'),eintrag('Demo-Modus','demo',demo?'läuft':''),...(daten.windows?[]:[eintrag('Verschlüsselung (HTTPS)','https',location.protocol=='https:'?'an':'')]),eintrag('Passwort ändern','passwort'),eintrag('Version','version',daten.update_neu?`Update auf ${daten.update_neu}`:daten.version),...platz(daten.speicher)]],
      haeuser:['Häuser und Zähler',()=>{const m=meldung();return[...daten.haeuser.map(h=>{const box=el('div',{className:'haus'}),normal=()=>box.replaceChildren(el('b',{textContent:h.name}),el('div',{className:'mut',textContent:ablesungen(h.jahre)}),el('ul',{className:'zl','aria-label':'Zähler von '+h.name},...h.zaehler.map(z=>el('li',{},el('span',{textContent:z.name}),el('small',{textContent:z.art=='summe'?'berechnet':[z.nummer&&'Nr. '+z.nummer,z.einheit].filter(Boolean).join(', ')})))),
          el('div',{className:'row'},knopf('Zähler bearbeiten',()=>{zid=h.id;menue('zaehler')},'ghost',{'aria-label':`Zähler von ${h.name} bearbeiten`}),h.id==hid?null:knopf('Anzeigen',()=>{hid=h.id;zeigen();$('dlg').close()}),knopf('Umbenennen',()=>{const i=el('input',{value:h.name,maxLength:40,required:true});
            box.replaceChildren(el('form',{onsubmit:e=>{e.preventDefault();tun(m,async()=>{await aendern('haus',{haus:h.id,name:i.value});await neuLaden();menue('haeuser')})()}},feld('Name',i),el('div',{className:'row'},el('button',{className:'voll',textContent:'Speichern'}),knopf('Abbrechen',normal))));i.select()}),
            knopf('Löschen',()=>box.replaceChildren(el('div',{className:'frage'},el('p',{textContent:`„${h.name}“ mit allen Zählern und Werten löschen (${ablesungen(h.jahre)})?${demo?'':' Der alte Stand wird vorher auf dem Server gesichert.'}`}),el('div',{className:'row'},knopf('Löschen',tun(m,async()=>{await aendern('haus-loeschen',{haus:h.id});await neuLaden();daten.haeuser.length?menue('haeuser'):$('dlg').close()}),'voll'),knopf('Abbrechen',normal)))),'ghost weg')));normal();return box}),
        el('div',{className:'haus'},knopf('Haus hinzufügen',()=>{$('dlg').close();assistent()},'voll')),m]}],
      zaehler:['Zähler',()=>{const h=daten.haeuser.find(x=>x.id==zid)||haus(),benutzt=new Set;for(const y of Object.values(h.jahre))for(const k in y)if(k!='year')for(const z in y[k])if(z!='x')benutzt.add(z);
        const L=structuredClone(h.zaehler),ort=el('div'),m=meldung(),frage=el('div');const zeichnen=zaehlerListe(ort,L,benutzt);
        const sichern=tun(m,async()=>{frage.replaceChildren();await aendern('haus',{haus:h.id,zaehler:L});await neuLaden();menue('zaehler');$('di').lastChild.sag('Gespeichert.')});
        return[el('p',{className:'mut',textContent:`Zähler von „${h.name}“. Zum Bearbeiten antippen.`}),ort,el('div',{className:'row',style:'margin-top:16px'},
          knopf('Zähler hinzufügen',()=>{const z={id:neueId(),name:'',einheit:'kWh',art:'stand',ziel:-1};L.push(z);zeichnen(z.id)}),knopf('Berechneten Wert hinzufügen',()=>{const z={id:neueId(),name:'',einheit:L.find(z=>z.art!='summe')?.einheit||'m³',art:'summe',ziel:-1,plus:[],minus:[]};L.push(z);zeichnen(z.id)})),
          frage,el('div',{className:'row',style:'margin-top:16px'},knopf('Speichern',()=>{const weg=h.zaehler.filter(z=>benutzt.has(z.id)&&!L.some(n=>n.id==z.id));if(!weg.length)return sichern();
            frage.replaceChildren(el('div',{className:'frage'},el('p',{textContent:`Alle Werte von ${weg.map(z=>`„${z.name}“`).join(', ')} werden gelöscht.${demo?'':' Der alte Stand wird vorher auf dem Server gesichert.'}`}),el('div',{className:'row'},knopf('Werte löschen und speichern',sichern,'voll'),knopf('Abbrechen',()=>menue('zaehler')))))},'voll')),m]}],
      bericht:['PDF-Bericht',()=>{const{haus:name,V,D,jahr}=s.werte(),m=meldung(),alle=[...new Set([...D.I,...V.flatMap(v=>[...D.C[v.k].keys()])])].sort((a,b)=>a-b);
        // Zeiträume beginnen mit dem ersten Verbrauch, davor gibt es nur einen Anfangsstand
        const voll=V.flatMap(v=>[...D.C[v.k].keys()]).sort((a,b)=>a-b);if(!voll.length)return el('p',{textContent:'Für einen Bericht braucht es mindestens zwei Ablesungen.'});
        const a=voll[0],b=alle[alle.length-1],MO=['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'],J=[];for(let y=Math.floor(b/12);y>=Math.floor(a/12);y--)J.push(y);
        const spanne=w=>w=='alles'?[a,b]:w=='zwoelf'?[Math.max(a,b-11),b]:[+w*12,+w*12+11],monat=(wert,name)=>{const mo=wahlfeld(MO.map((t,i)=>[i,t]),wert%12,()=>eigen(),{'aria-label':name+', Monat'}),ja=wahlfeld(J.map(y=>[y,y]),Math.floor(wert/12),()=>eigen(),{'aria-label':name+', Jahr'});return{ort:el('div',{className:'row',role:'group','aria-label':name},el('span',{className:'vb',textContent:name}),mo,ja),get i(){return+ja.value*12+ +mo.value},set i(i){mo.value=i%12;ja.value=Math.floor(i/12)}}};
        const start=J.includes(jahr)?String(jahr):'zwoelf',von=monat(spanne(start)[0],'Von'),bis=monat(spanne(start)[1],'Bis'),eigen=()=>{m.sag('');zr.value='eigen'};
        const zr=wahlfeld([['zwoelf','Letzte zwölf Monate'],...J.map(y=>[String(y),'Jahr '+y]),['alles','Alle Werte'],['eigen','Eigener Zeitraum']],start,w=>{m.sag('');if(w!='eigen')[von.i,bis.i]=spanne(w)});
        const K=V.map(v=>el('input',{type:'checkbox',checked:true,value:v.k})),setz=w=>()=>{for(const k of K)k.checked=w};
        return[el('p',{className:'mut',textContent:`Auswertung für „${name}“ mit Diagrammen, Tabellen und Vergleich zum Vorjahr.`}),feld('Zeitraum',zr),von.ort,bis.ort,
          el('h3',{textContent:'Zähler'}),...V.map((v,i)=>el('label',{className:'wahl'},K[i],el('span',{textContent:v.n}))),el('div',{className:'row'},knopf('Alle',setz(true)),knopf('Keine',setz(false))),
          el('div',{className:'row',style:'margin-top:22px'},knopf('PDF erstellen',tun(m,async()=>{const w=V.filter((v,i)=>K[i].checked);if(!w.length)throw Error('Bitte mindestens einen Zähler auswählen.');if(von.i>bis.i)throw Error('Der Anfang liegt nach dem Ende.');
            const t=i=>Math.floor(i/12)+'-'+String(i%12+1).padStart(2,'0'),u=URL.createObjectURL(new Blob([bericht({haus:name,V:w,D,von:von.i,bis:bis.i,schema,demo})],{type:'application/pdf'}));
            el('a',{href:u,download:`zaehlwerk-${name.toLowerCase().replace(/[^a-z0-9äöüß]+/g,'-')}-${t(von.i)}-bis-${t(bis.i)}.pdf`}).click();setTimeout(()=>URL.revokeObjectURL(u),9e3);return'Bericht erstellt. Er liegt bei deinen Downloads.'}),'voll')),m]}],
      daten:['Export und Import',()=>{if(demo)return el('p',{textContent:'In der Demo gibt es keinen Export und Import. Beende zuerst die Demo.'});const m=meldung(),frage=el('div'),laden=id=>tun(m,async()=>{const j=await ruf('export'+(id?'?haus='+id:'')),u=URL.createObjectURL(new Blob([JSON.stringify(j,null,1)],{type:'application/json'})),a=el('a',{href:u,download:`zaehlwerk-${id?haus().name.toLowerCase().replace(/[^a-z0-9äöüß]+/g,'-')+'-':''}${j.erstellt.slice(0,10)}.json`});a.click();setTimeout(()=>URL.revokeObjectURL(u),9e3);return'Export erstellt.'});
        const wahl=dateiWahl(f=>{wahl.value&&tun(m,async()=>{frage.replaceChildren();const d=await dateiLesen(f);wahl.value='';let modus='dazu';const name=d.alt?el('input',{value:'Mein Haus',maxLength:40,required:true}):null;
          const art=(w,t)=>el('label',{className:'wahl'},el('input',{type:'radio',name:'modus',checked:w==modus,onchange:()=>{modus=w}}),t);
          frage.replaceChildren(el('form',{className:'frage',onsubmit:e=>{e.preventDefault();tun(m,async()=>{const j=await aendern('import',{datei:d.j,modus,name:name?.value});hid=j.neu;frage.replaceChildren();await neuLaden();return'Import fertig.'})()}},
            el('p',{textContent:`„${d.name}“ enthält:`}),el('ul',{},...d.haeuser.map(h=>el('li',{textContent:(h.name?h.name+': ':'')+h.text}))),name&&feld('Name für dieses Haus',name),
            art('dazu','Zu den vorhandenen Häusern hinzufügen'),art('ersetzen','Alles ersetzen. Die vorhandenen Häuser werden gelöscht, der alte Stand wird vorher auf dem Server gesichert.'),
            el('div',{className:'row'},el('button',{className:'voll',textContent:'Importieren'}),knopf('Abbrechen',()=>frage.replaceChildren()))))})()});
        wahl.hidden=true;
        return[el('p',{className:'mut',textContent:'Die Datei enthält Häuser, Zähler, Stände und Zählerwechsel, aber kein Passwort.'}),el('h3',{textContent:'Export'}),el('div',{className:'row'},knopf(daten.haeuser.length>1?'Alle Häuser':'Export herunterladen',laden()),daten.haeuser.length>1&&knopf(`Nur „${haus().name}“`,laden(hid))),
          el('h3',{textContent:'Import'}),knopf('Datei auswählen',()=>wahl.click()),wahl,frage,m]}],
      backup:['Backup',()=>{if(demo)return el('p',{textContent:'In der Demo gibt es kein Backup. Deine echten Daten werden weiter automatisch gesichert.'});
        const m=meldung(),ort=el('div'),sch=el('input',{type:'checkbox',role:'switch',disabled:true}),hin=el('p',{className:'mut'}),wann=t=>new Date(t*1e3).toLocaleString('de-DE',{dateStyle:'medium',timeStyle:'short'})+' Uhr';
        const speichern=b=>{const d=new Date(b.zeit*1e3),z=n=>String(n).padStart(2,'0'),u=URL.createObjectURL(new Blob([JSON.stringify({format:'nebenkosten',formatversion:2,erstellt:d.toISOString(),haeuser:b.haeuser},null,1)],{type:'application/json'}));el('a',{href:u,download:`zaehlwerk-backup-${d.getFullYear()}-${z(d.getMonth()+1)}-${z(d.getDate())}-${z(d.getHours())}${z(d.getMinutes())}.json`}).click();setTimeout(()=>URL.revokeObjectURL(u),9e3)};
        const schalter=an=>{sch.checked=an;sch.disabled=false;hin.textContent=an?'zaehlwerk sichert einmal am Tag automatisch, wenn sich etwas geändert hat. Die neuesten 5 Backups bleiben erhalten.':'Es entstehen keine neuen Backups, und nichts wird automatisch auf die Freigabe kopiert. Vorhandene Backups bleiben, von Hand sichern geht weiter.'};
        sch.onchange=async()=>{const an=sch.checked;sch.disabled=true;m.sag('');try{zeig(await ruf('backup-schalten',{an}));m.sag(an?'Automatische Backups sind an.':'Automatische Backups sind aus.');neuLaden().catch(()=>{});if(an){setTimeout(async()=>{try{if(ort.isConnected&&!ort.querySelector('.frage'))zeig(await ruf('backups'))}catch{}},1500);freigabeNeu()}}catch(x){sch.checked=!an;sch.disabled=false;m.sag(x.message,1)}};
        const zeig=j=>{schalter(j.an);ort.replaceChildren(...(j.backups.length?j.backups.map(b=>{const box=el('div',{className:'haus'}),normal=()=>box.replaceChildren(el('b',{textContent:wann(b.zeit)}),...(b.haeuser||[]).map(h=>el('div',{className:'mut',textContent:`${h.name}: ${ablesungen(h.jahre)}`})),
          el('div',{className:'row'},...(b.haeuser?[knopf('Zurückspielen',()=>box.replaceChildren(el('div',{className:'frage'},el('p',{textContent:`Stand vom ${wann(b.zeit)} zurückspielen? Er ersetzt alle Häuser, Zähler und Werte. Der jetzige Stand wird vorher selbst als Backup gesichert.`}),el('div',{className:'row'},knopf('Zurückspielen',tun(m,async()=>{await aendern('backup-zurueck',{name:b.name});await neuLaden();zeig(await ruf('backups'));freigabeNeu();return'Das Backup ist zurückgespielt.'}),'voll'),knopf('Abbrechen',normal)))),'ghost',{'aria-label':`Backup vom ${wann(b.zeit)} zurückspielen`}),knopf('Herunterladen',()=>speichern(b),'ghost',{'aria-label':`Backup vom ${wann(b.zeit)} herunterladen`})]:[el('span',{className:'fehler',textContent:'Nicht lesbar'})]),knopf('Löschen',()=>box.replaceChildren(el('div',{className:'frage'},el('p',{textContent:`Backup vom ${wann(b.zeit)} endgültig löschen? Deine Zählerstände ändern sich nicht. Eine Kopie auf der Netzwerkfreigabe bleibt dort liegen, du kannst sie weiter unten löschen.`}),el('div',{className:'row'},knopf('Löschen',tun(m,async()=>{zeig(await ruf('backup-loeschen',{name:b.name}));return'Das Backup ist gelöscht.'}),'voll'),knopf('Abbrechen',normal)))),'ghost weg',{'aria-label':`Backup vom ${wann(b.zeit)} löschen`})));normal();return box}):[el('p',{className:'mut',textContent:'Noch kein Backup vorhanden.'})]))};
        tun(m,async()=>zeig(await ruf('backups')))();
        return[el('label',{className:'schalter'},sch,'Automatische Backups'),hin,knopf('Jetzt sichern',tun(m,async()=>{const j=await ruf('backup',{});zeig(j);if(j.neu)freigabeNeu();return j.neu?'Backup erstellt.':j.backups.length?'Seit dem letzten Backup hat sich nichts geändert.':'Es gibt noch nichts zu sichern.'}),'voll'),m,el('h3',{textContent:'Vorhandene Backups'}),ort,
          el('p',{className:'mut',style:'margin-top:16px',textContent:`Die Backups liegen ${daten.windows?'auf diesem PC':'im Container'}. Lade ab und zu eins herunter oder richte hier eine Freigabe ein, dann hast du die Werte auch bei einem Ausfall. Das Passwort ist nicht enthalten.`}),...freigabeTeil(wann)]}],
      lieferanten:['Lieferantenliste',()=>{const m=meldung(),info=el('p'),zeig=j=>{info.textContent=`Stand ${zeit(j.stand)}, ${j.anzahl.toLocaleString('de-DE')} Anbieter`};tun(m,async()=>zeig(await ruf('lieferanten')))();
        const b=knopf('Liste aktualisieren',async()=>{b.disabled=true;m.sag('Die Liste wird geladen …');try{const j=await ruf('lieferanten',{});lieferanten=null;zeig(j);m.sag(j.neu?'Die Liste ist jetzt aktuell.':'Du hast schon die neueste Liste.')}catch(x){m.sag(x.message,1)}finally{b.disabled=false}},'voll');
        return[info,b,m,el('p',{className:'mut',style:'margin-top:16px',textContent:'Der Knopf lädt die amtliche Liste der Strom- und Gaslieferanten von der Bundesnetzagentur. Dafür braucht zaehlwerk eine Internetverbindung. Wasserversorger stehen dort nicht, sie kommen mit den Updates von zaehlwerk. Deine eingetragenen Lieferanten ändern sich nicht.'})]}],
      demo:['Demo-Modus',()=>{const m=meldung();return[el('p',{textContent:demo?'Die Demo läuft. Deine echten Daten sind davon getrennt und unverändert.':'Die Demo zeigt zwei erfundene Häuser mit Zahlen für drei Jahre. Du kannst alles ausprobieren, auch eintragen und löschen. Deine echten Daten bleiben unverändert.'}),
        el('div',{className:'row'},demo?knopf('Demo beenden',tun(m,()=>demoSetzen(false)),'voll'):knopf('Demo starten',tun(m,()=>demoSetzen(true)),'voll'),demo&&knopf('Demo zurücksetzen',tun(m,()=>demoSetzen(true)))),m,
        el('p',{className:'mut',style:'margin-top:16px',textContent:'Die Demo gilt nur in diesem Browser-Tab. Jeder Start beginnt wieder mit den ursprünglichen Zahlen. Passwort, Verschlüsselung, Updates und Lieferantenliste sind auch in der Demo echt.'})]}],
      https:['Verschlüsselung',()=>{const m=meldung(),ort=el('div'),c=el('input',{type:'checkbox',role:'switch',disabled:true}),link=a=>el('a',{href:a,textContent:a.replace(/\/$/,'')});
        const zeig=j=>{c.checked=j.an;c.disabled=false;ort.replaceChildren(...(!j.an?j.sicher?[el('div',{className:'frage'},el('p',{},'HTTPS ist aus. Öffne die Seite jetzt hier: ',link(j.http)))]:[]
          :[!j.sicher&&el('div',{className:'frage'},el('p',{},'HTTPS läuft. Öffne jetzt ',link(j.https),' und melde dich dort an.'),el('p',{style:'margin:0',textContent:j.bestaetigt?'':'Erst wenn das geklappt hat, leitet die alte Adresse automatisch dorthin um.'})),
            j.sicher&&el('p',{textContent:'Diese Verbindung ist verschlüsselt. Aufrufe über http:// werden hierher umgeleitet.'}),
            el('p',{className:'mut',textContent:'Dein Browser warnt beim ersten Öffnen, weil du das Zertifikat selbst ausgestellt hast. Wähle dort „Erweitert“ und dann „Weiter“. Die Warnung verschwindet, wenn du das Zertifikat herunterlädst und auf deinem Gerät als vertrauenswürdig einrichtest.'}),
            knopf('Zertifikat herunterladen',()=>{const u=URL.createObjectURL(new Blob([j.zertifikat],{type:'application/x-x509-ca-cert'})),a=el('a',{href:u,download:'zaehlwerk.crt'});a.click();setTimeout(()=>URL.revokeObjectURL(u),9e3)}),
            el('h3',{textContent:'Gilt für'}),el('p',{textContent:j.namen.join(', ')}),el('h3',{textContent:'Fingerabdruck (SHA-256)'}),el('p',{className:'abdruck',textContent:j.abdruck}),
            el('p',{className:'mut',textContent:'Hat sich die Adresse geändert? Schalte HTTPS aus und über die neue Adresse wieder ein, dann wird ein passendes Zertifikat ausgestellt.'})].filter(Boolean)))};
        c.onchange=async()=>{const an=c.checked;c.disabled=true;m.sag(an?'Das Zertifikat wird ausgestellt …':'');try{zeig(await ruf('https',{an}));m.sag('')}catch(x){c.checked=!an;c.disabled=false;m.sag(x.message,1)}};
        tun(m,async()=>zeig(await ruf('https')))();
        return[el('label',{className:'schalter'},c,'HTTPS verwenden'),el('p',{className:'mut',textContent:'Verschlüsselt Passwort und Daten auf dem Weg zwischen Browser und Container. Auf dieser Adresse musst du dich danach neu anmelden.'}),m,ort]}],
      passwort:['Passwort ändern',()=>{const m=meldung(),p=(a)=>el('input',{type:'password',autocomplete:a,required:true}),a=p('current-password'),n=p('new-password'),w=p('new-password');n.minLength=8;
        return[el('form',{onsubmit:e=>{e.preventDefault();tun(m,async()=>{if(n.value!=w.value)throw Error('Die beiden neuen Passwörter sind verschieden.');drin((await ruf('passwort',{alt:a.value,neu:n.value})).token);a.value=n.value=w.value='';return'Passwort geändert.'})()}},el('input',{type:'text',autocomplete:'username',value:'admin',hidden:true}),feld('Bisheriges Passwort',a),feld('Neues Passwort, mindestens 8 Zeichen und 1 Sonderzeichen',n),feld('Neues Passwort wiederholen',w),el('p',{className:'mut',textContent:'Andere Geräte werden dabei abgemeldet.'}),el('button',{className:'voll',textContent:'Passwort ändern'})),m]}],
      version:['Version '+'',()=>{$('dh').textContent='Version '+daten.version;return el('div',{id:'vl'},daten.update&&updateTeil(),...versionen(daten.aenderungen),el('h4',{textContent:'Lizenzen und Quellen'}),el('ul',{},el('li',{},rechte(daten.aenderungen[0].datum)),el('li',{textContent:'Lieferantenliste: Strom und Gas aus der Liste der angezeigten Energielieferanten der Bundesnetzagentur, ergänzt aus Wikidata (CC0). Diese Daten stehen nicht unter der GPL. Die Liste ist nicht vollständig, vor allem bei Wasser.'}),el('li',{textContent:'Zum Lesen der amtlichen Liste ist pypdf enthalten, unter der BSD-3-Clause-Lizenz. Sie verträgt sich mit der GPL, der Lizenztext liegt in pypdf.zip.'}),el('li',{textContent:'Für die SMB-Freigabe sind pysmb (zlib-Lizenz) und pyasn1 (BSD-2-Clause-Lizenz) enthalten. Beide vertragen sich mit der GPL, die Lizenztexte liegen in pysmb.zip.'}),el('li',{textContent:daten.windows?'Windows-Version: Python ist enthalten und hat eine eigene freie Lizenz, nachzulesen in python\\LICENSE.txt.':'LXC-Vorlage: Debian und seine Pakete haben eigene freie Lizenzen, nachzulesen im Container unter /usr/share/doc.'})))}],
    };

    // ---- Kopie der Backups auf eine SMB-Freigabe ----
    let freigabeNeu=()=>{};
    const freigabeTeil=wann=>{const m=meldung(),ort=el('div');
      const formular=j=>{const pfad=el('input',{value:j.pfad||'',maxLength:200,required:true,autocomplete:'off',autocapitalize:'none',spellcheck:false,placeholder:'\\\\192.168.1.10\\backup\\zaehlwerk'}),nutzer=el('input',{value:j.benutzer||'',maxLength:100,required:true,autocomplete:'off',autocapitalize:'none',spellcheck:false}),pw=el('input',{type:'password',autocomplete:'new-password',placeholder:j.an?'unverändert':''}),los=el('button',{className:'voll',textContent:'Verbinden und speichern'});
        ort.replaceChildren(el('form',{onsubmit:async e=>{e.preventDefault();los.disabled=true;m.sag('Die Verbindung wird geprüft …');
            try{zeig(await ruf('backup-freigabe',{pfad:pfad.value,benutzer:nutzer.value,...(pw.value||!j.an?{passwort:pw.value}:{})}));m.sag('Verbunden. Neue Backups werden ab jetzt dorthin kopiert.');neuLaden().catch(()=>{})}catch(x){m.sag(x.message,1)}finally{los.disabled=false}}},
          feld('Freigabe und Ordner',pfad),feld('Benutzer',nutzer),feld('Passwort',pw),el('div',{className:'row'},los,j.an&&knopf('Abbrechen',()=>{m.sag('');zeig(j)}))))};
      // Backups auf der Freigabe, einzeln löschbar
      const liste=async L=>{const zeile=b=>{const box=el('div',{className:'haus'}),t=b.zeit?wann(b.zeit):b.name,normal=()=>box.replaceChildren(el('div',{className:'row',style:'margin:0'},el('b',{textContent:t}),el('span',{className:'sp'}),knopf('Löschen',()=>box.replaceChildren(el('div',{className:'frage'},el('p',{textContent:`Backup vom ${t} auf der Freigabe endgültig löschen? Die Verbindung und die Backups ${daten.windows?'auf diesem PC':'im Container'} bleiben.`}),el('div',{className:'row'},knopf('Löschen',tun(m,async()=>{fuellen(await ruf('backup-freigabe-loeschen',{name:b.name}));return'Das Backup ist auf der Freigabe gelöscht.'}),'voll'),knopf('Abbrechen',normal)))),'ghost weg',{'aria-label':`Backup vom ${t} auf der Freigabe löschen`})));normal();return box};
        const fuellen=j=>L.replaceChildren(el('h3',{textContent:'Backups auf der Freigabe'}),...(j.backups.length?j.backups.map(zeile):[el('p',{className:'mut',textContent:'Dort liegt noch kein Backup.'})]));
        L.replaceChildren(el('p',{className:'mut',style:'margin-top:16px',textContent:'Die Backups auf der Freigabe werden geladen …'}));try{fuellen(await ruf('backup-freigabe-liste'))}catch(x){L.replaceChildren(el('p',{className:'fehler',style:'margin-top:16px',textContent:x.message}))}};
      const zeig=j=>{if(!j.an)return formular(j);const L=el('div',{id:'fl'}),jetzt=knopf('Jetzt kopieren',async()=>{jetzt.disabled=true;m.sag('Wird kopiert …');try{const n=await ruf('backup-freigabe-jetzt',{});zeig(n);m.sag(n.fehler?'':'Fertig, die Freigabe ist auf dem neuesten Stand.');neuLaden().catch(()=>{})}catch(x){m.sag(x.message,1);jetzt.disabled=false}},'voll');
        ort.replaceChildren(el('p',{style:'overflow-wrap:anywhere'},el('b',{textContent:j.pfad}),el('br'),j.erfolg?`Zuletzt kopiert: ${wann(j.erfolg)}`:'Noch nichts kopiert.'),...(j.fehler?[el('p',{className:'fehler',textContent:`Letzter Versuch ${wann(j.versuch)}: ${j.fehler}`})]:[]),
          el('div',{className:'row'},jetzt,knopf('Ändern',()=>{m.sag('');formular(j)}),knopf('Verbindung trennen',()=>ort.replaceChildren(el('div',{className:'frage'},el('p',{textContent:'Verbindung zur Freigabe trennen? zaehlwerk kopiert dann nicht mehr dorthin und vergisst Benutzer und Passwort. Die Backups auf der Freigabe bleiben liegen.'}),el('div',{className:'row'},knopf('Verbindung trennen',tun(m,async()=>{zeig(await ruf('backup-freigabe-entfernen',{}));neuLaden().catch(()=>{});return'Die Verbindung ist getrennt.'}),'voll'),knopf('Abbrechen',()=>zeig(j))))))),L);if(!j.fehler)liste(L)};
      tun(m,async()=>zeig(await ruf('backup-freigabe')))();
      // Nach einem neuen Backup kopiert der Server im Hintergrund. Nicht stören, wenn gerade etwas offen ist
      freigabeNeu=()=>setTimeout(async()=>{const frei=()=>ort.isConnected&&!ort.querySelector('form,.frage');if(!frei())return;try{const j=await ruf('backup-freigabe');if(frei())zeig(j)}catch{}},2000);
      return[el('h3',{textContent:'Kopie auf eine Netzwerkfreigabe (SMB)'}),el('p',{className:'mut',textContent:`zaehlwerk kopiert jedes neue Backup zusätzlich auf dein NAS oder einen anderen PC. Auch dort bleiben die neuesten 5. Das Passwort wird verschlüsselt gespeichert. Der Schlüssel dazu liegt aber ebenfalls ${daten.windows?'auf diesem PC':'im Container'}, nimm deshalb am besten einen eigenen Benutzer, der nur diesen Ordner beschreiben darf.`}),ort,m]};

    // ---- Update: Datei hochladen, dann warten, bis die neue Version antwortet ----
    const updateTeil=()=>{const m=meldung(),frage=el('div'),wann=t=>new Date(t*1e3).toLocaleString('de-DE',{dateStyle:'medium',timeStyle:'short'})+' Uhr';
      const sperren=x=>{wahl.disabled=such.disabled=x};
      // Neuerungen zeigen und erst nach dem Klick einspielen. los() schickt das Update ab
      const anbieten=(neu,los,ab)=>{
        const start=knopf('Update einspielen',async()=>{start.disabled=true;if(ab)ab.disabled=true;sperren(true);m.sag('Update wird eingespielt …');
          try{const vorher=await(await fetch('api/version',{cache:'no-store'})).json(),{version}=await los();frage.replaceChildren();m.sag(`Version ${version} wird gestartet. Bitte die Seite offen lassen.`);
            for(let n=0;n<60;n++){await new Promise(r=>setTimeout(r,1500));let v;try{v=await(await fetch('api/version',{cache:'no-store',signal:AbortSignal.timeout(3000)})).json()}catch{continue}
              if(v.version==version){location.reload();return}
              if(v.lauf!=vorher.lauf){sperren(false);m.sag(`Version ${version} ist nicht gestartet. Version ${v.version} läuft weiter, deine Daten sind unverändert.`,1);return}}
            sperren(false);m.sag('Die Seite antwortet noch nicht. Bitte in einer Minute neu laden.',1)}
          catch(x){start.disabled=false;if(ab)ab.disabled=false;sperren(false);m.sag(x.message,1)}},'voll');
        frage.replaceChildren(el('div',{className:'frage'},el('p',{},el('b',{textContent:`Update von ${neu.jetzt} auf ${neu.version}`})),el('div',{className:'neues',tabIndex:0,role:'region','aria-label':'Neuerungen'},...versionen(neu.aenderungen)),el('p',{textContent:`Deine Daten werden vorher gesichert. Die Seite ist kurz nicht erreichbar. Startet die neue Version nicht, läuft die alte weiter.`}),el('div',{className:'row'},start,ab)))};
      const sch=el('input',{type:'checkbox',role:'switch',disabled:true}),stand=el('p',{className:'mut'});
      const zeig=async j=>{sch.checked=j.an;sch.disabled=false;stand.textContent=j.zeit?`Zuletzt gesucht: ${wann(j.zeit)}`:'Noch nicht gesucht.';if(daten.update_neu!=j.neu){daten.update_neu=j.neu;punkt()}
        if(!j.neu)return frage.replaceChildren();m.sag(`Version ${j.neu} wird geladen …`);sperren(true);
        try{const neu=await ruf('updates-laden',{});anbieten(neu,()=>ruf('updates-einspielen',{version:neu.version}));m.sag('')}finally{sperren(false)}};
      const such=knopf('Nach Updates suchen',async()=>{frage.replaceChildren();sperren(true);m.sag('Suche auf GitHub …');try{const j=await ruf('updates',{});await zeig(j);if(!j.neu)m.sag(`Version ${daten.version} ist die neueste.`)}catch(x){m.sag(x.message,1)}finally{sperren(false)}},'voll');
      sch.onchange=async()=>{const an=sch.checked;sch.disabled=true;m.sag('');try{await ruf('updates-schalten',{an})}catch(x){sch.checked=!an;m.sag(x.message,1)}finally{sch.disabled=false}};
      const i=el('input',{type:'file',accept:'.zip,application/zip',hidden:true,onchange:async()=>{const f=i.files[0];i.value='';if(!f)return;frage.replaceChildren();m.sag('Update wird geprüft …');sperren(true);
        try{const neu=await ruf('update-ansehen',f.slice(0,f.size,'application/zip'));m.sag('');anbieten(neu,()=>ruf('update',f.slice(0,f.size,'application/zip')),knopf('Abbrechen',()=>{frage.replaceChildren();m.sag('')}))}catch(x){m.sag(x.message,1)}finally{sperren(false)}}}),wahl=knopf('Update-Datei auswählen',()=>i.click(),'ghost');
      tun(m,async()=>zeig(await ruf('updates')))();
      return el('div',{},frage,m,el('div',{className:'row'},such,wahl),i,stand,el('label',{className:'schalter'},sch,'Täglich nach Updates suchen'),el('p',{className:'mut',textContent:'zaehlwerk fragt dafür bei GitHub nach. GitHub sieht dabei deine Internetadresse, aber keine deiner Daten. Eingespielt wird nur, wenn du es bestätigst. Ohne Internet geht es mit einer Update-Datei. Nimm nur Dateien aus einer Quelle, der du vertraust.'}))};

    // ---- Zähler bearbeiten: schreibt direkt in die Liste L ----
    const zaehlerListe=(ort,L,benutzt)=>{const offen=new Set;
      const ordnen=()=>{for(const z of L)if(z.art=='summe')for(const t of['plus','minus'])z[t]=z[t].filter(k=>L.some(q=>q.id==k&&q.art!='summe'&&q.einheit==z.einheit))};
      const klein=z=>`${z.einheit}, ${ARTEN[z.art]}`;
      const zeichnen=auf=>{if(auf)offen.add(auf);ordnen();ort.replaceChildren(...L.map((z,i)=>{const fest=benutzt.has(z.id),titel=el('span',{textContent:z.name||'Neuer Zähler'}),name=el('input',{value:z.name,maxLength:40,oninput:()=>{z.name=name.value;titel.textContent=name.value||'Neuer Zähler'}}),schieben=d=>{L.splice(i,1);L.splice(i+d,0,z);zeichnen()};
        const d=el('details',{open:offen.has(z.id),ontoggle:()=>d.open?offen.add(z.id):offen.delete(z.id)},el('summary',{},titel,el('small',{textContent:klein(z)})),el('div',{},feld('Name',name),
          el('div',{className:'paar'},feld('Einheit',wahlfeld(EINH.map(e=>[e,e]),z.einheit,w=>{z.einheit=w;delete z.anzeige;zeichnen()},{disabled:fest})),z.art=='summe'?null:feld('Erfassung',wahlfeld([['stand','Zählerstand'],['monat','Monatswert']],z.art,w=>{z.art=w;zeichnen()},{disabled:fest})),feld('Bewertung',wahlfeld([['-1','Weniger ist besser'],['1','Mehr ist besser'],['0','Neutral']],String(z.ziel),w=>{z.ziel=+w}))),
          z.art!='summe'&&el('div',{className:'paar'},...(()=>{const setz=(k,w)=>{w=w.trim();if(w)z[k]=w;else delete z[k]},e=el('input',{value:z.nummer||'',maxLength:100,autocomplete:'off',spellcheck:false,oninput:()=>setz('nummer',e.value)});return[feld('Zählernummer',e),feld('Aktueller Lieferant',lieferantFeld(z,z.lieferant,w=>setz('lieferant',w)))]})()),
          fest&&el('p',{className:'mut',textContent:'Einheit und Erfassung sind fest, weil es schon Werte gibt.'}),
          z.art=='summe'&&el('div',{},el('p',{className:'mut',textContent:'Welche Zähler gehören dazu?'}),el('div',{className:'paar'},...L.filter(q=>q.art!='summe'&&q.einheit==z.einheit).map(q=>feld(q.name||'Neuer Zähler',wahlfeld([['','nicht'],['plus','dazuzählen'],['minus','abziehen']],z.plus.includes(q.id)?'plus':z.minus.includes(q.id)?'minus':'',w=>{for(const t of['plus','minus'])z[t]=z[t].filter(k=>k!=q.id);if(w)z[w].push(q.id)}))))),
          el('div',{className:'row'},knopf('↑',()=>schieben(-1),'ghost ar',{disabled:!i,'aria-label':'Nach oben'}),knopf('↓',()=>schieben(1),'ghost ar',{disabled:i==L.length-1,'aria-label':'Nach unten'}),knopf('Entfernen',()=>{L.splice(i,1);for(const q of[...L])if(q.art=='summe'&&q.plus.length&&q.plus.every(k=>k==z.id))L.splice(L.indexOf(q),1);zeichnen()},'ghost weg'))));return d}));if(auf)ort.querySelector('details[open]:last-of-type input')?.focus()};
      zeichnen();return zeichnen};

    // ---- Assistent ----
    const assistent=()=>{if(!$('assi').hidden)return;const erst=!daten.haeuser.length,w={name:'',L:VORLAGEN.map(v=>({...v,an:false}))};sicht('assi');
      const fertig=async id=>{hid=id;$('assi').hidden=true;await neuLaden()};
      const raus=()=>{$('assi').hidden=true;zeigen()};
      const setz=(titel,...k)=>{$('ak').replaceChildren(el('h1',{textContent:titel}),...k.filter(Boolean));this.scrollIntoView();$('ak').querySelector('input:not([type=file]):not([type=checkbox])')?.focus()};
      const enden=(zurueck,...k)=>el('div',{className:'enden'},knopf('Zurück',zurueck),...k);
      const m=meldung(),start=()=>setz(erst?'Willkommen':'Haus hinzufügen',el('p',{textContent:erst?'Hier richtest du dein erstes Haus ein. Hast du schon Daten aus einer früheren Installation?':'Möchtest du leer starten oder eine Datei einlesen?'}),
        el('button',{type:'button',className:'gross',onclick:hausName},el('b',{textContent:'Neu anfangen'}),el('span',{textContent:'Zähler auswählen und ohne Werte starten'})),
        !demo&&el('button',{type:'button',className:'gross',onclick:datei},el('b',{textContent:'JSON-Datei einlesen'}),el('span',{textContent:'Export oder Sicherung aus zaehlwerk, auch aus älteren Versionen'})),
        erst&&el('button',{type:'button',className:'gross',onclick:()=>demoSetzen(true).catch(x=>m.sag(x.message,1))},el('b',{textContent:'Demo ansehen'}),el('span',{textContent:'Mit erfundenen Zahlen ausprobieren, danach geht es hier weiter'})),m,
        !erst&&el('div',{className:'enden'},knopf('Abbrechen',raus)));
      const hausName=()=>{const i=el('input',{value:w.name,maxLength:40,required:true,placeholder:'zum Beispiel Musterstraße 1'});setz('Wie heißt das Haus?',el('form',{onsubmit:e=>{e.preventDefault();w.name=i.value.trim();if(w.name)zaehlerWahl()}},el('p',{className:'mut',textContent:'Schritt 1 von 2. Der Name lässt sich später ändern.'}),feld('Name des Hauses oder Objekts',i),enden(start,el('button',{className:'voll',textContent:'Weiter'}))))};
      const zaehlerWahl=()=>{const ort=el('div'),m=meldung();
        const zeichnen=()=>{const an=id=>w.L.find(z=>z.id==id)?.an;ort.replaceChildren(...w.L.map(z=>{if(z.art=='summe'&&!z.plus.every(an)){z.an=false;return null}
          const c=el('input',{type:'checkbox',checked:z.an,onchange:()=>{z.an=c.checked;if(z.id=='ww'||z.id=='kw'){const q=w.L.find(q=>q.id=='wasser');if(an('kw')&&an('ww'))q.an=true}zeichnen()}}),n=el('input',{value:z.name,maxLength:40,oninput:()=>{z.name=n.value}});
          return el('div',{className:'zw'},el('label',{},c,el('span',{textContent:z.eigen?'Eigener Zähler':VORLAGEN.find(v=>v.id==z.id).name}),el('small',{textContent:z.eigen?'':z.einheit+(z.art=='summe'?', berechnet':'')})),
            z.an&&el('div',{className:'paar'},feld('Name',n),z.eigen&&feld('Einheit',wahlfeld(EINH.map(e=>[e,e]),z.einheit,x=>{z.einheit=x})),z.art!='summe'&&feld('Erfassung',wahlfeld([['stand','Zählerstand'],['monat','Monatswert']],z.art,x=>{z.art=x}))))}).filter(Boolean))};
        zeichnen();
        setz('Welche Zähler hast du?',el('p',{className:'mut',textContent:'Schritt 2 von 2. Beim Zählerstand trägst du den Stand vom Monatsletzten ein, beim Monatswert die Menge des Monats. Später kannst du im Menü Zähler ergänzen oder entfernen und Zählernummer und Lieferant eintragen.'}),ort,
          el('div',{className:'zw'},knopf('Eigenen Zähler hinzufügen',()=>{w.L.push({id:neueId(),name:'',einheit:'kWh',art:'stand',ziel:-1,an:true,eigen:true});zeichnen();ort.lastChild.querySelector('.paar input').focus()})),m,
          enden(hausName,knopf('Fertig',tun(m,async()=>{const L=w.L.filter(z=>z.an).map(({an,eigen,...z})=>z);if(!L.length)throw Error('Bitte mindestens einen Zähler auswählen.');if(L.some(z=>!z.name.trim()))throw Error('Bitte jedem Zähler einen Namen geben.');const h=await aendern('haus-neu',{name:w.name,zaehler:L});await fertig(h.id)}),'voll')))};
      const datei=()=>{const m=meldung(),ort=el('div'),wahl=dateiWahl(f=>tun(m,async()=>{ort.replaceChildren();const d=await dateiLesen(f),name=d.alt?el('input',{value:'Mein Haus',maxLength:40,required:true}):null;
          ort.replaceChildren(el('form',{onsubmit:e=>{e.preventDefault();tun(m,async()=>{const j=await aendern('import',{datei:d.j,modus:'dazu',name:name?.value});await fertig(j.neu)})()}},el('p',{textContent:`„${d.name}“ enthält:`}),el('ul',{},...d.haeuser.map(h=>el('li',{textContent:(h.name?h.name+': ':'')+h.text}))),name&&feld('Name für dieses Haus',name),el('div',{className:'enden'},el('button',{className:'voll',textContent:'Einlesen'}))))})());
        setz('JSON-Datei einlesen',el('p',{className:'mut',textContent:'Wähle eine Exportdatei oder Sicherung. Zähler und Werte werden übernommen.'}),feld('Datei',wahl),m,ort,el('div',{className:'enden'},knopf('Zurück',start)))};
      start()};

    if(token){sicht('app');holen()}else torZeigen();
    setInterval(holen,30000);document.addEventListener('visibilitychange',holen);
  }
}
customElements.define('nebenkosten-seite',Nebenkosten);
