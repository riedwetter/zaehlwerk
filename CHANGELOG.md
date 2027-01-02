# Änderungen

Erzeugt aus `app/aenderungen.json`, Zeiten in Europe/Berlin.

## 2.9.6 (2027-01-02 10:43)

- PDF-Bericht mit Kennzahlen, Diagrammen und Tabellen, Knopf „PDF-Bericht“ bei der Auswertung
- Zähler und Zeitraum für den Bericht frei wählbar, mit Vergleich zum Vorjahr
- Der Bericht entsteht auf deinem Gerät, ohne Internet

## 2.9.5 (2027-01-02 10:22)

- Sucht einmal am Tag auf GitHub nach einer neuen Version, abschaltbar unter Einstellungen → Version
- Gefundene Updates mit einem Knopf einspielen, die Neuerungen stehen direkt darüber
- Ein Punkt am Menü-Symbol zeigt ein verfügbares Update an

## 2.9.4 (2027-01-01 16:53)

- Neutrale Bezeichnung „Strom Rest“ beim Einlesen von Dateien aus Version 1.x

## 2.9.3 (2027-01-01 16:42)

- Schalter für automatische Backups, gilt auch für das Kopieren auf die Netzwerkfreigabe

## 2.9.2 (2027-01-01 16:35)

- Die Backups auf der Netzwerkfreigabe werden angezeigt und lassen sich einzeln löschen, die Verbindung bleibt dabei bestehen
- Der Knopf „Entfernen“ bei der Freigabe heißt jetzt „Verbindung trennen“

## 2.9.1 (2027-01-01 16:28)

- Backups lassen sich einzeln löschen
- Das Passwort für die Netzwerkfreigabe wird verschlüsselt gespeichert, ein schon gespeichertes wird umgestellt

## 2.9.0 (2027-01-01 16:18)

- Backups werden auf Wunsch zusätzlich auf eine Netzwerkfreigabe (SMB) kopiert, einzurichten unter Einstellungen, Backup
- Die Einstellungen zeigen den freien Speicherplatz

## 2.8.1 (2027-01-01 16:09)

- Vor dem Einspielen eines Updates werden die Neuerungen angezeigt, auch aus übersprungenen Versionen

## 2.8.0 (2027-01-01 16:06)

- Automatisches Backup: einmal am Tag, wenn sich etwas geändert hat. Die neuesten 5 bleiben erhalten
- Neuer Punkt „Backup“ in den Einstellungen: jetzt sichern, herunterladen und zurückspielen

## 2.7.0 (2027-01-01 15:27)

- Testversion als Windows-Programm, ohne Container

## 2.6.1 (2027-01-01 15:21)

- Zähler stehen im Menü direkt beim jeweiligen Haus und lassen sich dort bearbeiten

## 2.6.0 (2027-01-01 15:13)

- HTTPS mit selbst ausgestelltem Zertifikat, ein- und ausschaltbar in den Einstellungen
- Der Befehl zum Zurücksetzen des Passworts schaltet auch HTTPS aus
- Neue Passwörter brauchen mindestens 1 Sonderzeichen, bestehende gelten weiter

## 2.5.1 (2027-01-01 15:09)

- Neuer Menüpunkt Einstellungen mit Export und Import, Lieferantenliste, Demo-Modus, Passwort ändern und Version

## 2.5.0 (2027-01-01 15:03)

- Demo-Modus mit zwei erfundenen Häusern und Zahlen für drei Jahre, im Menü und im Assistenten
- Die echten Daten bleiben in der Demo unverändert
- riedwetter.com in der Fußzeile führt zu www.riedwetter.com

## 2.4.0 (2027-01-01 14:48)

- Der Name wird jetzt zaehlwerk geschrieben
- Lieferantenliste im Menü per Knopf aktualisieren, direkt von der Bundesnetzagentur
- Einige lange Firmennamen in der Lieferantenliste berichtigt
- LXC-Vorlage: Dienst, Benutzer und Ordner heißen zaehlwerk

## 2.3.1 (2027-01-01 14:39)

- Das Programm heißt jetzt Zählwerk
- LXC-Vorlage: neue Befehle zaehlwerk-netz und zaehlwerk-passwort-zuruecksetzen, die alten Namen gehen weiter

## 2.3.0 (2027-01-01 14:35)

- Updates als Datei im Menü unter „Version“ einspielen, ohne neuen Container
- Vor jedem Update werden die Daten gesichert. Startet die neue Version nicht, läuft die alte weiter

## 2.2.0 (2027-01-01 14:31)

- Zählernummer und Lieferant direkt auf der Startseite mit dem Stift ändern
- Lieferanten suchen und auswählen, nach Name oder Ort, mit rund 1.300 Anbietern für Strom, Gas und Wasser. Eigene Eingaben bleiben möglich
- Fußzeile mit Copyright und Lizenz
- Das Programm steht unter der GNU General Public License, Version 3 oder neuer

## 2.1.0 (2027-01-01 14:11)

- Vier Farbschemen, jeweils für hell und dunkel: Klassisch, Blau, Grün und Beere
- Dunkle Darstellung in Grau statt Ocker
- Zählernummer und aktueller Lieferant für jeden Zähler, sichtbar beim Eintragen und im Export

## 2.0.1 (2027-01-01 13:55)

- LXC-Vorlage: DHCP klappt auch, wenn die Netzwerkkarte nicht eth0 heißt oder der Router beim Start noch nicht bereit ist
- LXC-Vorlage: Die Konsole zeigt die Adresse der Seite an
- LXC-Vorlage: Befehl nebenkosten-netz zeigt alles Wichtige bei Netzwerkproblemen
- Hinweis zu DHCP: Beim Erstellen des Containers wählt Proxmox immer „Static“ vor, eine Vorlage kann das nicht ändern. Bleiben die Felder leer, holt sich der Container trotzdem eine Adresse per DHCP. Damit Proxmox es richtig anzeigt, dort „DHCP“ anklicken.

## 2.0.0 (2027-01-01 13:42)

- Mehrere Häuser oder Objekte verwalten: hinzufügen, wechseln, umbenennen, löschen
- Assistent bei der Neuinstallation: Zähler auswählen oder eine vorhandene JSON-Datei einlesen
- Zähler pro Haus frei anlegen, sortieren und entfernen, auch berechnete Werte
- Einstellungen im Menü mit Burger-Symbol
- Export und Import für alle Häuser oder ein einzelnes
- Versionen mit Datum und Uhrzeit

## 1.1.1 (2027-01-01 12:22)

- LXC-Vorlage: Netzwerk fest auf DHCP eingestellt
- LXC-Vorlage: Befehl nebenkosten-passwort-zuruecksetzen für ein vergessenes Passwort

## 1.1.0 (2027-01-01 11:52)

- Anmeldung mit Benutzer und Passwort, das Startpasswort muss bei der ersten Anmeldung geändert werden
- Passwort in den Einstellungen ändern
- Zählernamen frei wählbar
- Export und Import aller Daten als Datei
- Heller und dunkler Modus
- Versionsnummer mit Änderungsliste

## 1.0.0 (2027-01-01 11:10)

- Erste Version: Zählerstände eintragen, Zählerwechsel, Auswertung und CSV
