# Étape 1 — Lancement

## 1. Sujet choisi

**Sujet 3 : Copilote de veille réglementaire** (proposé par Leyton CognitX).

## 2. Pourquoi ce sujet

| Critère | Sujet 3 |
|---|---|
| Brique ML claire | Classification de texte (importance + routage), un problème ML bien posé |
| Évaluation mesurable | Précision / rappel / F1 sur un jeu annoté, comparaison avec une baseline |
| Données | Textes officiels **publics** (BOFiP, Légifrance) : pas de données confidentielles |
| Coût | Faible : modèles open source exécutables en local |
| Parcours de bout en bout faisable | Collecte → détection → classification → tableau de bord → synthèse |

## 3. Le besoin reformulé avec nos mots

Les consultants Leyton conseillent des entreprises sur le CIR, le CII et les subventions.
Quand la loi ou la doctrine fiscale change, leurs recommandations peuvent devenir fausses,
ce qui expose le client à un **redressement fiscal**. Aujourd'hui, ce suivi est manuel et dispersé.

Notre outil doit :
1. **Surveiller** les sources officielles et repérer ce qui est nouveau ou modifié ;
2. **Qualifier** chaque changement : important ou bruit ? quel thème ?
3. **Alerter** uniquement les consultants concernés, avec le texte source et sa date,
   et produire une **synthèse périodique**.

Contrainte principale : *trop d'alertes tue l'outil*, donc on privilégie la **précision**.

## 4. Vocabulaire métier

| Terme | Définition |
|---|---|
| CIR | Crédit d'Impôt Recherche : aide fiscale sur les dépenses de R&D |
| CII | Crédit d'Impôt Innovation : équivalent pour l'innovation des PME |
| JEI | Jeune Entreprise Innovante : statut ouvrant droit à des exonérations |
| BOFiP | Bulletin Officiel des Finances Publiques : doctrine fiscale de l'administration |
| Légifrance | Service public de diffusion du droit (lois, décrets, codes) |
| Rescrit | Prise de position formelle de l'administration sur une situation |
| Redressement fiscal | Correction imposée après un contrôle : le risque à éviter |

## 5. Première idée d'architecture (à affiner à l'étape 3)

```
[Collecteurs]      flux RSS / API Légifrance (PISTE) / pages BOFiP
      ↓
[Stockage]         textes + versions + métadonnées (date, source, URL)
      ↓
[Détection]        diff entre versions, déduplication
      ↓
[Qualification ML] importance (binaire) + thèmes (multi-label) + score de confiance
      ↓
[Alertes]          tableau de bord + notification aux consultants concernés
      ↓
[Synthèse]         résumé hebdomadaire, chaque point cité avec source et date
```

## 6. Checklist de lancement

- [x] Choix du sujet
- [x] Création du dépôt Git et de l'arborescence (`docs/`, `data/`, `src/`, `reports/`)
- [x] Premier README
- [ ] Compléter la composition de l'équipe dans le README
- [ ] Renommer le dépôt en `leyton-ml-gXX-sujet3` (une fois le numéro de groupe connu)
- [ ] Rendre le dépôt accessible à l'encadrant (public ou invitation)
- [ ] Inscrire le groupe sur le Google Sheet (une seule ligne par groupe)


➡️ Étape suivante : [02 — Comprendre et découper](02-comprendre-et-decouper.md)
