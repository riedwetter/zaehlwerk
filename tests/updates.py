# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Update-Dateien prüfen, einspielen und bei Fehlern zur alten Version zurückkehren."""
from gemeinsam import APP, UPDATES, ORDNER, alte_daten
import json,subprocess,os,shutil,time,sys,http.client,zipfile,io,signal
DIR=ORDNER+'/daten';PO=8208
env={**os.environ,'DATEN':DIR,'PORT':str(PO),'UPDATE_WARTEN':'5'}
p=subprocess.Popen([sys.executable,'-B',APP+'/start.py'],env=env)
def c(pfad,d=None,t=None,typ='application/json'):
    k=http.client.HTTPConnection('127.0.0.1',PO,timeout=10);h={}
    if t:h['Authorization']='Bearer '+t
    if d is not None:h['Content-Type']=typ
    k.request('GET' if d is None else 'POST','/api/'+pfad,d if isinstance(d,bytes) or d is None else json.dumps(d),h);r=k.getresponse();return r.status,json.loads(r.read())
def warte(pr,s=20):
    e=time.time()+s
    while time.time()<e:
        try:
            if pr(c('version')[1]):return True
        except OSError:pass
        time.sleep(.3)
    return False
ok=lambda n,b:print('ok ' if b else 'FEHLER',n)
ok('Start',warte(lambda v:v['version']==json.load(open(APP+'/aenderungen.json'))[0]['version']))
t=c('anmelden',{'benutzer':'admin','passwort':'admin'})[1]['token'];Z='application/zip';U=lambda v:open(f'{UPDATES}/zaehlwerk-update-{v}.zip','rb').read()
ok('vor Passwortwechsel gesperrt',c('update',U('9.9.1'),t,Z)[0]==403);t=c('passwort',{'alt':'admin','neu':'geheim-123'},t)[1]['token']
ok('ohne Anmeldung gesperrt',c('update',U('9.9.1'),None,Z)[0]==401)
c('import',{'datei':alte_daten(),'modus':'dazu'},t);H=c('daten',t=t)[1]['haeuser']
def zipf(d):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        for n,i in d.items():z.writestr(n,i)
    return b.getvalue()
k=bytearray(U('9.9.1'));z=zipfile.ZipFile(io.BytesIO(bytes(k)));A={n:z.read(n) for n in z.namelist()}
for n,b in [('kein ZIP',b'hallo'),('leer',b''),('fremdes ZIP',zipf({'a.txt':'x'})),('Pfad',zipf({**A,'../x.py':'1'})),('verändert',zipf({**A,'server.py':b'pass'})),('unvollständig',zipf({x:y for x,y in A.items() if x!='index.html'})),('abgeschnitten',bytes(k[:-500])),('falsches JSON',zipf({'update.json':'[]'}))]:
    s,a=c('update',b,t,Z);ok(f'abgelehnt: {n} ({a.get("fehler")})',s==400)
s0=c('version')[1]['lauf'];s,a=c('update-ansehen',U('9.10.0'),t,Z);ok('ansehen: beide neuen Versionen',s==200 and [v['version'] for v in a['aenderungen']]==['9.10.0','9.9.1'])
ok('ansehen ändert nichts',c('version')[1]['lauf']==s0);ok('ansehen ohne Anmeldung gesperrt',c('update-ansehen',U('9.10.0'),None,Z)[0]==401);ok('ansehen: falsche Datei',c('update-ansehen',b'hallo',t,Z)[0]==400)
ok('falscher Typ',c('update',{'a':1},t)[0]==415)
def update(v):
    s,a=c('update',U(v),t,Z);ok('angenommen '+v,s==200);return a
l=c('version')[1]['lauf'];update('9.9.1');ok('läuft als 9.9.1',warte(lambda v:v['version']=='9.9.1' and v['lauf']!=l));time.sleep(1.5)
j=c('daten',t=t)[1];ok('Daten und Anmeldung bleiben',j['haeuser']==H);print(open(DIR+'/programm/zustand.json').read())
s,a=c('update',U('9.9.1'),t,Z);ok('gleiche Version: '+a['fehler'],s==400)
for v in('9.9.2','9.9.3'):
    l=c('version')[1]['lauf'];update(v);ok(v+' zurück auf 9.9.1',warte(lambda w:w['version']=='9.9.1' and w['lauf']!=l));ok('Daten heil',c('daten',t=t)[1]['haeuser']==H)
time.sleep(1);print(open(DIR+'/programm/zustand.json').read(),sorted(os.listdir(DIR+'/programm')),sorted(os.listdir(DIR+'/sicherungen')))
ok('speichern geht wieder',c('haus-neu',{'name':'B','zaehler':[{'id':'gas','name':'Gas','einheit':'m³','art':'stand','ziel':-1}]},t)[0]==200)
p.send_signal(signal.SIGTERM);p.wait(15);time.sleep(.5)
try:c('version');ok('beendet',False)
except OSError:ok('beendet',True)
p=subprocess.Popen([sys.executable,'-B',APP+'/start.py'],env=env);ok('Neustart bleibt bei 9.9.1',warte(lambda v:v['version']=='9.9.1'))
print(subprocess.run([sys.executable,'-B',APP+'/start.py','version'],env=env,capture_output=True,text=True).stdout,subprocess.run([sys.executable,'-B',APP+'/start.py','passwort-zuruecksetzen'],env=env,capture_output=True,text=True).stdout);ok('Zurücksetzen wirkt',c('anmelden',{'benutzer':'admin','passwort':'admin'})[0]==200)
p.terminate();p.wait(15)
