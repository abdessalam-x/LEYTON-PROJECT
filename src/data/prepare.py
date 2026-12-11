"""Préparation du corpus : nettoyage, pré-étiquetage faible et échantillon à annoter.

Entrée  : data/raw/bofip_actualites.jsonl  (produit par collect_bofip.py)
Sorties :
  data/processed/actualites.csv           corpus nettoyé + pré-étiquettes (pas encore la vérité terrain)
  data/processed/a_annoter.csv            échantillon stratifié à annoter à la main (cf. docs/guide-annotation.md)

Les pré-étiquettes par mots-clés servent à deux choses :
  1. orienter l'échantillonnage (sinon presque tout l'échantillon serait du bruit) ;
  2. constituer la *baseline* que la brique ML devra battre.
Elles ne sont PAS utilisées comme vérité terrain.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/bofip_actualites.jsonl")
OUT_DIR = Path("data/processed")

# Thèmes de routage (une équipe de consultants par thème). Motifs sur texte normalisé (sans accents, minuscules).
THEMES: dict[str, list[str]] = {
    "CIR": [r"credit d.?impot (en faveur de la )?recherche", r"\bcir\b", r"244 quater b",
            r"depenses de recherche", r"agrement.{0,40}recherche"],
    "CII": [r"credit d.?impot innovation", r"\bcii\b", r"depenses d.?innovation",
            r"prototype", r"244 quater b.{0,30}k"],
    "JEI": [r"jeune(s)? entreprise(s)? (innovante|universitaire|de croissance)", r"\bjei\b",
            r"44 sexies.?0 a"],
    "PI": [r"propriete industrielle", r"brevet", r"238 (bis|quater)", r"\bip box\b",
           r"concession de licence"],
    "INDUSTRIE_VERTE": [r"industrie(s)? verte", r"\bc3iv\b", r"244 quater i"],
    "CONTROLE": [r"rescrit", r"controle fiscal", r"procedure de controle", r"redressement"],
}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().replace("\u2019", "'")
    return re.sub(r"\s+", " ", text).strip()


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").replace("\u00a0", " ")).strip()


def keyword_themes(norm: str) -> list[str]:
    return [t for t, pats in THEMES.items() if any(re.search(p, norm) for p in pats)]


def main() -> None:
    df = pd.read_json(RAW, lines=True, dtype={"identifiant_juridique": str})
    df = df.drop_duplicates(subset=["identifiant_juridique"]).reset_index(drop=True)

    df["titre"] = df["titre"].map(clean)
    df["contenu"] = df["contenu"].map(clean)
    df["date"] = pd.to_datetime(df["debut_de_validite"], errors="coerce")
    df["nb_mots"] = df["contenu"].str.split().str.len()
    df["is_rescrit"] = df["titre"].str.contains("rescrit", case=False)

    norm = (df["titre"] + " " + df["contenu"]).map(normalize)
    df["kw_themes"] = norm.map(lambda s: "|".join(keyword_themes(s)))
    df["kw_pertinent"] = (df["kw_themes"].str.replace("CONTROLE", "").str.strip("|") != "").astype(int)

    # Découpage temporel : on entraîne sur le passé, on teste sur le plus récent (comme en production).
    df = df.sort_values("date").reset_index(drop=True)
    cut_val, cut_test = df["date"].quantile([0.70, 0.85])
    df["split"] = "train"
    df.loc[df["date"] > cut_val, "split"] = "val"
    df.loc[df["date"] > cut_test, "split"] = "test"

    cols = ["identifiant_juridique", "date", "serie", "division", "titre", "contenu",
            "nb_mots", "is_rescrit", "kw_themes", "kw_pertinent", "split", "permalien"]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df[cols].to_csv(OUT_DIR / "actualites.csv", index=False, encoding="utf-8")

    # Échantillon à annoter : tous les candidats pertinents selon les mots-clés (plafonnés)
    # + autant de textes de la série BIC/IS non détectés (cas difficiles) + du bruit aléatoire.
    pos = df[df.kw_pertinent == 1]
    pos = pos.sample(min(len(pos), 250), random_state=42)
    hard = df[(df.kw_pertinent == 0) & df.serie.isin(["BIC", "IS", "BNC", "CF"])]
    hard = hard.sample(min(len(hard), 150), random_state=42)
    rest = df.drop(pos.index.union(hard.index))
    noise = rest.sample(min(len(rest), 200), random_state=42)
    sample = pd.concat([pos, hard, noise]).sample(frac=1, random_state=42)
    sample = sample.assign(importance="", themes="", annotateur="", commentaire="")
    sample[["identifiant_juridique", "date", "serie", "titre", "contenu", "permalien",
            "kw_themes", "importance", "themes", "annotateur", "commentaire"]] \
        .to_csv(OUT_DIR / "a_annoter.csv", index=False, encoding="utf-8")

    print(f"Corpus : {len(df)} actualités, du {df.date.min():%Y-%m-%d} au {df.date.max():%Y-%m-%d}")
    print(f"Splits : {df.split.value_counts().to_dict()}")
    print(f"Pertinentes selon mots-clés : {df.kw_pertinent.sum()} ({df.kw_pertinent.mean():.1%})")
    print("Thèmes (mots-clés) :", df.kw_themes.str.split("|").explode().replace("", pd.NA).dropna()
          .value_counts().to_dict())
    print("Séries :", df.serie.value_counts().head(10).to_dict())
    print(f"Échantillon à annoter : {len(sample)} textes -> {OUT_DIR / 'a_annoter.csv'}")


if __name__ == "__main__":
    main()
