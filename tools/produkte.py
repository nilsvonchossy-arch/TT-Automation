#!/usr/bin/env python3
"""Produktbewertung für den TikTok Shop (Affiliate).

Liest daten/produkte.csv, rechnet Provision pro Verkauf und den erwarteten Wert pro 1.000 Views,
prüft die Pflichtkriterien aus 01_Nischen-Analyse.md und schreibt ein Ranking nach
daten/produkt-ranking.md.

  python3 tools/produkte.py
  python3 tools/produkte.py --markt AT                                   # nur Produkte für den AT-Shop
  python3 tools/produkte.py --klickrate 1.5 --kaufrate 5 --retouren 10   # Annahmen in Prozent

Spalten der CSV (leer lassen, was du noch nicht weißt):
  id, name, kategorie, markt (DE, AT oder DE+AT), link, preis_eur, provision_prozent, bewertung, verkauft,
  sample (ja/nein), lieferzeit_tage, demo_3s (1–5: wie gut sieht man die Wirkung in 3 Sek.?), passt_zu,
  status, notizen
"""
from __future__ import annotations

import argparse
import csv
import math
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CSV_DATEI = REPO / "daten" / "produkte.csv"
RANKING = REPO / "daten" / "produkt-ranking.md"

PFLICHT = {"bewertung": 4.5, "provision_prozent": 12.0, "preis_min": 10.0, "preis_max": 40.0, "demo_3s": 3}


def zahl(wert: str) -> float | None:
    wert = (wert or "").strip().replace("€", "").replace("%", "").replace(",", ".")
    try:
        return float(wert)
    except ValueError:
        return None


def euro(x: float) -> str:
    return f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def tausender(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".") if math.isfinite(x) else "–"


def prozent(x: float) -> str:
    return f"{x:g}".replace(".", ",") + " %"


def bewerten(p: dict, klickrate: float, kaufrate: float, retouren: float) -> dict:
    preis, prov = zahl(p.get("preis_eur")), zahl(p.get("provision_prozent"))
    bew, verkauft = zahl(p.get("bewertung")), zahl(p.get("verkauft"))
    demo, liefer = zahl(p.get("demo_3s")), zahl(p.get("lieferzeit_tage"))
    fehlend = [k for k, v in (("Preis", preis), ("Provision", prov), ("Bewertung", bew), ("Demo", demo)) if v is None]
    if fehlend:
        return {**p, "gruppe": "offen", "grund": "fehlt: " + ", ".join(fehlend)}
    gruende = []
    if bew < PFLICHT["bewertung"]:
        gruende.append(f"Bewertung {bew:.1f} < {PFLICHT['bewertung']}")
    if prov < PFLICHT["provision_prozent"]:
        gruende.append(f"Provision {prov:.0f} % < {PFLICHT['provision_prozent']:.0f} %")
    if not PFLICHT["preis_min"] <= preis <= PFLICHT["preis_max"]:
        gruende.append(f"Preis {euro(preis)} außerhalb 10–40 €")
    if demo < PFLICHT["demo_3s"]:
        gruende.append(f"Wirkung schlecht zeigbar ({demo:.0f}/5)")
    pro_verkauf = preis * prov / 100 * (1 - retouren / 100)
    wert_1000 = pro_verkauf * 1000 * klickrate / 100 * kaufrate / 100
    punkte = (min(wert_1000 / 6.0, 1.0) * 35 + demo / 5 * 20 + max(0.0, min((bew - 4.0) / 1.0, 1.0)) * 15
              + min(math.log10((verkauft or 0) + 1) / 4, 1.0) * 15
              + (10 if (p.get("sample") or "").strip().lower() in {"ja", "j", "yes", "x"} else 0)
              + (5 if liefer is not None and liefer <= 5 else 2 if liefer is not None and liefer <= 10 else 0))
    return {**p, "gruppe": "raus" if gruende else "ok", "grund": "; ".join(gruende), "pro_verkauf": pro_verkauf,
            "wert_1000": wert_1000, "punkte": punkte,
            "views_100": 100 / wert_1000 * 1000 if wert_1000 else float("inf")}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--klickrate", type=float, default=1.5, help="Produktklicks pro View in %% (Standard 1,5)")
    ap.add_argument("--kaufrate", type=float, default=5.0, help="Käufe pro Klick in %% (Standard 5)")
    ap.add_argument("--retouren", type=float, default=10.0, help="Retouren/Stornos in %% (Standard 10)")
    ap.add_argument("--datei", type=Path, default=CSV_DATEI, help="Produkt-CSV")
    ap.add_argument("--ausgabe", type=Path, help="Ranking-Datei (Standard: daten/produkt-ranking[-<markt>].md)")
    ap.add_argument("--markt", help="nur Produkte für diesen Shop-Markt (DE oder AT)")
    args = ap.parse_args()
    with args.datei.open(encoding="utf-8") as f:
        zeilen_csv = list(csv.DictReader(f))
    if args.markt:
        zeilen_csv = [z for z in zeilen_csv
                      if not (z.get("markt") or "").strip() or args.markt.upper() in z["markt"].upper()]
    ausgabe = args.ausgabe or (RANKING.with_name(f"produkt-ranking-{args.markt.lower()}.md") if args.markt
                               else RANKING)
    produkte = [bewerten(z, args.klickrate, args.kaufrate, args.retouren) for z in zeilen_csv]
    ok = sorted((p for p in produkte if p["gruppe"] == "ok"), key=lambda p: p["punkte"], reverse=True)
    raus = [p for p in produkte if p["gruppe"] == "raus"]
    offen = [p for p in produkte if p["gruppe"] == "offen"]
    titel = f"Produkt-Ranking {args.markt.upper()}" if args.markt else "Produkt-Ranking"
    zeilen = [f"# {titel} ({date.today():%d.%m.%Y})", "",
              f"Annahmen: Klickrate {prozent(args.klickrate)}, Kaufrate {prozent(args.kaufrate)}, "
              f"Retouren {prozent(args.retouren)}. "
              "Erzeugt mit `python3 tools/produkte.py` aus `daten/produkte.csv`.", "",
              "## Empfohlen (erfüllt alle Pflichtkriterien)", ""]
    if ok:
        zeilen += ["| Rang | Produkt | Preis | Provision | € pro Verkauf | € pro 1.000 Views | Views für 100 €/Tag | "
                   "Punkte | Passt zu |", "|---|---|---|---|---|---|---|---|---|"]
        for i, p in enumerate(ok, 1):
            zeilen.append(f"| {i} | {p['name']} | {euro(zahl(p['preis_eur']))} | {zahl(p['provision_prozent']):.0f} % | "
                          f"{euro(p['pro_verkauf'])} | {euro(p['wert_1000'])} | {tausender(p['views_100'])} | "
                          f"{p['punkte']:.0f} | {p.get('passt_zu', '')} |")
    else:
        zeilen.append("_Noch kein Produkt mit vollständigen Daten._")
    if raus:
        zeilen += ["", "## Aussortiert", "", "| Produkt | Grund |", "|---|---|"]
        zeilen += [f"| {p['name']} | {p['grund']} |" for p in raus]
    if offen:
        zeilen += ["", "## Noch zu recherchieren (im Shop-Marktplatz suchen)", "",
                   "| ID | Produkt | Suchbegriff / Notiz | Passt zu | Fehlt |", "|---|---|---|---|---|"]
        zeilen += [f"| {p['id']} | {p['name']} | {p.get('notizen', '')} | {p.get('passt_zu', '')} | "
                   f"{p['grund'].removeprefix('fehlt: ')} |" for p in offen]
    ausgabe.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    print(f"{len(ok)} empfohlen, {len(raus)} aussortiert, {len(offen)} offen → {ausgabe}")


if __name__ == "__main__":
    main()
