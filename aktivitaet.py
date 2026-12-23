"""Zeichnet die Beiträge der letzten 12 Monate als Punktraster. Je größer der Punkt, desto mehr Beiträge. Das Quadrat ist heute."""
import json
import math
from datetime import date
from pathlib import Path

ORT = Path(__file__).resolve().parent
ZEICHEN = json.loads((ORT / "data/schriftzeichen.json").read_text(encoding="utf-8"))
MONATE = ["Jan", "Feb", "März", "Apr", "Mai", "Juni", "Juli", "Aug", "Sep", "Okt", "Nov", "Dez"]
FARBEN = {
    "hell": {"punkt": "#0a1020", "leer": "#a9cbff", "heute": "#1668f5", "text": "#17305f"},
    "dunkel": {"punkt": "#ffffff", "leer": "#2c4a80", "heute": "#4d91ff", "text": "#a9cbff"},
}


def text(wort, x, y, groesse, farbe, einzeln=False):
    teile, k = [], groesse / 100
    for schluessel in (["h" + z for z in wort] if einzeln else ["t" + wort]):
        breite, pfad = ZEICHEN[schluessel]
        teile.append(f'<path fill="{farbe}" transform="translate({x:.1f} {y}) scale({k})" d="{pfad}"/>')
        x += breite * k
    return "".join(teile), x


def zeichnen(daten, f):
    wochen, b, h = daten["weeks"], 1760, 436
    g = b / len(wochen)
    r_max, oben = g * 0.42, 66
    hoechstens = max(t["count"] for w in wochen for t in w) or 1
    s, letzter = [], None
    heute = wochen[-1][-1]["date"]
    for i, woche in enumerate(wochen):
        monat = int(woche[0]["date"][5:7])
        if monat != letzter and letzter is not None and i < len(wochen) - 2:
            s.append(text(MONATE[monat - 1], i * g + 4, 34, 32, f["text"])[0])
        letzter = monat
        for tag in woche:
            zeile = (date.fromisoformat(tag["date"]).weekday() + 1) % 7
            x, y, n = (i + 0.5) * g, oben + (zeile + 0.5) * g, tag["count"]
            if tag["date"] == heute:
                a = g * 0.86
                s.append(f'<rect x="{x - a / 2:.1f}" y="{y - a / 2:.1f}" width="{a:.1f}" height="{a:.1f}" fill="{f["heute"]}"/>')
            elif n == 0:
                s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{f["leer"]}"/>')
            else:
                r = 4.5 + (r_max - 4.5) * math.log1p(n) / math.log1p(hoechstens)
                s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f["punkt"]}"/>')
    zahl = f'{daten["total"]:,}'.replace(",", ".")
    p, x = text(zahl, 0, 420, 118, f["punkt"], True)
    s.append(p)
    s.append(text("Beiträge auf GitHub in den letzten 12 Monaten", x + 24, 420, 40, f["text"])[0])
    rechts = b - ZEICHEN["theute"][0] * 0.4
    s.append(f'<rect x="{rechts - 42:.1f}" y="392" width="28" height="28" fill="{f["heute"]}"/>')
    s.append(text("heute", rechts, 420, 40, f["text"])[0])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{b}" height="{h}" viewBox="0 0 {b} {h}" role="img" '
            f'aria-label="{zahl} Beiträge auf GitHub in den letzten 12 Monaten">{"".join(s)}</svg>')


if __name__ == "__main__":
    daten = json.loads((ORT / "data/contributions.json").read_text(encoding="utf-8"))
    for name, farben in FARBEN.items():
        (ORT / f"assets/aktivitaet-{name}.svg").write_text(zeichnen(daten, farben), encoding="utf-8")
