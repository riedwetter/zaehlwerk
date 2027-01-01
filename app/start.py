# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Startet die neueste Version und kehrt zur vorherigen zurück, wenn ein Update nicht läuft.

Diese Datei bleibt immer die aus der LXC-Vorlage. Updates liegen daneben im Datenordner:
programm/<Version>/     die Dateien einer Version
programm/zustand.json   {"version", "vorher", "bestaetigt", "fehler"}
programm/vor-update/    Kopie der Daten direkt vor dem Update
"""
import http.client
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

VORLAGE = Path(__file__).resolve().parent
ORDNER = Path(os.environ.get("DATEN", "/data"))
PORT = int(os.environ.get("PORT", 8080))
PROGRAMM = ORDNER / "programm"
ZUSTAND = PROGRAMM / "zustand.json"
NEUSTART = 75  # so beendet sich der Server nach dem Einspielen eines Updates
WARTEN = int(os.environ.get("UPDATE_WARTEN", 30))


def teile(version):
    return tuple(int(t) for t in version.split("."))


def version_in(ordner):
    return json.loads((ordner / "aenderungen.json").read_text("utf-8"))[0]["version"]


def zustand_lesen():
    try:
        z = json.loads(ZUSTAND.read_text("utf-8"))
        return z if isinstance(z, dict) else {}
    except (OSError, ValueError):
        return {}


def zustand_schreiben(z):
    neu = ZUSTAND.with_suffix(".neu")
    with open(neu, "w", encoding="utf-8") as f:
        json.dump(z, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(neu, ZUSTAND)


def auswahl():
    """Ordner der Version, die laufen soll. Eine neuere Vorlage geht vor."""
    v = zustand_lesen().get("version")
    if isinstance(v, str) and re.fullmatch(r"\d+\.\d+\.\d+", v):
        ordner = PROGRAMM / v
        try:
            if version_in(ordner) == v and teile(v) > teile(version_in(VORLAGE)):
                return ordner, v
        except (OSError, ValueError, LookupError, TypeError):
            pass
    return VORLAGE, version_in(VORLAGE)


def antwortet(version):
    try:
        c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=3)
        c.request("GET", "/api/version")
        richtig = json.loads(c.getresponse().read()).get("version") == version
        c.request("GET", "/")
        return richtig and c.getresponse().status == 200
    except (OSError, ValueError, AttributeError, http.client.HTTPException):
        return False


def laeuft_an(p, version):
    ende = time.monotonic() + WARTEN
    while time.monotonic() < ende:
        if p.poll() is not None:
            return False
        if antwortet(version):
            return True
        time.sleep(0.5)
    return False


def zurueck(version):
    z = zustand_lesen()
    for name in ("haeuser.json", "konto.json"):
        kopie = PROGRAMM / "vor-update" / name
        if kopie.exists():
            neu = ORDNER / (name + ".zurueck")
            shutil.copy(kopie, neu)
            os.replace(neu, ORDNER / name)
    zustand_schreiben({"version": z.get("vorher"), "vorher": None, "bestaetigt": True, "fehler": version})
    shutil.rmtree(PROGRAMM / version, ignore_errors=True)
    print(f"Version {version} startet nicht, die vorherige läuft weiter", file=sys.stderr, flush=True)


def aufraeumen(z):
    behalten = {z.get("version"), z.get("vorher"), "vor-update"}
    for o in PROGRAMM.iterdir():
        if o.is_dir() and o.name not in behalten:
            shutil.rmtree(o, ignore_errors=True)


def main():
    laufend = None

    def beenden(*_):
        if laufend and laufend.poll() is None:
            laufend.terminate()
            try:
                laufend.wait(10)
            except subprocess.TimeoutExpired:
                laufend.kill()
        os._exit(0)

    signal.signal(signal.SIGTERM, beenden)
    while True:
        ordner, version = auswahl()
        laufend = subprocess.Popen([sys.executable, "-B", "server.py"], cwd=ordner, env={**os.environ, "UPDATE_MOEGLICH": "1"})
        z = zustand_lesen()
        if ordner != VORLAGE and not z.get("bestaetigt"):
            if laeuft_an(laufend, version):
                z["bestaetigt"] = True
                zustand_schreiben(z)
                aufraeumen(z)
            else:
                laufend.kill()
                laufend.wait()
                zurueck(version)
                continue
        code = laufend.wait()
        if code != NEUSTART:
            sys.exit(code)


if __name__ == "__main__":
    if sys.argv[1:] == ["version"]:
        print(auswahl()[1])
    elif sys.argv[1:]:
        ordner = auswahl()[0]
        os.chdir(ordner)
        os.execv(sys.executable, [sys.executable, "-B", "server.py", *sys.argv[1:]])
    else:
        main()
