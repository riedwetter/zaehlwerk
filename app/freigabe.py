# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Kopiert Backups auf eine SMB-Freigabe, listet sie dort auf oder löscht eins. Läuft als eigener Prozess: Auftrag als JSON auf stdin, Ergebnis als JSON auf stdout.

Es wird nur gelöscht, was denselben Namen mit derselben Kennung trägt, also von dieser Installation stammt.
"""
import io
import json
import re
import socket
import sys
from pathlib import Path


class Fehler(Exception):
    def __init__(self, text, art="zugriff"):
        super().__init__(text)
        self.art = art


def ziel_lesen(pfad):
    r"""Zerlegt \\server\freigabe\ordner, auch mit / oder smb: davor."""
    teile = [t.strip() for t in re.sub(r"^smb:", "", pfad.strip(), flags=re.I).replace("\\", "/").split("/") if t.strip()]
    if len(teile) < 2:
        raise ValueError("Bitte Server und Freigabe angeben, zum Beispiel \\\\192.168.1.10\\backup")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,253}", teile[0]):
        raise ValueError("Der Servername ist ungültig")
    if any(t in (".", "..") or re.search(r'[<>:"|?*\x00-\x1f]', t) for t in teile[1:]) or len(pfad) > 300:
        raise ValueError("Der Pfad der Freigabe ist ungültig")
    return teile[0], teile[1], teile[2:]


def arbeiten(a):
    """Gibt die Namen der eigenen Backups zurück, die danach auf der Freigabe liegen."""
    sys.path.insert(0, str(Path(__file__).parent / "pysmb.zip"))
    from smb.base import NotReadyError, SMBTimeout
    from smb.smb_structs import OperationFailure, ProtocolError
    from smb.SMBConnection import SMBConnection

    server, freigabe, ordner = ziel_lesen(a["pfad"])
    domaene, _, benutzer = a["benutzer"].rpartition("\\")
    muster = re.compile(rf"zaehlwerk-backup-{re.escape(a['kennung'])}-[0-9-]+\.json")
    c = SMBConnection(benutzer, a["passwort"], "zaehlwerk", server, domain=domaene, use_ntlm_v2=True, is_direct_tcp=True)
    try:
        if not c.connect(server, a.get("port", 445), timeout=10):
            raise Fehler("Benutzer oder Passwort für die Freigabe ist falsch.", "anmeldung")
        ort = ""
        try:
            c.listPath(freigabe, "/", timeout=10)
        except OperationFailure as e:
            if "connect to shared device" in str(e):
                raise Fehler(f"Die Freigabe „{freigabe}“ gibt es auf dem Server nicht, oder der Benutzer darf sie nicht öffnen.") from None
            # Manche Server zeigen den Inhalt der Wurzel nicht, der Ordner darunter kann trotzdem gehen.
        for teil in ordner:
            ort += "/" + teil
            try:
                c.listPath(freigabe, ort, timeout=10)
            except OperationFailure:
                try:
                    c.createDirectory(freigabe, ort, timeout=10)
                except OperationFailure:
                    raise Fehler(f"Der Ordner „{ort[1:]}“ lässt sich nicht öffnen oder anlegen.") from None

        def groessen():
            return {f.filename: f.file_size for f in c.listPath(freigabe, ort or "/", timeout=10) if not f.isDirectory}

        if a.get("modus"):  # "liste" oder "loeschen"
            try:
                da = {n for n in groessen() if muster.fullmatch(n)}
                if a["modus"] == "loeschen":
                    if a["name"] not in da:
                        raise Fehler("Dieses Backup gibt es auf der Freigabe nicht mehr.", "fehlt")
                    c.deleteFiles(freigabe, f"{ort}/{a['name']}", timeout=10)
                    da = {n for n in groessen() if muster.fullmatch(n)}
                    if a["name"] in da:
                        raise Fehler("Das Backup ließ sich auf der Freigabe nicht löschen. Fehlt dem Benutzer das Recht dazu?")
                return sorted(da)
            except OperationFailure:
                raise Fehler("Die Freigabe lässt sich nicht lesen oder ändern. Fehlt dem Benutzer das Recht dazu?") from None

        try:
            if a.get("probe"):  # Schreibrecht prüfen, auch wenn es noch nichts zu kopieren gibt
                probe = f"{ort}/zaehlwerk-probe-{a['kennung']}.tmp"
                c.storeFile(freigabe, probe, io.BytesIO(b"zaehlwerk"), timeout=10)
                c.deleteFiles(freigabe, probe, timeout=10)
            lokal = {f"zaehlwerk-{Path(p).stem.replace('backup-', 'backup-' + a['kennung'] + '-', 1)}.json": Path(p) for p in a["dateien"]}
            da = {n for n in groessen() if muster.fullmatch(n)}
            bleiben = sorted(da | set(lokal))[-a["behalten"]:]
            for name in bleiben:
                if name in da:
                    continue
                try:
                    inhalt = lokal[name].read_bytes()
                except FileNotFoundError:
                    continue
                # Erst unter anderem Namen, damit nie eine halbe Datei als Backup dasteht.
                c.storeFile(freigabe, f"{ort}/{name}.tmp", io.BytesIO(inhalt), timeout=30)
                if groessen().get(name + ".tmp") != len(inhalt):
                    raise Fehler("Die Kopie ist unvollständig angekommen. Ist der Speicher der Freigabe voll?")
                c.rename(freigabe, f"{ort}/{name}.tmp", f"{ort}/{name}", timeout=10)
            for name in da - set(bleiben):
                c.deleteFiles(freigabe, f"{ort}/{name}", timeout=10)
            return bleiben
        except OperationFailure:
            raise Fehler("Schreiben auf die Freigabe klappt nicht. Fehlt dem Benutzer das Schreibrecht, oder ist der Speicher voll?") from None
    except NotReadyError:
        raise Fehler("Benutzer oder Passwort für die Freigabe ist falsch.", "anmeldung") from None
    except ProtocolError:
        raise Fehler("Der Server erlaubt nur SMB 3. zaehlwerk braucht SMB 2, das lässt sich meist am NAS als Mindestversion einstellen.") from None
    except socket.gaierror:
        raise Fehler(f"Der Server „{server}“ wurde nicht gefunden. Versuch es mit seiner IP-Adresse.", "verbindung") from None
    except (OSError, SMBTimeout):
        raise Fehler(f"Der Server „{server}“ ist nicht erreichbar.", "verbindung") from None
    finally:
        c.close()


if __name__ == "__main__":
    auftrag = json.loads(sys.stdin.buffer.read())
    try:
        ergebnis = {"ok": True, "da": arbeiten(auftrag)}
    except Fehler as e:
        ergebnis = {"ok": False, "fehler": str(e), "art": e.art}
    sys.stdout.buffer.write(json.dumps(ergebnis).encode())
