# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Sucht auf GitHub nach neuen Versionen von zaehlwerk und lädt deren Update-Datei.

Die Anfrage enthält keine Angaben zur Installation. Entwürfe und Vorabversionen zählen nicht.
"""
import hashlib
import json
import os
import re
import urllib.request

PROJEKT = "riedwetter/zaehlwerk"
LISTE = os.environ.get("UPDATE_LISTE", f"https://api.github.com/repos/{PROJEKT}/releases?per_page=30")
DATEIEN = os.environ.get("UPDATE_DATEIEN", f"https://github.com/{PROJEKT}/releases/download/")
NAME = re.compile(r"zaehlwerk-update-([0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,4})\.zip")
MAX_LISTE, MAX_DATEI = 3_000_000, 10_000_000


def nummer(version):
    return tuple(int(t) for t in version.split("."))


def laden(adresse, grenze):
    anfrage = urllib.request.Request(adresse, headers={"User-Agent": "zaehlwerk", "Accept": "application/vnd.github+json, */*"})
    with urllib.request.urlopen(anfrage, timeout=20) as r:
        inhalt = r.read(grenze + 1)
    if len(inhalt) > grenze:
        raise ValueError("Antwort zu groß")
    return inhalt


def neueste():
    """Die höchste veröffentlichte Version mit Update-Datei als {"version", "adresse", "summe"} oder None."""
    funde = []
    for r in json.loads(laden(LISTE, MAX_LISTE)):
        if r.get("draft") or r.get("prerelease"):
            continue
        for a in r.get("assets", []):
            m = NAME.fullmatch(a["name"])
            summe = re.fullmatch(r"sha256:([0-9a-f]{64})", a.get("digest") or "")
            if m and summe and a["browser_download_url"].startswith(DATEIEN):
                funde.append({"version": m[1], "adresse": a["browser_download_url"], "summe": summe[1]})
    return max(funde, key=lambda f: nummer(f["version"]), default=None)


def holen(fund):
    """Lädt die Update-Datei und vergleicht sie mit der Prüfsumme von GitHub."""
    roh = laden(fund["adresse"], MAX_DATEI)
    if hashlib.sha256(roh).hexdigest() != fund["summe"]:
        raise ValueError("Prüfsumme falsch")
    return roh
