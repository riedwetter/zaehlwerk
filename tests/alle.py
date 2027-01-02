# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Führt alle Tests gleichzeitig aus. Aufruf: python3 tests/alle.py"""
import os, subprocess, sys
from pathlib import Path
from gemeinsam import ORDNER, updates_bauen

updates_bauen(ORDNER)
hier = Path(__file__).parent
namen = ['haeuser', 'updates', 'demo_modus', 'https_schalter', 'backup', 'installation', 'updatesuche', 'bericht']
laeufe = {n: subprocess.Popen([sys.executable, '-B', str(hier / f'{n}.py')], env={**os.environ, 'UPDATES': ORDNER},
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for n in namen}
schlecht = 0
for n, p in laeufe.items():
    aus = p.communicate()[0]
    gut, fehler = aus.count('\nok ') + aus.startswith('ok '), aus.count('FEHLER')
    print(f'{n}: {gut} ok, {fehler} Fehler')
    if p.returncode or fehler or not gut:
        schlecht = 1
        print(aus)
sys.exit(schlecht)
