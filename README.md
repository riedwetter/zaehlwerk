# zaehlwerk

Wertet Strom, Gas, Wasser, Heizung und Solar im eigenen Haus aus. Du trägst nur die Zählerstände vom Monatsletzten ein, den Verbrauch und die Vergleiche mit dem Vorjahr rechnet das Programm. Es läuft als eigener LXC-Container in Proxmox und wird im Browser bedient, ohne Docker und ohne Cloud.

![Startseite mit erfundenen Zahlen aus dem Demo-Modus](docs/bilder/doku-eintragen.png)

## Was es kann

- mehrere Häuser mit frei wählbaren Zählern, auch berechnete Werte
- Zählerwechsel, vergessene Monate und Hinweise auf Tippfehler
- Jahresvergleich mit Diagrammen und CSV-Export
- PDF-Bericht für frei wählbare Zähler und Zeiträume
- Suche nach Strom- und Gaslieferanten, Liste der Bundesnetzagentur
- tägliches Backup, auf Wunsch auch auf eine SMB-Freigabe
- HTTPS per Schalter, Updates per Knopf mit automatischer Rückkehr zur alten Version
- Demo-Modus mit erfundenen Zahlen

Die Oberfläche gibt es bisher nur auf Deutsch.

## Installation

Führ diesen Befehl in der Shell deines Proxmox-Servers aus (**Datacenter → dein Server → Shell**):

```sh
bash -c "$(curl -fsSL https://raw.githubusercontent.com/riedwetter/zaehlwerk/main/lxc/installieren.sh)"
```

Das [Skript](lxc/installieren.sh) lädt die neueste Vorlage, prüft sie, legt den Container mit DHCP an und zeigt am Ende die Adresse. Melde dich dort mit `admin` / `admin` an, du legst sofort ein eigenes Passwort fest.

**Von Hand** geht es auch:

1. Lade die Datei `zaehlwerk-debian-13_…_amd64.tar.zst` aus den Releases herunter.
2. Lade sie in Proxmox unter **CT Templates → Upload** hoch und leg damit einen Container an. **Unprivileged container** und **Nesting** bleiben angehakt, 4 GB Platte, 1 Kern und 512 MB RAM reichen.
3. Öffne die Adresse, die in der Konsole des Containers steht, und melde dich mit `admin` / `admin` an. Du legst sofort ein eigenes Passwort fest.

Der Container holt sich seine Adresse immer per DHCP. Alles Weitere steht in der [Anleitung](docs/anleitung.md).

**Update:** zaehlwerk sucht täglich nach neuen Versionen, das lässt sich abschalten. Du spielst sie unter **Einstellungen → Version** mit einem Knopf ein. Ohne Internet geht es mit `zaehlwerk-update-….zip` aus den Releases. Die Änderungen stehen im [CHANGELOG](CHANGELOG.md).

zaehlwerk ist für das Heimnetz gedacht. Mach es nicht direkt aus dem Internet erreichbar.

## Entwicklung

Das Programm besteht aus Python ohne weitere Pakete und JavaScript ohne Framework.

```sh
DATEN=/tmp/zaehlwerk PORT=8080 python3 app/start.py   # starten
python3 tests/alle.py                                 # alle Tests, unter einer Minute
mkdir -p dist && python3 update_packen.py app dist    # Update-Datei bauen
lxc/bauen.sh                                          # LXC-Vorlage bauen, braucht Docker und zstd
```

Jede Änderung bekommt oben in `app/aenderungen.json` eine eigene Versionsnummer mit Datum und Uhrzeit. `app/start.py` wird von Updates nicht ersetzt, Änderungen daran brauchen eine neue Vorlage.

zaehlwerk wurde erfolgreich auf einem echten Proxmox-Server getestet. Jede neue Vorlage wird vor der Veröffentlichung zusätzlich in einem Testcontainer gestartet. Rückmeldungen sind willkommen.

## Mit KI entwickelt

Der Code, die Tests und die Anleitung wurden mit Claude von Anthropic geschrieben, nach Vorgaben und Rückmeldungen von riedwetter.com.

## Lizenz

© 2027 [riedwetter.com](https://www.riedwetter.com), [GPL-3.0-or-later](LICENSE). Mitgelieferte Teile mit eigenen Bedingungen stehen in [LIZENZEN.md](LIZENZEN.md).
