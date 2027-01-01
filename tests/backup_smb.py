# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Backup auf eine SMB-Freigabe. Braucht Samba, siehe tests/README.md. Aufruf: backup_smb.py <Ordner der Freigabe>"""
from gemeinsam import APP, UPDATES, ORDNER, alte_daten
import json,os,re,subprocess,sys,tempfile,time,urllib.request,urllib.error
from datetime import date,timedelta
from pathlib import Path
D=Path(tempfile.mkdtemp(prefix='sm'));B=D/'backups';S=Path(sys.argv[1]);Z=f'test ö {os.getpid()}';PW='Gehe!m-1'
ok=lambda n,b:print('ok ' if b else 'FEHLER',n)
def start(port=4455):
    return subprocess.Popen([sys.executable,'-B','server.py'],env={**os.environ,'DATEN':str(D),'PORT':'8235','BACKUP_PRUEFUNG':'0.5','SMB_PORT':str(port)},cwd=APP,stderr=open(D/'log','a'))
def c(p,d=None,t=None,demo=False):
    h={'Content-Type':'application/json'}
    if t:h['Authorization']='Bearer '+t
    if demo:h['X-Demo']='1'
    try:r=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request('http://127.0.0.1:8235/api/'+p,None if d is None else json.dumps(d).encode(),h));return r.status,json.loads(r.read())
    except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
p=start();time.sleep(1.5)
t=c('anmelden',{'benutzer':'admin','passwort':'admin'})[1]['token'];t=c('passwort',{'alt':'admin','neu':'geheim-123'},t)[1]['token']
F=lambda pfad,pw=PW,u='smbtest':c('backup-freigabe',{'pfad':pfad,'benutzer':u,**({} if pw is None else {'passwort':pw})},t)
P=f'\\\\127.0.0.1\\backup\\{Z}\\zaehlwerk';da=lambda:sorted(x.name for x in (S/Z/'zaehlwerk').iterdir())
ok('gesperrt ohne Anmeldung und in der Demo',c('backup-freigabe')[0]==401 and c('backup-freigabe-jetzt',{})[0]==401 and c('backup-freigabe',t=t,demo=True)[0]==409)
ok('nichts eingerichtet',c('backup-freigabe',t=t)[1]=={'an':False} and c('backup-freigabe-jetzt',{},t)[0]==404)
for n,a in [('falsches Passwort',(P,'falsch')),('falscher Benutzer',(P,PW,'niemand')),('Freigabe fehlt',('//127.0.0.1/gibtsnicht',)),('nur lesen',('//127.0.0.1/nurlesen',)),('Server unbekannt',('//gibtesnicht.invalid/x',)),('kein Pfad',('127.0.0.1',)),('Ausbruch',('//127.0.0.1/backup/../x',)),('ohne Passwort',(P,None))]:
    s,a=F(*a);ok(f'abgelehnt: {n}: {a.get("fehler")}',s==400 and not (D/'freigabe.json').exists())
s,a=F(P);ok('eingerichtet, Ordner angelegt, Probe weg',s==200 and a['an'] and 'passwort' not in a and da()==[])
ok('Zugang nur für den Dienst lesbar',oct((D/'freigabe.json').stat().st_mode)[-3:]=='600')
h=c('haus-neu',{'name':'A','zaehler':[{'id':'s','name':'Strom','einheit':'kWh','art':'stand','ziel':-1}]},t)[1]['id'];time.sleep(2.5)
ok('erstes Backup automatisch kopiert',len(da())==1 and bool(c('backup-freigabe',t=t)[1]['erfolg']))
(S/Z/'zaehlwerk'/'zaehlwerk-backup-ffffff-2020-01-01-000000-000000.json').write_text('fremd');(S/Z/'zaehlwerk'/'urlaub.txt').write_text('x')
def altern():
    for f in sorted(B.glob('backup-*')):
        y=date.fromisoformat(f.name[7:17])-timedelta(1);f.rename(B/f'backup-{y}{f.name[17:]}')
for m in range(1,8):
    c('setzen',{'haus':h,'jahr':2026,'monat':m,'werte':{'s':100+m}},t);c('backup',{},t);time.sleep(1.3)
k=json.load(open(D/'freigabe.json'))['kennung'];eig=[x for x in da() if k in x]
ok('5 eigene bleiben, fremde Dateien auch',len(eig)==5 and len(da())==7)
L=c('backups',t=t)[1]['backups'];ok('dieselben wie im Container',[x.replace(k+'-','').replace('zaehlwerk-','')[:-5] for x in eig]==[b['name'] for b in reversed(L)])
j=json.loads((S/Z/'zaehlwerk'/eig[-1]).read_text());ok('Datei wieder einlesbar',c('import',{'datei':j,'modus':'dazu'},t)[0]==200)
ok('Ändern ohne Passwort geht',F(P+'2',None)[0]==200);ok('aber nicht mit anderem Server',F('//localhost/backup',None)[0]==400);F(P,None)
FL=lambda:c('backup-freigabe-liste',t=t);X=lambda n,tt=None:c('backup-freigabe-loeschen',{'name':n},tt or t);eigene=lambda:[x for x in da() if k in x]
s_,f=FL();ok('Liste der Freigabe, neuestes zuerst, nur eigene',s_==200 and [b['name'] for b in f['backups']]==eigene()[::-1] and all(b['zeit'] for b in f['backups']))
ok('Liste gesperrt ohne Anmeldung, in der Demo',c('backup-freigabe-liste')[0]==401 and c('backup-freigabe-loeschen',{'name':'x'})[0]==401 and c('backup-freigabe-loeschen',{'name':'x'},t,True)[0]==409)
ok('fremde Namen abgelehnt',all(X(n)[0]==502 for n in ('urlaub.txt','zaehlwerk-backup-ffffff-2020-01-01-000000-000000.json','../x','')) and len(da())==7)
alle=eigene()
for n in alle:ok_=X(n);assert ok_[0]==200,ok_
ok('alle gelöscht, Verbindung bleibt',eigene()==[] and len(da())==2 and FL()[1]=={'backups':[]} and c('backup-freigabe',t=t)[1]['an'])
time.sleep(1.5);ok('kommen nicht von selbst wieder',eigene()==[])
c('setzen',{'haus':h,'jahr':2026,'monat':9,'werte':{'s':109}},t);c('backup',{},t);time.sleep(2);ok('nur das neue wird kopiert',len(eigene())==1)
c('backup-freigabe-jetzt',{},t);ok('Jetzt kopieren holt alle',len(eigene())==5)
Q=D/'freigabe.json';G=lambda:json.loads(Q.read_text())
import base64
ok('Passwort verschlüsselt',all(x not in f.read_bytes() for f in D.rglob('*') if f.is_file() for x in (PW.encode(),base64.b64encode(PW.encode()),PW.encode().hex().encode())) and oct((D/'schluessel').stat().st_mode)[-3:]=='600')
g=G();alt=dict(g);alt.pop('geheim');alt['passwort']=PW;p.terminate();p.wait(10);Q.write_text(json.dumps(alt));p=start();time.sleep(2)
ok('Klartext aus 2.9.0 umgestellt',PW not in Q.read_text() and 'passwort' not in G() and G()['geheim']!=g['geheim'] and not c('backup-freigabe-jetzt',{},t)[1]['fehler'])
sk=(D/'schluessel').read_text();(D/'schluessel').write_text(json.dumps('00'*32));i=c('backup-freigabe-jetzt',{},t)[1];ok('falscher Schlüssel: '+str(i['fehler']),bool(i['fehler']))
ok('neu eingeben hilft',F(P)[0]==200);(D/'schluessel').write_text(sk);F(P)
p.terminate();p.wait(10);p=start(4499);time.sleep(1.5);c('setzen',{'haus':h,'jahr':2026,'monat':10,'werte':{'s':110}},t);c('backup',{},t);time.sleep(1.5)
i=c('backup-freigabe',t=t)[1];ok('Ausfall gemeldet: '+str(i['fehler']),bool(i['fehler']) and c('daten',t=t)[1]['freigabe_fehler'] and bool(i['erfolg']))
v=i['versuch'];time.sleep(2);ok('nicht dauernd neue Versuche',c('backup-freigabe',t=t)[1]['versuch']==v);ok('lokal trotzdem gesichert',len(c('backups',t=t)[1]['backups'])==5)
p.terminate();p.wait(10);p=start(4456);time.sleep(1.5);ok('nur SMB3: '+str(c('backup-freigabe-jetzt',{},t)[1]['fehler']),True)
p.terminate();p.wait(10);p=start();time.sleep(1.5);i=c('backup-freigabe-jetzt',{},t)[1];ok('wieder erreichbar, nachgeholt',not i['fehler'] and len([x for x in da() if k in x])==5)
sp=c('daten',t=t)[1]['speicher'];ok('Speicherplatz',0<sp['frei']<=sp['gesamt'])
ok('Passwort steht nirgends im Log',PW not in (D/'log').read_text());print((D/'log').read_text())
SCH=lambda an,tt=None:c('backup-schalten',{'an':an},t if tt is None else tt)
ok('Schalter gesperrt ohne Anmeldung, in der Demo, falsche Eingabe',c('backup-schalten',{'an':False})[0]==401 and c('backup-schalten',{'an':False},t,True)[0]==409 and SCH('nein')[0]==400)
ok('aus',SCH(False)[1]['an'] is False and c('daten',t=t)[1]['backup_an'] is False);altern();c('setzen',{'haus':h,'jahr':2026,'monat':11,'werte':{'s':111}},t);n1,n2=len(list(B.iterdir())),sorted(da())
B0=sorted(x.name for x in B.iterdir());time.sleep(1.5);ok('aus: kein Backup, keine Kopie',sorted(x.name for x in B.iterdir())==B0 and sorted(da())==n2)
p.terminate();p.wait(10);p=start();time.sleep(1.8);ok('aus: bleibt nach Neustart aus',c('backups',t=t)[1]['an'] is False and sorted(x.name for x in B.iterdir())==B0)
ok('aus: von Hand sichern geht, wird nicht kopiert',c('backup',{},t)[1]['neu'] is True);time.sleep(1.5);ok('   Freigabe unverändert',sorted(da())==n2)
altern();c('setzen',{'haus':h,'jahr':2026,'monat':12,'werte':{'s':112}},t);SCH(True);time.sleep(2.5);i=c('backups',t=t)[1];ok('an: sichert und kopiert wieder',i['an'] and i['backups'][0]['haeuser'][0]['jahre']['2026']['m12']=={'s':112} and sorted(da())!=n2)
c('backup-freigabe-entfernen',{},t);ok('entfernt, Dateien bleiben',not (D/'freigabe.json').exists() and len(da())==7)
p.terminate();p.wait(10)
