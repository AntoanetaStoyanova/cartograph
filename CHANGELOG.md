## v0.16.1 (2026-12-26)

### Corrections

- mise à jour de dépendances vulnérables

### Documentation

- constat validé, SUR-02 terminé, risques R6 et R7 à jour
- dates d'expiration des jetons et contrôle cron-job.org (SUR-02)
- constat de la collecte au jour 60 (SUR-02)
- check-list de conformité validée, GOV-03 terminé
- matrice des risques validée et statut des valeurs dérivées précisé (GOV-03)
- liens vers les risques et la conformité, conditions relues alignées (GOV-03)
- log.md
- check-list de conformité, ISO 27018 et formulations impersonnelles (GOV-03)
- alertes Dependabot documentées et risque R12 mis à jour (GOV-03)
- calendrier recompté au 26 décembre
- matrice des risques et liste des lots expliqués (GOV-03)
- PGD validé, GOV-01 terminé
- PGD complété et relié au README et à CONTRIBUTING (GOV-01)
- plan de gouvernance des données, inventaire et classification (GOV-01)

## v0.16.0 (2026-12-26)

### Nouveautés

- fct_collection_value et règles de la collection (DBT-05)
- fct_collection, valeur et marge par exemplaire (DBT-05)
- stg_collection et contrôle de cohérence du journal de collection (DBT-05)

### Corrections

- retrait antérieur à l'acquisition refusé, carte inconnue du journal en avertissement (DBT-05)

### Documentation

- R-QUA-02 n'est plus le seul test en avertissement
- journal, revue de DBT-05
- journal de clôture DBT-05
- collection personnelle dans README et CONTRIBUTING (DBT-05)
- journal DBT-05, étape 3
- journal DBT-05, étape 2
- journal de clôture INF-02
- green-it, durée de Qualité avec l'export (INF-02)
- README, Release values des valeurs par carte (INF-02)
- publication des valeurs par carte et secours de l'historique figé (INF-02)

### Tests

- journal de collection d'exemple à prix fictifs (DBT-05)
- échantillon dbt avec deux semaines de prix fictifs (DBT-05)

### Maintenance

- **journal**: archive avant v0.16.0

## v0.15.0 (2026-12-24)

### Nouveautés

- export Parquet public avec figeage et refus sans tests verts (INF-02)
- tests de liste blanche et d'échelle du modèle public, règles R-PRX-20 et R-PRX-21 (INF-02)
- modèle public par carte avec valeur et fourchette en paliers de 5 % (INF-02)
- fourchette du groupe (value_low, value_high) dans mart_price_baseline (INF-02)

### Corrections

- produits aux cartes divergentes sans set ni série arbitraire (DBT-06)

### Documentation

- essai de publication des valeurs par carte (INF-02)
- journal de l'export public (INF-02)
- vocabulaire du staging dans la fiche métier (vue, qualify, null…)
- journal, plan INF-02 et étape 1 faite
- vocabulaire du fil de carte dans la fiche métier (grain, produit ambigu…)
- vocabulaire de base dans la fiche métier (TCGdex, Parquet, dbt…)
- limite firstEdition des replis code et niveau dans R-PRX-17 (DBT-06)

### Maintenance

- **journal**: archive avant v0.15.0

## v0.14.0 (2026-12-21)

### Nouveautés

- indices de tendance par portée, marché et finition (DBT-06)
- promo et none arrêtés à série × code, fiabilité de la valeur estimée (DBT-06)
- valeur estimée par set, rareté et finition avec repli (DBT-06)
- médiane hebdomadaire des prix par produit et finition (DBT-06)
- produits de référence par marché, set et rareté (DBT-06)
- finition reverse des cartes depuis les variantes TCGdex (DBT-06)

### Documentation

- règles métier DBT-06 validées, statut fait
- marts de prix privés dans CONTRIBUTING, journal de l'étape 7 (DBT-06)
- règles R-PRX-15 et R-PRX-16, journal de l'étape 3 (DBT-06)
- règles R-PRX-15 et R-PRX-16, journal de l'étape 3 (DBT-06)
- règles R-PRX-13 et R-PRX-14, journal de l'étape 2 (DBT-06)

### Tests

- ordre des niveaux de rareté dans chaque set (DBT-06)
- seuil et parts des tendances, règle R-PRX-18 (DBT-06)
- reverse_holo sans variante et colonnes de prix collecté dans les marts (DBT-06)

### Maintenance

- **journal**: archive avant v0.14.0
- DBT-06 étape 1, point ouvert firstEdition et wPromo

## v0.13.0 (2026-12-10)

### Nouveautés

- restauration vérifiée de la copie B2, bucket lu dans B2_BUCKET (INF-01)
- manifeste SHA-256 daté des snapshots pour la copie B2 (INF-01)
- statut public du run Qualité sans prix (INF-01)

### Corrections

- inv clean lit git ls-files -z, tests de finish et release sur contrôle ou push en échec
- **dbt**: int_rarity_unmapped ne propose plus le code none comme traduction
- PR de release lit tous les commits de develop (--paginate)
- PR de rareté supprime la branche vide si le PUT du seed échoue

### Documentation

- statut public, copie B2, restauration et jetons documentés (INF-01)
- statut public, copie B2, restauration et jetons documentés (INF-01)
- tcgplayer_prices sans liste fermée, macro et seed de rareté listés, test de complétude corrigé
- fix infrastructure descision

### Tests

- suivi compare à des valeurs fixes et au contenu du rapport
- échec dbt vérifié sur assert_broken seul (R-QUA-14)

### Maintenance

- **journal**: archive avant v0.13.0
- **journal**: audit du 2026-12-09

## v0.12.1 (2026-12-08)

### Corrections

- inv release borné au dernier tag, chemins git lus avec -z
- inv release saute les contrôles sans commit direct sur le code
- inv finish sans lint ni okflint, tests dbt sautés hors branche dbt

### Documentation

- inv finish et inv release plus rapides dans CONTRIBUTING (CI-05)
- journal, étape 12 de QUA-02 (mesure et documentation)
- contrat entre collecte et contrôle qualité, alertes et relance (QUA-02)
- minutes du workflow Qualité dans le bilan Green IT (QUA-02)
- journal, étape 11 de QUA-02 (règles métier)
- règles QUA-13 à 15 du contrôle qualité après collecte (QUA-02)
- journal, v0.12.0 sur main et PR vers main essayée (QUA-02)

### Maintenance

- **journal**: archive avant v0.12.1

## v0.12.0 (2026-12-08)

### Nouveautés

- PR de rareté qui reprend code et niveau de dbt, sans doublon si déjà dans develop (QUA-02)
- **dbt**: code traduit et niveau par règle proposés pour une rareté absente du seed (QUA-02)

### Documentation

- journal, étape 9 fusionnée dans develop (QUA-02)
- journal, étape 9 de QUA-02 (PR de rareté)
- journal, R-PRX-09 sur main et Qualité vert (QUA-02)

## v0.11.1 (2026-12-08)

### Corrections

- R-PRX-09 ne contrôle que les produits de la dernière collecte (QUA-02)

### Documentation

- journal, R-PRX-09 fusionnée dans develop (QUA-02)
- journal, R-PRX-09 bloque le run vert de Qualité (QUA-02)

### Maintenance

- **journal**: archive avant v0.11.1

## v0.11.0 (2026-12-07)

### Nouveautés

- PR develop vers main ouverte après une PR de rareté (QUA-02)

### Corrections

- la PR de rareté est un fix et décrit le parcours vers main (QUA-02)

### Maintenance

- **dbt**: rareté rare_shining

## v0.10.0 (2026-12-07)

### Nouveautés

- PR automatique pour les raretés absentes du seed (QUA-02)
- assert_rarity_mapped et rebuild tolérant (QUA-02)
- quarantaine des raretés absentes du seed (QUA-02)

### Documentation

- journal

### Tests

- sélection Dagster kind:dbt et rareté absente du seed (QUA-02)

## v0.9.0 (2026-12-07)

### Nouveautés

- inv rebuild exclut les tests donnees_reelles (QUA-02)
- inv dagster-check dans inv ci (ORC-03)
- module cartograph.orchestration, assets Dagster sur dbt (ORC-03)
- inv regles dans inv ci, R-COL-26 corrigée et règles sans test alignées (GOV-07)
- contrôle de traçabilité des règles métier, tâche inv regles (GOV-07)
- rapport de couverture des tests dbt, tâche inv couverture-tests (QUA-01)
- complétude des prix, couverture et fraîcheur de l'historique en tests dbt (QUA-01)
- couverture de l'historique et fraîcheur des prix en tests dbt (QUA-01)
- fct_price_snapshot incrémentale, rattrapage des jours manqués
- int_cardmarket_products et produits ambigus dans dim_cardfeat: int_cardmarket_products et produits ambigus dans dim_card
- marts dim_set et dim_card, hors TCG Pocket, rareté jointe
- int_rarity_mapping, code et niveau par nom de rareté
- seed rarity_levels, correspondance des raretés
- staging des prix TCGplayer par produit, finition et date
- staging des prix Cardmarket par produit, finition et date

### Corrections

- regles_contrat et citation sans test en écart dans inv regles (GOV-07)
- fct_price_history_status en vue et garde sur les arguments de inv dbt (QUA-01)
- dates de prix arrivées en retard chargées, exclusion de Pocket unifiée
- niveau vide réservé aux raretés hors échelle
- devise obligatoire dans le staging des prix

### Documentation

- durée de inv ci corrigée dans CONTRIBUTING (ORC-03)
- Dagster dans la veille, la spec maîtresse et CONTRIBUTING (ORC-03)
- inv rebuild exclut le tag donnees_reelles
- traçabilité des règles métier décrite dans README, CONTRIBUTING et roadmap (GOV-07)
- meta regles sur les modèles, seeds et tests singuliers dbt, R-QUA-06 sur tous les prix (GOV-07)
- meta regles sur les modèles de staging dbt (GOV-07)
- doc de plan de correction
- règles R-QUA-06 à R-QUA-10 et documentation des tests dbt (QUA-01)
- mise a jour du journal
- journal, GOV-06 clos et PR #41 fusionnée
- corrections de relecture du README et de CONTRIBUTING (GOV-06)
- liens vers les règles métier, identifiants R- et lot GOV-07 (GOV-06, étape 4)
- règles de rareté, d'historique et de qualité (GOV-06, étape 3)
- règles métier du catalogue et des prix (GOV-06, étape 2)
- DBT-04 clos, CI GitHub verte
- DBT-04 livré, comptes de la vraie base et documentation
- DBT-04 planifié
- DBT-03 clos, CI GitHub verte
- DBT-03 livré, contrôle de l'échelle des raretés
- DBT-03 planifié, correspondance des raretés
- DBT-02 clos, CI GitHub verte
- staging des prix documenté, prix de référence Cardmarket confirmé

### Tests

- matérialisation Dagster et code de sortie sur test dbt cassé (ORC-03)
- marqueur regle sur les tests Python reliés aux règles métier (GOV-07)
- test dbt non_negative sur les prix et reprise de R-HIS-02 (QUA-01)
- échantillon de prix fictifs et source tcgdex.prices

### Maintenance

- **journal**: archive avant v0.9.0
- groupe de dépendances orchestration (dagster, dagster-dbt) pour ORC-03
- Node 22 pour les hooks pre-commit

## v0.8.1 (2026-11-19)

### Corrections

- collecte qui garde les prix reçus avant une panne et journalise sous cartograph
- dbt lit removed_on, une carte retirée n'est plus courante

### Documentation

- suppression de l'ancien catalogue vérifiée, audit du 18 novembre clos
- aaudit du projet plus correction
- lot STO-01 clos, empreintes du catalogue vérifiées
- COL-05 livré et vérifié sur une exécution réelle

### Tests

- couverture des trouvailles de l'audit, logs des tests isolés

### Maintenance

- **journal**: archive avant v0.8.1

## v0.8.0 (2026-11-18)

### Nouveautés

- catalogue quotidien par fusion et fichier card-changes
- rotation des fiches hors prix, option --rotation
- fiches gardées par la collecte des prix et comparées au catalogue par empreinte
- repérage des cartes nouvelles, disparues et revenues par les listes de l'API
- empreinte de fiche et colonnes fingerprint et removed_on du catalogue

### Documentation

- catalogue quotidien et card-changes dans le README et la roadmap
- mise a jour journal
- lots DOC-01 et optimisation de la collecte clos
- lot CI-04 livré et renommé

## v0.7.0 (2026-11-18)

### Nouveautés

- inv clean et fichier .clean.
- inv clean et fichier .clean
- nettoyage des branches fusionnées
- alerte de version dans inv finish

### Documentation

- journal mise a jour
- invariants du dépôt

### Tests

- garde-fou contre les vrais prix dans les fixtures

### Maintenance

- **journal**: archive avant v0.7.0

## v0.6.0 (2026-11-17)

### Nouveautés

- staging dbt des sets datés et des nouvelles cartes

### Documentation

- regles métiers readme

## v0.5.0 (2026-11-17)

### Nouveautés

- sets collectés à chaque exécution

## v0.4.0 (2026-11-17)

### Nouveautés

- publier sets et nouvelles cartes dans la Release catalogue
- fiche et prix des nouvelles cartes le jour même
- **collect**: snapshot des sets avec date de sortie les jours du catalogue
- modèle stg_tcgdex__sets et analyse des changements du catalogue
- modèle stg_tcgdex__cards, une ligne par carte et par langue
- source dbt du catalogue et échantillon versionné pour inv ci
- tâche inv rebuild, base reconstruite depuis les Releases sans écraser l'ancienne en cas d'échec
- téléchargement des snapshots des Releases avec contrôle SHA-256
- inventaire des snapshots Parquet des Releases à rapatrier
- tâche inv dbt, lancée par inv ci, inv finish et inv release

### Corrections

- versionner l'échantillon Parquet lu par inv ci
- CI sans copie de .env.example, la variable GitHub suffit

### Réécritures

- renommer les colonnes de staging qui sont des mots-clés SQL

### Documentation

- Any toléré pour le JSON d'API non typé
- staging dbt et échantillon dans CONTRIBUTING, DBT-01 livré
- échantillon dbt, fiches corrigées par TCGdex
- spec et plan DBT-01, staging du catalogue
- inv rebuild dans CONTRIBUTING, STO-02 livré
- plan STO-02, reconstruction de la base
- projet dbt et inv dbt dans CONTRIBUTING
- journal du 16 novembre, CI-01 livré et FND-02 planifié

### Tests

- tests unitaires et contrats dbt sur le staging du catalogue

### Maintenance

- standard SQL vérifié par sqlfluff au commit, inv sql-fmt
- standard SQL vérifié par sqlfluff au commit, inv sql-fmt
- ignorer l'aperçu local des snapshots
- squelette dbt-duckdb (projet, profil DuckDB, couches)

## v0.3.1 (2026-11-16)

### Corrections

- variable TCGDEX_USER_AGENT passée aux contrôles de la CI

### Documentation

- CI, inv finish et protection des branches dans CONTRIBUTING et le README

### Maintenance

- ruleset de protection de develop et main
- inv release ouvre la pull request develop vers main avec le changelog
- tâche inv finish, contrôles, push et pull request vers develop
- workflow CI sur les pull requests, actionlint et zizmor au commit

## v0.3.0 (2026-11-15)

### Nouveautés

- lecture des lots de la roadmap et des jours travaillés pour le suivi

### Corrections

- suivi sans exécutions en cours, erreurs de gh visibles, couverture datée

### Réécritures

- temps de travail retiré des estimations du suivi

### Documentation

- corrections de la revue du dossier de veille
- veille technique et revue de veille à chaque porte
- veille légale, licences des modèles et conditions des services
- dossier de veille, sources et quotas revérifiés
- GOV-05 planifié, entrées P0-DEC et GOV-04 remises dans le journal
- bilan Green IT et lien vers la gouvernance dans le README
- calendrier révisé à chaque porte, dates des portes 1 à 3 validées
- plan gouvernance
- porte 0 franchie, neuf tests tranchés
- porte 0, durées réelles de novembre et replis vérifiés
- T9 passé, embeddings sur CPU en 15 minutes au plus sur un runner
- EMB-T9 revu, mesure sur runner seul et repli par indexation étalée
- COL-T2 passé, couverture française et variantes tranchées
- scan japonais par lecture du code et du numéro, limites notées
- avertissement, données et licence dans le README
- T5 passé, STO-03 clos
- manifeste quotidien décrit dans le README

### Maintenance

- licence MIT

## v0.2.1 (2026-11-09)

### Corrections

- résumé écrit après le catalogue, une collecte coupée ne perd plus le catalogue
- sélection des prix sans langue demandée ne lève plus d'erreur

### Réécritures

- table du catalogue déplacée dans snapshot.py, run.py réduit à l'orchestration
- sélection des produits à interroger déplacée dans prices.py
- latest_catalogue et bilan d'étape par défaut sortis de run.py

### Performances

- le jour du catalogue, prix tirés de ses fiches sans seconde passe sur l'API
- prix lisibles depuis les fiches du catalogue sans nouvel appel à l'API

### Documentation

- collecte du lundi en une seule passe, résumé après chaque étape
- collecte déclenchée par cron-job.org

### Maintenance

- schémas Mermaid gardés en local, hors git

## v0.2.0 (2026-10-30)

### Nouveautés

- tâche inv release. Commitizen et hook commit-msg

### Réécritures

- version lue dans pyproject.toml par importlib.metadata

### Documentation

- cycle de release et préfixes de commit dans CONTRIBUTING
- contrôles avant pull request, specs et plans locaux
- contrôles locaux et branches feature dans CONTRIBUTING

### Maintenance

- okflint pour les specs et plans (inv okflint)
- markdownlint et prettier au commit

## v0.1.0 (2026-10-30)

### Nouveautés

- manifeste quotidien sans prix (fichiers, Release, SHA-256, taille du dépôt)
- résumé Markdown de la collecte
- snapshots Parquet et commande inv collect (COL-02)
- client TCGdex COL-01 et cadrage des flux
- socle Python FND-01 (logs, beartype, langues)

### Corrections

- retire les vrais prix des fixtures TCGdex

### Réécritures

- résumé de collecte typé, doublons retirés et docstrings relues

### Documentation

- surveillance de la collecte dans le README
- note COL-T4, tcgdex/price-history écarté
- retour aux prix quotidiens
- retour aux prix quotidiens
- ORC-01 vérifié et collecte hebdomadaire

### Maintenance

- hooks pre-push retirés, blocage reporté à la CI GitHub
- hooks pre-commit et pre-push
- fins de ligne LF
- specs et plans gardés en local
- initial project structure from cruft template
