# Journal — cartograph

> **Usage — Claude Code** : ce fichier trace l'avancement du projet session par session —
> ce qui a été fait et ce qu'il reste à faire. Contrairement à `CURRENT.md` (état du code
> au moment d'une review), ce journal suit les décisions, les documents créés et les étapes
> franchies. Ajoute une entrée en haut (sous ce bloc) à chaque session de travail
> significative. Ne supprime pas les entrées précédentes.
>
> Format d'une entrée :
>
> ## [YYYY-MM-DD] — <titre court de la session>
> ### Fait
> - ce qui a été fait
>
> ### Reste à faire
> - ce qu'il reste à faire
>
> ### Références
> - fichiers, specs, plans

---

## [2026-12-10] — INF-01 : statut publié, copie B2 vérifiée

### Fait

- Session ouverte (`/workspace-init`).
- INF-01 étape 2 terminée (`../docs/plans/lot-inf-01-copie-statut.md`) : Release `status` créée dans `cartograph-data` (hors « Latest ») ; `quality.yml` propre à `actionlint` et `zizmor` ; vrais runs `code_ref=develop` vert (48504291362, 109 réussis) et rouge (48505189997, `assert_broken` sur branche jetable supprimée) : `status.json` publié, verdict rouge gardé, aucun message.
- INF-01 étape 3, code : `src/cartograph/bin/backup.py` (`manifest`, `write_manifest` avec `generated_at` et `files`, sous-commande `manifest`), `tests/test_backup.py` (7 tests), `cartograph-prices/.github/workflows/backup.yml` (le 5 à 11:43 UTC, rclone backend `b2`, `check --one-way`) ; `actionlint`, `zizmor` et `inv ci` verts (545 tests, 98,49 %).
- INF-01 étape 3 terminée : run manuel 48544630150 (`code_ref=develop`) vert, 102 Parquet au manifeste (= publiés), `rclone check` 103 identiques, 0 différence, 1 min 59 s ; premier run en 401 (clé B2 sans clé secrète) : nouvelle clé `cartograph-backup-2`, ancienne supprimée, D18 mis à jour dans `docs/specs/infra-cloud-donnees-app.md`.
- INF-01 étape 4, code : `backup.py` `verify` (manquant, altéré, en trop) et sous-commande `restore <dossier> [--remote]` (`rclone copy --checksum` depuis `b2:$B2_BUCKET/snapshots`, puis `verify`) ; `tests/test_backup.py` 17 tests verts, ruff et mypy propres (non commités) ; bucket lu dans `B2_BUCKET` (`.env`), jamais dans le code.
- INF-01 étape 4, essai réel : restauration de 102 Parquet (122 Mo) conforme au manifeste, tous lus par DuckDB ; contre `data/snapshots/` à jour, seuls 3 `cards-*` orphelins locaux en trop. Procédure « Copie B2 et restauration » dans `CONTRIBUTING.md`, `B2_BUCKET=` dans `.env.example`.
- `inv ci` : `dbt build --sample` en `IndexError` (`build_model_to_unit_test_map`) après `inv rebuild` sur la vraie base, réglé en supprimant `dbt/target/partial_parse.msgpack` (cache dbt périmé).
- INF-01 étape 4 commitée (`2a46e13`). Étape 5, documents : `CONTRIBUTING.md` (étape de statut de `quality.yml`, section « Jetons et secrets » avec expirations), `README.md` (`status.json`, copie B2, restauration), `green-it.md` (statut ~1 s, copie 2 min par mois, 122 Mo dans B2), INF-01 coché dans `roadmap-lots.md`, « Ce qui change » et vérifications de la spec infra marqués faits ; critères de fin cochés sauf `inv ci` et `statut: fait`.

### Reste à faire

- Fin d'INF-01 (`../docs/plans/lot-inf-01-copie-statut.md`, étape 5) : commit des documents (dont `docs/gouvernance/suivi/2026-12.md`, brouillon commenté au 10 décembre ; INF-01 lu comme fait, compté dans les 40 P1 faits), plan à `statut: fait`, puis `inv release` par Antoaneta pour que les crons installent `status.py` et `backup.py`. Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- `quality.yml` et `backup.yml` installent `main` par défaut, où `status.py` et `backup.py` manquent : le cron ne publiera le statut qu'après `inv release` (le `status.json` publié montre encore l'échec volontaire `assert_broken`).
- Secret `B2_ENDPOINT` de `cartograph-prices` inutilisé (backend natif `b2`) : le supprimer ou le garder pour INF-02.
- Corrections de documents restantes, à faire avec INF-01 et INF-02 : `CONTRIBUTING.md` (contrat de `Qualité`, « aucun artefact »), note INF dans le plan et la spec QUA-02 (critère « Aucun artefact »), `regles-metier.md` (règle « aucun prix collecté visible », R-COL-23), `green-it.md` si les minutes changent ; recompter les P1 ouverts de `calendrier.md` ; décider du sort d'ANO-01 (compare prédiction et prix réel, non publiable) ; markdownlint non lancé sur les fichiers modifiés (pre-commit).
- Q7 : une page web ne peut pas lire un Parquet de Release (pas de CORS) ; en tenir compte dans le benchmark APP-T1 et INF-02.
- Trancher Q6 à Q8 de `docs/specs/infra-cloud-donnees-app.md` (Q6 et Q7 après le benchmark de forme d'appli, APP-T1 ; Q8 avant EMB-02), puis `/workspace-plan lot-inf-02-export-public` après DBT-06 (vérifier d'abord dans le code et les workflows la liste « Ce qui change » de la spec, dont le contrat « aucun artefact » de `CONTRIBUTING.md`).
- `docs/specs/infra-cloud-donnees-app.md` : frontmatter refusé par `inv okflint` (`statut: validé` hors vocabulaire, `revu_le` champ inconnu) ; corriger la spec ou `okf-base.yaml`. Décider aussi si PRO-01 et APP-05 passent en P1 (« centraux » dans la spec ; priorités non changées).
- Vérifier avec `suivi` que les nouvelles lignes (INF-01, INF-02, APP-06) comptent bien dans le rapport du mois (lecture des lots vérifiée : INF-01, INF-02 et APP-T1 sont lus).
- Antoaneta : décider ce qui est laissé de côté au fil de l'eau si le temps manque (ordre proposé : P3, P2, APP-05, APP-04).
- Antoaneta : tous les jetons créés expirent entre octobre et décembre 2027 ; les renouveler avant octobre 2027.
- GOV-07 corrigé après `/cr` : `inv finish` (pull request vers `develop`).
- Éventuel : test `relationships` de `dim_card.cardmarket_product_id` vers `int_cardmarket_products` (seul trou réel du rapport de couverture).
- SUR-02 (contrôle du jour 60) : l'historique des runs `Qualité`, un par collecte, montre aussi que le cron tourne ; la fraîcheur (`assert_price_fresh`) le vérifie chaque jour.
- Rapport de novembre à régénérer en fin de mois (`inv suivi --mois 2026-11 --force`, commentaire gardé), puis `statut: fait` ; mettre à jour les chiffres de `docs/gouvernance/green-it.md`. Chaque début de mois : `inv ci` puis `inv suivi`, commentaire.
- Antoaneta : avant PRO-02, demander aux testeurs leur logiciel de caisse et un fichier d'import exemple.
- `cadrage-flux.md` : flux d'export pro (FX7 et FX8, écrans) à ajouter quand PRO-01 et PRO-02 seront planifiés.

### Références

## [2026-12-09] — Spec infra validée, roadmap alignée, INF-01 planifié

### Fait

- Session ouverte (`/workspace-init`).
- `docs/specs/infra-cloud-donnees-app.md` relue avec Antoaneta et réécrite (statut `validé`, décisions D1 à D26) ; MotherDuck écarté au départ.
- Même spec : Q1 à Q5 tranchées (variation et prix prédit sur 7 jours par paliers, pas de base privée en Release, B2 avec Parquet de prix et de catalogue, Release GitHub, calendrier appli en juin) ; ouvertes : Q6 signature, Q7 forme de l'appli, Q8 lieu de l'index d'embeddings.
- Revue de `roadmap-lots.md` : incohérences relevées et consignées dans « Ce qui change » de la spec.
- `docs/plans/roadmap-lots.md` corrigée d'après la spec infra : lot unique INF-01 (étape 6 bis, ordre interne : vérifications, copie B2 et statut, puis export après DBT-06), APP-T1 devenu benchmark de forme d'appli, nouveau APP-06 (scan embarqué ONNX), DBT-05, APP-01 à APP-05, EMB-02, SCN-02, PRO-02, DCK-01, SUR-02, GOV-01 à GOV-03 et ordre d'exécution (D26) mis à jour, doublon MLB-01 retiré. `docs/specs/roadmap-lots.md` n'est pas un doublon (règles de découpage) : gardée, avec un renvoi vers `plans/` qui fait foi.
- Roadmap : INF-01 coupé en INF-01 (vérifications, copie B2, statut ; dépend de QUA-02) et INF-02 (export public ; dépend de INF-01 et DBT-06) ; APP-T1 sans dépendance ; DBT-05, APP-01, GOV-01 et GOV-03 dépendent d'INF-02 ; ordre d'exécution mis à jour.
- Documents alignés sur la spec infra : spec maîtresse (exclusions, application, collection, données publiées, risque Releases), `cadrage-flux.md` (schéma, FX6 à FX12, écrans, valeur estimée, NiceGUI abandonné), `annex.md` (révision du 9 décembre), `veille.md` et plan GOV-05 (NiceGUI, Flet, B2, R2), `calendrier.md` (phases recalées, P1 ouverts à recompter), `README.md` (application Windows et Android, valeur estimée prévue). Usage personnel avec prix bruts supprimé de l'appli : prix bruts réservés au développement et aux tests.
- Revue code contre roadmap (lots cochés concordants) : DBT-03 de la roadmap corrigé (rareté absente du seed = quarantaine, pas arrêt du build), `CLAUDE.md` complété (`fct_price_completeness`, `fct_price_history_status`), mention d'un faux doublon `roadmap-lots.md` retirée de la spec.
- Conditions de Cardmarket et de TCGplayer lues (collées par Antoaneta) ; conclusions dans la spec, section « Faits vérifiés ».
- `docs/specs/lot-inf-01-copie-statut.md` et `docs/plans/lot-inf-01-copie-statut.md` créés (5 étapes). Décisions : statut publié dans la Release `status` de `cartograph-data` (jeton `STATUS_TOKEN` dans `cartograph-prices`), copie B2 par `backup.yml` dans `cartograph-prices` avec `rclone` et manifeste SHA-256.
- Plan lot-inf-01-copie-statut — Étape 1 : Vérifications (compte B2, bucket, clé sans expiration et secrets `B2_*` créés par Antoaneta) : limite de 1 000 fichiers par Release (seuil d'alerte 800, vers septembre 2027), DuckDB lit un Parquet de Release, JavaScript bloqué (assets de Release sans CORS : à reporter dans Q7 et INF-02), expiration des clés B2 optionnelle, builds `.exe` et APK plausibles. Consigné dans `docs/specs/lot-inf-01-copie-statut.md` et `infra-cloud-donnees-app.md`.
- QUA-02 clôturé à la demande d'Antoaneta, sans les essais sur vrai run (test cassé, collecte en échec, premier run rouge, PR `develop` → `main`) : roadmap cochée, plan et spec à `statut: fait`, note de clôture ajoutée. `actions: write` sur `PRICES_TOKEN` non vérifié.
- Plan lot-inf-01-copie-statut — Étape 2 : Statut public (partielle) : `src/cartograph/bin/status.py` et `tests/test_status.py` (13 tests), étape « Publier le statut » (`if: always()`, `STATUS_TOKEN`) ajoutée à `cartograph-prices/.github/workflows/quality.yml`, non commitée dans ce dépôt-là. Décisions : Dagster écrit `dbt/target/run_dbt-<id>/run_results.json` (vérifié sur l'échantillon), le module lit le plus récent ; un modèle ou un seed en erreur compte comme échec ; sans `run_results.json`, le statut est rouge (`dbt_build`) ; noms hors `[A-Za-z0-9_.]` remplacés par le type du nœud ; `main` renvoie 0 même si des tests échouent. `inv ci` vert (539 tests, couverture 98,5 %). `inv okflint` : seules les 2 erreurs déjà connues de la spec infra.

### Reste à faire

- Corrections de documents restantes, à faire avec INF-01 et INF-02 : `CONTRIBUTING.md` (contrat de `Qualité`, « aucun artefact »), note INF dans le plan et la spec QUA-02 (critère « Aucun artefact »), `regles-metier.md` (règle « aucun prix collecté visible », R-COL-23), `green-it.md` si les minutes changent ; recompter les P1 ouverts de `calendrier.md` ; décider du sort d'ANO-01 (compare prédiction et prix réel, non publiable) ; markdownlint non lancé sur les fichiers modifiés (pre-commit).
- Terminer l'étape 2 de `docs/plans/lot-inf-01-copie-statut.md` (reste deux cases) : créer à la main la Release `status` dans `cartograph-data` ; lancer `actionlint` et `zizmor` sur `quality.yml` (non installés ici) ; vérifier sur un vrai run (vert puis rouge) le contenu de `run_results.json` d'un test en échec et la publication ; ajouter `STATUS_TOKEN` à D18 (jeton créé par Antoaneta, expiration à noter). Puis Étape 3 : Manifeste et copie vers B2.
- Q7 : une page web ne peut pas lire un Parquet de Release (pas de CORS) ; en tenir compte dans le benchmark APP-T1 et INF-02.
- Trancher Q6 à Q8 de `docs/specs/infra-cloud-donnees-app.md` (Q6 et Q7 après le benchmark de forme d'appli, APP-T1 ; Q8 avant EMB-02), puis `/workspace-plan lot-inf-02-export-public` après DBT-06 (vérifier d'abord dans le code et les workflows la liste « Ce qui change » de la spec, dont le contrat « aucun artefact » de `CONTRIBUTING.md`).
- `docs/specs/infra-cloud-donnees-app.md` : frontmatter refusé par `inv okflint` (`statut: validé` hors vocabulaire, `revu_le` champ inconnu) ; corriger la spec ou `okf-base.yaml`. Décider aussi si PRO-01 et APP-05 passent en P1 (« centraux » dans la spec ; priorités non changées).
- Vérifier avec `suivi` que les nouvelles lignes (INF-01, INF-02, APP-06) comptent bien dans le rapport du mois (lecture des lots vérifiée : INF-01, INF-02 et APP-T1 sont lus).
- Antoaneta : décider ce qui est laissé de côté au fil de l'eau si le temps manque (ordre proposé : P3, P2, APP-05, APP-04).
- Antoaneta : tous les jetons créés expirent entre octobre et décembre 2027 ; les renouveler avant octobre 2027.
- GOV-07 corrigé après `/cr` : `inv finish` (pull request vers `develop`).
- Éventuel : test `relationships` de `dim_card.cardmarket_product_id` vers `int_cardmarket_products` (seul trou réel du rapport de couverture).
- SUR-02 (contrôle du jour 60) : l'historique des runs `Qualité`, un par collecte, montre aussi que le cron tourne ; la fraîcheur (`assert_price_fresh`) le vérifie chaque jour.
- Rapport de novembre à régénérer en fin de mois (`inv suivi --mois 2026-11 --force`, commentaire gardé), puis `statut: fait` ; mettre à jour les chiffres de `docs/gouvernance/green-it.md`. Chaque début de mois : `inv ci` puis `inv suivi`, commentaire.
- Antoaneta : avant PRO-02, demander aux testeurs leur logiciel de caisse et un fichier d'import exemple.
- `cadrage-flux.md` : flux d'export pro (FX7 et FX8, écrans) à ajouter quand PRO-01 et PRO-02 seront planifiés.

### Références

- [Spec infra](../docs/specs/infra-cloud-donnees-app.md), [annexe COL-T8](../docs/plans/annex.md), [roadmap](../docs/plans/roadmap-lots.md), [règles de découpage](../docs/specs/roadmap-lots.md), [spec INF-01](../docs/specs/lot-inf-01-copie-statut.md), [plan INF-01](../docs/plans/lot-inf-01-copie-statut.md)

## [2026-12-08] — R-PRX-09 sur main, PR de rareté avec code et niveau proposés, CI-05 planifié

### Fait

- Session ouverte (`/workspace-init`).
- Discussion (`/workspace-discuss`) sur la PR automatique de rareté. Constats de la revue : (1) doublons : `rarity_pr` ne voit que les PR ouvertes ; tant que `main` n'a pas la ligne, chaque run `Qualité` rouvre une PR (ligne en double dans le seed si la branche `rarity/…` est supprimée, erreur 422 si elle existe) ; la PR `develop` → `main` embarque tout `develop`, donc peut attendre ; (2) code en `snake_case` du nom : faux pour une traduction (`Magnifique rare` = `Secret Rare` en `en` sur 602 cartes, même `card_id`) ; (3) fin de `pr_body` périmée (PR vers `main` « à la main » ou `inv release`) depuis `release-pr.yml` ; (4) `rarity_levels.yml` dit encore « arrête le build ». Les 23 lignes du seed sans niveau sont `pocket`, `none`, `promo` (R-RAR-03), rien à déclarer ; aucune rareté collectée absente du seed dans la base locale.
- Décisions d'Antoaneta (8 décembre 2026), remplacent celle du 7 décembre (pas de niveau avant DBT-06) : la PR propose code et niveau dans le CSV (option a, CI verte, règle indiquée dans la description). Cas A, traduction : `int_rarity_unmapped.code_suggere` = code unique des mêmes `card_id` dans une autre langue, niveau repris. Cas B, rareté nouvelle : code `snake_case`, niveau par règles sur le nom (mots-clés, à écrire dans `regles-metier.md`, testées contre le seed actuel), vide si aucune règle. Cas C, plusieurs codes candidats : code `snake_case`, niveau vide exprès (CI rouge), candidats listés (`codes_candidats`). Antoaneta fusionne la PR `develop` → `main` le jour même puis relance `Qualité` ; le script garde quand même un garde-fou anti-doublon et une mise en garde.
- Cohérence plan/spec QUA-02 vérifiée puis corrigée (8 décembre 2026) : étape 9 complétée (`assert_rarity_mapped.sql` reprend code et niveau suggérés ; `CONTRIBUTING.md` à réécrire à l'étape 9, pas avant) ; jeton `CODE_PR_TOKEN` (et non `PRICES_TOKEN`) dans l'étape 5 et la spec ; `premiere_vue_le` retirée de la spec ; `gh api …/pulls` au lieu de `gh pr create` ; note DBT-06 de la roadmap réécrite. Décidé : le niveau proposé est calculé dans dbt (`int_rarity_unmapped.niveau_suggere`, `regle_niveau`, seed de mots-clés `rarity_level_rules` testé contre `rarity_levels`), `rarity_pr` ne fait que mettre en forme ; nom déjà dans `develop` : aucune PR, sans erreur, résumé avec le lien de la PR `develop` → `main` ou « aucune ouverte ».
- Plan et spec QUA-02 : étape 9 « PR de rareté : code par traduction, niveau proposé, sans doublon » insérée (7 corrections), place de l'étape 8 (R-PRX-09) réservée, plan renuméroté (10 `release-pr`, 11 règles, 12 mesure) ; spec : décisions « Correction » et « PR déjà ouverte » réécrites, critère ajouté.
- Plan QUA-02 : étape 8 (R-PRX-09) rédigée à partir de la solution du 7 décembre ; elle part seule sur `main` (PR `develop` → `main`) avant de commencer l'étape 9. Spec : décision R-PRX-09 ajoutée (catalogue du jour, contrôle sur le dernier `price_date`).
- Plan qua-02-dbt-apres-collecte — Étape 8 : Identifiants Cardmarket corrigés par TCGdex (R-PRX-09), sur la branche `feature/r-prx-09`. Créés : `dbt/tests/assert_price_product_in_catalogue.sql` et `.yml`, `tests/test_dbt_price_product.py` (deux cas sur l'échantillon copié : un produit inconnu le 17 passe, le 18 il échoue seul ; mutation vérifiée). Modifiés : `fct_price_snapshot.yml` (`relationships` retiré, description), R-PRX-09 dans `regles-metier.md`, note DBT-06 de la roadmap, plan, spec. Décision en cours de route : dbt refuse `ref` dans `where` (« The macro 'ref' is undefined »), d'où le test singulier prévu en repli. `inv ci` (485 pytest, 98 % de couverture, dbt 113/113, `inv regles` sans écart) et `inv okflint` verts. `inv finish` lancé par Antoaneta : PR #49 fusionnée dans `develop`. Publiée sur `main` en v0.11.1 (PR #50) ; run manuel de `Qualité` vert, `donnees_reelles` compris (8 décembre 2026) : étape 8 et case « run vert » de l'étape 7 cochées.
- Plan qua-02-dbt-apres-collecte — Étape 9 : PR de rareté : code par traduction, niveau proposé, sans doublon, sur la branche `feature/rarity-pr-suggestions` (non poussée). Créés : seed `dbt/seeds/rarity_level_rules.csv` et `.yml` (41 mots-clés), macro `dbt/macros/rarity_level_rule.sql` et `.yml`, test `dbt/tests/assert_rarity_level_rules_match_seed.sql` et `.yml`. Modifiés : `int_rarity_unmapped.sql` et `.yml` (`code_suggere`, `codes_candidats`, `niveau_suggere`, `regle_niveau`, deux tests unitaires), `assert_rarity_mapped.sql` (ligne CSV avec code et niveau suggérés et leur origine), `dbt_project.yml` (types du seed), `src/cartograph/bin/rarity_pr.py` (met en forme sans décider, `read_context` remplacé par `read_neighbours`, garde-fou « déjà dans develop », `add_to_seed` refuse un doublon, `pr_body` sans le paragraphe périmé, mise en garde du jour même), `tests/test_rarity_pr.py`, `tests/test_dbt_rarity_mapped.py` (cas traduction sur l'échantillon copié), `rarity_levels.yml`, `CONTRIBUTING.md`, R-RAR-05 réécrite et R-RAR-06 ajoutée dans `regles-metier.md`, note DBT-06, plan, spec. Décisions en cours de route : mot-clé comme mot entier ; pas de règle « rare » → 3 (exceptions `Magnifique rare` et `Rare` dans le test du seed) ; `meta: regles` retirées des nouvelles colonnes (`inv regles` refuse une citation sans test de colonne). Un `dbt build` lancé sans `CARTOGRAPH_DUCKDB` a ajouté la table `rarity_level_rules` à `data/cartograph.duckdb` (sans effet, `inv rebuild` la remplace). `inv ci` (492 pytest, 98 % de couverture, dbt 122/122, `inv regles` sans écart) et `inv okflint` verts.
- Étape 9 fusionnée dans `develop` (PR #51, `inv finish` par Antoaneta). Étape 10 : `actionlint` et `zizmor --persona=pedantic` sur `release-pr.yml` sans constat (une suppression déjà en place), case cochée.
- v0.12.0 publiée sur `main` (PR #52) ; run manuel de `Qualité` vert. Étape 10 : secret `CODE_PR_TOKEN` présent dans `cartograph` ; « PR vers main » lancé depuis `main` : vert, « Rien à publier ».
- Plan qua-02-dbt-apres-collecte — Étape 11 : Règles métier, sur `feature/qua-02-regles-metier`. `regles-metier.md` : R-QUA-13 (workflow `Qualité` après chaque collecte, tous les tests ; testé en partie : `test_real_mode_settings_exclude_nothing`), R-QUA-14 (test en échec → workflow en échec ; `test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`), R-QUA-15 (qualité décidée dans dbt seul, « aucun », choix de conception) ; ligne QUA-02 retirée de « À venir » ; « Règles sans test » et liste des règles testées en partie complétées. Marqueurs `regle` ajoutés dans `tests/test_orchestration.py` et `tests/test_orchestration_run.py`. « Le workflow ne lit que le code de sortie » reformulé dans la spec et `CONTRIBUTING.md` : le code de sortie est le seul verdict, l'étape de PR de rareté lit `int_rarity_unmapped` sans rien décider. `inv ci` (492 pytest, 98,42 %, dbt 122/122, 73 règles, 0 écart) et `inv okflint` verts.
- Plan qua-02-dbt-apres-collecte — Étape 12 : Mesure et documentation, sur `feature/qua-02-mesure-doc`. Minutes de `Qualité` relevées (`gh api …/runs`) : six runs du 7 et du 8 décembre, 2 min 11 s à 2 min 38 s, 3 minutes facturées chacun ; environ 90 min par mois, 4,5 % du quota privé de 2 000 min, runner privé 2 processeurs et 8 Go (9,1 W), 0,16 kWh par an : `docs/gouvernance/green-it.md`. `CONTRIBUTING.md` : section « Contrôle qualité après collecte » (contrat `collect.yml` → `quality.yml`, entrée `code_ref`, étapes, alertes et notifications GitHub Mobile, relance), contrat ajouté aux consignes. `README.md` : puce dans « Surveillance » (workflow `Qualité`, quarantaine des raretés, PR automatique), tests `donnees_reelles` lancés par `Qualité`. Critère « `--no-dev` n'installe pas Dagster » vérifié (`uv export --frozen --no-dev`). Critères de fin `inv ci` (73 règles, 0 écart) et `inv okflint` cochés. Décision : QUA-02 non coché dans la roadmap tant que les critères vérifiés sur un vrai run restent ouverts.
- `/workspace-plan` CI-05 : `docs/specs/ci-05-finish-release-rapides.md` et `docs/plans/ci-05-finish-release-rapides.md` créés (3 étapes), décisions du 8 décembre 2026 dans la spec. Mesuré : sans les 13 tests dbt/Dagster (10 + 3 de `test_orchestration.py` sur la fixture `manifest`), 479 tests en 25 s, couverture 98,32 %.
- Plan ci-05-finish-release-rapides — Étape 1 : Marqueur `dbt` et `inv finish` allégé, sur `feature/ci-05-finish-release-rapides` (non commitée). Modifiés : `pyproject.toml` (marqueur `dbt`), `pytestmark` dans `tests/test_orchestration_run.py`, `tests/test_dbt_rarity_mapped.py`, `tests/test_dbt_price_product.py`, trois `@pytest.mark.dbt` dans `tests/test_orchestration.py`, `tasks/__init__.py` (`DBT_PATHS`, `_touches_dbt`, `finish` sans lint ni okflint, diff lu une fois et passé à `_confirm_without_bump`), `tests/test_tasks_finish.py` (+12 tests). `pytest -m dbt` : 13 tests ; `pytest -m "not dbt"` : 491 tests en 22 s, 98,32 %. `inv ci` (504 pytest, 98,42 %, dbt 122/122, 0 écart) et `inv okflint` verts.

- Étape 1 commitée par Antoaneta (`6693fd0`).
- Plan ci-05-finish-release-rapides — Étape 2 : `inv release` conditionnel. Modifiés : `tasks/__init__.py` (`RELEASE_CHECK_PATHS`, `LAST_MERGE`, `_direct_commit_paths`, `_needs_release_checks` qui affiche les chemins en cause ou « contrôles sautés »), `tests/test_tasks_release.py` (+13 tests : contrôles sautés, sans fusion, chemins). Commandes git essayées sur l'historique réel de `develop` : depuis #51, seul `.ai-context/JOURNAL.md` remonte, le bump `72ab5b5` est exclu. `inv ci` (517 pytest, 98,42 %, dbt 122/122, 0 écart) et `inv okflint` verts.

- Étape 2 commitée par Antoaneta (`2a17577`).
- Plan ci-05-finish-release-rapides — Étape 3 : Documentation et mesure. `CONTRIBUTING.md` : marqueur `dbt` dans « Tests », `--no-verify` rattrapé par la CI, `inv finish` (contrôles et chemins dbt), `inv release` (contrôles conditionnels, chemins), phrase sur `inv dbt --sample`. Roadmap : ligne CI-05 (non cochée) et ordre « Pipeline de données ». Mesure des contrôles de `finish` hors branche dbt : 30 s (mypy 3 s avec cache, 37 s à froid ; pytest 27 s, 504 tests, 98,32 %), contre environ 9 min avant. `inv ci` (517 pytest, 98,42 %, dbt 122/122, 0 écart) et `inv okflint` verts. Plan et spec CI-05 passés à `statut: fait`.
- `/cr` de CI-05 puis corrections (`tasks/__init__.py`, `tests/test_tasks_release.py`, `tests/test_tasks_finish.py`, `CONTRIBUTING.md`, spec, plan) : `inv release` borné au dernier tag (`git describe --tags --abbrev=0`) au lieu de la dernière fusion, filtre `^bump:` retiré (le bump porte le tag) ; chemins lus avec `git … -z` (`_nul_paths`, espaces et accents) ; `uv.lock` dans `DBT_PATHS`. Le `git fetch` avant le diff de `finish` n'a pas été ajouté (constat INFO déjà présent avant CI-05). `inv ci` (520 pytest, 98,42 %, dbt 122/122, 0 écart) et `inv okflint` verts.

- CI-05 fusionné dans `develop` (PR #55), publié en v0.12.1 sur `main` (PR #56) par Antoaneta ; CI-05 coché dans `roadmap-lots.md`. Premier `inv release` sous la nouvelle règle : aucun commit direct depuis v0.12.0 (simulé avant), contrôles sautés.
- Discussion (`/workspace-discuss`) sur l'infrastructure cloud : base complète dans MotherDuck construite par `Qualité`, `inv rebuild` mensuel en secours, prix collectés pour Antoaneta seule, utilisateurs limités aux données dérivées ; offres gratuites vérifiées (MotherDuck Lite, HF Spaces, Render, Oracle, Cloud Run). Spec à valider : `docs/specs/infra-cloud-donnees-app.md`.

### Reste à faire

- 9 décembre 2026 : relire avec Antoaneta `docs/specs/infra-cloud-donnees-app.md` (choix C1 à C11, architecture, « Ce qui change », questions ouvertes 1 et 2), puis `/workspace-plan` sur `Qualité` → MotherDuck si validé.

- GOV-07 corrigé après `/cr` : `inv finish` (pull request vers `develop`).
- Éventuel : test `relationships` de `dim_card.cardmarket_product_id` vers `int_cardmarket_products` (seul trou réel du rapport de couverture).
- SUR-02 (contrôle du jour 60) : l'historique des runs `Qualité`, un par collecte, montre aussi que le cron tourne ; la fraîcheur (`assert_price_fresh`) le vérifie chaque jour.
- Avant la porte 1 : relire dans un navigateur les conditions de Cardmarket et de TCGplayer (veille).
- Rapport de novembre à régénérer en fin de mois (`inv suivi --mois 2026-11 --force`, commentaire gardé), puis `statut: fait` ; mettre à jour les chiffres de `docs/gouvernance/green-it.md`. Chaque début de mois : `inv ci` puis `inv suivi`, commentaire.
- Antoaneta : avant PRO-02, demander aux testeurs leur logiciel de caisse et un fichier d'import exemple.
- `cadrage-flux.md` : flux d'export pro (FX7 et FX8, écrans) à ajouter quand PRO-01 et PRO-02 seront planifiés.

### Références

- Infrastructure cloud : [spec](../docs/specs/infra-cloud-donnees-app.md) (à valider).
- Plan : `docs/plans/qua-02-dbt-apres-collecte.md` (étapes 8, 9, 11 et 12) ; spec : `docs/specs/qua-02-dbt-apres-collecte.md`.
- CI-05 : [spec](../docs/specs/ci-05-finish-release-rapides.md), [plan](../docs/plans/ci-05-finish-release-rapides.md) ; fichiers : `tasks/__init__.py`, `tests/test_tasks_finish.py`, `tests/test_tasks_release.py`, `pyproject.toml`, `CONTRIBUTING.md`.
- Fichiers : `dbt/models/intermediate/int_rarity_unmapped.sql`, `dbt/seeds/rarity_level_rules.csv`, `dbt/macros/rarity_level_rule.sql`, `src/cartograph/bin/rarity_pr.py`, `dbt/tests/assert_price_product_in_catalogue.sql`, `dbt/models/marts/fct_price_snapshot.yml`, `tests/test_dbt_price_product.py`, `docs/gouvernance/regles-metier.md`, `tests/test_orchestration.py`, `tests/test_orchestration_run.py`, `CONTRIBUTING.md`, `README.md`, `docs/gouvernance/green-it.md`.
