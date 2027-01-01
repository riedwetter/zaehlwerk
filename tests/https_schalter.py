# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""HTTPS: schalten, umleiten, Update und Neustart mit HTTPS."""
from gemeinsam import APP, UPDATES, ORDNER, alte_daten
import json, os, socket, ssl, subprocess, sys, tempfile, time, urllib.request, urllib.error
DIR = tempfile.mkdtemp(prefix='ssl')
IP = subprocess.check_output(['hostname', '-I'], text=True).split()[0]
H, S = 8220, 8443
E = {**os.environ, 'DATEN': DIR, 'PORT': str(H), 'SSL_PORT': str(S), 'UPDATE_WARTEN': '8'}
ok = lambda n, b: print('ok ' if b else 'FEHLER', n)
start = lambda: subprocess.Popen([sys.executable, '-B', APP + '/start.py'], env=E, cwd=APP)


class Nicht(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None


U = ssl.create_default_context(); U.check_hostname = False; U.verify_mode = ssl.CERT_NONE


def c(pfad, d=None, t=None, sicher=False, ctx=U, host=None, roh=None):
    host = host or IP
    h = {'Content-Type': 'application/zip' if roh else 'application/json'}
    if t: h['Authorization'] = 'Bearer ' + t
    o = urllib.request.build_opener(urllib.request.ProxyHandler({}), Nicht, urllib.request.HTTPSHandler(context=ctx))
    u = (f'https://{host}:{S}/' if sicher else f'http://{host}:{H}/') + pfad
    try:
        r = o.open(urllib.request.Request(u, roh or (None if d is None else json.dumps(d).encode()), h), timeout=10); b = r.read(); s, k = r.status, r.headers
    except urllib.error.HTTPError as e: b = e.read(); s, k = e.code, e.headers
    except (OSError, urllib.error.URLError) as e: return 0, repr(e), {}
    try: return s, json.loads(b), k
    except ValueError: return s, b, k


def warte(v):
    for _ in range(40):
        time.sleep(.3)
        if (c('api/version')[1] or {}) and isinstance(c('api/version')[1], dict) and c('api/version')[1].get('version') == v: return True
    return False


p = start(); warte('2.7.0')
t = c('api/anmelden', {'benutzer': 'admin', 'passwort': 'admin'})[1]['token']; t = c('api/passwort', {'alt': 'admin', 'neu': 'geheim-123'}, t)[1]['token']
ok('ohne Anmeldung kein Schalten', c('api/https', {'an': True})[0] == 401 and c('api/https')[0] == 401)
ok('anfangs aus', c('api/https', t=t)[1]['an'] is False and c('', sicher=True)[0] == 0)
# belegter Port
b = socket.socket(); b.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); b.bind(('', S)); b.listen()
r = c('api/https', {'an': True}, t); ok(f'Port belegt: {r[1]}', r[0] == 500 and c('api/https', t=t)[1]['an'] is False); b.close()
r = c('api/https', {'an': True}, t); i = r[1]; ok(f"an, gilt für {i.get('namen')}", r[0] == 200 and i['an'] and not i['bestaetigt'] and IP in i['namen'] and i['https'] == f'https://{IP}:{S}/')
ok('Schlüssel nur für den Dienst lesbar', oct(os.stat(DIR + '/https.pem').st_mode)[-3:] == '600' and sorted(f for f in os.listdir(DIR) if f.startswith('https')) == ['https.json', 'https.pem'])
ok('vor der Bestätigung geht HTTP weiter', c('')[0] == 200 and c('api/daten', t=t)[0] == 200)
ok('HTTPS-Seite ohne Anmeldung bestätigt nicht', c('', sicher=True)[0] == 200 and c('api/daten', sicher=True)[0] == 401 and c('')[0] == 200)
streng = ssl.create_default_context(cadata=i['zertifikat']); ok('Zertifikat gültig mit strenger Prüfung', c('', sicher=True, ctx=streng)[0] == 200)
ok('kein TLS 1.1', (lambda x: (setattr(x, 'check_hostname', False), setattr(x, 'verify_mode', ssl.CERT_NONE), setattr(x, 'maximum_version', ssl.TLSVersion.TLSv1_1), c('', sicher=True, ctx=x)[0] == 0)[-1])(ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)))
# eine hängende Verbindung darf andere nicht aufhalten
k = socket.create_connection((IP, S)); z = time.time(); ok('hängende Verbindung stört nicht', c('api/version', sicher=True)[0] == 200 and time.time() - z < 2); k.close()
ok('bestätigt durch Anmeldung über HTTPS', c('api/daten', t=t, sicher=True)[0] == 200 and c('api/https', t=t, sicher=True)[1]['bestaetigt'])
r = c('LICENSE?x=1'); ok('HTTP leitet um', r[0] == 302 and r[2]['Location'] == f'https://{IP}:{S}/LICENSE')
ok('API über HTTP gesperrt', c('api/daten', t=t)[1].get('code') == 'https' and c('api/anmelden', {'benutzer': 'admin', 'passwort': 'x'})[0] == 403)
ok('lokale Prüfung von start.py geht', c('', host='127.0.0.1')[0] == 200 and c('api/version')[0] == 200)
# Update mit eingeschaltetem HTTPS: gut und kaputt
r = c('api/update', t=t, sicher=True, roh=open(UPDATES + '/zaehlwerk-update-9.9.1.zip', 'rb').read()); ok(f'Update mit HTTPS {r[1]}', r[0] == 200 and warte('9.9.1')); time.sleep(1)
ok('danach HTTPS an, Anmeldung bleibt', c('api/daten', t=t, sicher=True)[0] == 200 and c('')[0] == 302 and c('api/https', t=t, sicher=True)[1]['abdruck'] == i['abdruck'])
r = c('api/update', t=t, sicher=True, roh=open(UPDATES + '/zaehlwerk-update-9.9.2.zip', 'rb').read()); time.sleep(4); ok('kaputtes Update: alte Version, HTTPS an', warte('9.9.1') and c('api/daten', t=t, sicher=True)[0] == 200)
r = c('api/https', {'an': False}, t, sicher=True); ok('aus', r[0] == 200 and r[1]['an'] is False and r[1]['http'] == f'http://{IP}:{H}/'); time.sleep(2.5)
ok('HTTP geht wieder, HTTPS zu', c('')[0] == 200 and c('api/daten', t=t)[0] == 200 and c('', sicher=True)[0] == 0)
r = c('api/https', {'an': True}, t); ok('wieder an, dasselbe Zertifikat', r[1]['abdruck'] == i['abdruck'] and not r[1]['bestaetigt'] and c('api/daten', t=t, sicher=True)[0] == 200)
print(subprocess.run([sys.executable, '-B', APP + '/start.py', 'passwort-zuruecksetzen'], env=E, text=True, capture_output=True).stdout)
ok('Notfallbefehl: HTTP sofort erreichbar', c('')[0] == 200 and c('api/anmelden', {'benutzer': 'admin', 'passwort': 'admin'})[0] == 200)
# Neustart mit beschädigtem Zertifikat
json.dump({'an': True, 'bestaetigt': True, 'namen': [IP]}, open(DIR + '/https.json', 'w')); open(DIR + '/https.pem', 'w').write('kaputt')
p.terminate(); p.wait(15); p = start(); warte('9.9.1'); ok('beschädigtes Zertifikat: HTTP bleibt erreichbar', c('')[0] == 200)
t = c('api/anmelden', {'benutzer': 'admin', 'passwort': 'admin'})[1]['token']
r = [c('api/passwort', {'alt': 'admin', 'neu': n}, t) for n in ('geheim12345', 'geheim 12345', 'größer123', 'kurz-1', 'geheim-123')]
ok(f'Sonderzeichen nötig {[x[0] for x in r]} {r[0][1]}', [x[0] for x in r] == [400, 400, 400, 400, 200]); t = r[4][1]['token']
ok('beschädigtes Zertifikat wird ersetzt', c('api/https', {'an': False}, t)[0] == 200 and c('api/https', {'an': True}, t)[1].get('an') and c('api/daten', t=t, sicher=True)[0] == 200)
p.terminate(); p.wait(15)
