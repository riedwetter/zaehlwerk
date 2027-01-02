# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Neue Versionen suchen, laden und einspielen. GitHub wird durch einen kleinen Server ersetzt."""
import hashlib, http.client, http.server, json, os, signal, subprocess, sys, threading, time
from pathlib import Path
from gemeinsam import APP, UPDATES, ORDNER

ok = lambda n, b: print('ok ' if b else 'FEHLER', n)
GP, PO = 8241, 8242
DIR = ORDNER + '/daten'
lage = {'liste': [], 'dateien': {}, 'status': 200, 'fragen': 0, 'kopf': None}


class GitHub(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/liste':
            lage['fragen'] += 1; lage['kopf'] = dict(self.headers)
            b = lage['liste'] if isinstance(lage['liste'], bytes) else json.dumps(lage['liste']).encode()
        else:
            b = lage['dateien'].get(self.path[9:], b'')
        self.send_response(lage['status']); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def log_message(self, *a): pass


threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1', GP), GitHub).serve_forever, daemon=True).start()
AKTUELL = json.loads(Path(APP, 'aenderungen.json').read_text('utf-8'))[0]['version']


def release(version, von=None, **mehr):
    """von: Version, deren Datei geliefert wird. Ohne Angabe eine, die es nicht gibt."""
    n = f'zaehlwerk-update-{version}.zip'
    roh = Path(UPDATES, f'zaehlwerk-update-{von}.zip').read_bytes() if von else b'nichts'
    lage['dateien'][n] = roh
    return {'tag_name': 'v' + version, 'draft': False, 'prerelease': False, 'assets': [
        {'name': f'zaehlwerk-debian-13_{version}_amd64.tar.zst', 'browser_download_url': 'x', 'digest': None},
        {'name': n, 'browser_download_url': f'http://127.0.0.1:{GP}/dateien/{n}', 'digest': 'sha256:' + hashlib.sha256(roh).hexdigest()}], **mehr}


def c(pfad, d=None, t=None):
    k = http.client.HTTPConnection('127.0.0.1', PO, timeout=15); h = {}
    if t: h['Authorization'] = 'Bearer ' + t
    if d is not None: h['Content-Type'] = 'application/json'
    k.request('GET' if d is None else 'POST', '/api/' + pfad, None if d is None else json.dumps(d), h); r = k.getresponse()
    return r.status, json.loads(r.read())


def warte(f, s=20):
    ende = time.time() + s
    while time.time() < ende:
        try:
            if f(): return True
        except OSError: pass
        time.sleep(.2)
    return False


E = {**os.environ, 'DATEN': DIR, 'PORT': str(PO), 'UPDATE_WARTEN': '5', 'UPDATE_LISTE': f'http://127.0.0.1:{GP}/liste', 'UPDATE_DATEIEN': f'http://127.0.0.1:{GP}/dateien/'}
start = lambda **m: subprocess.Popen([sys.executable, '-B', APP + '/start.py'], env={**E, **m})
p = start(); warte(lambda: c('version')[0] == 200)
ok('ohne Anmeldung gesperrt', c('updates')[0] == 401 and [c(x, {})[0] for x in ('updates', 'updates-schalten', 'updates-laden', 'updates-einspielen')] == [401] * 4)
t = c('anmelden', {'benutzer': 'admin', 'passwort': 'admin'})[1]['token']; t = c('passwort', {'alt': 'admin', 'neu': 'geheim-123'}, t)[1]['token']
c('haus-neu', {'name': 'A', 'zaehler': [{'id': 's', 'name': 'Strom', 'einheit': 'kWh', 'art': 'stand', 'ziel': -1}]}, t); H = c('daten', t=t)[1]['haeuser']
ok('Anfang: an, noch nicht gesucht', c('updates', t=t)[1] == {'an': True, 'zeit': None, 'neu': None})

suche = lambda: c('updates', {}, t)
lage['liste'] = [release(AKTUELL), release('1.0.0')]
s, a = suche(); ok('keine neuere Version', s == 200 and a['neu'] is None and a['zeit']); ok('nichts zu laden', c('updates-laden', {}, t)[0] == 404)
ok('überträgt nur den Programmnamen', lage['kopf']['User-Agent'] == 'zaehlwerk' and AKTUELL not in str(lage['kopf']))
lage['liste'] = [release('9.9.8', prerelease=True), release('9.9.7', draft=True), {**release('9.9.6'), 'assets': []}]
ok('Vorab, Entwurf und ohne Datei zählen nicht', suche()[1]['neu'] is None)
fremd = release('9.9.5'); fremd['assets'][1]['browser_download_url'] = 'http://127.0.0.1:1/boese.zip'; ohne = release('9.9.4'); ohne['assets'][1]['digest'] = None
lage['liste'] = [fremd, ohne]; ok('fremde Adresse und fehlende Prüfsumme zählen nicht', suche()[1]['neu'] is None)
lage['liste'] = [release('9.9.1', '9.9.1'), release('9.10.0', '9.10.0'), release('9.9.2', '9.9.2')]
ok('9.10.0 ist neuer als 9.9.2', suche()[1]['neu'] == '9.10.0' and c('daten', t=t)[1]['update_neu'] == '9.10.0')
for n, x in [('Fehler 500', {'status': 500}), ('kein JSON', {'liste': b'<html>'}), ('falscher Aufbau', {'liste': ['x']})]:
    alt = dict(lage); lage.update(x); s, a = suche(); lage.update(alt); ok(f'{n}: {a["fehler"]}', s == 502)
ok('letztes Ergebnis bleibt', c('updates', t=t)[1]['neu'] == '9.10.0')
ok('ohne Ansehen nicht einspielbar', c('updates-einspielen', {'version': '9.10.0'}, t)[0] == 409)
gut = lage['dateien']['zaehlwerk-update-9.10.0.zip']; lage['dateien']['zaehlwerk-update-9.10.0.zip'] = gut[:-9] + b'verbogen!'
s, a = c('updates-laden', {}, t); ok('verändert: ' + a['fehler'], s == 502); lage['dateien']['zaehlwerk-update-9.10.0.zip'] = gut

l = c('version')[1]['lauf']; lage['liste'] = [release('9.9.2', '9.9.2')]; suche()
s, a = c('updates-laden', {}, t); ok('Neuerungen vorher', s == 200 and a['version'] == '9.9.2' and a['jetzt'] == AKTUELL and a['aenderungen'][0]['punkte'] == ['Testversion'] and c('version')[1]['lauf'] == l)
ok('andere Version als angezeigt abgelehnt', c('updates-einspielen', {'version': '9.9.1'}, t)[0] == 409)
ok('kaputtes Update angenommen', c('updates-einspielen', {'version': '9.9.2'}, t) == (200, {'version': '9.9.2'}))
ok('alte Version läuft wieder, Daten heil', warte(lambda: c('version')[1]['lauf'] != l and c('version')[1]['version'] == AKTUELL) and c('daten', t=t)[1]['haeuser'] == H); time.sleep(1)
lage['liste'] = [release('9.10.0', '9.10.0')]; suche(); c('updates-laden', {}, t); c('updates-einspielen', {'version': '9.10.0'}, t)
ok('9.10.0 läuft', warte(lambda: c('version')[1]['version'] == '9.10.0')); time.sleep(1)
j = c('daten', t=t)[1]; ok('Daten da, Hinweis weg', j['haeuser'] == H and j['update_neu'] is None)

ok('Schalter aus', c('updates-schalten', {'an': False}, t)[1]['an'] is False and c('updates-schalten', {'an': 1}, t)[0] == 400)
p.send_signal(signal.SIGTERM); p.wait(15); n = lage['fragen']
p = start(UPDATE_ABSTAND='1'); warte(lambda: c('version')[0] == 200); time.sleep(3.5); ok('aus: keine automatische Suche', lage['fragen'] == n)
ok('aus: von Hand geht', suche()[0] == 200); n = lage['fragen']
c('updates-schalten', {'an': True}, t); lage['liste'] = [release('9.11.0', '9.10.0')]
ok('an: sucht von selbst', warte(lambda: c('updates', t=t)[1]['neu'] == '9.11.0', 8) and lage['fragen'] > n)
s, a = c('updates-laden', {}, t); ok('Datei mit falscher Version: ' + a['fehler'], s in (400, 502))
p.terminate(); p.wait(15)
