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
