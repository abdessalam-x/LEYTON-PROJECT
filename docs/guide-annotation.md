# Guide d'annotation

Fichier à annoter : `data/processed/a_annoter.csv`. Lire le **titre**, puis le **contenu**, et ouvrir le
`permalien` en cas de doute. Remplir les colonnes `importance`, `themes`, `annotateur` et, si besoin, `commentaire`.

## Colonne `importance` (une seule valeur)

| Valeur | Sens | Effet dans l'outil | Exemples |
|---|---|---|---|
| **2 — critique** | Modifie une règle d'un dispositif suivi par Leyton : taux, assiette, éligibilité, plafond, obligation déclarative, date d'application | **Alerte** immédiate | Nouveau taux du CII ; dépenses de personnel retirées de l'assiette du CIR ; changement de conditions pour le statut JEI |
| **1 — à surveiller** | Concerne un dispositif suivi, sans changer la règle : précision mineure, rescrit d'application, mise à jour de liste, renumérotation | Mentionnée dans la **synthèse** seulement | Mise à jour de la liste des organismes de recherche ; rescrit d'application du CIR |
| **0 — bruit** | Hors périmètre Leyton, ou modification purement formelle | Ignorée | TVA sur l'enseignement ; taxe foncière ; « commentaires modifiés sans nouveauté doctrinale » |

## Colonne `themes` (plusieurs valeurs possibles, séparées par `|`, vide si importance = 0)

| Code | Périmètre |
|---|---|
| `CIR` | Crédit d'impôt recherche (art. 244 quater B CGI), agrément, jeunes docteurs |
| `CII` | Crédit d'impôt innovation |
| `JEI` | Jeunes entreprises innovantes, universitaires et de croissance (art. 44 sexies-0 A) |
| `PI` | Régime des revenus de la propriété industrielle : brevets, IP box (art. 238) |
| `INDUSTRIE_VERTE` | Crédit d'impôt investissement industries vertes (C3IV) |
| `CONTROLE` | Procédure de contrôle, rescrit, pénalités, si cela concerne les dispositifs ci-dessus |

## Règles

- En cas de doute entre deux niveaux, choisir le **plus élevé** et le signaler dans `commentaire`.
- Ne pas se fier à la colonne `kw_themes` : c'est la sortie de la baseline par mots-clés, pas une vérité.
- **Double annotation** : les 50 premières lignes sont annotées par deux membres, sans se concerter,
  pour calculer le kappa de Cohen. Les désaccords sont discutés et tranchés, et la décision est notée ici.

## Décisions prises (journal)

| Date | Cas | Décision |
|---|---|---|
| … | … | … |
