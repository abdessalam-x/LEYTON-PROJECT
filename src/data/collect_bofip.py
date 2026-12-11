"""Collecte des « Actualités » du BOFiP via l'open data du ministère de l'Économie.

Source : jeu de données « BOFiP Impôts - publications en vigueur »
https://data.economie.gouv.fr/explore/dataset/bofip-vigueur/
Licence : Licence Ouverte / Open Licence v2.0 (Etalab) : réutilisation libre avec mention de la source.

Chaque « Actualité » annonce une modification de la doctrine fiscale : c'est
l'unité de « changement » que le copilote doit qualifier.

Usage :
    python -m src.data.collect_bofip            # toutes les actualités
    python -m src.data.collect_bofip --since 2024-01-01
"""
from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/bofip-vigueur/exports/json"
FIELDS = ["type", "titre", "debut_de_validite", "serie", "division",
          "identifiant_juridique", "permalien", "contenu"]
OUT = Path("data/raw/bofip_actualites.jsonl")


def fetch(since: str | None) -> list[dict]:
    where = 'type="Actualité"'
    if since:
        where += f' AND debut_de_validite >= date"{since}"'
    params = {"select": ",".join(FIELDS), "where": where, "order_by": "debut_de_validite"}
    url = f"{API}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "esisa-ml-veille-student-project"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", help="date minimale AAAA-MM-JJ")
    args = ap.parse_args()

    records = fetch(args.since)
    collected_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for r in records:
            r["source"] = "BOFiP"
            r["collected_at"] = collected_at
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(records)} actualités écrites dans {OUT}")


if __name__ == "__main__":
    main()
