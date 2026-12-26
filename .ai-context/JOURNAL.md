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

- Plan et spec : [lot-inf-02-export-public](../docs/plans/lot-inf-02-export-public.md), [spec](../docs/specs/lot-inf-02-export-public.md)
> - fichiers, specs, plans

---

## [2026-12-26] — DBT-05 : collection personnelle livrée

### Fait

- Plan `dbt-05-collection-personnelle` — Étape 1 : prix fictifs du 19 au 29 novembre (`dbt/sample/`), recette du README, `tests/test_dbt_price_product.py` (dernière date : le 29), test des deux semaines publiées dans `tests/test_dbt_public_no_price.py` ; `inv ci` vert (577 tests).
- Sur l'échantillon, `assert_rarity_level_order_by_set` avertit désormais (3 paires) : les prix fictifs suivent `id_product`, pas la rareté ; non bloquant, laissé tel quel.
- Plan `dbt-05-collection-personnelle` — Étape 2 : journal d'exemple `dbt/sample/collection/`, variable `collection_path` (`dbt_project.py`), source `collection.events`, `stg_collection` (`condition` → `card_condition`, `origin` → `entry_origin`, mots-clés SQL), `assert_collection_events_consistent`, `tests/test_dbt_collection.py`, R-QUA-04 étendue au journal ; `inv ci` vert (585 tests).
- Plan `dbt-05-collection-personnelle` — Étape 3 : `dbt/models/marts/fct_collection.sql` et `.yml`, `assert_collection_card_known`, `assert_collection_reverse_has_variant` (avertissement) ; `inv ci` vert (588 tests). `pre-commit --all-files` ignore les fichiers non suivis : le lancer avec `--files` sur les nouveaux.
- Plan `dbt-05-collection-personnelle` — Étape 4 : `fct_collection_value`, règles R-PRX-24 à R-PRX-28, `README.md`, `CONTRIBUTING.md`, `cadrage-flux.md`, roadmap (DBT-05 coché, comparaison CI passée à APP-02) ; `inv ci` vert (589 tests). Plan et spec : `statut: fait`. La valeur du jour est la somme de `fct_collection`, pas le dernier point de la courbe (consigné dans la spec).
- Revue `/cr` de DBT-05, trois corrections : retrait daté avant l'acquisition refusé, carte inconnue du journal en avertissement (ne bloque plus l'export public), valeur par défaut de `collection_path` testée (R-PRX-28) ; `inv ci` vert (590 tests).
- `docs/specs/dbt-05-collection-personnelle.md` et `docs/plans/dbt-05-collection-personnelle.md` créés.
- Décisions d'Antoaneta : un `item_id` par exemplaire ; comparaison CI appli / dbt reportée à APP-02 ; échantillon de prix fictifs étendu pour calculer des valeurs.

### Reste à faire

- Lot suivant (`GOV-01`, `/workspace-plan GOV-01`).
- Antoaneta : supprimer le secret `B2_ENDPOINT` de `cartograph-prices` (INF-02 ne lit pas le bucket).
- Recompter les P1 ouverts de `calendrier.md`.
- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Q7 : une page web ne peut pas lire un Parquet de Release (pas de CORS) ; en tenir compte dans le benchmark APP-T1 et INF-02.
- Trancher Q6 à Q8 de `docs/specs/infra-cloud-donnees-app.md` (Q6 et Q7 après le benchmark de forme d'appli, APP-T1 ; Q8 avant EMB-02). Q7 ne bloque pas INF-02 (Parquet seul).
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

- Plan et spec : [dbt-05-collection-personnelle](../docs/plans/dbt-05-collection-personnelle.md), [spec](../docs/specs/dbt-05-collection-personnelle.md)

## [2026-12-24] — INF-02 : export, figeage et publication

### Fait

- Session ouverte (`/workspace-init`).
- Plan lot-inf-02-export-public — Étape 4 : Export et figeage (code écrit, 11 tests de `test_export.py` et `test_status.py` verts, `inv ci` vert, 570 tests, 86 règles sans écart ; `okflint` : 2 erreurs connues). Créés : `src/cartograph/bin/export.py`, `tests/test_export.py` ; `status.py` expose `count_results` ; règles R-PRX-22 (figeage) et R-PRX-23 (refus sans tests verts), à relire par Antoaneta. Refus aussi sans aucun test réussi, avec un fichier publié absent ou des colonnes hors liste blanche.
- Plan lot-inf-02-export-public — Étape 5 : Publication par `Qualité` (partielle). Étape « Publier les valeurs par carte » écrite dans `../cartograph-prices/.github/workflows/quality.yml` (non commitée ; actionlint et zizmor verts, jamais exécutée). `STATUS_TOKEN` réutilisé (expire le 9 décembre 2027). Release `values`, fichier `card_values.parquet` ; le fichier publié est obligatoire (premier export à la main), l'ancien gardé en `card_values.previous.parquet`.
- Étape 5 terminée : Release `values` créée par Antoaneta, `Qualité` d'essai vert sur les branches `feature/` (run 51591694731, job 3 min 24 s dont 4 s de publication, 4 minutes facturées comme le run de `main` du matin à 3 min 15 s) ; lecture DuckDB sans jeton vérifiée (8 semaines du 26 octobre au 14 décembre, environ 74 000 lignes par semaine, 394 Ko). `card_values.previous.parquet` bien déposé.
- Mise en production faite par Antoaneta : PR 59 vers `develop`, release v0.15.0 (PR 60 vers `main`), puis PR 1 de `cartograph-prices` : `Qualité` publie désormais les valeurs chaque jour.
- Plan lot-inf-02-export-public — Étape 6 : Documents (`CONTRIBUTING.md`, `README.md`, `green-it.md`, roadmap INF-02 cochée, spec infra, note QUA-02, en-tête de `quality.yml` non commité) ; critères d'acceptation de la spec cochés ; `inv ci` vert (570 tests, 86 règles sans écart), `okflint` : 2 erreurs connues.
- Antoaneta a validé les règles et les décisions de la spec : plan et spec INF-02 à `statut: fait`.

### Reste à faire

- Antoaneta : supprimer le secret `B2_ENDPOINT` de `cartograph-prices` (INF-02 ne lit pas le bucket).
- Recompter les P1 ouverts de `calendrier.md`.

- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Q7 : une page web ne peut pas lire un Parquet de Release (pas de CORS) ; en tenir compte dans le benchmark APP-T1 et INF-02.
- Trancher Q6 à Q8 de `docs/specs/infra-cloud-donnees-app.md` (Q6 et Q7 après le benchmark de forme d'appli, APP-T1 ; Q8 avant EMB-02). Q7 ne bloque pas INF-02 (Parquet seul).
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

- [plan](../docs/plans/lot-inf-02-export-public.md), [spec](../docs/specs/lot-inf-02-export-public.md), `src/cartograph/bin/export.py`, `tests/test_export.py`, `../cartograph-prices/.github/workflows/quality.yml`
