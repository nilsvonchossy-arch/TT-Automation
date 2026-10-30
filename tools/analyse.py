#!/usr/bin/env python3
"""Wochenanalyse: Welche Hooks und Formate gewinnen, was wird neu geschnitten, wie weit ist das Ziel?

Liest daten/video-kpis.csv (eine Zeile pro Video, Werte aus TikTok Studio → Analysen) und schreibt
einen Bericht nach daten/berichte/wochenbericht-<datum>.md.

  python3 tools/analyse.py                  # alle Daten, Fokus letzte 7 Tage
  python3 tools/analyse.py --tage 14
  python3 tools/analyse.py --konto AT       # nur ein Konto

Spalten der CSV:
  datum (JJJJ-MM-TT), konto (DE/AT), video_id, typ (CRP/SHOP), hook, laenge_s, views, avg_watch_s, vollstaendig_prozent,
  bindung_3s_prozent, likes, kommentare, shares, saves, neue_follower, produktklicks, bestellungen,
  provision_eur, crp_eur
"""
from __future__ import annotations

import argparse
import csv
import re
import statistics
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CSV_DATEI = REPO / "daten" / "video-kpis.csv"
BERICHTE = REPO / "daten" / "berichte"
HOOKS = REPO / "02_30-Hooks.md"

# Richtwerte aus 04_30-Tage-Posting-Plan.md
ZIELE = {"bindung_3s": 60.0, "watch_ratio": 0.40, "interaktion_1000": 10.0, "follower_1000": 3.0,
         "klickrate": 1.0, "kaufrate": 3.0}
TAGESZIEL = 1000.0


def zahl(wert: str) -> float:
    try:
        return float((wert or "0").replace(",", ".").replace("%", "").replace("€", "").strip() or 0)
    except ValueError:
        return 0.0


def euro(x: float) -> str:
    return f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def tausender(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


def dez(x: float, stellen: int = 1) -> str:
    return f"{x:.{stellen}f}".replace(".", ",")


def hook_typen() -> dict[str, str]:
    """Hook-Nummer → Typ (Überschrift der Gruppe in 02_30-Hooks.md)."""
    typen, aktuell = {}, "?"
    if HOOKS.exists():
        for zeile in HOOKS.read_text(encoding="utf-8").splitlines():
            if zeile.startswith("### "):
                aktuell = zeile[4:].strip()
            m = re.match(r"\| (\d+) \|", zeile)
            if m:
                typen[m.group(1)] = aktuell
    return typen


def kennzahlen(z: dict) -> dict:
    views = zahl(z.get("views"))
    laenge = zahl(z.get("laenge_s")) or 1.0
    klicks = zahl(z.get("produktklicks"))
    k = {
        "views": views,
        "bindung_3s": zahl(z.get("bindung_3s_prozent")),
        "watch_ratio": zahl(z.get("avg_watch_s")) / laenge,
        "interaktion_1000": (zahl(z.get("shares")) + zahl(z.get("saves"))) / views * 1000 if views else 0.0,
        "follower_1000": zahl(z.get("neue_follower")) / views * 1000 if views else 0.0,
        "klickrate": klicks / views * 100 if views else 0.0,
        "kaufrate": zahl(z.get("bestellungen")) / klicks * 100 if klicks else 0.0,
        "euro": zahl(z.get("provision_eur")) + zahl(z.get("crp_eur")),
    }
    k["euro_1000"] = k["euro"] / views * 1000 if views else 0.0
    basis = ["bindung_3s", "watch_ratio", "interaktion_1000", "follower_1000"]
    k["punkte"] = statistics.mean(min(k[n] / ZIELE[n], 2.0) for n in basis) * 100
    return k


def diagnose(z: dict, k: dict) -> str:
    if k["bindung_3s"] and k["bindung_3s"] < ZIELE["bindung_3s"]:
        return "Hook schwach → Bewegung im ersten Bild, Problem sofort zeigen, Hook-Baukasten"
    if k["watch_ratio"] < ZIELE["watch_ratio"]:
        return "Mitte zieht sich → kürzere Sätze, schnellere Schnitte, Nachher früher anteasern"
    if z.get("typ", "").upper() == "SHOP" and k["klickrate"] < ZIELE["klickrate"]:
        return "wenig Produktklicks → Produkt in Sek. 0–2 zeigen, Preis nennen"
    if z.get("typ", "").upper() == "SHOP" and k["klicks_ok"] and k["kaufrate"] < ZIELE["kaufrate"]:
        return "Klicks ohne Käufe → Preis, Bewertungen, Lieferzeit prüfen oder Produkt wechseln"
    if k["follower_1000"] < ZIELE["follower_1000"]:
        return "kaum neue Follower → Serie starten („Teil 2“), klarer Grund zum Folgen"
    return "solide – Thema behalten"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tage", type=int, default=7, help="Zeitraum für Tageswerte und Hochrechnung")
    ap.add_argument("--datei", type=Path, default=CSV_DATEI)
    ap.add_argument("--ausgabe", type=Path, help="Bericht-Datei (Standard: daten/berichte/wochenbericht-<datum>.md)")
    ap.add_argument("--konto", help="nur dieses Konto auswerten (z. B. DE oder AT)")
    args = ap.parse_args()
    with args.datei.open(encoding="utf-8") as f:
        zeilen = [z for z in csv.DictReader(f) if z.get("video_id")]
    if args.konto:
        zeilen = [z for z in zeilen if (z.get("konto") or "").strip().upper() == args.konto.upper()]
    if not zeilen:
        print("Noch keine Daten in", args.datei, f"(Konto {args.konto})" if args.konto else "")
        return
    typen = hook_typen()
    for z in zeilen:
        z["_k"] = kennzahlen(z)
        z["_k"]["klicks_ok"] = zahl(z.get("produktklicks")) >= 20
        z["_hooktyp"] = typen.get((z.get("hook") or "").lstrip("#H"), "ohne Hook-Nr.")
    letzte = max(date.fromisoformat(z["datum"]) for z in zeilen)
    seit = letzte - timedelta(days=args.tage - 1)
    zeitraum = [z for z in zeilen if date.fromisoformat(z["datum"]) >= seit]
    tage = min(args.tage, (letzte - min(date.fromisoformat(z["datum"]) for z in zeitraum)).days + 1)
    views_tag = sum(z["_k"]["views"] for z in zeitraum) / tage
    euro_tag = sum(z["_k"]["euro"] for z in zeitraum) / tage
    wert_1000 = euro_tag / views_tag * 1000 if views_tag else 0.0
    bericht = [f"# Wochenbericht{' ' + args.konto.upper() if args.konto else ''} bis {letzte:%d.%m.%Y}", "",
               f"Zeitraum: {tage} Tage ({len(zeitraum)} Videos). Gesamtdaten: {len(zeilen)} Videos. "
               "Views = Stand ca. 7 Tage nach dem Posten.", "",
               "## Stand zum Ziel", "",
               f"- Views pro Tag: **{tausender(views_tag)}**",
               f"- Einnahmen pro Tag: **{euro(euro_tag)}**",
               f"- Wert pro 1.000 Views (gemischt): **{euro(wert_1000)}**"]
    if wert_1000:
        bericht.append(f"- Bei diesem Wert brauchst du für {euro(TAGESZIEL)}/Tag rund "
                       f"**{tausender(TAGESZIEL / wert_1000 * 1000)} Views pro Tag**")
    for typ in ("CRP", "SHOP"):
        teil = [z for z in zeitraum if z.get("typ", "").upper() == typ]
        if teil:
            v = sum(z["_k"]["views"] for z in teil)
            e = sum(z["_k"]["euro"] for z in teil)
            bericht.append(f"- {typ}: {len(teil)} Videos, {tausender(v)} Views, {euro(e)}"
                           + (f", {euro(e / v * 1000)} pro 1.000 Views" if v else ""))
    shop = [z for z in zeitraum if z.get("typ", "").upper() == "SHOP"]
    if shop:
        klicks = sum(zahl(z.get("produktklicks")) for z in shop)
        views = sum(z["_k"]["views"] for z in shop)
        bestell = sum(zahl(z.get("bestellungen")) for z in shop)
        bericht += ["", "## Shop-Trichter", "",
                    f"- Klickrate: **{dez(klicks / views * 100, 2)} %** (Ziel ≥ {dez(ZIELE['klickrate'])} %)"
                    if views else "- Klickrate: –",
                    f"- Kaufrate: **{dez(bestell / klicks * 100)} %** (Ziel ≥ {dez(ZIELE['kaufrate'])} %)"
                    if klicks else "- Kaufrate: –"]
    gruppen: dict[str, list] = {}
    for z in zeilen:
        gruppen.setdefault(z["_hooktyp"], []).append(z)
    bericht += ["", "## Hook-Typen (alle Daten)", "", "| Hook-Typ | Videos | Ø Views | Ø Bindung 3 Sek. | Ø Punkte |",
                "|---|---|---|---|---|"]
    for typ, gruppe in sorted(gruppen.items(), key=lambda g: -statistics.mean(z["_k"]["punkte"] for z in g[1])):
        bericht.append(f"| {typ} | {len(gruppe)} | {tausender(statistics.mean(z['_k']['views'] for z in gruppe))} | "
                       f"{statistics.mean(z['_k']['bindung_3s'] for z in gruppe):.0f} % | "
                       f"{statistics.mean(z['_k']['punkte'] for z in gruppe):.0f} |")
    sortiert = sorted(zeitraum, key=lambda z: z["_k"]["punkte"], reverse=True)
    n = max(1, round(len(sortiert) * 0.2))
    median_views = statistics.median(z["_k"]["views"] for z in zeitraum)
    gewinner = [z for z in sortiert[:n] if z["_k"]["views"] >= median_views] or sortiert[:1]
    verlierer = sortiert[-n:] if len(sortiert) > n else []
    bericht += ["", "## Gewinner → nächste Woche verdoppeln", ""]
    for z in gewinner:
        aktion = "5 neue Varianten mit anderen Hooks drehen" if z.get("typ", "").upper() == "SHOP" \
            else "Remake mit neuem Hook + Teil 2 als Serie"
        bericht.append(f"- **{z['video_id']}** ({tausender(z['_k']['views'])} Views, Punkte {z['_k']['punkte']:.0f}, "
                       f"Hook-Typ {z['_hooktyp']}): {aktion}")
    if verlierer:
        bericht += ["", "## Schwächste Videos → Diagnose", ""]
        bericht += [f"- **{z['video_id']}** ({tausender(z['_k']['views'])} Views): {diagnose(z, z['_k'])}"
                    for z in verlierer]
    bericht += ["", "## Alle Videos im Zeitraum", "",
                "| Video | Typ | Views | Bindung 3 s | Ø gesehen | Saves+Shares/1.000 | Follower/1.000 | Klickrate | € |",
                "|---|---|---|---|---|---|---|---|---|"]
    for z in sortiert:
        k = z["_k"]
        bericht.append(f"| {z['video_id']} | {z.get('typ', '')} | {tausender(k['views'])} | {k['bindung_3s']:.0f} % | "
                       f"{k['watch_ratio'] * 100:.0f} % | {dez(k['interaktion_1000'])} | {dez(k['follower_1000'])} | "
                       f"{dez(k['klickrate'], 2)} % | {euro(k['euro'])} |")
    name = f"wochenbericht-{args.konto.lower() + '-' if args.konto else ''}{letzte:%Y-%m-%d}.md"
    ziel = args.ausgabe or BERICHTE / name
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text("\n".join(bericht) + "\n", encoding="utf-8")
    print(f"{len(zeitraum)} Videos ausgewertet · {euro(euro_tag)}/Tag · {tausender(views_tag)} Views/Tag → {ziel}")


if __name__ == "__main__":
    main()
