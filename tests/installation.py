# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Installationsskript mit nachgebildeten Proxmox-Befehlen. Ersetzt keinen Test auf einem echten Proxmox-Server."""
import hashlib, json, os, pty, select, subprocess, time
from pathlib import Path
from gemeinsam import WURZEL, ORDNER

ok = lambda n, b: print('ok ' if b else 'FEHLER', n)
O = Path(ORDNER); BIN = O / 'bin'; BIN.mkdir(); (O / 'cache').mkdir()
VORLAGE = b'Vorlage' * 1000
N = 'zaehlwerk-debian-13_9.9.9_amd64.tar.zst'
ZIEL = O / 'cache' / N


def release(inhalt=VORLAGE, **mehr):
    a = lambda n, d: {'name': n, 'browser_download_url': 'https://github.com/x/' + n, 'digest': 'sha256:' + hashlib.sha256(d).hexdigest()}
    return [{'tag_name': 'v10.0.0', 'draft': False, 'assets': [a('zaehlwerk-update-10.0.0.zip', b'')]},
            {'tag_name': 'v9.9.9', 'draft': False, 'prerelease': True, 'body': 'Zeile\n"Text" ü', 'assets': [a('zaehlwerk-update-9.9.9.zip', b''), a(N, inhalt)], **mehr}]


def befehl(name, text):
    (BIN / name).write_text('#!/bin/bash\n' + text); (BIN / name).chmod(0o755)


befehl('id', 'echo ${T_UID:-0}')
befehl('dpkg-query', 'echo -n ${T_PAKET:-6.0.18}')
befehl('ip', 'echo "3: lo: <UP> mtu"; echo "4: docker0: <UP> mtu"')
befehl('sleep', ':')
befehl('pvesh', '[ "$4" != 100 ] || { echo "VM 100 already exists" >&2; exit 2; }; echo 123')
befehl('pvesm', f'''if [ "$1" = path ]; then echo "{O}/cache/${{2#*/}}"; exit; fi
echo "Name             Type     Status     Total (KiB)      Used (KiB) Available (KiB)        %"
[ "$3" = vztmpl ] && printf 'local dir active 1 1 1 1%%\\nkaputt dir inactive 1 1 1 1%%\\n' || printf '%b' "${{T_ROOT:-local-lvm lvmthin active 1 1 1 1%\\n}}"''')
befehl('pct', f'''printf '%s\\n' "$*" >> {O}/pct.log
case $1 in create) [ -z "$T_KAPUTT" ] || {{ echo "kaputt" >&2; exit 255; }};; exec) [ -n "$T_OHNE_IP" ] || echo "2: eth0    inet 192.0.2.7/24 brd x scope global eth0";; esac''')
befehl('curl', f'''a=("$@"); url=${{a[-1]}}; while [ $# -gt 0 ]; do [ "$1" = -o ] && aus=$2; shift; done
case $url in *api.github.com*) [ -z "$T_404" ] || exit 22; cat {O}/api.json;; *.zst) echo geladen >> {O}/curl.log; cat {O}/vorlage > "$aus";; esac''')


def lauf(tty=None, **env):
    (O / 'pct.log').write_text(''); (O / 'curl.log').write_text('')
    E = {**os.environ, 'PATH': f"{BIN}:{os.environ['PATH']}", **env}
    K = ['bash', '-c', (WURZEL / 'lxc/installieren.sh').read_text('utf-8')]  # so wie im Einzeiler der Anleitung
    if tty is None:
        p = subprocess.run(K, env=E, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30)
        return p.returncode, p.stdout, (O / 'pct.log').read_text()
    m, s = pty.openpty(); p = subprocess.Popen(K, env=E, stdin=s, stdout=s, stderr=s); os.close(s); os.write(m, tty.encode()); aus = b''
    ende = time.time() + 20
    while time.time() < ende:
        if select.select([m], [], [], .2)[0]:
            try: aus += os.read(m, 9999)
            except OSError: break
        elif p.poll() is not None: break
    return p.wait(5), aus.decode(), (O / 'pct.log').read_text()


def api(d, inhalt=VORLAGE):
    (O / 'api.json').write_text(json.dumps(d)); (O / 'vorlage').write_bytes(inhalt)


def scheitert(name, text, **env):
    r, aus, log = lauf(**env); ok(f'{name}: {aus.strip().splitlines()[-1]}', r == 1 and text in aus and 'create' not in log)


api(release())
scheitert('kein root', 'als root', T_UID='1000')
scheitert('pve-container zu alt', '5.3.1', T_PAKET='5.2.7')
scheitert('Nummer vergeben', 'schon vergeben', CTID='100')
scheitert('Nummer ungültig', 'Zahl ab 100', CTID='12; ls')
scheitert('Bridge fehlt', 'gibt es nicht', BRIDGE='vmbr77')
scheitert('Speicher fehlt', 'keine Container', SPEICHER='gibtsnicht')
scheitert('Projekt nicht öffentlich', 'nicht öffentlich', T_404='1')
api(release(draft=True)); scheitert('nur Entwurf', 'noch keine Version')
api(release(), b'abgebrochen'); scheitert('Prüfsumme falsch', 'unvollständig')
ok('keine Reste', not list((O / 'cache').iterdir()))
api(release()); r, aus, log = lauf()
ok('angelegt und gestartet', r == 0 and 'http://192.0.2.7' in aus and 'zaehlwerk 9.9.9 läuft in Container 123' in aus and 'start 123' in log)
ok('DHCP, unprivilegiert, Nesting', log.splitlines()[0] == f'create 123 local:vztmpl/{N} --hostname zaehlwerk --ostype debian --arch amd64 --unprivileged 1 --features nesting=1 --cores 1 --memory 512 --swap 512 --rootfs local-lvm:4 --net0 name=eth0,bridge=lo,ip=dhcp --onboot 1')
ok('Vorlage geprüft abgelegt', ZIEL.read_bytes() == VORLAGE and len(list((O / 'cache').iterdir())) == 1)
r, aus, log = lauf(tty='124\nhaus-zaehler\ntank\n\n', VLAN='20', T_ROOT='abc dir active 1 1 1 1%\\nlocal-lvm lvmthin active 1 1 1 1%\\ntank zfspool active 1 1 1 1%\\n')
ok('Antworten übernommen, Passwort fragt Proxmox', r == 0 and 'create 124 ' in log and '--hostname haus-zaehler' in log and 'tank:4' in log and 'ip=dhcp,tag=20' in log and log.splitlines()[0].endswith('--password') and 'auf [local-lvm]' in aus)
ok('Vorlage nicht doppelt geladen', 'schon vorhanden' in aus and (O / 'curl.log').read_text() == '')
r, aus, log = lauf(T_KAPUTT='1'); ok('Proxmox lehnt ab', r == 1 and 'nicht anlegen' in aus and 'start' not in log)
r, aus, log = lauf(T_OHNE_IP='1'); ok('ohne Adresse: Hinweis', r == 0 and 'zaehlwerk-netz' in aus)
ZIEL.write_bytes(b'fremd'); r, aus, log = lauf(); ok('fremde Datei bleibt', r == 1 and ZIEL.read_bytes() == b'fremd' and 'create' not in log)
