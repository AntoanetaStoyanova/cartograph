---
type: reference
statut: fait
redige_le: 2026-12-26
---

# Plan de gouvernance des données

*Rédigé le 26 décembre 2026.*

Ce document dit, pour chaque donnée de Cartograph, ce qu'elle est, où elle se trouve et qui peut la lire. Il couvre les trois dépôts (`cartograph`, `cartograph-data`, `cartograph-prices`), le poste de développement et les services tiers. Les règles que le code applique aux données sont dans [regles-metier.md](regles-metier.md), les conditions des sources dans [veille.md](veille.md), les risques dans [risques.md](risques.md), la conformité dans [conformite.md](conformite.md).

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
| Inventaire des cartes physiques et photos | Poste local, `data/inventaire/` | CSV, JPEG | Propriétaire du projet | Propriétaire du projet ; les visuels des cartes restent à The Pokémon Company | Aucune |

Le reste de `data/` (résumés de run, Parquet téléchargés) et `logs/` suit le niveau des jeux ci-dessus. `data/` et `logs/` sont ignorés par Git.

## Services tiers

| Service | Ce qu'il détient |
| --- | --- |
| GitHub | Les trois dépôts, leurs Releases, artefacts, journaux et secrets ; prix et brut dans le dépôt privé |
| Backblaze B2 | La copie des Parquet de prix et de catalogue |
| cron-job.org | Un jeton GitHub limité au déclenchement de `Collecte`, et l'historique des réponses |
| healthchecks.io | Les signaux de début, de succès et d'échec de la collecte, sans donnée |

## Licences et base légale

Constats détaillés, sources et dates dans [veille.md](veille.md). Ce n'est pas un avis juridique.

| Sujet | Base | Ce que Cartograph en fait |
| --- | --- | --- |
| Code, workflows, documentation | Licence MIT ([`LICENSE`](../../LICENSE)) | Réutilisables avec la mention de licence |
| Catalogue TCGdex | Licence MIT de `tcgdex/cards-database`, © TCGdex | Republié avec attribution, sans images |
| Prix Cardmarket | Droit des bases de données (directive 96/9/CE) et conditions de Cardmarket | Collectés, jamais republiés |
| Prix TCGplayer | Conditions de TCGplayer, qui se dit propriétaire de ses prix | Collectés, jamais republiés, aucune valeur dérivée publiée |
| Valeurs estimées et variations publiées | Dérivées des prix Cardmarket : médianes par groupe de cartes, par paliers | Publiées ; le risque restant est accepté et coté dans la [matrice des risques](risques.md) (R1) et analysé dans la [check-list de conformité](conformite.md) |
| Marques et visuels Pokémon | Nintendo, Creatures, GAME FREAK | Avertissement dans le README ; images de cartes jamais publiées |
| RGPD | Règlement 2016/679, article 2, paragraphe 2, point c (activité strictement personnelle) | La collection ne quitte pas l'appareil ; le projet ne traite aucune donnée des testeurs. À revoir si une remontée de données est ajoutée |

## Rétention et suppression

Les prix, le brut, la base complète et la copie B2 sont gardés en entier jusqu'à la soutenance (septembre 2027). Avant le 28 octobre 2027, première expiration d'un jeton, décider de continuer la collecte, ou de l'arrêter et de supprimer prix et brut, copie B2 comprise (décidé le 26 décembre 2026).

| Jeu | Durée | Suppression |
| --- | --- | --- |
| `cards-*` publics | Le plus récent, celui du jour et ceux des lundis, sans limite | Automatique, par `Collecte` (R-COL-26) |
| `card-changes-*`, `sets-*`, `new-cards-*` | Sans limite | Aucune |
| Manifestes, échantillon, fixtures | Sans limite (historique Git) | Aucune |
| Artefact de collecte (résumé et log) | 7 jours | Automatique |
| Journaux Actions des trois dépôts | 90 jours | Automatique, réglage GitHub |
| `status.json` | Dernier run | Écrasé à chaque run |
| Valeurs par carte | Sans limite : une semaine publiée ne change plus (R-PRX-22) | Aucune |
| Releases `data-AAAA-MM` (prix et brut) | Jusqu'à la revue d'octobre 2027 | À la main |
| Copie B2 | Jusqu'à la revue d'octobre 2027 ; la copie n'efface rien | À la main, dans le bucket |
| `data/snapshots/`, `data/raw/`, base locale | Jusqu'à la revue d'octobre 2027 | À la main |
| `logs/` | Les 10 derniers fichiers de chaque programme | Automatique |
| Journal de collection | Au choix de la personne | Suppression du fichier sur son appareil |
| Inventaire et photos | Au choix | À la main |

La Release `catalogue` accepte 1 000 fichiers et en reçoit environ 2,5 par jour (92 le 26 décembre 2026). À 800, le catalogue passe à une Release par mois.

Une demande de suppression d'un testeur ne demande rien au projet : sa collection n'est que sur son appareil.

## Rôles et accès

| Rôle | Qui | Accès | Responsabilités |
| --- | --- | --- | --- |
| Propriétaire des données | Propriétaire du projet | Tout | Classer, publier, supprimer, gérer les jetons, traiter les alertes, tenir ce document |
| Automates | `Collecte`, `Qualité`, `Copie B2` | Ce que leurs jetons permettent | Collecter, contrôler, publier, copier |
| Testeurs | Cinq personnes, à partir de juin 2027 | Données publiques ; leur propre collection | Garder leur fichier de collection |
| Public | Tout le monde | Dépôts `cartograph` et `cartograph-data`, leurs Releases | Citer les sources |

Chaque jeton est limité à un dépôt ou au bucket. La liste, les droits et les dates d'expiration sont dans [`CONTRIBUTING.md`](../../CONTRIBUTING.md), section « Jetons et secrets ».

## Qualité

| Étage | Contrôles | En cas d'échec |
| --- | --- | --- |
| Collecte | Règles de la famille COL ; manifeste avec le SHA-256 de chaque fichier ; healthchecks.io | E-mail de healthchecks.io et de GitHub ; relance manuelle de `Collecte` |
| Base dbt | Contrats de colonnes, tests bloquants par défaut (R-QUA-01, R-QUA-03) | `Qualité` en échec, e-mail « Run failed » (R-QUA-14) |
| Données réelles | Complétude et couverture d'au moins 98 %, prix de deux jours au plus (R-QUA-07 à R-QUA-09) | Idem |
| Publication | Liste blanche de colonnes, export seulement si les tests sont verts (R-PRX-20, R-PRX-23) | Valeurs de la semaine non publiées ; `status.json` publié avec les tests échoués |
| Copie hors GitHub | `rclone check` après la copie, empreintes vérifiées à la restauration | `Copie B2` en échec, e-mail de GitHub |
| Code | `inv ci`, qui vérifie aussi que chaque règle est reliée à un test | Pull request non fusionnable |

Certains tests dbt ne sont que des avertissements : ils signalent un cas à regarder sans bloquer. La liste complète des règles et de leurs tests est dans [regles-metier.md](regles-metier.md).

## Écarts connus

Relevés le 26 décembre 2026, à corriger dans des lots à part.

- Les valeurs par carte et `status.json` sont publiés sans licence déclarée.
- L'historique des valeurs par carte n'est pas dans la copie B2 : sa seule autre version est la précédente, dans la même Release.
- Le journal de collection et l'inventaire avec ses photos n'ont aucune copie.
- Le tableau « Jetons et secrets » de `CONTRIBUTING.md` omet le jeton de cron-job.org (expire le 30 octobre 2027), décrit dans le README de `cartograph-data`.
- Le README de `cartograph-data` omet le droit `actions: write` de `PRICES_TOKEN`.
- Le secret `B2_ENDPOINT` de `cartograph-prices` ne sert à aucun workflow.
- Le seuil de 800 fichiers de la Release `catalogue` n'est surveillé par rien.
- Les avertissements dbt ne déclenchent aucune alerte et ne sont pas comptés dans `status.json`.

## Révisions

Ce document est revu à chaque porte, avec la veille. Un lot qui ajoute, déplace ou publie un jeu de données le met à jour dans la même pull request.

| Date | Changement |
| --- | --- |
| 26 décembre 2026 | Première version |
| 26 décembre 2026 | Renvois vers la matrice des risques et la check-list ; écart sur la relecture des conditions retiré (elles ont été relues les 8 et 9 décembre 2026) |
