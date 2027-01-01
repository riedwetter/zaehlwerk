# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Automatisches Backup, zurückspielen und löschen."""
from gemeinsam import APP, UPDATES, ORDNER, alte_daten
import json,os,subprocess,sys,tempfile,time,urllib.request,urllib.error
from datetime import date,timedelta
from pathlib import Path
D=Path(tempfile.mkdtemp(prefix='bk'));B=D/'backups'
ok=lambda n,b:print('ok ' if b else 'FEHLER',n)
E={**os.environ,'DATEN':str(D),'PORT':'8231','BACKUP_PRUEFUNG':'0.5'}
def c(p,d=None,t=None,demo=False):
    h={'Content-Type':'application/json'}
    if t:h['Authorization']='Bearer '+t
    if demo:h['X-Demo']='1'
    try:r=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request('http://127.0.0.1:8231/api/'+p,None if d is None else json.dumps(d).encode(),h));return r.status,json.loads(r.read())
    except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
start=lambda:subprocess.Popen([sys.executable,'-B','server.py'],env=E,cwd=APP)
p=start();time.sleep(1.5)
t=c('anmelden',{'benutzer':'admin','passwort':'admin'})[1]['token'];t=c('passwort',{'alt':'admin','neu':'geheim-123'},t)[1]['token']
L=lambda:c('backups',t=t)[1]['backups']
ok('leer: kein Backup',L()==[] and c('backup',{},t)[1]['neu'] is False)
ok('ohne Anmeldung gesperrt',c('backups')[0]==401 and c('backup',{})[0]==401 and c('backup-zurueck',{'name':'x'})[0]==401)
ok('in der Demo gesperrt',c('backups',t=t,demo=True)[0]==409 and c('backup-zurueck',{'name':'x'},t,True)[0]==409)
h=c('haus-neu',{'name':'A','zaehler':[{'id':'s','name':'Strom','einheit':'kWh','art':'stand','ziel':-1}]},t)[1]['id'];time.sleep(1.2)
ok('automatisch angelegt',len(L())==1)
setz=lambda m,v:c('setzen',{'haus':h,'jahr':2026,'monat':m,'werte':{'s':v}},t)
def altern(tage):
    """Datiert alle Backups zurück, als wären Tage vergangen."""
    for f in sorted(B.glob('backup-*')):
        y=date.fromisoformat(f.name[7:17])-timedelta(tage);f.rename(B/f'backup-{y}{f.name[17:]}')
setz(1,100);time.sleep(1.2);ok('am selben Tag kein zweites',len(L())==1)
altern(1);time.sleep(1.2);ok('am nächsten Tag das zweite',len(L())==2)
altern(1);time.sleep(1.2);ok('ohne Änderung keins',len(L())==2)
for m in range(2,8):setz(m,100+m);altern(1);time.sleep(1)
l=L();ok('nur 5 bleiben',len(l)==5==len(list(B.iterdir())))
ok('die neuesten, neuestes zuerst',[len(b['haeuser'][0]['jahre']['2026'])-1 for b in l]==[7,6,5,4,3])
setz(8,108);r=c('backup-zurueck',{'name':l[-1]['name']},t);H=c('daten',t=t)[1]['haeuser']
ok('zurückgespielt, gleiche Haus-ID',r[0]==200 and H[0]['id']==h and len(H[0]['jahre']['2026'])-1==3)
n=L();ok('voriger Stand ist oberstes Backup',len(n)==5 and len(n[0]['haeuser'][0]['jahre']['2026'])-1==8)
c('backup-zurueck',{'name':n[0]['name']},t);ok('rückgängig geht',len(c('daten',t=t)[1]['haeuser'][0]['jahre']['2026'])-1==8)
ok('fremde Namen abgelehnt',c('backup-zurueck',{'name':'../haeuser'},t)[0]==404 and c('backup-zurueck',{},t)[0]==400)
f=sorted(B.glob('*'))[-1];f.write_text('{kaputt');ok('kaputtes Backup gemeldet',L()[0]['haeuser'] is None and c('backup-zurueck',{'name':f.stem},t)[0]==400)
ok('danach geht ein neues',c('backup',{},t)[1]['neu'] is True)
l=L();r=c('backup-loeschen',{'name':l[0]['name']},t);time.sleep(1.2)
ok('löschen, kommt nicht gleich wieder',r[0]==200 and [b['name'] for b in L()]==[b['name'] for b in l[1:]] and len(l)==5)
ok('löschen: gesperrt, fremd, doppelt',c('backup-loeschen',{'name':l[1]['name']})[0]==401 and c('backup-loeschen',{'name':'../haeuser'},t)[0]==404 and c('backup-loeschen',{'name':l[0]['name']},t)[0]==404 and (D/'haeuser.json').exists() and c('backup-loeschen',{'name':l[1]['name']},t,True)[0]==409)
ok('kaputtes löschen geht',c('backup-loeschen',{'name':f.stem},t)[0]==200 and not f.exists())
setz(9,109)
ok('von Hand sichern geht weiter',c('backup',{},t)[1]['neu'] is True);n0=len(L())
p.terminate();p.wait(10);p=start();time.sleep(1.5);ok('nach Neustart noch da',len(L())==n0);p.terminate();p.wait(10)
