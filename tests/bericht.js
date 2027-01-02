// Copyright (C) 2027 riedwetter.com
// SPDX-License-Identifier: GPL-3.0-or-later
// Prüft den PDF-Bericht ohne Browser. Aufruf über bericht.py, mit Ordner als Argument werden die PDFs gespeichert.
const {bericht, Pdf} = require('../app/bericht.js'), fs = require('fs'), ziel = process.argv[2];
let schlecht = 0;
const ok = (t, w) => { console.log((w ? 'ok ' : 'FEHLER ') + t); if (!w) schlecht = 1; };
// Erfundene Werte: f(i) liefert den Verbrauch des Monats i
const reihe = (von, bis, f) => new Map(Array.from({length: bis - von + 1}, (_, j) => [von + j, f(von + j)]).filter(x => x[1]));
const v = (k, n, extra = {}) => ({k, n, u: 'kWh', c: 1, d: 1, g: -1, t: 'z', i: '', ...extra});
const mache = (name, V, C, R, von, bis, extra = {}) => {
  const d = Buffer.from(bericht({haus: 'Haus (Müller) \\ Söhne', V, D: {C, R}, von, bis, jetzt: new Date(2027, 0, 2, 12), ...extra})), s = d.toString('latin1');
  if (ziel) fs.writeFileSync(`${ziel}/${name}.pdf`, d);
  // Jede Adresse im Verzeichnis muss auf ihr Objekt zeigen, jede Länge muss stimmen
  const x = +s.match(/startxref\n(\d+)/)[1], ab = [...s.slice(x).matchAll(/^(\d{10}) 00000 n/gm)].map(m => +m[1]);
  ok(name + ': Aufbau der Datei', s.slice(x, x + 4) == 'xref' && ab.every((p, i) => s.startsWith(`${i + 1} 0 obj`, p))
    && [...s.matchAll(/<<\/Length (\d+)>>\nstream\n/g)].every(m => s.startsWith('\nendstream', m.index + m[0].length + +m[1])) && !/NaN|Infinity|undefined/.test(s));
  const seiten = [...s.matchAll(/stream\n([\s\S]*?)\nendstream/g)].map(m => [...m[1].matchAll(/ (-?[\d.]+) (-?[\d.]+) Td \(((?:\\.|[^\\)])*)\) Tj/g)].map(t => ({x: +t[1], y: +t[2], t: t[3].replace(/\\(.)/g, '$1')})));
  ok(name + ': alles auf der Seite', seiten.flat().every(t => t.x >= 30 && t.x < 560 && t.y > 15 && t.y < 830));
  return {seiten, texte: seiten.map(s => s.map(t => t.t))};
};
const M = (j, m) => j * 12 + m - 1;

// Ein Jahr mit Vorjahr
const a = mache('jahr', [v('s', 'Strom')], {s: reihe(M(2025, 1), M(2026, 12), i => ({v: i < M(2026, 1) ? 100 : 110}))}, new Map([[M(2026, 1), {s: 1234.5}], [M(2026, 2), {s: 1345}]]), M(2026, 1), M(2026, 12));
ok('Summe, Vorjahr und Veränderung', ['1.320', '1.200', '10,0 %'].every(t => a.texte[1].includes(t)));
ok('Stände mit gleich vielen Nachkommastellen', ['1.234,5', '1.345,0'].every(t => a.texte[1].includes(t)));
ok('Klammern und Umlaute im Namen', a.texte[0].includes('Haus (M\xfcller) \\ S\xf6hne'));

// Lücken: kein Vergleich, wenn im Vorjahr ein Monat fehlt
const l = mache('luecke', [v('s', 'Strom'), v('x', 'Leer')], {s: reihe(M(2025, 2), M(2026, 11), i => ({v: 50, e: i == M(2026, 5)})), x: new Map}, new Map([[M(2026, 6), {s: 9, x: {s: {alt: 20, neu: 1, dat: null}}}]]), M(2026, 1), M(2026, 12));
ok('Kein Vergleich bei fehlendem Vorjahresmonat', l.texte[1].includes('keine Vorjahreswerte'));
ok('Hinweise auf Lücke, Schätzung, Zählerwechsel und leeren Zähler', l.texte[0].some(t => t.startsWith('Nicht f')) && l.texte[0].some(t => t.includes('Leer')) && l.texte[1].includes('~50') && l.texte[1].some(t => t.startsWith('Z\xe4hlerwechsel: Juni 2026')) && l.seiten.length == 2);

// Viele Jahre, große Zahlen, viele Zähler mit langen und ungewöhnlichen Namen
const viele = Array.from({length: 22}, (_, i) => v('z' + i, `Zähler ${i} mit einem sehr langen Namen für Wohnung, Keller und Garage 🏠 Łódź`, {u: 'm³', c: 3, d: 3, i: 'Nr. 1234567890, Stadtwerke mit sehr langem Namen GmbH & Co. KG'}));
const C = Object.fromEntries(viele.map((z, n) => [z.k, reihe(M(1990, 4), M(2026, 11), i => ({v: 1234.567 + (i * 37 + n) % 900}))]));
const R = new Map(Array.from({length: M(2026, 11) - M(1990, 4) + 1}, (_, j) => [M(1990, 4) + j, {z0: 12345678.123 + j * 1500}]));
const g = mache('lang', viele, C, R, M(1990, 4), M(2026, 11), {demo: true, schema: 'gruen'});
ok('Lange Zeiträume laufen auf weitere Seiten', g.seiten.length > 23 && g.texte.every((s, i) => s.includes(`Seite ${i + 1} von ${g.seiten.length}`)));
ok('Jedes Jahr steht in der Tabelle', g.texte.flat().filter(t => t == '2003').length >= 23);
ok('Demo ist gekennzeichnet', g.texte.every(s => s.some(t => t.includes('erfunden'))));

// Berechneter Zähler mit negativen Werten, einzelner Monat, lauter Nullen
mache('negativ', [v('r', 'Differenz', {t: 'r', g: 1})], {r: reihe(M(2025, 1), M(2026, 12), i => ({v: i % 5 * 20 - 50}))}, new Map, M(2026, 1), M(2026, 12), {schema: 'beere'});
mache('monat', [v('s', 'Strom')], {s: reihe(M(2026, 3), M(2026, 3), () => ({v: 7.25}))}, new Map, M(2026, 3), M(2026, 3));
mache('null', [v('s', 'Strom')], {s: reihe(M(2024, 1), M(2026, 12), () => ({v: 0}))}, new Map, M(2024, 1), M(2026, 12));
let text = ''; try { bericht({haus: 'x', V: [v('s', 'Strom')], D: {C: {s: new Map}, R: new Map}, von: 1, bis: 2}); } catch (e) { text = e.message; }
ok('Ohne Werte gibt es eine Meldung', text.includes('keine Werte'));
ok('Zeichenbreiten stimmen', Math.abs(new Pdf().breite('Zählerstand 1.234,5 m³', 10) - 103.39) < .2);
process.exit(schlecht);
