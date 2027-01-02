# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Pfade, erfundene Ablesungen und Test-Updates für alle Tests."""
import json, os, random, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
WURZEL = Path(__file__).resolve().parent.parent
APP = str(WURZEL / 'app')
ORDNER = tempfile.mkdtemp(prefix='zaehlwerk-')
UPDATES = os.environ.get('UPDATES', '')
os.environ.setdefault('UPDATE_LISTE', 'http://127.0.0.1:9/')  # Tests fragen nie das echte GitHub


def alte_daten():
    """Erfundener Export im Format 1 mit allen alten Zählern und vier Zählerwechseln."""
    z = random.Random(1)
    stand = {'kw': 24.3, 'ww': 11.8, 'og': 7000.0, 'ges': 19000.0, 'haus': 300.0, 'gas': 50000.0}
    plus = {'kw': 3, 'ww': 1.5, 'og': 200, 'ges': 480, 'haus': 9, 'gas': 140}
    wechsel = {(2022, 11, 'og'), (2023, 8, 'ges'), (2026, 8, 'ges'), (2026, 10, 'haus')}
    jahre = {}
    for j in range(2013, 2027):
        doc = jahre[str(j)] = {'year': j}
        for m in range(1, 13):
            if j == 2013 and m < 12 or j == 2026 and m == 12:
                continue
            w = {}
            for k in stand:
                stand[k] = round(stand[k] + plus[k] * z.uniform(.7, 1.3), 1)
                if (j, m, k) in wechsel:
                    w.setdefault('x', {})[k] = {'alt': stand[k], 'neu': 0, 'dat': f'{j}-{m:02}-02'}
                    stand[k] = round(plus[k] * .9, 1)
                w[k] = stand[k]
            if j >= 2023:
                w.update(wb=round(z.uniform(80, 250), 1), pv=round(z.uniform(50, 900), 1))
            doc[f'm{m:02}'] = w
    return {'format': 'nebenkosten', 'formatversion': 1, 'app': '1.1.1', 'erstellt': '2027-01-01T12:00:00', 'namen': {}, 'jahre': jahre}


def updates_bauen(ziel):
    """9.9.1 läuft, 9.9.2 stürzt ab, 9.9.3 hängt, 9.10.0 läuft und enthält auch die Liste von 9.9.1."""
    faelle = {'9.9.1': '', '9.9.2': '    schreiben({"haeuser":[]});sys.exit("kaputt")\n', '9.9.3': '    time.sleep(999)\n', '9.10.0': ''}
    for v, zusatz in faelle.items():
        o = Path(ziel) / v
        shutil.copytree(APP, o, ignore=shutil.ignore_patterns('__pycache__'))
        liste = json.loads((o / 'aenderungen.json').read_text('utf-8'))
        for n in (['9.9.1'] if v == '9.10.0' else []) + [v]:
            liste.insert(0, {'version': n, 'datum': '2027-01-01T15:00', 'punkte': ['Testversion']})
        (o / 'aenderungen.json').write_text(json.dumps(liste), 'utf-8')
        code = (o / 'server.py').read_text('utf-8'); stelle = '    global server\n'
        assert code.count(stelle) == 1
        (o / 'server.py').write_text(code.replace(stelle, stelle + zusatz), 'utf-8')
        subprocess.run([sys.executable, '-B', str(WURZEL / 'update_packen.py'), str(o), str(ziel)], check=True, stdout=subprocess.DEVNULL)
