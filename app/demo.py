# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""Erfundene Häuser mit Zahlen für die letzten drei vollen Jahre. Nichts davon ist echt."""
import random
from datetime import date

# Anteil der Monate am Jahresverbrauch in Prozent, Januar bis Dezember
GLEICH = (8.6, 7.8, 8.4, 8.1, 8.3, 8.4, 8.0, 7.9, 8.2, 8.6, 8.6, 9.1)
GARTEN = (7.1, 6.5, 7.3, 8.0, 9.3, 10.4, 10.6, 10.1, 8.4, 7.6, 7.2, 7.5)
LICHT = (10.0, 8.7, 8.7, 7.9, 7.4, 6.9, 6.8, 6.9, 7.5, 8.9, 9.7, 10.6)
HEIZUNG = (17.6, 14.9, 12.4, 7.9, 3.6, 1.7, 1.5, 1.5, 2.9, 8.2, 12.6, 15.2)
SONNE = (2.6, 4.6, 8.4, 11.3, 13.2, 13.9, 13.8, 12.2, 9.2, 5.8, 2.9, 2.1)
FAHREN = (9.6, 8.9, 8.5, 8.0, 7.9, 7.4, 6.3, 6.9, 8.2, 8.7, 9.5, 10.1)


def haus(id, name, zaehler, kurven, jahr, lücke=None, wechsel=None):
    """kurven: Zähler -> (Anfangsstand oder None, Verteilung, Verbrauch der drei Jahre, Streuung, Stellen)"""
    zufall = random.Random(name)  # immer dieselben Zahlen
    jahre = {str(jahr - 3): {"year": jahr - 3, "m12": {k: v[0] for k, v in kurven.items() if v[0] is not None}}}
    stand = {k: v[0] for k, v in kurven.items()}
    for n in range(3):
        doc = jahre[str(jahr - 2 + n)] = {"year": jahr - 2 + n}
        for m in range(12):
            werte = {}
            for k, (anfang, anteile, mengen, streuung, stellen) in kurven.items():
                menge = mengen[n] * anteile[m] / 100 * zufall.uniform(1 - streuung, 1 + streuung)
                if anfang is None:
                    werte[k] = round(menge, stellen)
                    continue
                vorher = stand[k]
                stand[k] = round(vorher + menge, stellen)
                if wechsel and wechsel[:3] == (k, n, m + 1):
                    alt = round(vorher + menge * 0.45, stellen)  # am 14. getauscht, der neue beginnt bei 0
                    stand[k] = round(menge * 0.55, stellen)
                    werte["x"] = {k: {"alt": alt, "neu": 0, "dat": f"{jahr - 2 + n}-{m + 1:02d}-14"}}
                werte[k] = stand[k]
            if (n, m + 1) != lücke:
                doc[f"m{m + 1:02d}"] = werte
    return {"id": id, "name": name, "zaehler": zaehler, "jahre": jahre}


def haeuser(jahr=None):
    """jahr: letztes volles Jahr"""
    jahr = jahr or date.today().year - 1
    z = lambda id, name, einheit, art="stand", ziel=-1, **mehr: {"id": id, "name": name, "einheit": einheit, "art": art, "ziel": ziel, **mehr}
    return [
        haus("hde1", "Demo Einfamilienhaus", [
            z("haus", "Wasser", "m³", nummer="DEMO-W-1001", lieferant="Wasserwerk Musterstadt"),
            z("ges", "Strom", "kWh", nummer="DEMO-S-2002", lieferant="Musterstrom"),
            z("rest", "Strom ohne Wallbox", "kWh", "summe", plus=["ges"], minus=["wb"]),
            z("gas", "Gas", "m³", nummer="DEMO-G-3003", lieferant="Mustergas", anzeige=1),
            z("wb", "Wallbox", "kWh", "monat", 0),
            z("pv", "Solarertrag", "kWh", "monat", 1),
        ], {
            "haus": (412.318, GARTEN, (138, 131, 126), .07, 3),
            "wb": (None, FAHREN, (1480, 1820, 2150), .10, 0),
            "ges": (28417, LICHT, (5260, 5390, 5480), .04, 0),
            "gas": (9634.2, HEIZUNG, (1910, 1835, 1690), .07, 1),
            "pv": (None, SONNE, (7420, 7890, 7610), .09, 0),
        }, jahr, wechsel=("haus", 1, 5)),
        haus("hde2", "Demo Ferienwohnung", [
            z("kw", "Kaltwasser", "m³", nummer="DEMO-K-4004", lieferant="Wasserwerk Musterstadt"),
            z("ww", "Warmwasser", "m³", nummer="DEMO-H-5005"),
            z("wasser", "Wasser zusammen", "m³", "summe", plus=["kw", "ww"], minus=[]),
            z("og", "Strom", "kWh", nummer="DEMO-S-6006", lieferant="Musterstrom"),
            z("fw", "Fernwärme", "kWh", nummer="DEMO-F-7007", lieferant="Fernwärme Musterstadt"),
        ], {
            "kw": (86.204, GARTEN, (41, 44, 39), .15, 3),
            "ww": (39.871, GLEICH, (17, 18.5, 16.5), .14, 3),
            "og": (7325, GLEICH, (1240, 1310, 1185), .10, 0),
            "fw": (15480, HEIZUNG, (4850, 4620, 4390), .07, 0),
        }, jahr, lücke=(1, 8)),
    ]
