# Étape 2 — Comprendre et découper

## 1. Analyse du besoin

### Qui utilise l'outil ?

| Acteur | Ce qu'il attend | Ce qu'il craint |
|---|---|---|
| **Consultant CIR / CII / JEI** | Être prévenu vite d'un changement qui touche ses dossiers | Être noyé sous des alertes hors sujet |
| **Manager d'équipe** | Une synthèse périodique lisible, pour briefer l'équipe | Rater un changement majeur (ex. : taux, assiette) |
| **Expert / référent technique** | Valider ou rejeter une alerte, corriger son thème | Une IA « boîte noire » qu'il ne peut pas contrôler |

### Ce qu'est un « changement » dans notre système

Une **actualité du BOFiP** : un avis publié par l'administration fiscale à chaque modification
de sa doctrine. Chaque actualité a un identifiant (`ACTU-AAAA-NNNNN`), une date, une série
(BIC, IS, TVA…), un titre, un texte et un lien permanent. C'est l'unité qu'on qualifie.

> Légifrance (lois, décrets) est une seconde source à brancher ensuite : son accès passe par
> l'API officielle PISTE, qui demande une inscription. Le BOFiP suffit pour un premier parcours
> de bout en bout, et la doctrine fiscale reprend de toute façon les textes de loi.

### User stories prioritaires

1. *En tant que consultant CIR*, je reçois une alerte quand une actualité modifie les règles du CIR,
   avec le titre, la date, le lien vers le BOFiP et la raison de l'alerte.
2. *En tant que consultant*, je ne reçois **pas** d'alerte pour la TVA sur l'enseignement ou la taxe foncière.
3. *En tant qu'expert*, je peux marquer une alerte « utile / inutile » et corriger son thème :
   ce retour réentraîne le modèle (humain dans la boucle).
4. *En tant que manager*, je reçois chaque semaine une synthèse où chaque point cite sa source et sa date.

### Ce que disent les données (corpus collecté le 11/12/2026)

| Indicateur | Valeur |
|---|---|
| Actualités BOFiP disponibles | **2 811**, de 2012 à décembre 2026 |
| Repérées comme pertinentes par des mots-clés simples | **≈ 4 %** |
| Thèmes repérés (mots-clés) | CIR 49 · PI 43 · JEI 24 · CII 11 · Industrie verte 5 · Contrôle / rescrit 353 |
| Séries les plus fréquentes | BIC 412 · TVA 346 · IR 261 · FORM 234 · IF 206 · IS 202 |

**Conséquences pour le projet :**
- Les classes sont **très déséquilibrées** : environ 96 % de bruit. L'*accuracy* ne veut rien dire ;
  on mesurera la **précision**, le **rappel**, le **F1** et l'aire sous la courbe précision-rappel.
- Les mots-clés font des erreurs visibles. Ils retiennent par exemple le « crédit d'impôt apprentissage »
  ou le régime du mécénat, et confondent les thèmes CII et PI avec les textes CIR qui les citent.
  C'est la **baseline** que le ML devra battre.
- Certains thèmes ont très peu d'exemples (CII : 11, Industrie verte : 5). On devra regrouper
  des thèmes ou utiliser des méthodes adaptées aux petits volumes (embeddings + classifieur léger, *few-shot*).

## 2. Découpage en briques

| # | Brique | Rôle | Entrée → sortie | ML ? |
|---|---|---|---|---|
| B1 | **Collecte** | Récupérer les nouvelles actualités chaque jour | API open data → `data/raw/*.jsonl` | Non |
| B2 | **Stockage** | Historiser les textes, éviter les doublons | JSONL → base SQLite | Non |
| B3 | **Détection** | Repérer le nouveau et le modifié, filtrer les « modifications sans nouveauté doctrinale » | base → changements à qualifier | Règles |
| B4 | **Qualification d'importance** | Changement important / à surveiller / bruit + score de confiance | texte → classe + probabilité | **Oui, cœur ML** |
| B5 | **Routage thématique** | Quels thèmes, donc quels consultants | texte → {CIR, CII, JEI, PI, …} | **Oui** |
| B6 | **Explication** | Pourquoi l'alerte : passages et mots qui ont pesé | modèle → extraits surlignés | Oui (interprétabilité) |
| B7 | **Alertes + tableau de bord** | Afficher, filtrer, valider ou rejeter les alertes | qualifications → interface web | Non |
| B8 | **Synthèse périodique** | Résumé hebdomadaire sourcé | alertes de la semaine → rapport | Gabarit, puis LLM en option |
| B9 | **Boucle de retour** | Retours des experts → nouvelles annotations → réentraînement | clics → `data/annotations` | Oui (apprentissage continu) |

## 3. Priorisation : ce qu'on livre d'abord

> Règle d'or : une solution simple qui marche de bout en bout vaut mieux qu'une brique parfaite isolée.

| Version | Contenu | Objectif |
|---|---|---|
| **V0 : parcours de bout en bout** | B1 + B3 simple + B4 en baseline mots-clés + B7 minimal (liste des alertes) | Démontrer le parcours complet |
| **V1 : la brique ML** | Annotation de ≈ 450 textes, puis B4 avec TF-IDF + régression logistique, puis embeddings français (CamemBERT, sentence-transformers) ; B5 ; comparaison chiffrée avec la baseline | Avoir un modèle évalué, prêt pour la revue de mi-parcours |
| **V2 : la valeur métier** | B6 explications, B8 synthèse, B9 retours des experts, seuil d'alerte réglé pour une précision cible | Préparer la soutenance |
| *Bonus* | Source Légifrance (API PISTE), notifications par email, réglage des seuils par consultant | Si le temps le permet |

## 4. Préparation des données (fait)

| Élément | Détail |
|---|---|
| Source | [BOFiP Impôts — publications en vigueur](https://data.economie.gouv.fr/explore/dataset/bofip-vigueur/), Ministères économiques et financiers |
| Licence | **Licence Ouverte v2.0** (Etalab) : réutilisation libre avec mention de la source. Accès par l'API officielle, pas de *scraping* |
| Collecte | `python -m src.data.collect_bofip` → `data/raw/bofip_actualites.jsonl` (2 811 actualités) |
| Préparation | `python -m src.data.prepare` → nettoyage, dédoublonnage, pré-étiquetage par mots-clés, découpage |
| Découpage | **Temporel** : train 70 % (les plus anciennes), val 15 %, test 15 % (les plus récentes). C'est le cas réel : on prédit le futur à partir du passé, sans fuite d'information |
| Échantillon à annoter | `data/processed/a_annoter.csv` : **456 textes**, dont 106 candidats repérés par mots-clés, 150 cas difficiles (séries BIC/IS/BNC/CF non repérées) et 200 textes tirés au hasard |
| Annotation | Manuelle, selon le [guide d'annotation](guide-annotation.md). Une partie est annotée par deux personnes pour mesurer l'accord (kappa de Cohen) |

Les étiquettes par mots-clés servent **uniquement** à orienter l'échantillonnage et de baseline.
Ce ne sont jamais des données de vérité.

## 5. Risques identifiés

| Risque | Parade |
|---|---|
| Trop peu d'exemples positifs | Échantillonnage orienté ; embeddings pré-entraînés ; regroupement des thèmes rares |
| Annotations incohérentes entre membres | Guide d'annotation, double annotation sur 50 textes, calcul du kappa |
| Le périmètre métier exact de Leyton est mal connu | Faire valider la liste des thèmes lors de la première intervention de Leyton |
| Biais temporel (vocabulaire et dispositifs qui changent : CII réformé en 2025…) | Découpage temporel pour mesurer honnêtement ; réentraînement grâce à la boucle de retour |

## 6. Questions à poser à Leyton lors de la première intervention

1. Quels thèmes correspondent à de vraies équipes de consultants ? Faut-il ajouter des sujets hors BOFiP, comme les subventions ou le CICE ?
2. Qu'est-ce qui distingue, pour eux, une alerte « critique » d'une information « à surveiller » ?
3. Quel volume d'alertes par semaine est acceptable pour un consultant ?
4. Peuvent-ils nous fournir des exemples d'actualités passées qui ont réellement changé leurs recommandations ? Ce serait un jeu de test de grande valeur.
