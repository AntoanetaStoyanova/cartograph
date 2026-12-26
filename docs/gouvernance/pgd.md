---
type: reference
statut: en cours
redige_le: 2026-12-26
---

# Plan de gouvernance des données

*Rédigé le 26 décembre 2026.*

Ce document dit, pour chaque donnée de Cartograph, ce qu'elle est, où elle se trouve et qui peut la lire. Il couvre les trois dépôts (`cartograph`, `cartograph-data`, `cartograph-prices`), le poste de développement et les services tiers. Les règles que le code applique aux données sont dans [regles-metier.md](regles-metier.md), les conditions des sources dans [veille.md](veille.md).

## Niveaux de classification

| Niveau | Contenu | Règle de diffusion |
| --- | --- | --- |
| Public | Catalogue, données dérivées sans prix collecté, code, données d'exemple inventées | Publié librement, avec la mention de la source |
| Privé | Prix collectés, réponses brutes de l'API et tout ce qui les contient | Jamais publié : dépôt privé, poste local et copie privée seulement |
| Personnel | Collection, inventaire et photos des cartes | Reste sur l'appareil de la personne ; jamais publié ni envoyé |
| Secret | Jetons, clés, adresse de ping | Secrets GitHub, `.env` ignoré par Git, réglages du service tiers ; jamais dans un fichier versionné |

Un fichier qui mélange deux niveaux prend le plus restrictif : le JSON brut contient des prix, il est privé.

## Inventaire

### Données publiques

| Jeu | Emplacement | Format | Producteur | Licence | Copie |
| --- | --- | --- | --- | --- | --- |
| Catalogue : `cards-*`, `card-changes-*`, `sets-*`, `new-cards-*` | Release `catalogue` de `cartograph-data` | Parquet | `Collecte` | MIT, © TCGdex | B2, poste local |
| Manifestes de collecte (statuts, tailles, empreintes) | `cartograph-data`, `manifest/AAAA/` | JSON versionné | `Collecte` | MIT | Historique Git |
| Résumé et log d'une collecte, sans prix | Artefact et journal Actions de `cartograph-data` | JSON, texte | `Collecte` | MIT | Aucune |
| Statut qualité (dates, nombres et noms des tests échoués) | Release `status` de `cartograph-data` | `status.json` | `Qualité` | Non déclarée | Aucune |
| Valeurs estimées par carte, par paliers, et leur version précédente | Release `values` de `cartograph-data` | Parquet | `Qualité`, si les tests sont verts | Non déclarée | Version précédente dans la même Release |
| Échantillon : extrait du catalogue, prix et collection inventés | `cartograph`, `dbt/sample/` | Parquet versionné | À la main | MIT (catalogue © TCGdex) | Historique Git |
| Fixtures de test, à prix fictifs | `cartograph`, `tests/fixtures/` | JSON versionné | À la main | MIT (données TCGdex) | Historique Git |

### Données privées

| Jeu | Emplacement | Format | Producteur | Droits | Copie |
| --- | --- | --- | --- | --- | --- |
| Prix Cardmarket et TCGplayer : `prices-*` | Releases `data-AAAA-MM` de `cartograph-prices` | Parquet | `Collecte` | Cardmarket et TCGplayer ; aucune licence de réutilisation | B2, poste local |
| Réponses brutes de l'API (prix compris) | Releases `data-AAAA-MM` ; `data/raw/` en cas de collecte locale | JSON gzip | `Collecte` | Idem | Aucune |
| Base complète | Poste local, `data/cartograph.duckdb` ; reconstruite puis perdue à chaque run de `Qualité` | DuckDB | dbt | Idem | Aucune, reconstruite depuis les Parquet |
| Copie hors GitHub des Parquet de prix et de catalogue, avec `manifest.json` | Bucket privé Backblaze B2 | Parquet, JSON | `Copie B2`, le 5 du mois | Idem | — |
| Journaux des runs `Qualité` et `Copie B2` | Actions de `cartograph-prices` | Texte | GitHub | — | Aucune |

### Données personnelles

| Jeu | Emplacement | Format | Producteur | Propriétaire | Copie |
| --- | --- | --- | --- | --- | --- |
| Journal de collection (achats, prix payés, retraits) | Fichier local hors dépôt, désigné par `collection_path` ; sur l'appareil pour l'application (à venir) | Parquet | La personne | La personne | Aucune |
| Inventaire des cartes physiques et photos | Poste local, `data/inventaire/` | CSV, JPEG | Antoaneta | Antoaneta ; les visuels des cartes restent à The Pokémon Company | Aucune |

Le reste de `data/` (résumés de run, Parquet téléchargés) et `logs/` suit le niveau des jeux ci-dessus. `data/` et `logs/` sont ignorés par Git.

## Services tiers

| Service | Ce qu'il détient |
| --- | --- |
| GitHub | Les trois dépôts, leurs Releases, artefacts, journaux et secrets ; prix et brut dans le dépôt privé |
| Backblaze B2 | La copie des Parquet de prix et de catalogue |
| cron-job.org | Un jeton GitHub limité au déclenchement de `Collecte`, et l'historique des réponses |
| healthchecks.io | Les signaux de début, de succès et d'échec de la collecte, sans donnée |
