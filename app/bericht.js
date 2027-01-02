// Copyright (C) 2027 riedwetter.com
// SPDX-License-Identifier: GPL-3.0-or-later
// zaehlwerk: PDF-Bericht. Das PDF entsteht im Browser, ohne fremde Bibliothek und ohne Internet.

// ---- PDF schreiben: A4, eingebaute Schrift Helvetica, Maße in Punkt, y zählt von oben ----
const Pdf=(()=>{
const B=595.28,H=841.89;
// Zeichenbreiten ab Zeichen 32 in Tausendstel, „556*10“ steht für zehnmal 556
const BREITEN=['278*2 355 556*2 889 667 191 333*2 389 584 278 333 278*2 556*10 278*2 584*3 556 1015 667*2 722*2 667 611 778 722 278 500 667 556 833 722 778 667 778 722 667 611 722 667 944 667*2 611 278*3 469 556 333 556*2 500 556*2 278 556*2 222*2 500 222 833 556*4 333 500 278 556 500 722 500*3 334 260 334 584 0 556 0 222 556 333 1000 556*2 333 1000 667 333 1000 0 611 0*2 222*2 333*2 350 556 1000 333 1000 500 333 944 0 500 667 278 333 556*4 260 556 333 737 370 556 584 333 737 552 400 549 333*3 576 537 333*3 365 556 834*3 611 667*6 1000 722 667*4 278*4 722*2 778*5 584 778 722*4 667*2 611 556*6 889 500 556*4 278*4 556*7 549 611 556*4 500 556 500',
'278 333 474 556*2 889 722 238 333*2 389 584 278 333 278*2 556*10 333*2 584*3 611 975 722*4 667 611 778 722 278 556 722 611 833 722 778 667 778 722 667 611 722 667 944 667*2 611 333 278 333 584 556 333 556 611 556 611 556 333 611*2 278*2 556 278 889 611*4 389 556 333 611 556 778 556*2 500 389 280 389 584 0 556 0 278 556 500 1000 556*2 333 1000 667 333 1000 0 611 0*2 278*2 500*2 350 556 1000 333 1000 556 333 944 0 500 667 278 333 556*4 280 556 333 737 370 556 584 333 737 552 400 549 333*3 576 556 333*3 365 556 834*3 611 722*6 1000 722 667*4 278*4 722*2 778*5 584 778 722*4 667*2 611 556*6 889 556*5 278*4 611*7 549 611*5 556 611 556'
].map(t=>t.split(' ').flatMap(x=>{const[a,n=1]=x.split('*');return Array(+n).fill(+a)}));
const W1252='€\0‚ƒ„…†‡ˆ‰Š‹Œ\0Ž\0\0‘’“”•–—˜™š›œ\0žŸ';
const zeichen=c=>{const u=c.codePointAt(0);if(u>=32&&u<127||u>=160&&u<256)return String.fromCharCode(u);const i=W1252.indexOf(c);return u>32&&i>=0?String.fromCharCode(128+i):null};
// Zeichen, die es in der Schrift nicht gibt: ähnliches nehmen, Bildzeichen weglassen
const ANDERE={'−':'–','≈':'~','\u202f':' ','ł':'l','Ł':'L','đ':'d','Đ':'D','ı':'i'};
const ersatz=c=>ANDERE[c]?zeichen(ANDERE[c]):[...c.normalize('NFKD')].map(x=>zeichen(x)||'').join('')||(/[\p{L}\p{N}]/u.test(c)?'?':'');
const text=t=>[...String(t).normalize('NFC')].map(c=>zeichen(c)||ersatz(c)).join('').replace(/\s+/g,' ').trim();
const n=v=>String(Math.round(v*100)/100),rgb=f=>[1,3,5].map(i=>n(parseInt(f.slice(i,i+2),16)/255)).join(' ');
return class{
  constructor(){this.seiten=[];this.neu()}
  neu(){this.s=[];this.seiten.push(this.s)}
  breite(t,g,fett){let s=0;for(const c of text(t))s+=BREITEN[+!!fett][c.charCodeAt(0)-32]||0;return s*g/1000}
  kurz(t,g,fett,max){t=String(t);if(this.breite(t,g,fett)<=max)return t;while(t&&this.breite(t+'…',g,fett)>max)t=t.slice(0,-1);return t.trimEnd()+'…'}
  // a: 'l' links, 'r' rechts, 'm' mittig. max kürzt zu lange Texte.
  text(t,x,y,{g=9,f='#1b1e22',fett,a='l',max}={}){if(max)t=this.kurz(t,g,fett,max);const b=a=='l'?0:this.breite(t,g,fett)/(a=='m'?2:1);
    t=text(t).replace(/[\\()]/g,'\\$&');this.s.push(`BT /F${fett?2:1} ${n(g)} Tf ${rgb(f)} rg ${n(x-b)} ${n(H-y)} Td (${t}) Tj ET`)}
  flaeche(x,y,b,h,f,r=0,unten=r){ // r: Rundung oben, unten: Rundung unten
    const k=.5523,X=x+b,o=H-y,u=H-y-h,p=(...a)=>a.map(n).join(' ');
    this.s.push(`${rgb(f)} rg `+(r||unten?`${p(x+unten,u)} m ${p(X-unten,u)} l `+(unten?`${p(X-unten+unten*k,u,X,u+unten-unten*k,X,u+unten)} c `:'')+`${p(X,o-r)} l `+(r?`${p(X,o-r+r*k,X-r+r*k,o,X-r,o)} c `:'')+`${p(x+r,o)} l `+(r?`${p(x+r-r*k,o,x,o-r+r*k,x,o-r)} c `:'')+`${p(x,u+unten)} l `+(unten?`${p(x,u+unten-unten*k,x+unten-unten*k,u,x+unten,u)} c `:'')+'f':`${p(x,u,b,h)} re f`))}
  linie(x1,y1,x2,y2,f,d=.6){this.s.push(`${rgb(f)} RG ${n(d)} w ${n(x1)} ${n(H-y1)} m ${n(x2)} ${n(H-y2)} l S`)}
  pfeil(x,y,auf,f,g=6){const o=H-y,z=auf?[0,g*.85]:[g*.85,0];this.s.push(`${rgb(f)} rg ${n(x)} ${n(o+z[0])} m ${n(x+g)} ${n(o+z[0])} l ${n(x+g/2)} ${n(o+z[1])} l f`)}
  fertig(titel,wann=new Date){
    const O=[],lang=t=>'<FEFF'+[...Array(t.length).keys()].map(i=>t.charCodeAt(i).toString(16).padStart(4,'0')).join('')+'>',z=x=>String(x).padStart(2,'0');
    const seite=i=>5+2*i;
    O[1]='<</Type/Catalog/Pages 2 0 R/Lang(de-DE)/ViewerPreferences<</DisplayDocTitle true>>>>';
    O[2]=`<</Type/Pages/Count ${this.seiten.length}/Kids[${this.seiten.map((_,i)=>seite(i)+' 0 R').join(' ')}]>>`;
    O[3]='<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding>>';O[4]='<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Bold/Encoding/WinAnsiEncoding>>';
    this.seiten.forEach((s,i)=>{const c=s.join('\n');O[seite(i)]=`<</Type/Page/Parent 2 0 R/MediaBox[0 0 ${B} ${H}]/Resources<</Font<</F1 3 0 R/F2 4 0 R>>>>/Contents ${seite(i)+1} 0 R>>`;O[seite(i)+1]=`<</Length ${c.length}>>\nstream\n${c}\nendstream`});
    const info=O.length;O[info]=`<</Title ${lang(titel)}/Creator(zaehlwerk)/Producer(zaehlwerk)/CreationDate(D:${wann.getFullYear()}${z(wann.getMonth()+1)}${z(wann.getDate())}${z(wann.getHours())}${z(wann.getMinutes())}00)>>`;
    let a='%PDF-1.4\n%\xe2\xe3\xcf\xd3\n';const ab=[];
    for(let i=1;i<O.length;i++){ab[i]=a.length;a+=`${i} 0 obj\n${O[i]}\nendobj\n`}
    const x=a.length;a+=`xref\n0 ${O.length}\n0000000000 65535 f \n${ab.slice(1).map(p=>String(p).padStart(10,'0')+' 00000 n \n').join('')}trailer\n<</Size ${O.length}/Root 1 0 R/Info ${info} 0 R>>\nstartxref\n${x}\n%%EOF\n`;
    return Uint8Array.from(a,c=>c.charCodeAt(0))}
}})();

// ---- Bericht ----
// haus: Name; V: gewählte Zähler, D: {R,C} wie in nebenkosten.js; von, bis: Monate als Jahr*12+Monat
const BERICHT_FARBEN={klassisch:['#1d2733','#257de0'],blau:['#0b2a49','#1b66b8'],gruen:['#0c321e','#1c7a49'],beere:['#4a0e30','#a32f6b']};
function bericht({haus,V,D,von,bis,schema,demo,jetzt=new Date}){
const MN=['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'],MS=MN.map(m=>m.slice(0,3));
const Y=i=>Math.floor(i/12),M=i=>i%12,nm=i=>MN[M(i)]+' '+Y(i),dt=d=>d.toLocaleDateString('de-DE',{day:'2-digit',month:'2-digit',year:'numeric'});
const fmt=(v,d,min=0)=>v==null?'':v.toLocaleString('de-DE',{maximumFractionDigits:d,minimumFractionDigits:min});
const[DUNKEL,AKZENT]=BERICHT_FARBEN[schema]||BERICHT_FARBEN.klassisch,INK='#1b1e22',MUT='#5f6468',LINIE='#dfe2e5',HELL='#f4f5f7',VOR='#b9bbbe',GUT='#08702c',SCHLECHT='#b8231a';
const L=40,R=555.28,BR=R-L,UNTEN=790,p=new Pdf;
const monate=Array.from({length:bis-von+1},(_,j)=>von+j),lang=monate.length>12,ganzesJahr=monate.length==12&&M(von)==0;
const zeitraum=ganzesJahr?String(Y(von)):von==bis?nm(von):`${nm(von)} bis ${nm(bis)}`;
const stand=(k,i)=>{const v=D.R.get(i)?.[k];return typeof v=='number'&&isFinite(v)?v:null};
const auswerten=v=>{const C=D.C[v.k],da=monate.filter(i=>C.has(i));if(!da.length)return null;
  const summe=da.reduce((a,i)=>a+C.get(i).v,0),max=da.reduce((a,i)=>C.get(i).v>C.get(a).v?i:a),q={v,C,da,summe,max,mittel:summe/da.length,e:da.some(i=>C.get(i).e)};
  // Vergleich wie in der Auswertung: nur, wenn es jeden Monat auch im Jahr davor gibt
  if(!lang&&da.every(i=>C.has(i-12))){const s=da.reduce((a,i)=>a+C.get(i-12).v,0);if(s>0){q.vor=s;q.p=(summe/s-1)*100}}
  // Nachkommastellen je Spalte einheitlich, damit die Zahlen untereinander stehen
  const krumm=(w,m)=>w.some(x=>x!=null&&Math.abs(x*m-Math.round(x*m))>1e-6),w=monate.flatMap(i=>[C.get(i)?.v,C.get(i-12)?.v]);
  q.s=krumm(w,1)?1:0;q.w=v.c==3?3:q.s;q.st=Math.min(3,[0,1,2,3].find(d=>!krumm(monate.map(i=>stand(v.k,i)),10**d))??3);
  q.wechsel=monate.flatMap(i=>{const x=D.R.get(i)?.x?.[v.k];return x?[`${x.dat?dt(new Date(x.dat+'T12:00')):nm(i)}, alter Zähler ${fmt(x.alt,3)}, neuer ab ${fmt(x.neu,3)}`]:[]});
  return q};
const A=V.map(v=>[v,auswerten(v)]),Q=A.map(a=>a[1]).filter(Boolean),leer=A.filter(a=>!a[1]).map(a=>a[0].n);
if(!Q.length)throw Error('Für diese Auswahl gibt es im gewählten Zeitraum keine Werte.');
const ganz=(q,x)=>fmt(x,q.s,q.s);
// Veränderung in Prozent, rechtsbündig: Pfeil in Farbe, Zahl in Textfarbe
const aenderung=(pz,g,x,y,o={})=>{if(pz==null)return p.text('–',x,y,{f:MUT,...o,a:'r'});const t=fmt(Math.abs(pz),1,1)+' %',b=p.breite(t,o.g||9,o.fett);p.text(t,x,y,{...o,a:'r'});if(Math.abs(pz)>=.05)p.pfeil(x-b-(o.g||9)*.95,y,pz>0,!g||Math.abs(pz)<.5?MUT:pz*g>0?GUT:SCHLECHT,(o.g||9)*.68)};
let y=0;
const kopf=()=>{p.neu();p.flaeche(0,0,595.28,6,AKZENT);p.text(haus,L,32,{g:8.5,f:MUT,max:300});p.text(zeitraum,R,32,{g:8.5,f:MUT,a:'r'});y=46};
const platz=h=>{if(y+h>UNTEN){kopf();y+=14;return true}};
const absatz=(t,o={})=>{const g=o.g||8.5;let z='';const raus=()=>{platz(g*1.5);p.text(z,L,y+g,{f:MUT,...o,g});y+=g*1.5};for(const w of t.split(' ')){const n=z?z+' '+w:w;if(z&&p.breite(n,g)>BR){raus();z=w}else z=n}if(z)raus()};

// Erste Seite: Kopf und Überblick
p.flaeche(0,0,595.28,168,DUNKEL);p.flaeche(L,42,26,4,AKZENT,2);p.text('zaehlwerk',L,66,{g:11,f:'#ffffff',fett:true});
p.text('Verbrauchsbericht',L,104,{g:29,f:'#ffffff',fett:true});p.text(zeitraum,L,128,{g:14,f:'#ffffff'});
p.text(haus,R,66,{g:11,f:'#ffffff',fett:true,a:'r',max:330});p.text('Erstellt am '+dt(jetzt),R,128,{g:9,f:'#ffffff',a:'r'});
if(demo)p.text('Demo: Alle Zahlen sind erfunden.',R,104,{g:9,f:'#ffffff',a:'r'});
y=204;
const sp={bild:250,summe:lang?430:390,mittel:lang?R-6:458,p:R-6};
const ueberKopf=()=>{p.text('Zähler',L+6,y,{g:8.5,f:MUT});p.text('Verlauf',sp.bild,y,{g:8.5,f:MUT});p.text('Summe',sp.summe,y,{g:8.5,f:MUT,a:'r'});p.text('Ø pro Monat',sp.mittel,y,{g:8.5,f:MUT,a:'r'});if(!lang)p.text('zum Vorjahr',sp.p,y,{g:8.5,f:MUT,a:'r'});y+=8};
p.text('Überblick',L,y,{g:17,fett:true});y+=24;ueberKopf();
for(const q of Q){if(platz(42))ueberKopf();const v=q.v;p.linie(L,y,R,y,LINIE);
  p.text(v.n,L+6,y+(v.i?17:24),{g:10.5,fett:true,max:sp.bild-L-20});if(v.i)p.text(v.i,L+6,y+30,{g:8,f:MUT,max:sp.bild-L-20});
  const mx=Math.max(1e-9,...q.da.map(i=>q.C.get(i).v)),w=Math.min(10,(lang?100:70)/monate.length);monate.forEach((i,j)=>{const c=q.C.get(i);if(c&&c.v>0){const h=Math.max(.6,c.v/mx*24);p.flaeche(sp.bild+j*w,y+33-h,Math.max(.4,w-(w>3?1.2:w*.25)),h,AKZENT,w<3?0:Math.min(1.2,h/2,w/4),0)}});
  p.text(ganz(q,q.summe),sp.summe,y+19,{g:10.5,fett:true,a:'r'});p.text(v.u,sp.summe,y+31,{g:8,f:MUT,a:'r'});p.text(fmt(q.mittel,1,1),sp.mittel,y+19,{g:10.5,a:'r'});p.text(v.u,sp.mittel,y+31,{g:8,f:MUT,a:'r'});
  if(!lang)aenderung(q.p,v.g,sp.p,y+19,{g:10.5});y+=42}
p.linie(L,y,R,y,LINIE);y+=12;
if(!lang&&Q.some(q=>q.da.length<monate.length))absatz('Nicht für alle Monate liegen Werte vor. Summe und Vorjahr beziehen sich auf die vorhandenen Monate.');
if(leer.length)absatz('Ohne Werte in diesem Zeitraum: '+leer.join(', ')+'.');

// Säulendiagramm. S: [{f,d:[{v,blass}|null]}], X: Beschriftung je Platz ('' lässt weg)
function diagramm(titel,S,X,h,{legende,werte,trenner}={}){
  p.text(titel,L,y+11,{g:11,fett:true});if(legende){let x=R;for(const[f,t]of[...legende].reverse()){p.text(t,x,y+11,{g:8.5,f:MUT,a:'r'});x-=p.breite(t,8.5)+11;p.flaeche(x,y+4,7,7,f,1.5);x-=12}}
  y+=24;const alle=S.flatMap(s=>s.d.filter(Boolean).map(d=>d.v)),mx=Math.max(0,...alle),mn=Math.min(0,...alle),sp=mx-mn||1,r=sp/4,e=10**Math.floor(Math.log10(r)),st=[1,2,2.5,5,10].map(x=>x*e).find(x=>x>=r*.999),o=Math.ceil(mx/st-1e-9)*st||(mn<0?0:st),u=Math.floor(mn/st+1e-9)*st;
  const l=L+38,hh=h-38,Yp=v=>y+6+(o-v)/(o-u)*(hh-6),w=(R-l)/X.length;
  for(let v=u;v<=o+st/9;v+=st){p.linie(l,Yp(v),R,Yp(v),Math.abs(v)<st/9?'#9aa0a5':LINIE,.5);p.text(fmt(Math.abs(v)<st/9?0:v,2),l-6,Yp(v)+3,{g:8,f:MUT,a:'r'})}
  const bw=Math.min(18,w>6?(w*.72-1.5*(S.length-1))/S.length:w*.7);
  X.forEach((t,i)=>{const x0=l+w*i+(w-bw*S.length-1.5*(S.length-1))/2;if(t)p.text(t,trenner?l+w*i+2:l+w*(i+.5),y+hh+12,{g:8,f:MUT,a:trenner?'l':'m'});if(trenner&&t&&i)p.linie(l+w*i,y+hh,l+w*i,y+hh+5,'#9aa0a5',.5);
    S.forEach((s,j)=>{const d=s.d[i];if(!d||!d.v)return;const x=x0+j*(bw+1.5),a=Yp(Math.max(0,d.v)),b=Yp(Math.min(0,d.v)),k=bw<4?0:Math.min(2.5,(b-a)/2,bw/3);p.flaeche(x,a,bw,b-a,d.blass?VOR:s.f,d.v>0?k:0,d.v>0?0:k);
      if(werte){const t=fmt(d.v,Math.abs(d.v)<100?1:0),b2=p.breite(t,8,true)+4,yt=d.v>0?a-4:b+10;p.flaeche(x+bw/2-b2/2,yt-7,b2,9,'#ffffff');p.text(t,x+bw/2,yt,{g:8,fett:true,a:'m'})}})});
  y+=h}
// Tabelle Jahre mal Monate
function raster(titel,jahre,zelle,summe){
  const ab=L+34,w=(R-ab)/(summe?13.3:12),kopfz=()=>{MS.forEach((m,j)=>p.text(m,ab+w*(j+1)-3,y+9,{g:7.5,f:MUT,a:'r'}));if(summe)p.text('Summe',R-3,y+9,{g:7.5,f:MUT,a:'r'});y+=14};
  platz(60);p.text(titel,L,y+11,{g:11,fett:true});y+=20;kopfz();
  const T=jahre.map(j=>[j,MS.map((_,m)=>zelle(j*12+m)),summe?summe(j):'']);
  // Schrift so groß, dass auch die längste Zahl in ihre Spalte passt
  const nb=Math.max(...T.flatMap(t=>t[1].map(z=>p.breite(z,1))),.1),sb=Math.max(...T.map(t=>p.breite(t[2],1,true)),.1),g=Math.min(8,(w-4)/nb,(w*1.3-4)/sb);
  T.forEach(([j,z,s],n)=>{if(platz(15))kopfz();if(n%2==0)p.flaeche(L,y,BR,15,HELL,2);p.text(String(j),L+5,y+10.5,{g:8,fett:true});z.forEach((t,m)=>p.text(t,ab+w*(m+1)-3,y+10.5,{g,a:'r'}));if(summe)p.text(s,R-3,y+10.5,{g,fett:true,a:'r'});y+=15});y+=14}

for(const q of Q){const v=q.v,C=q.C;kopf();
  p.text(v.n,L,y+34,{g:22,fett:true,max:BR});y+=40;if(v.i){p.text(v.i,L,y+11,{g:9.5,f:MUT,max:BR});y+=14}y+=14;
  // Kennzahlen
  const kw=(BR-30)/4,K=[['Summe',ganz(q,q.summe),v.u+(q.da.length<monate.length?` in ${q.da.length} ${q.da.length==1?'Monat':'Monaten'}`:'')],['Durchschnitt pro Monat',fmt(q.mittel,1,1),v.u],['Höchster Monat',ganz(q,C.get(q.max).v),`${v.u} im ${nm(q.max)}`]];
  K.push(lang?['Durchschnitt pro Jahr',fmt(q.mittel*12,1,1),v.u+', aus zwölf Monaten']:['Zum Vorjahr',null,q.p==null?'keine Vorjahreswerte':`vorher ${ganz(q,q.vor)} ${v.u}`]);
  K.forEach(([t,w,u],i)=>{const x=L+i*(kw+10);p.flaeche(x,y,kw,62,HELL,6);p.text(t,x+10,y+16,{g:8,f:MUT,max:kw-20});
    if(w==null){if(q.p==null)p.text('–',x+10,y+37,{g:17,fett:true,f:MUT});else{const o=Math.abs(q.p)>=.05;if(o)p.pfeil(x+10,y+36.5,q.p>0,!v.g||Math.abs(q.p)<.5?MUT:q.p*v.g>0?GUT:SCHLECHT,11);p.text(fmt(Math.abs(q.p),1,1)+' %',x+(o?26:10),y+37,{g:17,fett:true})}}
    else p.text(w,x+10,y+37,{g:Math.min(17,17*(kw-20)/p.breite(w,17,true)),fett:true});p.text(u,x+10,y+51,{g:8,f:MUT,max:kw-20})});y+=84;
  const voll=i=>{const c=C.get(i);return c&&{v:c.v}},z=i=>{const c=C.get(i);return c?(c.e?'~':'')+fmt(c.v,q.w,q.w):''};
  if(!lang){
    const vg=monate.some(i=>C.has(i-12)),j=ganzesJahr?[String(Y(von)),String(Y(von)-1)]:['Zeitraum','Vorjahr'];
    const S=[{f:AKZENT,d:monate.map(voll)}];if(vg)S.unshift({f:VOR,d:monate.map(i=>voll(i-12))});
    diagramm(`Verbrauch pro Monat (${v.u})`.replace('Verbrauch',v.g>0?'Ertrag':'Verbrauch'),S,monate.map(i=>ganzesJahr?MS[M(i)]:`${MS[M(i)]} ${String(Y(i)).slice(2)}`),190,{legende:vg?[[VOR,j[1]],[AKZENT,j[0]]]:null});y+=8;
    // Tabelle: Spalten ohne Inhalt fallen weg
    const E=monate.some(i=>v.t=='z'&&stand(v.k,i)!=null),sp=[['Monat','l',i=>nm(i)],E&&['Zählerstand','r',i=>fmt(stand(v.k,i),q.st,q.st)],[v.g>0?'Ertrag':'Verbrauch','r',z],vg&&['Vorjahr','r',i=>z(i-12)]].filter(Boolean),n=sp.length-1+(vg?1:0),x=i=>L+150+(BR-156)*i/n;
    const kz=()=>{sp.forEach(([t,a],i)=>p.text(t+(i?` (${v.u})`:''),i?x(i):L+6,y+9,{g:8,f:MUT,a}));if(vg)p.text('Veränderung',x(n),y+9,{g:8,f:MUT,a:'r'});y+=15};kz();
    monate.forEach((i,r)=>{if(platz(17))kz();if(r%2==0)p.flaeche(L,y,BR,17,HELL,2);sp.forEach(([,a,f],j)=>p.text(f(i),j?x(j):L+6,y+12,{g:9,a,fett:j==sp.length-(vg?2:1)}));
      const c=C.get(i),b=C.get(i-12);if(vg&&c&&b&&b.v>0)aenderung((c.v/b.v-1)*100,v.g,x(n),y+12);y+=17});
    p.linie(L,y,R,y,INK,.9);p.text('Summe',L+6,y+13,{g:9,fett:true});const sv=sp.findIndex(s=>s[2]==z);p.text(ganz(q,q.summe),x(sv),y+13,{g:9,fett:true,a:'r'});if(q.vor!=null){p.text(ganz(q,q.vor),x(sv+1),y+13,{g:9,a:'r'});aenderung(q.p,v.g,x(n),y+13)}y+=28}
  else{
    const js=[...new Set(monate.map(Y))],J=js.map(j=>{const m=monate.filter(i=>Y(i)==j&&C.has(i));return m.length?{v:m.reduce((a,i)=>a+C.get(i).v,0),blass:m.length<12}:null}),was=v.g>0?'Ertrag':'Verbrauch',bl=J.some(d=>d?.blass);
    diagramm(`${was} pro Jahr (${v.u})`,[{f:AKZENT,d:J}],js.map(j=>j%Math.ceil(js.length/18)?'':String(j)),160,{werte:js.length<=16,legende:bl?[[AKZENT,'ganzes Jahr'],[VOR,'nicht alle zwölf Monate']]:null});
    const jede=Math.ceil(js.length/16);diagramm(`${was} pro Monat (${v.u})`,[{f:AKZENT,d:monate.map(voll)}],monate.map((i,n)=>(M(i)==0||!n&&M(i)<9)&&Y(i)%jede==0?String(Y(i)):''),150,{trenner:true});y+=6;
    const kurz=i=>{const c=C.get(i);return c&&i>=von&&i<=bis?(c.e?'~':'')+ganz(q,c.v):''},jd=js.filter((_,n)=>J[n]);
    raster(`${was} je Monat (${v.u})`,jd,kurz,j=>ganz(q,J[js.indexOf(j)].v));
    const sj=js.filter(j=>monate.some(i=>Y(i)==j&&stand(v.k,i)!=null));if(v.t=='z'&&sj.length)raster(`Zählerstände am Monatsende (${v.u})`,sj,i=>i>=von&&i<=bis?fmt(stand(v.k,i),Math.min(1,q.st),Math.min(1,q.st)):'')}
  if(q.e||!lang&&monate.some(i=>C.get(i-12)?.e))absatz('~ In diesem Zeitraum fehlt eine Ablesung, der Verbrauch ist gleichmäßig auf die Monate verteilt.');
  if(q.wechsel.length)absatz('Zählerwechsel: '+q.wechsel.join('; ')+'.')}
// Fußzeilen erst am Ende, vorher steht die Seitenzahl nicht fest
p.seiten.forEach((s,i)=>{p.s=s;p.linie(L,806,R,806,LINIE);p.text('zaehlwerk, riedwetter.com'+(demo?'. Demo mit erfundenen Zahlen':''),L,820,{g:8,f:MUT});p.text(`Seite ${i+1} von ${p.seiten.length}`,R,820,{g:8,f:MUT,a:'r'})});
return p.fertig(`Verbrauchsbericht ${haus}, ${zeitraum}`,jetzt)}
if(typeof module!='undefined')module.exports={bericht,Pdf};
