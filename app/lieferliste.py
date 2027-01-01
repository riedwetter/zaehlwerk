# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Lädt die Liste der Energielieferanten von der Bundesnetzagentur und macht daraus die Lieferantenliste.

Läuft als eigener Prozess: lieferliste.py <Zieldatei>. Ergänzungen, die nicht in der
amtlichen Liste stehen (vor allem Wasser), kommen aus "zusatz" in der mitgelieferten lieferanten.json.
"""
import io
import json
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

HIER = Path(__file__).resolve().parent
ADRESSE = ("https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/HandelundVertrieb/"
           "Lieferantenanzeige/DL/EnergielieferantenListe.pdf?__blob=publicationFile")
MINDESTENS = 500  # weniger Anbieter heißt: Die Liste ist anders aufgebaut als erwartet
MONATE = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
ZEILE = re.compile(r"^(\S.*?)\s{3,}(\S.*?)?\s*(?:AUT )?\b(\d{4,6})\s+(\S.*?)\s{2,}(Strom)?\s*(Gas)?[\s<]*$")


def seiten_text(pdf):
    sys.path.insert(0, str(HIER / "pypdf.zip"))
    import pypdf
    return "\n".join(s.extract_text(extraction_mode="layout") for s in pypdf.PdfReader(io.BytesIO(pdf)).pages)


def stand_lesen(text):
    m = re.search(r"Stand:?\s+(\d{1,2})\.\s*(\w+)\s+(\d{4})", text)
    if not m or m[2] not in MONATE:
        raise ValueError("Stand nicht gefunden")
    return f"{m[3]}-{MONATE.index(m[2]) + 1:02d}-{int(m[1]):02d}"


def zeilen_lesen(text):
    """Gibt [Name, Ort, Sparten] zurück. Der Rest eines langen Namens steht allein in der Zeile darunter."""
    treffer, offen = [], False
    for z in text.split("\n"):
        m = ZEILE.match(z)
        if m and (m[5] or m[6]):
            treffer.append([m[1], m[4].strip(), ("s" if m[5] else "") + ("g" if m[6] else "")])
            offen = True
        elif offen and z.strip() and not re.search(r"\S\s{3,}\S", z) and not re.match(r"\s{20,}|\s*\d+\s*$|(Liste der|Stand|Seite|Firma)\b", z):
            treffer[-1][0] += " " + z
        else:
            offen = False
    return [[" ".join(name.split(", c/o")[0].split()), ort, art] for name, ort, art in treffer]


def kern(name):
    """Name ohne Rechtsform, Umlaute und Satzzeichen, um doppelte Einträge zu erkennen."""
    t = name.lower().replace("ß", "ss").replace("ae", "a").replace("oe", "o").replace("ue", "u")
    t = re.sub(r"[\u0300-\u036f]", "", unicodedata.normalize("NFD", t))
    t = re.sub(r"\b(gmbh|mbh|ag|kg|kgaa|co|se|ohg|ug|eg|aor|kdor|gbr|e\.? ?k|haftungsbeschrankt)\b", " ", t)
    return re.sub(r"[^a-z0-9]+", "", t)


def zusammen(amtlich, zusatz):
    alle = {}
    for name, ort, art in [*amtlich, *([n, o, a] for n, a, o in zusatz)]:
        ort = re.sub(r", OT .*", "", ort)
        e = alle.setdefault(kern(name), [name, "", ort])
        e[1] = "".join(a for a in "sgw" if a in e[1] + art)
        e[2] = e[2] or ort
    return sorted(alle.values(), key=lambda e: kern(e[0]))


def bauen(pdf, zusatz):
    text = seiten_text(pdf)
    amtlich = zeilen_lesen(text)
    if len(amtlich) < MINDESTENS:
        raise ValueError(f"nur {len(amtlich)} Anbieter erkannt")
    return {"stand": stand_lesen(text), "zusatz": zusatz, "liste": zusammen(amtlich, zusatz)}


def main(ziel):
    try:
        with urllib.request.urlopen(urllib.request.Request(ADRESSE, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as a:
            pdf = a.read(20_000_000)
    except OSError as e:
        print(repr(e), file=sys.stderr)
        sys.exit(3)
    try:
        neu = bauen(pdf, json.loads((HIER / "lieferanten.json").read_text("utf-8"))["zusatz"])
    except Exception as e:  # jede Störung beim Lesen heißt: alte Liste behalten
        print(repr(e), file=sys.stderr)
        sys.exit(4)
    Path(ziel).write_text(json.dumps(neu, ensure_ascii=False, separators=(",", ":")), "utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
