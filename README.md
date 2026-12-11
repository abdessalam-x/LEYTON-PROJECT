# Copilote de veille réglementaire — Sujet 3

Projet industriel de Machine Learning · M1 Informatique · ESISA × Leyton CognitX · 2026–2027
Encadrement : Youssef Mekouar (ESISA)

## L'équipe

| Nom | Prénom | Classe | GitHub |
|-----|--------|--------|--------|
|Ben-Kaltoum|Abdessalam|Groupe B|https://github.com/abdessalam-x|
|Fatihi|Youssef|Groupe B||
| … | … | … | … |

## Le sujet en une phrase

Surveiller en continu les sources officielles (BOFiP, Légifrance, agences publiques),
**détecter les changements qui comptent vraiment** pour les dossiers CIR / CII,
et **alerter les bons consultants**, avec une synthèse périodique et toujours la source et sa date.

## Le parcours de la solution

```
Sources officielles → Collecte → Détection → Qualification (ML) → Alertes + synthèse
```

## La brique ML (piste initiale)

> *Comment la solution apprend-elle à distinguer un changement important du bruit, et à savoir qui il concerne ?*

1. **Classification d'importance** : un texte nouveau ou modifié est-il pertinent pour Leyton (CIR, CII, JEI, subventions…) ou est-ce du bruit ?
2. **Routage** : quels thèmes / quels consultants sont concernés (classification multi-label) ?
3. **Évaluation** : précision privilégiée (peu d'alertes, mais justes), rappel, F1, comparaison avec une baseline par mots-clés.

Détails : [01 — Lancement](docs/01-lancement.md) · [02 — Comprendre et découper](docs/02-comprendre-et-decouper.md) · [Guide d'annotation](docs/guide-annotation.md)

## Démarrage rapide

```bash
pip install -r requirements.txt
python -m src.data.collect_bofip   # collecte des actualités BOFiP (open data, Licence Ouverte v2.0)
python -m src.data.prepare         # nettoyage, découpage temporel, échantillon à annoter
```

## Organisation du dépôt

```
├── README.md    l'équipe, le sujet, la démo
├── docs/        cadrage, architecture
├── data/        données (textes officiels publics, annotations)
├── src/         le code
└── reports/     rapports
```

## Démo

*À venir.*

## Règles du projet

- Données publiques, fictives ou anonymisées uniquement ; conditions d'utilisation des sites respectées.
- Humain dans la boucle : l'IA propose, le consultant décide.
- Aucune clé d'API dans le dépôt (voir `.gitignore`).
- Usage d'IA générative déclaré.
