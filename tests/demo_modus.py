# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Demo-Modus: gültige Zahlen, echte Daten bleiben unberührt."""
from gemeinsam import APP, UPDATES, ORDNER, alte_daten
import sys,os,json,shutil,threading,urllib.request,hashlib
sys.path.insert(0,APP);sys.dont_write_bytecode=True
os.environ.update(DATEN=ORDNER,PORT='8212')
import server as s,demo
ok=lambda n,b:print('ok ' if b else 'FEHLER',n)
for h in demo.haeuser(2026):
    s.zaehler_pruefen(h['zaehler'])==h['zaehler'] or ok('Zähler '+h['name'],0)
    ok('gültig '+h['name'],s.jahre_pruefen(h['jahre'],h['zaehler'])==h['jahre'] and list(h['jahre'])==['2023','2024','2025','2026'])
    for z in h['zaehler']:
        if z['art']!='stand':continue
        p=None
        for j in h['jahre'].values():
            for m in sorted(k for k in j if k!='year'):
                v=j[m][z['id']];x=j[m].get('x',{}).get(z['id'])
                if p is not None and (x and not(x['alt']>=p and v>=x['neu']) or not x and v<=p):ok(f"steigt nicht {z['name']} {m}",0)
                p=v
threading.Thread(target=s.main,daemon=True).start() if 0 else None
s.uebernehmen();s.schreiben(s.konto_anlegen('geheim-123',False),s.KONTO,0o600)
srv=s.ThreadingHTTPServer(('127.0.0.1',8212),s.Anfrage);threading.Thread(target=srv.serve_forever,daemon=True).start()
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def c(p,d=None,dm=1,t=None):
    h={'Content-Type':'application/json'}
    if t:h['Authorization']='Bearer '+t
    if dm:h['X-Demo']='1'
    try:
        r=op.open(urllib.request.Request('http://127.0.0.1:8212/api/'+p,None if d is None else json.dumps(d).encode(),h));return r.status,json.load(r)
    except urllib.error.HTTPError as e:return e.code,json.load(e)
ok('ohne Anmeldung keine Demo',c('daten')[0]==401 and c('demo',{})[0]==401)
t=c('anmelden',{'benutzer':'admin','passwort':'geheim-123'},0)[1]['token']
c('import',{'datei':alte_daten(),'modus':'dazu','name':'Echt'},0,t)
sig=lambda:hashlib.sha256(open(ORDNER+'/haeuser.json','rb').read()).hexdigest()+str(sorted(os.listdir(ORDNER+'/sicherungen')) if os.path.exists(ORDNER+'/sicherungen') else 0);v=sig()
ok('Demo starten',c('demo',{},1,t)[0]==200);H=c('daten',None,1,t)[1]['haeuser'];ok('zwei Demo-Häuser',[h['id'] for h in H]==['hde1','hde2'])
ok('eintragen',c('setzen',{'haus':'hde1','jahr':2027,'monat':1,'werte':{'pv':200}},1,t)[0]==200 and '2027' in c('daten',None,1,t)[1]['haeuser'][0]['jahre'])
ok('Zähler ändern',c('zaehler',{'haus':'hde1','zaehler':'gas','nummer':'1'},1,t)[0]==200 and c('haus',{'haus':'hde2','name':'X'},1,t)[0]==200)
ok('neues Haus',c('haus-neu',{'name':'N','zaehler':[s.zaehler('a','A','kWh')]},1,t)[0]==200)
ids=[h['id'] for h in c('daten',None,1,t)[1]['haeuser']];r=[c('haus-loeschen',{'haus':i},1,t)[0] for i in ids];ok(f'löschen, eins bleibt {r}',r==[200,200,409])
ok('echtes Haus aus Demo nicht erreichbar',c('haus-loeschen',{'haus':c('daten',None,0,t)[1]['haeuser'][0]['id']},1,t)[0]==404)
ok('kein Export/Import',c('export',None,1,t)[0]==409 and c('import',{'datei':{},'modus':'ersetzen'},1,t)[0]==409)
ok('zurückgesetzt',c('demo',{},1,t)[0]==200 and c('daten',None,1,t)[1]['haeuser']==H)
ok('echte Daten und Sicherungen unverändert',sig()==v);ok('echter Export ohne Demo',[h['name'] for h in c('export',None,0,t)[1]['haeuser']]==['Echt'])
