# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""zaehlwerk (früher Nebenkosten): liefert die Seite aus und speichert alles unter /data.

haeuser.json  Häuser mit ihren Zählern und Ständen
backup.json   Schalter für die automatischen Backups
backups/      automatische Backups, die neuesten fünf
freigabe.json Zugang zur SMB-Freigabe für Kopien der Backups, Passwort verschlüsselt
schluessel    Schlüssel dafür, gilt nur zusammen mit /etc/machine-id
updates.json  Schalter und Ergebnis der Suche nach neuen Versionen
konto.json    Passwort (nur als Prüfwert) und offene Anmeldungen

Ein Haus: {"id", "name", "zaehler": [...], "jahre": {"2026": {"year": 2026, "m01": {...}}}}
Ein Zähler hat die Art "stand" (fortlaufend), "monat" (Summe des Monats) oder
"summe" (berechnet aus anderen, mit den Listen "plus" und "minus").
"nummer" und "lieferant" sind freiwillige Angaben zum Zähler.
"""
import hashlib
import hmac
import http.client
import io
import json
import os
import re
import secrets
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import threading
import time
import zipfile
import zlib
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import demo
import freigabe
import updatesuche

HIER = Path(__file__).parent
ORDNER = Path(os.environ.get("DATEN", "/data"))
PORT = int(os.environ.get("PORT", 8080))
ADRESSE = os.environ.get("HOST", "")  # leer: im ganzen Netz erreichbar
WINDOWS = os.name == "nt"
SMB_PORT = int(os.environ.get("SMB_PORT", 445))
SSL_PORT = int(os.environ.get("SSL_PORT", 443))
DATEI = ORDNER / "haeuser.json"
DEMO_DATEI = ORDNER / "demo.json"  # Änderungen im Demo-Modus, getrennt von den echten Daten
ALTE_DATEI = ORDNER / "nebenkosten.json"  # bis Version 1.1
ALTE_NAMEN = ORDNER / "einstellungen.json"
KONTO = ORDNER / "konto.json"
SICHERUNGEN = ORDNER / "sicherungen"
BACKUPS = ORDNER / "backups"
BACKUP_SCHALTER = ORDNER / "backup.json"
BACKUPS_BEHALTEN = 5
UPDATE_SUCHE = ORDNER / "updates.json"
UPDATE_ABSTAND = float(os.environ.get("UPDATE_ABSTAND", 86400))  # Sekunden zwischen zwei automatischen Suchen
BACKUP_PRUEFUNG = float(os.environ.get("BACKUP_PRUEFUNG", 600))  # Sekunden
AENDERUNGEN = json.loads((HIER / "aenderungen.json").read_text("utf-8"))
VERSION = AENDERUNGEN[0]["version"]
PROGRAMM = ORDNER / "programm"  # Updates, siehe start.py
LAUF = secrets.token_hex(4)  # ändert sich bei jedem Start
EINHEITEN = ("m³", "kWh", "MWh", "l", "kg")
MAX_HAEUSER, MAX_ZAEHLER = 50, 40


def zaehler(id, name, einheit, art="stand", ziel=-1, **mehr):
    return {"id": id, "name": name, "einheit": einheit, "art": art, "ziel": ziel, **mehr}


# Die festen Zähler bis Version 1.1, für die Übernahme alter Dateien
ALTE_ZAEHLER = [
    zaehler("kw", "Kaltwasser OG", "m³"),
    zaehler("ww", "Warmwasser OG", "m³"),
    zaehler("wasser", "Wasser OG zusammen", "m³", "summe", plus=["kw", "ww"], minus=[]),
    zaehler("haus", "Wasser Haus", "m³", anzeige=1),
    zaehler("og", "Strom OG", "kWh"),
    zaehler("ges", "Strom Haus", "kWh"),
    zaehler("rest", "Strom Rest", "kWh", "summe", plus=["ges"], minus=["og"]),
    zaehler("gas", "Gas", "m³", anzeige=1),
    zaehler("wb", "Wallbox", "kWh", "monat", 0),
    zaehler("pv", "Solarertrag", "kWh", "monat", 1),
]
ANGABEN = (("nummer", "Zählernummer"), ("lieferant", "Lieferant"))
BENUTZER = STARTPASSWORT = "admin"
ANMELDUNG_TAGE = 90
VERSUCHE, SPERRZEIT = 5, 60
SEITEN = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/nebenkosten.js": ("nebenkosten.js", "text/javascript; charset=utf-8"),
    "/bericht.js": ("bericht.js", "text/javascript; charset=utf-8"),
    "/verwaltung.js": ("verwaltung.js", "text/javascript; charset=utf-8"),
    "/LICENSE": ("LICENSE", "text/plain; charset=utf-8"),
}
sperre = threading.Lock()
lage = threading.local()  # lage.demo: Diese Anfrage kommt aus dem Demo-Modus
DEMO_WEGE = ("/api/daten", "/api/setzen", "/api/haus-neu", "/api/haus", "/api/zaehler", "/api/haus-loeschen")


def zahl(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1e9:
        raise ValueError("Ungültige Zahl")
    return v


def name_pruefen(v, was):
    if not isinstance(v, str) or not v.isprintable():
        raise ValueError(f"Ungültiger Name: {was}")
    v = " ".join(v.split())
    if not 1 <= len(v) <= 40:
        raise ValueError(f"{was} braucht einen Namen mit 1 bis 40 Zeichen")
    return v


def angabe_pruefen(v, was):
    """Freiwillige Angabe, leer ist erlaubt."""
    if v is None:
        return ""
    if not isinstance(v, str) or not v.isprintable() or len(v) > 100:
        raise ValueError(f"{was}: höchstens 100 Zeichen in einer Zeile")
    return " ".join(v.split())


def zaehler_pruefen(liste):
    if not isinstance(liste, list) or len(liste) > MAX_ZAEHLER:
        raise ValueError(f"Höchstens {MAX_ZAEHLER} Zähler pro Haus")
    neu = {}
    for z in liste:
        if not isinstance(z, dict) or not isinstance(z.get("id"), str) or not re.fullmatch(r"[a-z][a-z0-9]{0,15}", z["id"]):
            raise ValueError("Ungültiger Zähler")
        if z["id"] in neu or z["id"] == "x":
            raise ValueError("Ein Zähler kommt doppelt vor")
        if z.get("einheit") not in EINHEITEN or z.get("art") not in ("stand", "monat", "summe") or type(z.get("ziel")) is not int or z["ziel"] not in (-1, 0, 1):
            raise ValueError("Ungültiger Zähler")
        sauber = zaehler(z["id"], name_pruefen(z.get("name"), "Jeder Zähler"), z["einheit"], z["art"], z["ziel"])
        if type(z.get("anzeige")) is int and 0 <= z["anzeige"] <= 3:
            sauber["anzeige"] = z["anzeige"]
        if z["art"] != "summe":
            for feld, was in ANGABEN:
                if angabe := angabe_pruefen(z.get(feld), was):
                    sauber[feld] = angabe
        if z["art"] == "summe":
            for seite in ("plus", "minus"):
                teile = z.get(seite)
                if not isinstance(teile, list) or not all(isinstance(t, str) for t in teile):
                    raise ValueError("Ungültiger berechneter Wert")
                sauber[seite] = list(dict.fromkeys(teile))
        neu[z["id"]] = sauber
    if all(z["art"] == "summe" for z in neu.values()):
        raise ValueError("Ein Haus braucht mindestens einen Zähler")
    for z in neu.values():
        if z["art"] != "summe":
            continue
        teile = z["plus"] + z["minus"]
        if not z["plus"] or len(set(teile)) != len(teile) or any(t not in neu or neu[t]["art"] == "summe" for t in teile):
            raise ValueError(f"„{z['name']}“ braucht mindestens einen Zähler zum Zusammenzählen")
        if any(neu[t]["einheit"] != z["einheit"] for t in teile):
            raise ValueError(f"Bei „{z['name']}“ müssen alle Zähler dieselbe Einheit haben")
    return list(neu.values())


def werte_pruefen(werte, liste):
    """Prüft die Werte eines Monats und lässt Leerfelder weg."""
    arten = {z["id"]: z["art"] for z in liste if z["art"] != "summe"}
    if not isinstance(werte, dict) or set(werte) - set(arten) - {"x"}:
        raise ValueError("Unbekannter Zähler")
    neu = {k: zahl(werte[k]) for k in arten if werte.get(k) is not None}
    wechsel = werte.get("x") or {}
    if not isinstance(wechsel, dict):
        raise ValueError("Ungültiger Zählerwechsel")
    x = {}
    for k, w in wechsel.items():
        if w is None:
            continue
        if arten.get(k) != "stand" or not isinstance(w, dict):
            raise ValueError("Ungültiger Zählerwechsel")
        dat = w.get("dat")
        if dat is not None and not (isinstance(dat, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", dat)):
            raise ValueError("Ungültiges Datum")
        if k in neu:
            x[k] = {"alt": zahl(w.get("alt")), "neu": zahl(w.get("neu")), "dat": dat}
    if x:
        neu["x"] = x
    return neu


def jahre_pruefen(roh, liste):
    if not isinstance(roh, dict):
        raise ValueError("Das ist keine zaehlwerk-Datei")
    jahre = {}
    for jahr, doc in roh.items():
        if not re.fullmatch(r"2[01][0-9]{2}", jahr) or not isinstance(doc, dict):
            raise ValueError("Das ist keine zaehlwerk-Datei")
        neu = {"year": int(jahr)}
        for m, werte in doc.items():
            if m == "year" or werte is None:
                continue
            if not re.fullmatch(r"m(0[1-9]|1[0-2])", m):
                raise ValueError(f"Unbekannter Eintrag im Jahr {jahr}")
            try:
                werte = werte_pruefen(werte, liste)
            except ValueError as e:
                raise ValueError(f"{e} ({m[1:]}/{jahr})") from None
            if werte:
                neu[m] = werte
        if len(neu) > 1:
            jahre[jahr] = neu
    return jahre


def altes_haus(jahre, namen, name):
    """Macht aus den Daten bis Version 1.1 ein Haus."""
    if not isinstance(namen, dict):
        raise ValueError("Ungültige Zählernamen")
    liste = zaehler_pruefen([{**z, "name": namen.get(z["id"]) or z["name"]} for z in ALTE_ZAEHLER])
    return {"id": neue_id(), "name": name, "zaehler": liste, "jahre": jahre_pruefen(jahre, liste)}


def import_pruefen(d, name=None):
    """Liest eine Exportdatei, eine Sicherung oder die Datei der Home-Assistant-Integration."""
    if not isinstance(d, dict):
        raise ValueError("Das ist keine zaehlwerk-Datei")
    name = name_pruefen(name or "Mein Haus", "Das Haus")
    if d.get("format") == "nebenkosten" and d.get("formatversion") == 2:
        if not isinstance(d.get("haeuser"), list) or not 1 <= len(d["haeuser"]) <= MAX_HAEUSER:
            raise ValueError("Die Datei enthält keine Häuser")
        haeuser = []
        for h in d["haeuser"]:
            if not isinstance(h, dict):
                raise ValueError("Das ist keine zaehlwerk-Datei")
            liste = zaehler_pruefen(h.get("zaehler"))
            haeuser.append({"id": neue_id(), "name": name_pruefen(h.get("name"), "Das Haus"), "zaehler": liste, "jahre": jahre_pruefen(h.get("jahre"), liste)})
        return haeuser
    if d.get("format") == "nebenkosten":
        if d.get("formatversion") != 1:
            raise ValueError("Die Datei stammt aus einer neueren Version")
        haus = altes_haus(d.get("jahre"), d.get("namen") or {}, name)
    else:
        haus = altes_haus(d.get("data") if d.get("key") == "nebenkosten" else d, {}, name)
    if not haus["jahre"]:
        raise ValueError("Die Datei enthält keine Zählerstände")
    return [haus]


def neue_id():
    return "h" + secrets.token_hex(5)


def beharrlich(aufgabe):
    """Windows sperrt Dateien kurz, während eine andere Anfrage oder ein Virenscanner sie liest."""
    for _ in range(40 if WINDOWS else 0):
        try:
            return aufgabe()
        except PermissionError:
            time.sleep(0.05)
    return aufgabe()


def im_demo():
    return getattr(lage, "demo", False)


def lesen(datei=None):
    if datei is None and im_demo():
        if not DEMO_DATEI.exists():
            return {"haeuser": demo.haeuser()}
        datei = DEMO_DATEI
    datei = datei or DATEI
    return json.loads(beharrlich(lambda: datei.read_text("utf-8")))


def haus_finden(haeuser, d):
    for h in haeuser:
        if isinstance(d, dict) and h["id"] == d.get("haus"):
            return h
    raise Abgelehnt(404, "Dieses Haus gibt es nicht mehr.")


def freier_name(name, haeuser):
    """Hängt bei gleichem Namen eine Nummer an."""
    belegt, neu, n = {h["name"] for h in haeuser}, name, 2
    while neu in belegt:
        neu, n = f"{name[:35]} ({n})", n + 1
    return neu


def schreiben(inhalt, datei=None, rechte=0o644):
    """Schreibt erst eine neue Datei und tauscht sie dann aus, damit nie eine halbe Datei bleibt."""
    datei = datei or (DEMO_DATEI if im_demo() else DATEI)
    neu = datei.with_suffix(".neu")
    with open(os.open(neu, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, rechte), "w", encoding="utf-8") as f:
        json.dump(inhalt, f, ensure_ascii=False, separators=(",", ":"))
        f.flush()
        os.fsync(f.fileno())
    beharrlich(lambda: os.replace(neu, datei))


def ausfuhr(haus=None):
    haeuser = lesen()["haeuser"]
    if haus:
        haeuser = [haus_finden(haeuser, {"haus": haus})]
    return {"format": "nebenkosten", "formatversion": 2, "app": VERSION,
            "erstellt": datetime.now().isoformat(timespec="seconds"), "haeuser": haeuser}


def sichern(name=None):
    """Hebt vor der ersten Änderung eines Tages und vor jedem Löschen oder Import den alten Stand auf, je 30 bleiben."""
    if im_demo():
        return
    SICHERUNGEN.mkdir(exist_ok=True)
    ziel = SICHERUNGEN / (f"{name}-{datetime.now():%Y-%m-%d-%H%M%S-%f}.json" if name else f"nebenkosten-{date.today()}.json")
    if name or not ziel.exists():
        schreiben(ausfuhr(), ziel)
    for alt in sorted(SICHERUNGEN.glob(f"{name or 'nebenkosten'}-*.json"))[:-30]:
        alt.unlink()


def backup_dateien():
    """Alle Backups, das älteste zuerst."""
    return sorted(d for d in BACKUPS.glob("backup-*.json") if re.fullmatch(r"backup-[0-9-]+", d.stem))


def backup_haeuser(datei):
    """Die Häuser aus einem Backup oder None, wenn es nicht lesbar ist."""
    try:
        roh = lesen(datei)
        haeuser = import_pruefen(roh)
        for h, alt in zip(haeuser, roh["haeuser"]):
            if isinstance(alt.get("id"), str) and re.fullmatch(r"h[0-9a-f]{1,20}", alt["id"]):
                h["id"] = alt["id"]
        return haeuser
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return None


def backup_machen():
    """Legt ein Backup an, wenn sich seit dem letzten etwas geändert hat. Nur mit Sperre aufrufen."""
    jetzt = lesen(DATEI)["haeuser"]
    vorhanden = backup_dateien()
    if not jetzt or (vorhanden and backup_haeuser(vorhanden[-1]) == jetzt):
        return False
    BACKUPS.mkdir(exist_ok=True)
    name = f"backup-{datetime.now():%Y-%m-%d-%H%M%S-%f}"
    if vorhanden and name <= vorhanden[-1].stem:  # Die Uhr ging zwischendurch vor
        name = vorhanden[-1].stem + "-1"
    schreiben({"format": "nebenkosten", "formatversion": 2, "app": VERSION, "erstellt": datetime.now().isoformat(timespec="seconds"), "haeuser": jetzt}, BACKUPS / f"{name}.json")
    for alt in backup_dateien()[:-BACKUPS_BEHALTEN]:
        alt.unlink()
    return True


backup_wecken = threading.Event()
backup_pause = None  # Tag, an dem jemand ein Backup gelöscht hat. Sonst wäre es gleich wieder da


def backup_an():
    """Automatische Backups sind an, solange sie niemand ausschaltet."""
    try:
        return lesen(BACKUP_SCHALTER).get("an") is not False
    except (OSError, ValueError, AttributeError):
        return True


def backup_schalten(d):
    """Schaltet automatische Backups und Kopien. Vorhandene Backups und Sichern von Hand bleiben."""
    if not isinstance(d, dict) or type(d.get("an")) is not bool:
        raise ValueError("Ungültige Eingabe")
    with sperre:
        schreiben({"an": d["an"]}, BACKUP_SCHALTER)
    backup_wecken.set()
    return backup_liste()


def backup_automatisch():
    """Läuft im Hintergrund: höchstens ein automatisches Backup am Tag."""
    while True:
        try:
            with sperre:
                vorhanden = backup_dateien()
                if backup_an() and backup_pause != date.today() and (not vorhanden or not vorhanden[-1].stem.startswith(f"backup-{date.today()}")):
                    backup_machen()
            freigabe_umstellen()
            if backup_an() and freigabe_faellig() and freigabe_sperre.acquire(blocking=False):
                try:
                    freigabe_kopieren(lesen(FREIGABE))
                finally:
                    freigabe_sperre.release()
        except Exception as e:  # darf nie dauerhaft ausfallen
            print("Backup:", repr(e), file=sys.stderr, flush=True)
        backup_wecken.wait(BACKUP_PRUEFUNG)
        backup_wecken.clear()


def backup_liste():
    with sperre:
        return {"an": backup_an(), "behalten": BACKUPS_BEHALTEN, "backups": [{"name": d.stem, "zeit": int(d.stat().st_mtime), "haeuser": backup_haeuser(d)} for d in reversed(backup_dateien())]}


def backup_finden(name):
    for d in backup_dateien():
        if d.stem == name:
            return d
    raise Abgelehnt(404, "Dieses Backup gibt es nicht mehr.")


def backup_jetzt():
    with sperre:
        neu = backup_machen()
    backup_wecken.set()  # Kopie auf die Freigabe gleich hinterher
    return {**backup_liste(), "neu": neu}


def backup_zurueck(d):
    """Ersetzt alle Häuser durch ein Backup. Der jetzige Stand wird vorher selbst zum Backup."""
    name = text(d, "name")
    with sperre:
        haeuser = backup_haeuser(backup_finden(name))
        if not haeuser:
            raise Abgelehnt(400, "Dieses Backup ist nicht lesbar.")
        backup_machen()
        schreiben({"haeuser": haeuser})
    backup_wecken.set()
    return {"ok": True}


def backup_loeschen(d):
    """Löscht ein Backup im Container. Eine Kopie auf der Freigabe bleibt."""
    global backup_pause
    name = text(d, "name")
    with sperre:
        backup_finden(name).unlink()
        backup_pause = date.today()
    return backup_liste()


# ---- Gespeicherte Passwörter verschlüsseln ----
# Zum Kopieren braucht zaehlwerk das Passwort im Klartext, ein Prüfwert wie bei der Anmeldung reicht nicht.
# Der Schlüssel hängt auch an diesem Container: Der Datenordner allein genügt nicht zum Entschlüsseln.
SCHLUESSEL = ORDNER / "schluessel"


def geheim_schluessel(anlegen=False):
    if anlegen and not SCHLUESSEL.exists():
        schreiben(secrets.token_hex(32), SCHLUESSEL, 0o600)
    try:
        rechner = Path("/etc/machine-id").read_bytes().strip()
    except OSError:
        rechner = b""
    haupt = bytes.fromhex(lesen(SCHLUESSEL))
    return [hmac.digest(haupt, zweck + rechner, "sha256") for zweck in (b"verschluesseln:", b"pruefen:")]


def geheim_strom(schluessel, einmal, daten):
    """HMAC-SHA256 im Zählermodus, ver- und entschlüsselt."""
    strom = b"".join(hmac.digest(schluessel, einmal + n.to_bytes(4, "big"), "sha256") for n in range(len(daten) // 32 + 1))
    return bytes(a ^ b for a, b in zip(daten, strom))


def verschluesseln(klartext):
    k, pruef = geheim_schluessel(True)
    einmal = secrets.token_bytes(16)
    klar = klartext.encode()
    daten = einmal + geheim_strom(k, einmal, len(klar).to_bytes(2, "big") + klar.ljust(128, b"\0"))
    return (daten + hmac.digest(pruef, daten, "sha256")).hex()


def entschluesseln(geheim):
    """Der Klartext oder None, wenn der Schlüssel nicht passt."""
    try:
        k, pruef = geheim_schluessel()
        roh = bytes.fromhex(geheim)
        daten, siegel = roh[:-32], roh[-32:]
        if not hmac.compare_digest(hmac.digest(pruef, daten, "sha256"), siegel):
            return None
        klar = geheim_strom(k, daten[:16], daten[16:])
        return klar[2:2 + int.from_bytes(klar[:2], "big")].decode()
    except (OSError, ValueError, TypeError):
        return None


# ---- Kopie der Backups auf eine SMB-Freigabe ----
FREIGABE = ORDNER / "freigabe.json"  # {"pfad", "benutzer", "geheim", "kennung", "letzte"}
freigabe_sperre = threading.Lock()


def freigabe_lesen():
    try:
        z = lesen(FREIGABE)
        return z if isinstance(z, dict) and z.get("pfad") else None
    except (OSError, ValueError):
        return None


def freigabe_umstellen():
    """Version 2.9.0 hat das Passwort im Klartext gespeichert."""
    with freigabe_sperre:
        z = freigabe_lesen()
        if z and "passwort" in z:
            z["geheim"] = verschluesseln(z.pop("passwort"))
            schreiben(z, FREIGABE, 0o600)


def freigabe_faellig():
    """Nach einem Fehler später noch einmal. Bei falschem Passwort selten, damit das NAS den Zugang nicht sperrt."""
    z = freigabe_lesen()
    if not z:
        return False
    letzte, vorhanden = z["letzte"], backup_dateien()
    if letzte["ok"]:
        return bool(vorhanden) and vorhanden[-1].stem != letzte["name"]
    return not 0 <= time.time() - letzte["zeit"] < (86400 if letzte.get("art") == "anmeldung" else 3600)


def freigabe_auftrag(z, **mehr):
    """Führt einen Auftrag auf der Freigabe in einem eigenen Prozess aus."""
    passwort = entschluesseln(z["geheim"])
    auftrag = {**{k: z[k] for k in ("pfad", "benutzer", "kennung")}, "passwort": passwort, "port": SMB_PORT, **mehr}
    try:
        if passwort is None:
            raise LookupError
        p = subprocess.run([sys.executable, "-B", str(HIER / "freigabe.py")], input=json.dumps(auftrag).encode(), stdout=subprocess.PIPE, timeout=120)
        return json.loads(p.stdout)
    except LookupError:
        return {"ok": False, "fehler": "Das gespeicherte Passwort passt nicht zu diesem Container. Bitte unter „Ändern“ neu eingeben.", "art": "anmeldung"}
    except subprocess.TimeoutExpired:
        return {"ok": False, "fehler": "Die Freigabe antwortet zu langsam.", "art": "verbindung"}
    except ValueError:
        return {"ok": False, "fehler": "Die Arbeit auf der Freigabe ist fehlgeschlagen.", "art": "zugriff"}


def freigabe_name(datei, z):
    return f"zaehlwerk-backup-{z['kennung']}-{datei.stem.removeprefix('backup-')}.json"


def freigabe_kopieren(z, probe=False):
    """Kopiert die Backups und merkt sich das Ergebnis. Nur mit freigabe_sperre aufrufen."""
    dateien = backup_dateien()
    # Was jemand auf der Freigabe gelöscht hat, kommt nicht von selbst wieder.
    z["geloescht"] = sorted(set(z.get("geloescht", [])) & {freigabe_name(d, z) for d in dateien})
    ergebnis = freigabe_auftrag(z, probe=probe, behalten=BACKUPS_BEHALTEN, dateien=[str(d) for d in dateien if freigabe_name(d, z) not in z["geloescht"]])
    ergebnis.pop("da", None)
    vorher = z.get("letzte") or {}
    z["letzte"] = {**ergebnis, "zeit": int(time.time()), "name": dateien[-1].stem if dateien else None}
    z["erfolg"] = z["letzte"]["zeit"] if ergebnis["ok"] and dateien else z.get("erfolg")
    if not ergebnis["ok"] and ergebnis != {k: vorher.get(k) for k in ergebnis}:
        print("Freigabe:", ergebnis["fehler"], file=sys.stderr, flush=True)
    if not probe or ergebnis["ok"]:
        schreiben(z, FREIGABE, 0o600)
    return ergebnis


def freigabe_info():
    """Alles außer dem Passwort."""
    z = freigabe_lesen()
    if not z:
        return {"an": False}
    return {"an": True, "pfad": z["pfad"], "benutzer": z["benutzer"], "erfolg": z.get("erfolg"), "fehler": z["letzte"].get("fehler"), "versuch": z["letzte"]["zeit"]}


def freigabe_liste(loeschen=None):
    """Die eigenen Backups auf der Freigabe, das neueste zuerst. Löscht auf Wunsch vorher eins."""
    z = freigabe_lesen()
    if not z:
        raise Abgelehnt(404, "Es ist keine Freigabe eingerichtet.")
    e = freigabe_auftrag(z, modus="loeschen", name=loeschen) if loeschen else freigabe_auftrag(z, modus="liste")
    if not e["ok"]:
        raise Abgelehnt(502, e["fehler"])
    if loeschen:
        z["geloescht"] = sorted({*z.get("geloescht", []), loeschen})
        schreiben(z, FREIGABE, 0o600)
    liste = []
    for name in reversed(e["da"]):
        try:
            zeit = int(datetime.strptime("-".join(name.removesuffix(".json").split("-")[3:7]), "%Y-%m-%d-%H%M%S").timestamp())
        except ValueError:
            zeit = None
        liste.append({"name": name, "zeit": zeit})
    return {"backups": liste}


def freigabe_arbeit(aufgabe):
    if not freigabe_sperre.acquire(timeout=20):
        raise Abgelehnt(409, "Gerade wird schon kopiert. Bitte gleich noch einmal versuchen.")
    try:
        return aufgabe()
    finally:
        freigabe_sperre.release()


def freigabe_setzen(d):
    """Speichert den Zugang erst, wenn eine Probe auf der Freigabe geklappt hat."""
    pfad, benutzer = text(d, "pfad").strip(), text(d, "benutzer").strip()
    server = freigabe.ziel_lesen(pfad)[0]
    if not benutzer or not benutzer.isprintable():
        raise ValueError("Bitte einen Benutzer für die Freigabe angeben")
    alt = freigabe_lesen()
    passwort = d.get("passwort")
    if passwort is None:  # unverändert, aber nie an einen anderen Server schicken
        if not alt or alt["benutzer"] != benutzer or freigabe.ziel_lesen(alt["pfad"])[0] != server:
            raise ValueError("Bitte das Passwort für die Freigabe eingeben")
        geheim = alt["geheim"]
    else:
        if len(text(d, "passwort").encode()) > 128:
            raise ValueError("Das Passwort für die Freigabe ist zu lang")
        geheim = verschluesseln(d["passwort"])
    neu = {"pfad": pfad, "benutzer": benutzer, "geheim": geheim, "kennung": alt["kennung"] if alt else secrets.token_hex(3),
           "geloescht": alt.get("geloescht", []) if alt and alt["pfad"] == pfad else []}
    ergebnis = freigabe_kopieren(neu, probe=True)
    if not ergebnis["ok"]:
        raise Abgelehnt(400, ergebnis["fehler"])
    return freigabe_info()


def freigabe_jetzt():
    z = freigabe_lesen()
    if not z:
        raise Abgelehnt(404, "Es ist keine Freigabe eingerichtet.")
    z["geloescht"] = []  # ausdrücklich gewünscht, also alles
    freigabe_kopieren(z)
    return freigabe_info()


def freigabe_entfernen():
    FREIGABE.unlink(missing_ok=True)
    return freigabe_info()


def speicherplatz():
    try:
        p = shutil.disk_usage(ORDNER)
        return {"frei": p.free, "gesamt": p.total}
    except OSError:
        return None


def setzen(d):
    if not isinstance(d, dict) or type(d.get("jahr")) is not int or type(d.get("monat")) is not int:
        raise ValueError("Jahr oder Monat fehlt")
    jahr, monat = str(d["jahr"]), f"m{d['monat']:02d}"
    if not 2000 <= d["jahr"] <= 2199 or not 1 <= d["monat"] <= 12:
        raise ValueError("Ungültiger Monat")
    with sperre:
        alles = lesen()
        haus = haus_finden(alles["haeuser"], d)
        werte = werte_pruefen(d.get("werte"), haus["zaehler"])
        doc = {k: v for k, v in haus["jahre"].get(jahr, {"year": d["jahr"]}).items() if k != monat}
        if werte:
            doc[monat] = werte
        haus["jahre"][jahr] = doc
        if len(doc) == 1:
            del haus["jahre"][jahr]
        sichern()
        schreiben(alles)
    return {"ok": True}


def haus_neu(d):
    d = d if isinstance(d, dict) else {}
    haus = {"id": neue_id(), "name": name_pruefen(d.get("name"), "Das Haus"), "zaehler": zaehler_pruefen(d.get("zaehler")), "jahre": {}}
    with sperre:
        alles = lesen()
        if len(alles["haeuser"]) >= MAX_HAEUSER:
            raise ValueError(f"Mehr als {MAX_HAEUSER} Häuser sind nicht möglich")
        haus["name"] = freier_name(haus["name"], alles["haeuser"])
        alles["haeuser"].append(haus)
        schreiben(alles)
    return haus


def haus_aendern(d):
    """Ändert Name oder Zähler. Werte entfernter Zähler werden gelöscht, vorher wird gesichert."""
    with sperre:
        alles = lesen()
        haus = haus_finden(alles["haeuser"], d)
        if "name" in d:
            haus["name"] = freier_name(name_pruefen(d["name"], "Das Haus"), [h for h in alles["haeuser"] if h is not haus])
        if "zaehler" in d:
            neu = zaehler_pruefen(d["zaehler"])
            benutzt = {k for doc in haus["jahre"].values() for m, w in doc.items() if m != "year" for k in w if k != "x"}
            vorher, nachher = {z["id"]: z for z in haus["zaehler"]}, {z["id"]: z for z in neu if z["art"] != "summe"}
            for k in benutzt & set(nachher):
                if (vorher[k]["art"], vorher[k]["einheit"]) != (nachher[k]["art"], nachher[k]["einheit"]):
                    raise ValueError(f"Bei „{nachher[k]['name']}“ gibt es schon Werte, Einheit und Erfassung bleiben deshalb fest")
            weg = benutzt - set(nachher)
            if weg:
                sichern("vor-loeschen")
                for jahr, doc in list(haus["jahre"].items()):
                    for m in [m for m in doc if m != "year"]:
                        doc[m] = {k: v for k, v in doc[m].items() if k not in weg}
                        if "x" in doc[m]:
                            doc[m]["x"] = {k: v for k, v in doc[m]["x"].items() if k not in weg}
                            if not doc[m]["x"]:
                                del doc[m]["x"]
                        if not doc[m]:
                            del doc[m]
                    if len(doc) == 1:
                        del haus["jahre"][jahr]
            haus["zaehler"] = neu
        schreiben(alles)
    return haus


def zaehler_angaben(d):
    """Ändert nur Zählernummer und Lieferant eines Zählers."""
    with sperre:
        alles = lesen()
        haus = haus_finden(alles["haeuser"], d)
        z = next((z for z in haus["zaehler"] if z["id"] == d.get("zaehler") and z["art"] != "summe"), None)
        if not z:
            raise Abgelehnt(404, "Diesen Zähler gibt es nicht mehr.")
        for feld, was in ANGABEN:
            if feld in d:
                z.pop(feld, None)
                if angabe := angabe_pruefen(d[feld], was):
                    z[feld] = angabe
        schreiben(alles)
    return z


def haus_loeschen(d):
    with sperre:
        alles = lesen()
        haus = haus_finden(alles["haeuser"], d)
        if im_demo() and len(alles["haeuser"]) == 1:
            raise Abgelehnt(409, "In der Demo bleibt mindestens ein Haus.")
        sichern("vor-loeschen")
        alles["haeuser"].remove(haus)
        schreiben(alles)
    return {"ok": True}


def demo_neu():
    """Jede Demo beginnt mit den ursprünglichen Zahlen."""
    with sperre:
        DEMO_DATEI.unlink(missing_ok=True)
    return {"ok": True}


def einspielen(d):
    """Hängt die Häuser einer Datei an oder ersetzt damit alle vorhandenen."""
    if not isinstance(d, dict) or d.get("modus") not in ("dazu", "ersetzen"):
        raise ValueError("Ungültige Eingabe")
    neu = import_pruefen(d.get("datei"), d.get("name"))
    with sperre:
        alles = lesen()
        if alles["haeuser"]:
            sichern("vor-import")
        haeuser = [] if d["modus"] == "ersetzen" else alles["haeuser"]
        if len(haeuser) + len(neu) > MAX_HAEUSER:
            raise ValueError(f"Mehr als {MAX_HAEUSER} Häuser sind nicht möglich")
        for h in neu:
            h["name"] = freier_name(h["name"], haeuser)
            haeuser.append(h)
        schreiben({"haeuser": haeuser})
    return {"haeuser": haeuser, "neu": neu[0]["id"]}


def uebernehmen():
    """Legt beim ersten Start die Datei an, mit den Daten aus Version 1.x, falls vorhanden."""
    haeuser = []
    if ALTE_DATEI.exists():
        namen = lesen(ALTE_NAMEN).get("namen", {}) if ALTE_NAMEN.exists() else {}
        haeuser = [altes_haus(lesen(ALTE_DATEI), namen, "Mein Haus")]
    schreiben({"haeuser": haeuser})


# ---- Lieferantenliste ----
LIEFERANTEN = ORDNER / "lieferanten.json"  # aktualisierte Liste, sonst gilt die mitgelieferte
liste_sperre = threading.Lock()


def lieferanten():
    """Die neuere von mitgelieferter und aktualisierter Liste."""
    mit = lesen(HIER / "lieferanten.json")
    try:
        neu = lesen(LIEFERANTEN)
        if neu["stand"] > mit["stand"] and isinstance(neu["liste"], list):
            return neu
    except (OSError, ValueError, LookupError, TypeError):
        pass
    return mit


def liste_info(aktualisiert=False):
    d = lieferanten()
    return {"stand": d["stand"], "anzahl": len(d["liste"]), "neu": aktualisiert}


def lieferanten_holen():
    """Lädt die amtliche Liste in einem eigenen Prozess. Bei jeder Störung bleibt die alte."""
    if not liste_sperre.acquire(blocking=False):
        raise Abgelehnt(409, "Die Liste wird gerade schon aktualisiert.")
    ziel = LIEFERANTEN.with_suffix(".laden")
    try:
        try:
            code = subprocess.run([sys.executable, "-B", str(HIER / "lieferliste.py"), str(ziel)], timeout=90).returncode
        except subprocess.TimeoutExpired:
            code = 3
        if code == 3:
            raise Abgelehnt(502, "Die Bundesnetzagentur ist nicht erreichbar. Besteht eine Internetverbindung? Die bisherige Liste bleibt.")
        if code:
            raise Abgelehnt(502, "Die neue Liste ist nicht lesbar, vermutlich wurde ihr Aufbau geändert. Die bisherige Liste bleibt.")
        if lesen(ziel)["stand"] <= lieferanten()["stand"]:
            return liste_info()
        os.replace(ziel, LIEFERANTEN)
        return liste_info(True)
    finally:
        ziel.unlink(missing_ok=True)
        liste_sperre.release()


# ---- HTTPS mit selbst ausgestelltem Zertifikat ----
SSL_ZUSTAND = ORDNER / "https.json"  # {"an", "bestaetigt", "namen"}
ZERTIFIKAT = ORDNER / "https.pem"  # Schlüssel und Zertifikat
ssl_sperre = threading.Lock()
ssl_server = None


class Server(ThreadingHTTPServer):
    allow_reuse_address = not WINDOWS  # dort könnten sonst zwei Programme denselben Port benutzen


class SicherServer(Server):
    sicher = True

    def handle_error(self, request, client_address):
        # Abgelehnte Zertifikate und abgebrochene Verbindungen sind hier normal.
        if not isinstance(sys.exc_info()[1], OSError):
            super().handle_error(request, client_address)


def ssl_zustand():
    try:
        z = lesen(SSL_ZUSTAND)
        return z if isinstance(z, dict) else {}
    except (OSError, ValueError):
        return {}


def zertifikat_ausstellen(namen):
    """Stellt mit openssl ein Zertifikat für diese Namen und Adressen aus, gültig für zehn Jahre."""
    eintraege = ",".join(("IP:" if re.fullmatch(r"[0-9.]+", n) else "DNS:") + n for n in namen)
    vorgaben = f"""[req]
distinguished_name=dn
x509_extensions=v3
prompt=no
[dn]
CN=zaehlwerk
[v3]
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature
extendedKeyUsage=serverAuth
subjectKeyIdentifier=hash
subjectAltName={eintraege}
"""
    schluessel, zert, beide = (ORDNER / f"https.{e}" for e in ("key.neu", "crt.neu", "pem.neu"))
    try:
        p = subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes", "-sha256", "-days", "3650",
                            "-config", "/dev/stdin", "-keyout", str(schluessel), "-out", str(zert)], input=vorgaben, text=True, capture_output=True, timeout=30)
        if p.returncode:
            print("openssl:", p.stderr, file=sys.stderr, flush=True)
            raise Abgelehnt(500, "Das Zertifikat konnte nicht ausgestellt werden.")
        with open(os.open(beide, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            f.write(schluessel.read_text() + zert.read_text())
        os.replace(beide, ZERTIFIKAT)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        raise Abgelehnt(500, "Im Container fehlt openssl, deshalb geht HTTPS hier nicht.") from None
    finally:
        for d in (schluessel, zert, beide):
            d.unlink(missing_ok=True)


def zertifikat_lesen():
    return re.search(r"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----\n", ZERTIFIKAT.read_text(), re.S)[0]


def zertifikat_brauchbar():
    try:
        ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(ZERTIFIKAT)
        return True
    except OSError:
        return False


def ssl_starten():
    global ssl_server
    if ssl_server:
        return
    regeln = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    regeln.load_cert_chain(ZERTIFIKAT)
    s = SicherServer(("", SSL_PORT), Anfrage)
    # Der Verbindungsaufbau läuft erst im Thread der Anfrage, damit niemand alle anderen aufhält.
    s.socket = regeln.wrap_socket(s.socket, server_side=True, do_handshake_on_connect=False)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    ssl_server = s


def ssl_beenden():
    global ssl_server
    if ssl_server:
        ssl_server.shutdown()
        ssl_server.server_close()
        ssl_server = None


def ssl_info(anfrage):
    z, name = ssl_zustand(), anfrage.rechnername() or "localhost"
    an = bool(z.get("an") and ssl_server)
    info = {"an": an, "bestaetigt": an and bool(z.get("bestaetigt")), "sicher": anfrage.sicher(),
            "https": f"https://{name}" + (f":{SSL_PORT}" if SSL_PORT != 443 else "") + "/", "http": f"http://{name}" + (f":{PORT}" if PORT != 80 else "") + "/"}
    if an:
        pem = zertifikat_lesen()
        abdruck = hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest().upper()
        info.update(zertifikat=pem, namen=z.get("namen", []), abdruck=":".join(abdruck[i:i + 2] for i in range(0, 64, 2)))
    return info


def ssl_schalten(anfrage, d):
    if not isinstance(d, dict) or type(d.get("an")) is not bool:
        raise ValueError("Ungültige Eingabe")
    with ssl_sperre:
        z = ssl_zustand()
        if d["an"]:
            if not (z.get("an") and ssl_server):
                namen = list(dict.fromkeys(n for n in (anfrage.rechnername(), anfrage.connection.getsockname()[0], socket.gethostname(), "localhost")
                                           if n and re.fullmatch(r"[A-Za-z0-9.-]{1,253}", n)))
                # Dasselbe Zertifikat weiter benutzen, solange es zur Adresse passt. Sonst warnt der Browser erneut.
                if not zertifikat_brauchbar() or not set(namen) <= set(z.get("namen", [])):
                    ssl_beenden()
                    zertifikat_ausstellen(namen)
                    z["namen"] = namen
                try:
                    ssl_starten()
                except OSError as e:
                    print("HTTPS:", repr(e), file=sys.stderr, flush=True)
                    raise Abgelehnt(500, f"HTTPS konnte nicht starten. Vielleicht ist Port {SSL_PORT} belegt.") from None
                schreiben({"an": True, "bestaetigt": False, "namen": z["namen"]}, SSL_ZUSTAND)
            return ssl_info(anfrage)
        schreiben({**z, "an": False, "bestaetigt": False}, SSL_ZUSTAND)
        info = {**ssl_info(anfrage), "an": False, "bestaetigt": False}

        def spaeter():  # erst noch antworten
            with ssl_sperre:
                if not ssl_zustand().get("an"):
                    ssl_beenden()

        threading.Timer(1.5, spaeter).start()
        return info


def ssl_bestaetigen():
    """Die erste angemeldete Anfrage über HTTPS zeigt, dass es klappt. Ab dann leitet HTTP dorthin um."""
    z = ssl_zustand()
    if z.get("an") and not z.get("bestaetigt"):
        with ssl_sperre:
            z = ssl_zustand()
            if z.get("an"):
                schreiben({**z, "bestaetigt": True}, SSL_ZUSTAND)


# ---- Update ----
def update_pruefen(roh):
    """Liest eine Update-Datei vollständig und gibt Version und Dateien zurück."""
    falsch = "Das ist keine Update-Datei für zaehlwerk"
    try:
        with zipfile.ZipFile(io.BytesIO(roh)) as z:
            infos = z.infolist()
            if len(infos) > 100 or sum(i.file_size for i in infos) > 30_000_000:
                raise ValueError(falsch)
            namen = [i.filename for i in infos]
            if len(set(namen)) != len(namen) or not all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,60}", n) for n in namen):
                raise ValueError(falsch)
            dateien = {n: z.read(n) for n in namen}
        info = json.loads(dateien.pop("update.json"))
        if info["format"] != "nebenkosten-update":
            raise ValueError(falsch)
        if info["formatversion"] != 1:
            raise Abgelehnt(400, "Dieses Update braucht eine neue LXC-Vorlage.")
        version, summen = info["version"], info["dateien"]
        if not re.fullmatch(r"[0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,4}", version):
            raise ValueError(falsch)
    except (zipfile.BadZipFile, KeyError, TypeError, AttributeError, ValueError, NotImplementedError, RuntimeError, EOFError, zlib.error):
        raise ValueError(falsch) from None
    if summen != {n: hashlib.sha256(b).hexdigest() for n, b in dateien.items()}:
        raise ValueError("Die Update-Datei ist beschädigt. Bitte noch einmal herunterladen.")
    try:
        if json.loads(dateien["aenderungen.json"])[0]["version"] != version or not {"index.html", "server.py"} <= set(dateien):
            raise ValueError
        compile(dateien["server.py"], "server.py", "exec")
    except (ValueError, LookupError, TypeError, SyntaxError):
        raise ValueError("Die Update-Datei ist unvollständig.") from None
    return version, dateien


nummer = updatesuche.nummer


def update_zulassen(roh):
    """Prüft eine Update-Datei und ob sie zur laufenden Version passt."""
    if not os.environ.get("UPDATE_MOEGLICH"):
        raise Abgelehnt(400, "Updates per Datei gibt es nur im LXC-Container.")
    version, dateien = update_pruefen(roh)
    if version == VERSION:
        raise Abgelehnt(400, f"Version {version} läuft schon.")
    if nummer(version) < nummer(VERSION):
        raise Abgelehnt(400, f"Version {version} ist älter als die laufende Version {VERSION}.")
    return version, dateien


def update_ansehen(roh):
    """Sagt vor dem Einspielen, was neu ist, auch aus übersprungenen Versionen. Ändert nichts."""
    version, dateien = update_zulassen(roh)
    neu = []
    for a in json.loads(dateien["aenderungen.json"]):
        try:
            if nummer(a["version"]) > nummer(VERSION):
                neu.append({"version": a["version"], "datum": str(a["datum"]), "punkte": [str(p) for p in a["punkte"]]})
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return {"version": version, "jetzt": VERSION, "aenderungen": neu}


def update_einspielen(roh):
    """Legt die neue Version neben die alte. start.py schaltet um und bei Fehlern wieder zurück."""
    version, dateien = update_zulassen(roh)
    # Die Sperre bleibt bis zum Neustart, damit nach der Datensicherung nichts mehr gespeichert wird.
    if not sperre.acquire(timeout=10):
        raise Abgelehnt(503, "Gerade wird gespeichert. Bitte noch einmal versuchen.")
    try:
        sichern("vor-update")
        for o in (PROGRAMM / "vor-update", PROGRAMM / f"{version}.neu", PROGRAMM / version):
            shutil.rmtree(o, ignore_errors=True)
        (PROGRAMM / "vor-update").mkdir(parents=True)
        for d in (DATEI, KONTO):
            shutil.copy(d, PROGRAMM / "vor-update" / d.name)
        neu = PROGRAMM / f"{version}.neu"
        neu.mkdir()
        for name, inhalt in dateien.items():
            with open(neu / name, "wb") as f:
                f.write(inhalt)
                f.flush()
                os.fsync(f.fileno())
        os.replace(neu, PROGRAMM / version)
        schreiben({"version": version, "vorher": HIER.name if HIER.parent == PROGRAMM else None, "bestaetigt": False}, PROGRAMM / "zustand.json")
    except BaseException:
        sperre.release()
        raise
    threading.Timer(1, neu_starten).start()
    return {"version": version}


# ---- Neue Versionen auf GitHub ----
such_sperre = threading.Lock()
geladen = {}  # zuletzt geladene Update-Datei: {"version", "roh"}


def suche_lesen():
    try:
        z = lesen(UPDATE_SUCHE)
        return z if isinstance(z, dict) else {}
    except (OSError, ValueError):
        return {}


def suche_info():
    """"neu" ist die gefundene Version, solange sie neuer als die laufende ist."""
    z = suche_lesen()
    v = z.get("version")
    return {"an": z.get("an") is not False, "zeit": z.get("zeit"), "neu": v if v and nummer(v) > nummer(VERSION) else None}


def suche_merken(**mehr):
    with sperre:
        schreiben({**suche_lesen(), **mehr}, UPDATE_SUCHE)


def suche_schalten(d):
    if not isinstance(d, dict) or type(d.get("an")) is not bool:
        raise ValueError("Ungültige Eingabe")
    suche_merken(an=d["an"])
    return suche_info()


def suchen():
    """Fragt GitHub. Bei einer Störung bleibt das letzte Ergebnis."""
    if not os.environ.get("UPDATE_MOEGLICH"):
        raise Abgelehnt(400, "Updates gibt es nur im LXC-Container.")
    with such_sperre:
        try:
            fund = updatesuche.neueste()
        except (OSError, http.client.HTTPException):
            raise Abgelehnt(502, "GitHub ist nicht erreichbar. Besteht eine Internetverbindung?") from None
        except (ValueError, LookupError, TypeError, AttributeError):
            raise Abgelehnt(502, "Die Antwort von GitHub ist nicht lesbar. Bitte später noch einmal versuchen.") from None
        suche_merken(zeit=int(time.time()), **(fund or {"version": None, "adresse": None, "summe": None}))
    return suche_info()


def suche_laden():
    """Lädt die gefundene Version und zeigt, was neu ist. Eingespielt wird noch nichts."""
    with such_sperre:
        z, v = suche_lesen(), suche_info()["neu"]
        if not v:
            raise Abgelehnt(404, "Es gibt keine neuere Version.")
        if geladen.get("summe") != z["summe"]:
            try:
                roh = updatesuche.holen(z)
            except (OSError, http.client.HTTPException):
                raise Abgelehnt(502, "Das Update konnte nicht geladen werden. Bitte später noch einmal versuchen.") from None
            except ValueError:
                raise Abgelehnt(502, "Das Update ist unvollständig oder verändert und wird nicht eingespielt. Bitte noch einmal suchen.") from None
            geladen.update(roh=roh, summe=z["summe"], version=v)
        info = update_ansehen(geladen["roh"])
        if info["version"] != v:
            raise Abgelehnt(502, "Das Update passt nicht zur angekündigten Version.")
        return info


def suche_einspielen(d):
    """Spielt genau die Version ein, deren Neuerungen vorher angezeigt wurden."""
    with such_sperre:
        if not geladen or not isinstance(d, dict) or d.get("version") != geladen["version"]:
            raise Abgelehnt(409, "Bitte zuerst noch einmal nach Updates suchen.")
        return update_einspielen(geladen["roh"])


def suche_automatisch():
    """Läuft im Hintergrund und sucht einmal am Tag. Ohne Internet still, der nächste Versuch kommt später."""
    while True:
        time.sleep(min(60, UPDATE_ABSTAND))
        try:
            z = suche_lesen()
            if z.get("an") is not False and not 0 <= time.time() - (z.get("zeit") or 0) < UPDATE_ABSTAND:
                suchen()
                continue
        except Abgelehnt:
            time.sleep(min(3600, UPDATE_ABSTAND))
        except Exception as e:  # darf nie dauerhaft ausfallen
            print("Updatesuche:", repr(e), file=sys.stderr, flush=True)
            time.sleep(min(3600, UPDATE_ABSTAND))


# ---- Anmeldung ----
class Abgelehnt(Exception):
    def __init__(self, status, fehler, code=None):
        super().__init__(fehler)
        self.status, self.inhalt = status, {"fehler": fehler, "code": code}


def pruefwert(passwort, salz):
    return hashlib.scrypt(passwort.encode(), salt=bytes.fromhex(salz), n=2**14, r=8, p=1).hex()


def kennung(token):
    return hashlib.sha256(token.encode()).hexdigest()


def konto_anlegen(passwort=STARTPASSWORT, wechsel=True):
    salz = secrets.token_hex(16)
    return {"benutzer": BENUTZER, "salz": salz, "pruefwert": pruefwert(passwort, salz), "wechsel": wechsel, "anmeldungen": {}}


def anmeldung_neu(konto):
    """Trägt eine neue Anmeldung ein. Gespeichert wird nur ihr Hash."""
    token, jetzt = secrets.token_urlsafe(32), time.time()
    offen = {k: bis for k, bis in konto["anmeldungen"].items() if bis > jetzt}
    offen[kennung(token)] = int(jetzt + ANMELDUNG_TAGE * 86400)
    konto["anmeldungen"] = dict(sorted(offen.items(), key=lambda e: e[1])[-50:])
    schreiben(konto, KONTO, 0o600)
    return token


fehlversuche = {}  # Adresse: (Anzahl, gesperrt bis)


def passwort_pruefen(konto, passwort, adresse):
    """Nach fünf falschen Passwörtern ist die Adresse eine Minute gesperrt. Nur mit Sperre aufrufen."""
    jetzt = time.monotonic()
    for a in [a for a, (_, bis) in fehlversuche.items() if bis < jetzt - 600]:
        del fehlversuche[a]
    anzahl, bis = fehlversuche.get(adresse, (0, 0))
    if anzahl >= VERSUCHE:
        if jetzt < bis:
            raise Abgelehnt(429, "Zu viele Versuche. Bitte eine Minute warten.")
        anzahl = 0
    if hmac.compare_digest(pruefwert(passwort, konto["salz"]), konto["pruefwert"]):
        fehlversuche.pop(adresse, None)
        return True
    fehlversuche[adresse] = (anzahl + 1, jetzt + SPERRZEIT)
    return False


def text(d, feld):
    v = d.get(feld) if isinstance(d, dict) else None
    if not isinstance(v, str) or len(v) > 200:
        raise ValueError("Ungültige Eingabe")
    return v


def anmelden(d, adresse):
    benutzer, passwort = text(d, "benutzer"), text(d, "passwort")
    with sperre:
        konto = lesen(KONTO)
        richtig = passwort_pruefen(konto, passwort, adresse)
        if not richtig or benutzer.strip().lower() != konto["benutzer"]:
            raise Abgelehnt(401, "Benutzer oder Passwort ist falsch.", "falsch")
        return {"token": anmeldung_neu(konto), "wechsel": konto["wechsel"]}


def passwort_aendern(d, adresse):
    alt, neu = text(d, "alt"), text(d, "neu")
    with sperre:
        konto = lesen(KONTO)
        if not passwort_pruefen(konto, alt, adresse):
            raise Abgelehnt(400, "Das bisherige Passwort ist falsch.")
        if len(neu) < 8:
            raise Abgelehnt(400, "Das neue Passwort braucht mindestens 8 Zeichen.")
        if all(z.isalnum() or z.isspace() for z in neu):
            raise Abgelehnt(400, "Das neue Passwort braucht mindestens 1 Sonderzeichen, zum Beispiel ! ? - oder #.")
        if neu == alt:
            raise Abgelehnt(400, "Das neue Passwort muss sich vom bisherigen unterscheiden.")
        # Alle anderen Geräte werden dabei abgemeldet.
        return {"token": anmeldung_neu(konto_anlegen(neu, False))}


class Anfrage(BaseHTTPRequestHandler):
    server_version = "Zaehlwerk"
    sys_version = ""
    timeout = 30

    def antwort(self, status, inhalt, typ="application/json; charset=utf-8"):
        if not isinstance(inhalt, bytes):
            inhalt = json.dumps(inhalt, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(inhalt)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; form-action 'none'; base-uri 'none'")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(inhalt)

    def angemeldet(self, wechsel_erlaubt=False):
        art, _, token = self.headers.get("Authorization", "").partition(" ")
        konto = lesen(KONTO)
        if art != "Bearer" or konto["anmeldungen"].get(kennung(token), 0) < time.time():
            raise Abgelehnt(401, "Bitte anmelden.", "anmelden")
        if konto["wechsel"] and not wechsel_erlaubt:
            raise Abgelehnt(403, "Bitte zuerst das Passwort ändern.", "wechsel")
        return kennung(token)

    def sicher(self):
        return getattr(self.server, "sicher", False)

    def rechnername(self):
        """Name oder Adresse, unter der der Browser die Seite aufruft."""
        name = re.sub(r":[0-9]+$", "", self.headers.get("Host", ""))
        return name if re.fullmatch(r"[A-Za-z0-9.-]{1,253}", name) else None

    def umleiten(self, pfad):
        """Schickt unverschlüsselte Aufrufe zu HTTPS, sobald es dort nachweislich klappt."""
        # start.py prüft Updates im Container selbst über HTTP, deshalb bleibt 127.0.0.1 ausgenommen.
        if self.sicher() or not ssl_server or pfad == "/api/version" or self.client_address[0] == "127.0.0.1":
            return False
        z = ssl_zustand()
        if not (z.get("an") and z.get("bestaetigt")):
            return False
        if pfad.startswith("/api/") or self.command == "POST" or not self.rechnername():
            self.close_connection = True
            self.antwort(403, {"fehler": "Bitte die Seite über HTTPS öffnen.", "code": "https"})
        else:
            self.send_response(302)
            self.send_header("Location", ssl_info(self)["https"] + pfad.lstrip("/"))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", "0")
            self.end_headers()
        return True

    def daten(self):
        self.angemeldet()
        if self.sicher():
            ssl_bestaetigen()
        return {**lesen(), "version": VERSION, "aenderungen": AENDERUNGEN, "update": bool(os.environ.get("UPDATE_MOEGLICH")), "windows": WINDOWS,
                "update_neu": suche_info()["neu"] if os.environ.get("UPDATE_MOEGLICH") else None,
                "speicher": speicherplatz(), "backup_an": backup_an(), "freigabe_fehler": backup_an() and bool(freigabe_info().get("fehler"))}

    def eingabe(self, grenze=20000):
        # Nur JSON: So kann keine fremde Webseite über den Browser etwas abschicken.
        if self.headers.get_content_type() != "application/json":
            raise Abgelehnt(415, "Nur JSON")
        laenge = int(self.headers.get("Content-Length", 0))
        if laenge > grenze:
            raise Abgelehnt(413, "Die Datei ist zu groß")
        if laenge <= 0:
            raise ValueError("Leere Eingabe")
        try:
            return json.loads(self.rfile.read(laenge))
        except (ValueError, RecursionError):
            raise ValueError("Die Datei ist nicht lesbar") from None

    def update_datei(self, grenze=10_000_000):
        if self.headers.get_content_type() != "application/zip":
            raise Abgelehnt(415, "Nur ZIP")
        laenge = int(self.headers.get("Content-Length", 0))
        if laenge > grenze:
            raise Abgelehnt(413, "Die Datei ist zu groß")
        return self.rfile.read(max(laenge, 0))

    def ausfuehren(self, aufgabe):
        try:
            self.antwort(200, aufgabe())
        except Abgelehnt as e:
            self.antwort(e.status, e.inhalt)
        except (ValueError, UnicodeError) as e:
            self.antwort(400, {"fehler": str(e)})
        except (OSError, KeyError) as e:
            print("Fehler:", repr(e), file=sys.stderr, flush=True)
            self.antwort(500, {"fehler": "Speicher nicht lesbar oder beschreibbar"})

    def demo_erkennen(self, pfad):
        """Merkt sich den Demo-Modus für diese Anfrage. Export und Import gibt es dort nicht."""
        an = self.headers.get("X-Demo") == "1"
        lage.demo = an and pfad in DEMO_WEGE
        return an and (pfad in ("/api/export", "/api/import") or pfad.startswith("/api/backup"))

    def do_GET(self):
        pfad = self.path.split("?")[0]
        if self.umleiten(pfad):
            return
        if self.demo_erkennen(pfad):
            return self.antwort(409, {"fehler": "Export, Import und Backup gibt es in der Demo nicht."})
        if pfad in SEITEN:
            name, typ = SEITEN[pfad]
            return self.antwort(200, (HIER / name).read_bytes(), typ)
        if pfad == "/lieferanten.json":
            return self.ausfuehren(lieferanten)

        def ausfuhr_bitte():
            self.angemeldet()
            haus = re.fullmatch(r"/api/export\?haus=(h[0-9a-f]+)", self.path)
            return ausfuhr(haus and haus[1])

        aufgabe = {
            "/api/version": lambda: {"version": VERSION, "datum": AENDERUNGEN[0]["datum"], "lauf": LAUF},
            "/api/daten": self.daten,
            "/api/https": lambda: self.angemeldet() and ssl_info(self),
            "/api/export": ausfuhr_bitte,
            "/api/lieferanten": lambda: self.angemeldet() and liste_info(),
            "/api/updates": lambda: self.angemeldet() and suche_info(),
            "/api/backups": lambda: self.angemeldet() and backup_liste(),
            "/api/backup-freigabe": lambda: self.angemeldet() and freigabe_info(),
            "/api/backup-freigabe-liste": lambda: self.angemeldet() and freigabe_arbeit(freigabe_liste),
        }.get(pfad)
        if not aufgabe:
            return self.antwort(404, {"fehler": "Nicht gefunden"})
        self.ausfuehren(aufgabe)

    do_HEAD = do_GET

    def do_POST(self):
        self.close_connection = True
        if self.umleiten(self.path):
            return
        if self.demo_erkennen(self.path):
            return self.antwort(409, {"fehler": "Export, Import und Backup gibt es in der Demo nicht."})
        aufgabe = {
            "/api/anmelden": lambda: anmelden(self.eingabe(), self.client_address[0]),
            "/api/abmelden": self.abmelden,
            "/api/passwort": lambda: self.angemeldet(True) and passwort_aendern(self.eingabe(), self.client_address[0]),
            "/api/setzen": lambda: self.angemeldet() and setzen(self.eingabe()),
            "/api/haus-neu": lambda: self.angemeldet() and haus_neu(self.eingabe()),
            "/api/haus": lambda: self.angemeldet() and haus_aendern(self.eingabe()),
            "/api/zaehler": lambda: self.angemeldet() and zaehler_angaben(self.eingabe()),
            "/api/update-ansehen": lambda: self.angemeldet() and update_ansehen(self.update_datei()),
            "/api/update": lambda: self.angemeldet() and update_einspielen(self.update_datei()),
            "/api/updates": lambda: self.angemeldet() and suchen(),
            "/api/updates-schalten": lambda: self.angemeldet() and suche_schalten(self.eingabe()),
            "/api/updates-laden": lambda: self.angemeldet() and suche_laden(),
            "/api/updates-einspielen": lambda: self.angemeldet() and suche_einspielen(self.eingabe()),
            "/api/lieferanten": lambda: self.angemeldet() and lieferanten_holen(),
            "/api/https": lambda: self.angemeldet() and ssl_schalten(self, self.eingabe()),
            "/api/backup-freigabe": lambda: self.angemeldet() and freigabe_arbeit(lambda d=self.eingabe(): freigabe_setzen(d)),
            "/api/backup-freigabe-loeschen": lambda: self.angemeldet() and freigabe_arbeit(lambda n=text(self.eingabe(), "name"): freigabe_liste(n or "-")),
            "/api/backup-freigabe-jetzt": lambda: self.angemeldet() and freigabe_arbeit(freigabe_jetzt),
            "/api/backup-freigabe-entfernen": lambda: self.angemeldet() and freigabe_arbeit(freigabe_entfernen),
            "/api/backup": lambda: self.angemeldet() and backup_jetzt(),
            "/api/backup-schalten": lambda: self.angemeldet() and backup_schalten(self.eingabe()),
            "/api/backup-loeschen": lambda: self.angemeldet() and backup_loeschen(self.eingabe()),
            "/api/backup-zurueck": lambda: self.angemeldet() and backup_zurueck(self.eingabe()),
            "/api/demo": lambda: self.angemeldet() and demo_neu(),
            "/api/haus-loeschen": lambda: self.angemeldet() and haus_loeschen(self.eingabe()),
            "/api/import": lambda: self.angemeldet() and einspielen(self.eingabe(5_000_000)),
        }.get(self.path)
        if not aufgabe:
            return self.antwort(404, {"fehler": "Nicht gefunden"})
        self.ausfuehren(aufgabe)

    def abmelden(self):
        wer = self.angemeldet(True)
        with sperre:
            konto = lesen(KONTO)
            konto["anmeldungen"].pop(wer, None)
            schreiben(konto, KONTO, 0o600)
        return {"ok": True}

    def log_message(self, *a):
        pass


ende = {"code": 0}


def neu_starten():
    ende["code"] = 75
    server.shutdown()


def main():
    global server
    try:
        ORDNER.mkdir(parents=True, exist_ok=True)
        if sys.stdout is None or sys.stderr is None:  # unter Windows ohne Konsole
            sys.stdout = sys.stderr = open(ORDNER / "zaehlwerk.log", "w", encoding="utf-8", buffering=1)
        if not DATEI.exists():
            uebernehmen()
        if not KONTO.exists():
            schreiben(konto_anlegen(), KONTO, 0o600)
        lesen()["haeuser"], lesen(KONTO)
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"{ORDNER} ist nicht lesbar oder beschreibbar: {e}")
    try:
        server = Server((ADRESSE, PORT), Anfrage)
    except OSError as e:
        sys.exit(f"Port {PORT} ist nicht frei: {e}")
    signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown).start())
    if ssl_zustand().get("an"):
        try:
            ssl_starten()
        except OSError as e:  # lieber ohne HTTPS erreichbar als gar nicht
            print("HTTPS konnte nicht starten:", repr(e), file=sys.stderr, flush=True)
    print(f"zaehlwerk {VERSION} läuft auf Port {PORT}" + (f" und {SSL_PORT} (HTTPS)" if ssl_server else ""), flush=True)
    threading.Thread(target=backup_automatisch, daemon=True).start()
    if os.environ.get("UPDATE_MOEGLICH"):
        threading.Thread(target=suche_automatisch, daemon=True).start()
    server.serve_forever()
    if not ende["code"]:
        sperre.acquire(timeout=5)  # laufendes Speichern abwarten
    sys.stdout.flush()
    os._exit(ende["code"])


if __name__ == "__main__":
    if sys.argv[1:] == ["passwort-zuruecksetzen"]:
        schreiben(konto_anlegen(), KONTO, 0o600)
        if ssl_zustand().get("an"):
            schreiben({**ssl_zustand(), "an": False, "bestaetigt": False}, SSL_ZUSTAND)
            print("HTTPS ist ausgeschaltet, die Seite ist wieder über http:// erreichbar.")
        print("Zurückgesetzt. Anmeldung jetzt mit admin / admin, danach ein neues Passwort wählen.")
    elif sys.argv[1:]:
        sys.exit("Unbekannter Befehl. Möglich ist: passwort-zuruecksetzen")
    else:
        main()
