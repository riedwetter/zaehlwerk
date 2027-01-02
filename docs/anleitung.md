# zaehlwerk: Installation und Dokumentation

zaehlwerk wertet Strom, Gas, Wasser, Heizung und Solar aus. Du trägst nur die Zählerstände vom Monatsletzten ein, den Verbrauch und die Vergleiche rechnet das Programm. Es läuft als eigener LXC-Container in Proxmox und wird im Browser bedient. Diese Anleitung gilt für Version 2.9.6.

## Was du brauchst

- **Proxmox VE 9**, oder Proxmox VE 8 mit dem Paket `pve-container` ab Version 5.3.1. Ältere Stände starten Debian 13 nicht.
- **Die Vorlage** `zaehlwerk-debian-13_2.9.6_amd64.tar.zst` (74 MB) aus den Releases dieses Projekts
- **Platz im Server:** 4 GB Festplatte, 1 Prozessorkern und 512 MB Arbeitsspeicher.
- **Einen Router, der Adressen per DHCP vergibt.** Das ist bei Heimroutern der Normalfall.

## Schnelle Installation per Befehl

1. Öffne in Proxmox die **Shell** deines Servers. Du brauchst dafür den Benutzer `root`.
2. Füg diesen Befehl ein und drück Enter:

```sh
bash -c "$(curl -fsSL https://raw.githubusercontent.com/riedwetter/zaehlwerk/main/lxc/installieren.sh)"
```

3. Beantworte die Fragen nach Nummer, Name, Speicher und Bridge. Enter übernimmt jeweils den Vorschlag.
4. Vergib ein root-Passwort für die Konsole des Containers.

Das Skript lädt die neueste Vorlage von GitHub, prüft sie, legt den Container mit DHCP an und startet ihn. Am Ende zeigt es die Adresse. Weiter geht es dann bei „Erste Anmeldung und Einrichtung“.

## Installation von Hand in Proxmox

### Vorlage hochladen

1. Klick links auf deinen Speicher, meist `local`.
2. Öffne **CT Templates** und klick auf **Upload**.
3. Wähle die Vorlage aus und warte, bis der Upload fertig ist.

### Container anlegen

Klick oben rechts auf **Create CT** und geh die Schritte durch:

| Schritt | Eintrag |
| --- | --- |
| General | Hostname `zaehlwerk` und ein root-Passwort. **Unprivileged container** und **Nesting** bleiben angehakt. |
| Template | Speicher `local` und die hochgeladene Vorlage |
| Disks | 4 GB |
| CPU | 1 Kern |
| Memory | 512 MB |
| Network | Name `eth0`, Bridge wie bei deinen anderen Containern (meist `vmbr0`), IPv4 auf **DHCP** |
| DNS | unverändert |
| Confirm | **Start after created** anhaken und **Finish** klicken |

Proxmox wählt beim Netzwerk immer **Static** vor, das lässt sich in einer Vorlage nicht ändern. Der Container holt sich seine Adresse trotzdem per DHCP. Eine in Proxmox eingetragene feste IP wird ignoriert.

### Adresse finden

Öffne in Proxmox die **Console** des Containers. Dort steht die Adresse, zum Beispiel `http://192.168.1.50`. Gib dem Container im Router eine feste Zuordnung, damit die Adresse gleich bleibt.

Damit der Container nach einem Neustart des Servers von selbst startet, stell unter **Options** den Punkt **Start at boot** auf **Yes**.

## Erste Anmeldung und Einrichtung

1. Öffne die Adresse des Containers im Browser.
2. Melde dich mit Benutzer `admin` und Passwort `admin` an.
3. Leg ein eigenes Passwort fest. Es braucht mindestens 8 Zeichen und 1 Sonderzeichen.
4. Wähle im Assistenten, wie es losgeht:
   - **Neu anfangen:** Du gibst dem Haus einen Namen und hakst deine Zähler an. Eigene Zähler mit Name und Einheit sind möglich.
   - **JSON-Datei einlesen:** Du übernimmst einen Export oder eine Sicherung, auch aus älteren Versionen.
   - **Demo ansehen:** Du probierst alles mit erfundenen Zahlen aus. Danach geht es im Assistenten weiter.

![Assistent mit den drei Möglichkeiten Neu anfangen, JSON-Datei einlesen und Demo ansehen](bilder/doku-assistent.png)

Jeder Zähler wird auf eine von zwei Arten erfasst:

- **Zählerstand:** Du trägst ein, was der Zähler am Monatsletzten anzeigt. Das passt für Strom, Gas und Wasser.
- **Monatswert:** Du trägst die Menge des ganzen Monats ein. Das passt für Wallbox und Solarertrag, wenn eine App die Summe nennt.

Sobald es Werte gibt, bleiben Einheit und Erfassung eines Zählers fest.

## Zählerstände eintragen

Die Startseite zeigt den Monat, der als Nächstes fehlt. Trag die Stände vom Monatsletzten ein und klick auf **Speichern**. Mit **Rückgängig** nimmst du das letzte Speichern zurück.

![Startseite mit den Karten für Wasser, Strom, Gas, Wallbox und Solarertrag, Zahlen aus dem Demo-Modus](bilder/doku-eintragen.png)

- **Kommazahlen:** Du kannst `530,594` oder `530.594` schreiben, das Programm erkennt beides am letzten Stand.
- **Tippfehler:** Ist ein Wert kleiner als der letzte Stand, lässt er sich nicht speichern. Bei ungewöhnlich hohem oder niedrigem Verbrauch erscheint ein Hinweis.
- **Vergessener Monat:** Lass ihn leer. Der Verbrauch wird gleichmäßig auf die Monate verteilt und mit ≈ markiert.
- **Korrigieren:** Tippe in der Tabelle „Verbrauch“ auf den Monat, ändere den Wert und speichere.

### Zähler wurde gewechselt

1. Klick beim betroffenen Zähler auf **Zähler wurde gewechselt**.
2. Trag den Endstand des alten und den Startstand des neuen Zählers ein.
3. Trag oben den Stand des neuen Zählers vom Monatsletzten ein und speichere.
4. Ändere über den Stift die Zählernummer.

## Auswertung

Unter dem Formular steht jedes Jahr im Vergleich zum Vorjahr. Grün bedeutet besser, Rot schlechter. Was besser ist, legst du je Zähler fest, beim Solarertrag ist das zum Beispiel mehr.

![Jahresvergleich mit Diagrammen für Gas pro Monat und pro Jahr, Zahlen aus dem Demo-Modus](bilder/doku-auswertung.png)

- **Diagramme:** Klick auf einen Zähler in der Liste, dann zeigen die Diagramme ihn pro Monat und pro Jahr.
- **Tabellen:** Du siehst Verbrauch oder Zählerstände für jeden Monat und darunter alle Jahre.
- **Als CSV sichern:** Lädt die Werte für Excel herunter.

### PDF-Bericht erstellen

1. Klick bei der Auswertung auf **PDF-Bericht**.
2. Wähle den Zeitraum: ein Jahr, die letzten zwölf Monate, alle Werte oder einen eigenen Zeitraum mit **Von** und **Bis**.
3. Lass nur die Zähler angehakt, die du brauchst, und klick auf **PDF erstellen**.

Der Bericht beginnt mit einem Überblick. Danach hat jeder Zähler eine eigene Seite mit Kennzahlen, Diagramm und Tabelle. Bis zwölf Monate siehst du den Vergleich zum Vorjahr, bei längeren Zeiträumen die Jahre nebeneinander. Die Farben richten sich nach deinem Farbschema.

## Häuser und Zähler verwalten

Alles dazu steht im Menü oben rechts unter **Häuser und Zähler**. Dort siehst du jedes Haus mit seinen Zählern.

- **Haus hinzufügen:** Startet den Assistenten für ein weiteres Haus. Ab zwei Häusern wechselst du oben auf der Startseite.
- **Zähler bearbeiten:** Hier änderst du Namen und Reihenfolge und fügst Zähler hinzu oder entfernst sie.
- **Berechneter Wert:** Zählt Zähler mit derselben Einheit zusammen oder zieht sie voneinander ab, zum Beispiel Strom ohne Wallbox.
- **Löschen:** Entfernt ein Haus mit allen Werten. Vorher wird der alte Stand im Container gesichert.

Zählernummer und Lieferant änderst du am schnellsten mit dem Stift auf der Startseite. Beim Lieferanten suchst du nach Name oder Ort. Fehlt er in der Liste, tippst du den Namen einfach ein.

## Einstellungen

| Punkt | Wofür |
| --- | --- |
| Export und Import | Alle Häuser oder ein einzelnes als Datei sichern und wieder einlesen |
| Backup | Automatische Backups ansehen, herunterladen, zurückspielen und auf eine Netzwerkfreigabe kopieren |
| Lieferantenliste | Strom- und Gaslieferanten von der Bundesnetzagentur neu laden. Der Container braucht dafür Internet. |
| Demo-Modus | Zwei erfundene Häuser mit Zahlen für drei Jahre, getrennt von deinen Daten |
| Verschlüsselung (HTTPS) | Verschlüsselte Verbindung ein- und ausschalten |
| Passwort ändern | Neues Passwort festlegen. Andere Geräte werden dabei abgemeldet. |
| Version | Änderungsliste, Lizenzen und Updates |

Unter den Punkten siehst du den freien Speicherplatz. Darstellung (hell oder dunkel) und Farbschema stehen direkt im Menü und gelten nur für das jeweilige Gerät.

### HTTPS einschalten

1. Öffne **Einstellungen → Verschlüsselung (HTTPS)** und leg den Schalter um.
2. Klick auf den angezeigten `https://`-Link.
3. Der Browser warnt, weil der Container das Zertifikat selbst ausgestellt hat. Wähle **Erweitert** und dann **Weiter**.
4. Melde dich neu an. Ab dann leitet die alte Adresse automatisch um.

Die Warnung verschwindet, wenn du das Zertifikat auf derselben Seite herunterlädst und auf deinem Gerät als vertrauenswürdig einrichtest. Ändert sich die Adresse des Containers, schalte HTTPS aus und über die neue Adresse wieder ein.

## Updates

zaehlwerk sucht einmal am Tag auf GitHub nach einer neuen Version. Gibt es eine, erscheint ein Punkt am Menü-Symbol. Du brauchst für Updates keinen neuen Container.

1. Öffne **Einstellungen → Version**. Mit **Nach Updates suchen** fragst du sofort nach.
2. Lies die angezeigten Neuerungen und klick auf **Update einspielen**.
3. Lass die Seite offen. Nach ein paar Sekunden lädt sie mit der neuen Version neu.

Ohne dein Zutun wird nichts eingespielt. Mit dem Schalter „Täglich nach Updates suchen“ schaltest du die Suche ab.

**Ohne Internet** oder vor Version 2.9.5 nimmst du die Update-Datei, zum Beispiel `zaehlwerk-update-2.9.6.zip`. Klick auf **Update-Datei auswählen** und wähle die ZIP-Datei, ohne sie zu entpacken.

Deine Daten werden vorher gesichert. Startet die neue Version nicht, läuft automatisch die alte weiter. Spiel nur Dateien ein, deren Herkunft du kennst, denn das Programm prüft nur, ob sie vollständig sind.

Das funktioniert ab Version 2.3.0. Bei älteren Containern exportierst du die Daten, legst einen neuen Container an und liest sie dort ein. Sicherheitsupdates für Debian installiert der Container selbst.

## Daten sichern

zaehlwerk macht einmal am Tag automatisch ein Backup, wenn sich etwas geändert hat. Die neuesten 5 bleiben erhalten. Unter **Einstellungen → Backup** kannst du sie herunterladen, zurückspielen, löschen oder sofort eins anlegen. Vor dem Zurückspielen wird der jetzige Stand selbst als Backup gesichert. Mit dem Schalter „Automatische Backups“ schaltest du das tägliche Backup und das Kopieren auf die Freigabe aus. Von Hand geht beides weiter.

Die Backups liegen im Container. Gegen einen Ausfall des Servers hilft nur eine Kopie an einem anderen Ort. Weitere Wege:

- **Proxmox-Backup:** Sichert den ganzen Container mit allen Daten. Richte es unter **Datacenter → Backup** als regelmäßigen Auftrag ein.
- **Export:** Eine Datei mit Häusern, Zählern, Ständen und Zählerwechseln, aber ohne Passwort. Sie eignet sich auch für den Umzug in einen anderen Container.
- **Zusätzliche Sicherungen:** Der Container sichert vor der ersten neuen Ablesung eines Tages, vor jedem Löschen, Import und Update. Je Anlass bleiben die letzten 30 erhalten.

Die zusätzlichen Sicherungen liegen im Container unter `/var/lib/zaehlwerk/sicherungen`. In Containern aus Vorlagen vor 2.4.0 heißt der Ordner `/var/lib/nebenkosten/sicherungen`. Jede Datei lässt sich über **Export und Import** wieder einlesen.

### Backup auf eine Netzwerkfreigabe (SMB)

1. Leg auf deinem NAS oder PC einen Benutzer an, der nur den Backup-Ordner beschreiben darf. zaehlwerk speichert das Passwort verschlüsselt, der Schlüssel liegt aber im selben Container.
2. Öffne **Einstellungen → Backup** und trag Freigabe, Benutzer und Passwort ein, zum Beispiel `\\192.168.1.10\backup\zaehlwerk`.
3. Klick auf **Verbinden und speichern**. Gespeichert wird nur, wenn eine Probe auf der Freigabe klappt.

Ab dann wird jedes neue Backup dorthin kopiert. Auch dort bleiben die neuesten 5, andere Dateien rührt zaehlwerk nicht an. Unter „Backups auf der Freigabe“ kannst du sie einzeln löschen. „Verbindung trennen“ entfernt dagegen den Zugang, die Dateien bleiben liegen. Klappt das Kopieren nicht, steht im Menü **Backup prüfen**. Der Server muss SMB 2 erlauben, nur SMB 3 reicht nicht.

Eine Datei von der Freigabe liest du über **Export und Import** wieder ein, in einem neuen Container auch im Assistenten.

## Hilfe bei Problemen

| Problem | Lösung |
| --- | --- |
| Der Container startet nicht | Öffne in Proxmox unten das Task-Log. Häufig ist `pve-container` zu alt oder **Nesting** nicht angehakt. |
| In der Konsole steht keine Adresse | Warte eine Minute. Prüf dann unter **Network → net0**, ob Bridge und VLAN-Tag zu deinen anderen Containern passen. |
| Die Seite ist nicht erreichbar | Prüf in der Konsole, ob sich die Adresse geändert hat. |
| Passwort vergessen | Gib in der Konsole `zaehlwerk-passwort-zuruecksetzen` ein. |
| Anmeldung gesperrt | Nach 5 falschen Versuchen wartest du 1 Minute. |
| HTTPS klappt nicht mehr | Derselbe Befehl schaltet auch HTTPS aus. |
| Ein Update wird abgelehnt | Lade die ZIP-Datei noch einmal herunter und entpack sie nicht. |

### Befehle in der Konsole

Melde dich in der Proxmox-Konsole als `root` mit dem Passwort an, das du beim Anlegen vergeben hast.

| Befehl | Wirkung |
| --- | --- |
| `zaehlwerk-netz` | Zeigt Version, Adresse, Dienste und DHCP-Meldungen |
| `zaehlwerk-passwort-zuruecksetzen` | Setzt die Anmeldung auf admin/admin zurück und schaltet HTTPS aus. Die Zählerstände bleiben. |
| `systemctl restart zaehlwerk` | Startet das Programm neu |
| `journalctl -u zaehlwerk -n 50` | Zeigt die letzten Meldungen des Programms |

## Sicherheit und Technik

zaehlwerk ist für das Heimnetz gedacht. Mach den Container nicht direkt aus dem Internet erreichbar, sondern greif von unterwegs per VPN zu. Ohne HTTPS gehen Passwort und Daten unverschlüsselt durchs Netz.

| Bereich | Angabe |
| --- | --- |
| System | Debian 13 mit Python, ohne Docker und ohne Datenbank-Server |
| Ports | 80 für HTTP, 443 für HTTPS, wenn eingeschaltet |
| Dienst | `zaehlwerk`, läuft unter einem eigenen Benutzer ohne root-Rechte |
| Daten | `/var/lib/zaehlwerk/haeuser.json` |
| Internet | Für Debian-Updates, die Suche nach neuen Versionen auf GitHub und den Knopf „Liste aktualisieren“ |

## Lizenzen

zaehlwerk steht unter der GPL-3.0-or-later, © 2027 [riedwetter.com](https://www.riedwetter.com). Den Lizenztext öffnest du über die Fußzeile.

Andere Teile haben eigene Bedingungen: Die Lieferantenliste stammt von der Bundesnetzagentur und aus Wikidata (CC0), `pypdf` steht unter der BSD-3-Clause-Lizenz, pysmb unter der zlib-Lizenz und pyasn1 unter der BSD-2-Clause-Lizenz. Die Lizenzen der Debian-Pakete liegen im Container unter `/usr/share/doc`.
