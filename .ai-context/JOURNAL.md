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

## [2026-12-30] — Planification de SCN-02

### Fait

- Session ouverte (`/workspace-init`).
- Relance `52087410744` vérifiée : réussie, fichiers du 27 dans la Release `catalogue`.
- SCN-02 terminé : `data/inventaire/verite-terrain.csv` créé par script jetable (62 photos FR : 12 cartes en `reglage`, 46 en `test` ; 4 photos `japonais`).
- SCN-02 planifié : `docs/specs/scn-02-verite-terrain.md` et `docs/plans/scn-02-verite-terrain.md`. Décisions : photos actuelles, CSV local, deux jeux par carte, sans SHA-256 ni colonne de condition.

### Reste à faire

- Planifier EMB-01 (`/workspace-plan emb-01`) : téléchargement des images.
- Manuel : le 5 janvier 2027, vérifier `Copie B2`, puis faire la revue de la porte 1 (calendrier, veille, risques, conformité, PGD ; R5 et R15).
- Manuel : vérifier la double authentification du compte GitHub (`conformite.md`, R9).
- Manuel : copier hors du poste les specs, les plans, l'inventaire et les photos (R5, aucune copie connue).
- Manuel : relire `docs/comprendre-dbt.md` (dont l'affichage du schéma Mermaid), signaler les passages peu clairs, puis commiter.
- Manuel : supprimer le secret `B2_ENDPOINT` de `cartograph-prices` (INF-02 ne lit pas le bucket).
- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Q7 : une page web ne peut pas lire un Parquet de Release (pas de CORS) ; en tenir compte dans le benchmark APP-T1 et INF-02.
- Trancher Q6 à Q8 de `docs/specs/infra-cloud-donnees-app.md` (Q6 et Q7 après le benchmark de forme d'appli, APP-T1 ; Q8 avant EMB-02). Q7 ne bloque pas INF-02 (Parquet seul).
- `docs/specs/infra-cloud-donnees-app.md` : frontmatter refusé par `inv okflint` (`statut: validé` hors vocabulaire, `revu_le` champ inconnu) ; corriger la spec ou `okf-base.yaml`. Décider aussi si PRO-01 et APP-05 passent en P1 (« centraux » dans la spec ; priorités non changées).
- Vérifier avec `suivi` que les nouvelles lignes (INF-01, INF-02, APP-06) comptent bien dans le rapport du mois (lecture des lots vérifiée : INF-01, INF-02 et APP-T1 sont lus).
- Manuel : décider ce qui est laissé de côté au fil de l'eau si le temps manque (ordre proposé : P3, P2, APP-05, APP-04).
- Éventuel : test `relationships` de `dim_card.cardmarket_product_id` vers `int_cardmarket_products` (seul trou réel du rapport de couverture).
- Rapport de novembre à régénérer en fin de mois (`inv suivi --mois 2026-11 --force`, commentaire gardé), puis `statut: fait` ; mettre à jour les chiffres de `docs/gouvernance/green-it.md`. Chaque début de mois : `inv ci` puis `inv suivi`, commentaire.
- Manuel : avant PRO-02, demander aux testeurs leur logiciel de caisse et un fichier d'import exemple.
- `cadrage-flux.md` : flux d'export pro (FX7 et FX8, écrans) à ajouter quand PRO-01 et PRO-02 seront planifiés.

### Références

- [Spec SCN-02](../docs/specs/scn-02-verite-terrain.md)
- [Plan SCN-02](../docs/plans/scn-02-verite-terrain.md)

## [2026-12-27] — Session en cours

### Fait

- Session ouverte (`/workspace-init`).
- Échec de `Collecte` du 27 décembre analysé (coupure vers l'API GitHub à la publication du catalogue), exécution relancée.
- `cartograph-data` : appels aux Releases tentés 5 fois dans `collect.yml`, commité et poussé.
- Incident et correction documentés (`README.md`, `docs/gouvernance/surveillance.md`).

### Reste à faire

- Vérifier que la relance `52087410744` a réussi et publié les fichiers du 27 dans la Release `catalogue`.
- Manuel : le 5 janvier 2027, vérifier `Copie B2`, puis faire la revue de la porte 1 (calendrier, veille, risques, conformité, PGD ; R5 et R15).
- Manuel : vérifier la double authentification du compte GitHub (`conformite.md`, R9).
- Manuel : copier hors du poste les specs, les plans, l'inventaire et les photos (R5, aucune copie connue).
- Manuel : relire `docs/comprendre-dbt.md` (dont l'affichage du schéma Mermaid), signaler les passages peu clairs, puis commiter.
- Manuel : supprimer le secret `B2_ENDPOINT` de `cartograph-prices` (INF-02 ne lit pas le bucket).
- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Q7 : une page web ne peut pas lire un Parquet de Release (pas de CORS) ; en tenir compte dans le benchmark APP-T1 et INF-02.
- Trancher Q6 à Q8 de `docs/specs/infra-cloud-donnees-app.md` (Q6 et Q7 après le benchmark de forme d'appli, APP-T1 ; Q8 avant EMB-02). Q7 ne bloque pas INF-02 (Parquet seul).
- `docs/specs/infra-cloud-donnees-app.md` : frontmatter refusé par `inv okflint` (`statut: validé` hors vocabulaire, `revu_le` champ inconnu) ; corriger la spec ou `okf-base.yaml`. Décider aussi si PRO-01 et APP-05 passent en P1 (« centraux » dans la spec ; priorités non changées).
- Vérifier avec `suivi` que les nouvelles lignes (INF-01, INF-02, APP-06) comptent bien dans le rapport du mois (lecture des lots vérifiée : INF-01, INF-02 et APP-T1 sont lus).
- Manuel : décider ce qui est laissé de côté au fil de l'eau si le temps manque (ordre proposé : P3, P2, APP-05, APP-04).
- Éventuel : test `relationships` de `dim_card.cardmarket_product_id` vers `int_cardmarket_products` (seul trou réel du rapport de couverture).
- Rapport de novembre à régénérer en fin de mois (`inv suivi --mois 2026-11 --force`, commentaire gardé), puis `statut: fait` ; mettre à jour les chiffres de `docs/gouvernance/green-it.md`. Chaque début de mois : `inv ci` puis `inv suivi`, commentaire.
- Manuel : avant PRO-02, demander aux testeurs leur logiciel de caisse et un fichier d'import exemple.
- `cadrage-flux.md` : flux d'export pro (FX7 et FX8, écrans) à ajouter quand PRO-01 et PRO-02 seront planifiés.

### Références

## [2026-12-26] — DBT-05, GOV-01, GOV-03, SUR-02 livrés

### Fait

- Plan `dbt-05-collection-personnelle` — Étape 1 : prix fictifs du 19 au 29 novembre (`dbt/sample/`), recette du README, `tests/test_dbt_price_product.py` (dernière date : le 29), test des deux semaines publiées dans `tests/test_dbt_public_no_price.py` ; `inv ci` vert (577 tests).
- Sur l'échantillon, `assert_rarity_level_order_by_set` avertit désormais (3 paires) : les prix fictifs suivent `id_product`, pas la rareté ; non bloquant, laissé tel quel.
- Plan `dbt-05-collection-personnelle` — Étape 2 : journal d'exemple `dbt/sample/collection/`, variable `collection_path` (`dbt_project.py`), source `collection.events`, `stg_collection` (`condition` → `card_condition`, `origin` → `entry_origin`, mots-clés SQL), `assert_collection_events_consistent`, `tests/test_dbt_collection.py`, R-QUA-04 étendue au journal ; `inv ci` vert (585 tests).
- Plan `dbt-05-collection-personnelle` — Étape 3 : `dbt/models/marts/fct_collection.sql` et `.yml`, `assert_collection_card_known`, `assert_collection_reverse_has_variant` (avertissement) ; `inv ci` vert (588 tests). `pre-commit --all-files` ignore les fichiers non suivis : le lancer avec `--files` sur les nouveaux.
- Plan `dbt-05-collection-personnelle` — Étape 4 : `fct_collection_value`, règles R-PRX-24 à R-PRX-28, `README.md`, `CONTRIBUTING.md`, `cadrage-flux.md`, roadmap (DBT-05 coché, comparaison CI passée à APP-02) ; `inv ci` vert (589 tests). Plan et spec : `statut: fait`. La valeur du jour est la somme de `fct_collection`, pas le dernier point de la courbe (consigné dans la spec).
- Revue `/cr` de DBT-05, trois corrections : retrait daté avant l'acquisition refusé, carte inconnue du journal en avertissement (ne bloque plus l'export public), valeur par défaut de `collection_path` testée (R-PRX-28) ; `inv ci` vert (590 tests).
- `docs/specs/dbt-05-collection-personnelle.md` et `docs/plans/dbt-05-collection-personnelle.md` créés.
- Décisions : un `item_id` par exemplaire ; comparaison CI appli / dbt reportée à APP-02 ; échantillon de prix fictifs étendu pour calculer des valeurs.
- `docs/specs/gov-01-gouvernance-donnees.md` et `docs/plans/gov-01-gouvernance-donnees.md` créés (trois étapes, document `docs/gouvernance/pgd.md`, aucun code) ; rétention des prix privés : tout garder jusqu'à la soutenance, revue en octobre 2027 (dans la spec).
- Plan `gov-01-gouvernance-donnees` — Étape 1 : `docs/gouvernance/pgd.md` (niveaux, inventaire, services tiers), vérifié sur les workflows et les Releases ; écarts relevés notés dans le plan (étape 2) ; `inv ci` vert, `inv okflint` : les 2 erreurs préexistantes seulement.
- `docs/comprendre-dbt.md` créé : la partie dbt expliquée aux non-spécialistes, exemples inventés (non commité).
- Plan `gov-01-gouvernance-donnees` — Étape 2 : `pgd.md` complété (licences, rétention, rôles, qualité, écarts connus, révisions) ; `inv ci` vert (590 tests). Les détails du risque sur les valeurs publiées sont laissés à GOV-03 (dépôt public).
- Plan `gov-01-gouvernance-donnees` — Étape 3 : liens dans `README.md` et `CONTRIBUTING.md`, GOV-01 coché dans la roadmap, C8.1 à « Fait » dans `../competences/couverture-rncp40167.md` ; `inv ci` vert (590 tests). Reste la relecture.
- `pgd.md` relu et validé manuellement ; `pgd.md`, plan et spec GOV-01 en `statut: fait`.
- `docs/specs/gov-03-risques-conformite.md` et `docs/plans/gov-03-risques-conformite.md` créés (quatre étapes). Décisions : analyse complète du risque Cardmarket dans les documents publics ; alertes Dependabot activées dans ce lot.
- Plan `gov-03-risques-conformite` — Étape 1 : `docs/gouvernance/risques.md` (16 risques, matrice, plan de traitement ; cotations à valider) ; `inv ci` vert. Protection des secrets active sur les deux dépôts publics.
- `docs/gouvernance/lots.md` créé à la demande : explique les codes de lots (feuille de route locale) ; lié depuis `risques.md`. À tenir à jour quand un lot change.
- `calendrier.md` : P1 ouverts recomptés, scénarios recalculés, lien vers `lots.md` ; dates inchangées (revue à la porte 1).
- Plan `gov-03-risques-conformite` — Étape 2 : alertes Dependabot activées sur les trois dépôts ; `filelock`, `docutils` et `soupsieve` mis à jour (commit `967912c`), `orjson` sans correctif ; section « Alertes Dependabot » dans `CONTRIBUTING.md`, R12 mis à jour.
- Plan `gov-03-risques-conformite` — Étape 3 : `docs/gouvernance/conformite.md` (check-list, analyse du risque Cardmarket, correspondance ISO 27018 d'après le sommaire de l'aperçu public ; annexe A non lue, donc non évaluée).
- Documents de gouvernance et journaux : formulations impersonnelles (sans prénom) ; `inv ci` vert (590 tests), `okflint` : les 3 erreurs hors lot.
- Plan `gov-03-risques-conformite` — Étape 4 : liens (`pgd.md`, `README.md`, `CONTRIBUTING.md`), `veille.md` alignée sur la lecture des 8 et 9 décembre, GOV-03 coché (roadmap, `lots.md`, couverture RNCP), `calendrier.md` recompté. Reste la relecture.
- `risques.md` validé (`statut: fait`) ; dans `conformite.md`, publication des valeurs dérivées passée à « Partiel » (données transformées, effet juridique incertain).
- `conformite.md` validé ; `conformite.md`, plan et spec GOV-03 en `statut: fait`.
- `docs/specs/sur-02-controle-jour-60.md` et `docs/plans/sur-02-controle-jour-60.md` créés (deux étapes, sans code) ; décision : rappel des jetons dans l'agenda personnel.
- Plan `sur-02-controle-jour-60` — Étape 1 : `docs/gouvernance/surveillance.md` (60 jours de prix sur 60, 5 échecs et 1 annulation expliqués) ; `inv ci` vert, `okflint` : les 3 erreurs hors lot. Reste la vérification manuelle.
- SUR-02 : cron-job.org et healthchecks.io vérifiés ; dates d'expiration exactes et jeton cron-job.org dans `CONTRIBUTING.md` ; droits de `PRICES_TOKEN` corrigés dans le `README.md` de `cartograph-data` (non commité).
- Plan `sur-02-controle-jour-60` — Étape 2 : rappel créé dans l'agenda, `risques.md` (R6, R7), `lots.md`, `calendrier.md`, `README.md`, roadmap ; plan et spec en `statut: fait`.
- `surveillance.md` relu et validé (`statut: fait`).

### Reste à faire

- Manuel : le 5 janvier 2027, vérifier `Copie B2`, puis faire la revue de la porte 1 (calendrier, veille, risques, conformité, PGD ; R5 et R15).
- Manuel : vérifier la double authentification du compte GitHub (`conformite.md`, R9).
- Manuel : copier hors du poste les specs, les plans, l'inventaire et les photos (R5, aucune copie connue).
- Manuel : relire `docs/comprendre-dbt.md` (dont l'affichage du schéma Mermaid), signaler les passages peu clairs, puis commiter.
- Manuel : supprimer le secret `B2_ENDPOINT` de `cartograph-prices` (INF-02 ne lit pas le bucket).
- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Q7 : une page web ne peut pas lire un Parquet de Release (pas de CORS) ; en tenir compte dans le benchmark APP-T1 et INF-02.
- Trancher Q6 à Q8 de `docs/specs/infra-cloud-donnees-app.md` (Q6 et Q7 après le benchmark de forme d'appli, APP-T1 ; Q8 avant EMB-02). Q7 ne bloque pas INF-02 (Parquet seul).
- `docs/specs/infra-cloud-donnees-app.md` : frontmatter refusé par `inv okflint` (`statut: validé` hors vocabulaire, `revu_le` champ inconnu) ; corriger la spec ou `okf-base.yaml`. Décider aussi si PRO-01 et APP-05 passent en P1 (« centraux » dans la spec ; priorités non changées).
- Vérifier avec `suivi` que les nouvelles lignes (INF-01, INF-02, APP-06) comptent bien dans le rapport du mois (lecture des lots vérifiée : INF-01, INF-02 et APP-T1 sont lus).
- Manuel : décider ce qui est laissé de côté au fil de l'eau si le temps manque (ordre proposé : P3, P2, APP-05, APP-04).
- Éventuel : test `relationships` de `dim_card.cardmarket_product_id` vers `int_cardmarket_products` (seul trou réel du rapport de couverture).
- Rapport de novembre à régénérer en fin de mois (`inv suivi --mois 2026-11 --force`, commentaire gardé), puis `statut: fait` ; mettre à jour les chiffres de `docs/gouvernance/green-it.md`. Chaque début de mois : `inv ci` puis `inv suivi`, commentaire.
- Manuel : avant PRO-02, demander aux testeurs leur logiciel de caisse et un fichier d'import exemple.
- `cadrage-flux.md` : flux d'export pro (FX7 et FX8, écrans) à ajouter quand PRO-01 et PRO-02 seront planifiés.

### Références

- Plan et spec : [sur-02-controle-jour-60](../docs/plans/sur-02-controle-jour-60.md), [spec](../docs/specs/sur-02-controle-jour-60.md)
- Plan et spec : [gov-03-risques-conformite](../docs/plans/gov-03-risques-conformite.md), [spec](../docs/specs/gov-03-risques-conformite.md)
- [risques](../docs/gouvernance/risques.md), [conformite](../docs/gouvernance/conformite.md), [lots](../docs/gouvernance/lots.md)
- [comprendre-dbt](../docs/comprendre-dbt.md)
- Plan et spec : [gov-01-gouvernance-donnees](../docs/plans/gov-01-gouvernance-donnees.md), [spec](../docs/specs/gov-01-gouvernance-donnees.md)
- Plan et spec : [dbt-05-collection-personnelle](../docs/plans/dbt-05-collection-personnelle.md), [spec](../docs/specs/dbt-05-collection-personnelle.md)
