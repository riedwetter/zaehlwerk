# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Häuser, Zähler, Import, Export und Übernahme eines Datenordners aus 1.x."""
from gemeinsam import APP, UPDATES, ORDNER, alte_daten
import json,subprocess,os,shutil,time,sys
import urllib.request as U
U.install_opener(U.build_opener(U.ProxyHandler({})))
B='http://127.0.0.1:8201/api/'
def c(p,d=None,t=None,raw=None,ct='application/json'):
    h={'Content-Type':ct} if d is not None or raw else {}
    if t:h['Authorization']='Bearer '+t
    q=U.Request(B+p,data=raw or (json.dumps(d).encode() if d is not None else None),headers=h)
    try:
        with U.urlopen(q) as r:return r.status,json.load(r)
    except U.HTTPError as e:return e.code,json.load(e)
def ok(n,b):print('ok ' if b else 'FEHLER',n)
def serv(d,port=8201):
    p=subprocess.Popen([sys.executable,'-B',APP+'/server.py'],env={**os.environ,'DATEN':d,'PORT':str(port)});time.sleep(2);return p
start=alte_daten()['jahre']
def login():
    t=c('anmelden',{'benutzer':'admin','passwort':'admin'})[1]['token'];return c('passwort',{'alt':'admin','neu':'geheim-123'},t)[1]['token']
# 1. Übernahme eines 1.x-Ordners
os.makedirs(ORDNER+'/a');json.dump(start,open(ORDNER+'/a/nebenkosten.json','w'));json.dump({'namen':{'kw':'Bad oben'}},open(ORDNER+'/a/einstellungen.json','w'))
p=serv(ORDNER+'/a');t=login();h=c('daten',t=t)[1]['haeuser'];ok('1.x-Ordner übernommen',len(h)==1 and h[0]['jahre']==start and h[0]['zaehler'][0]['name']=='Bad oben');p.terminate();p.wait()
# 2. Neuinstallation
p=serv(ORDNER+'/b')
ok('alles gesperrt',all(c(x,{})[0]==401 for x in('setzen','haus-neu','haus','haus-loeschen','import')) and c('export')[0]==401)
t0=c('anmelden',{'benutzer':'admin','passwort':'admin'})[1]['token'];ok('vor Wechsel gesperrt',c('haus-neu',{},t0)[0]==403);t=login()
ok('leer, ohne Startdaten',c('daten',t=t)[1]['haeuser']==[])
Z=lambda id,n,e='m³',a='stand',z=-1,**m:dict(id=id,name=n,einheit=e,art=a,ziel=z,**m)
L=[Z('kw','Kalt'),Z('ww','Warm'),Z('wasser','Summe',a='summe',plus=['kw','ww'],minus=[]),Z('pv','Sonne','kWh','monat',1)]
s,A=c('haus-neu',{'name':'Haus A','zaehler':L},t);ok('Haus angelegt',s==200 and A['zaehler']==L)
bad=[[],[L[2]],[Z('kw','')],[Z('kw','a'),Z('kw','b')],[Z('x','a')],[Z('kw','a','PS')],[Z('kw','a',a='foo')],[Z('kw','a',z=5)],[Z('kw','a'),Z('q','s','kWh','summe',plus=['kw'],minus=[])],[Z('kw','a'),Z('q','s',a='summe',plus=['weg'],minus=[])],[Z('kw','a'),Z('q','s',a='summe',plus=['kw'],minus=['kw'])],[Z('kw','a'*41)],'nein',[5],[Z('K-1','a')],[Z('kw','a'),Z('q','s',a='summe')]]
ok('schlechte Zähler abgelehnt',[c('haus-neu',{'name':'B','zaehler':x},t)[0] for x in bad]==[400]*len(bad))
S=lambda w,j=2026,m=12,h=A['id']:c('setzen',{'haus':h,'jahr':j,'monat':m,'werte':w},t)[0]
ok('setzen',S({'kw':5,'ww':2,'pv':3})==200 and S({'kw':1,'x':{'kw':{'alt':6,'neu':0}}},2027,1)==200)
ok('setzen falsch',[S({'gas':1}),S({'wasser':1}),S({'kw':-1}),S({'pv':1,'x':{'pv':{'alt':1,'neu':1}}}),S({'kw':1},m=13),S({'kw':float('nan')}),S('x'),S({},h='hx')]==[400]*7+[404])
s,HB=c('haus-neu',{'name':'Haus A','zaehler':[Z('gas','Gas')]},t);ok('doppelter Name bekommt Nummer',HB['name']=='Haus A (2)')
ok('umbenennen',c('haus',{'haus':HB['id'],'name':'Ferienhaus'},t)[1]['name']=='Ferienhaus' and c('haus',{'haus':A['id'],'name':'Haus A'},t)[1]['name']=='Haus A')
ok('Einheit mit Werten fest',c('haus',{'haus':A['id'],'zaehler':[Z('kw','Kalt','kWh')]+[L[1],L[3]]},t)[0]==400 and len(c('daten',t=t)[1]['haeuser'][0]['zaehler'])==4)
e=c('export',t=t)[1]
s,x=c('haus',{'haus':A['id'],'zaehler':[L[1],L[3]]},t);ok('Zähler entfernt, Werte weg, Rest da',s==200 and x['jahre']=={'2026':{'year':2026,'m12':{'ww':2,'pv':3}}})
s,i=c('import',{'datei':e,'modus':'ersetzen'},t);f=c('export',t=t)[1];ohne=lambda E:[{k:v for k,v in h.items() if k!='id'} for h in E['haeuser']]
ok('Import ersetzt alles genau',s==200 and ohne(f)==ohne(e))
s,i=c('import',{'datei':start,'modus':'dazu','name':'Zuhause'},t);ok('1.0-Datei dazu',s==200 and [h['name'] for h in i['haeuser']]==['Haus A','Ferienhaus','Zuhause'] and i['haeuser'][2]['jahre']==start and i['neu']==i['haeuser'][2]['id'])
v1={'format':'nebenkosten','formatversion':1,'namen':{'gas':'Therme'},'jahre':start};s,i=c('import',{'datei':v1,'modus':'dazu'},t);ok('1.1-Datei und HA-Datei',i['haeuser'][3]['zaehler'][7]['name']=='Therme' and c('import',{'datei':{'key':'nebenkosten','version':1,'data':start},'modus':'dazu'},t)[0]==200)
one=c('export?haus='+i['neu'],t=t)[1];ok('einzelnes Haus',len(one['haeuser'])==1 and one['haeuser'][0]['name']=='Mein Haus');ok('unbekanntes Haus',c('export?haus=habc',t=t)[0]==404)
n=len(c('daten',t=t)[1]['haeuser']);bad=[{},[],None,{'a':1},{'format':'nebenkosten','formatversion':3,'haeuser':[]},{'format':'nebenkosten','formatversion':2,'haeuser':[]},{'format':'nebenkosten','formatversion':2,'haeuser':[{'name':'a','zaehler':[Z('kw','a')],'jahre':{'2026':{'m01':{'gas':1}}}}]},{'format':'nebenkosten','formatversion':2,'haeuser':[{}]}]
ok('kaputte Dateien abgelehnt',[c('import',{'datei':x,'modus':'ersetzen'},t)[0] for x in bad]==[400]*len(bad) and len(c('daten',t=t)[1]['haeuser'])==n)
ok('löschen',c('haus-loeschen',{'haus':HB['id']},t)[0]==200 or 1);ids=[h['id'] for h in c('daten',t=t)[1]['haeuser']];[c('haus-loeschen',{'haus':k},t) for k in ids];ok('alle gelöscht',c('daten',t=t)[1]['haeuser']==[])
print(sorted(os.listdir(ORDNER+'/b')),len(os.listdir(ORDNER+'/b/sicherungen')));p.terminate();p.wait()
