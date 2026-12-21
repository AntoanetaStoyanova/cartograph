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

## [2026-12-21] — DBT-06 étapes 1 à 7 : modèles livrés, documents à jour, validation à faire

### Fait

- Session ouverte (`/workspace-init`).
- Plan dbt-06 — Étape 1 : Variantes et finitions des cartes. `cards-2026-12-10.parquet` : 0 % de cartes sans `variants` (en 23 919, fr 22 349, ja 13 361), sous le seuil de 10 %. `has_reverse_variant` ajouté à `stg_tcgdex__cards` (`coalesce(variants.reverse, false)`) et `dim_card` (`not_null`, contrat) ; test unitaire `stg_tcgdex__cards_reads_reverse_variant`, test `dim_card` mis à jour ; R-CAT-10 dans `regles-metier.md`. `inv ci` vert (556 tests) ; `inv okflint` : seules les 2 erreurs déjà connues de la spec infra.
- Décision : `weekly_change_band` (paliers de 5 %) remplacé par `weekly_change_pct`, variation de l'indice arrondie à une décimale (plan et spec DBT-06 mis à jour) ; l'indice est relatif, sans prix, et le seuil de 5 produits masque les petits groupes. Affichage à régler dans l'appli (« stable » sous ±0,5 %).
- Plan dbt-06 — Étape 2 : Produits de référence et prix hebdomadaires. `int_price_products` (une ligne par produit non ambigu à carte courante : `market`, plus petit `set_id`, `serie_id` de ce set, `rarity_code`, `rarity_level`, plus `has_reverse_variant` ajouté au plan pour `int_price_weekly`), `int_price_weekly` (`week_start` × produit × finition, `median_trend_price` ; semaines de 4 jours au moins, semaine de la dernière collecte écartée sans dimanche), tests unitaires `int_price_products_selects_reference_products` et `int_price_weekly_keeps_published_weeks`, tests singuliers `assert_price_product_single_market` (erreur) et `assert_price_product_single_group` (avertissement), R-PRX-13 et R-PRX-14 (lignes DBT-06 « À venir » retirées). `inv ci` vert (143 dbt), `okflint` : mêmes 2 erreurs connues. Contrôle sur `data/cartograph.duckdb` (lecture seule, sans prix) : 19 205 produits `europe`, 10 919 `ja`, semaine du 7 décembre exclue (4 jours, dimanche non collecté), 6 semaines publiées, aucun produit mixte ni sur deux séries ou codes.
- Plan dbt-06 — Étape 3 : `mart_price_baseline`, cas nominal. `dbt/models/marts/mart_price_baseline.{sql,yml}` : médiane des médianes hebdomadaires, repli set × code → série × code → code × marché → niveau × marché, seuil `min_baseline_products` (variable dbt, 5) par finition ; cibles = (set, code, marché) des cartes courantes de `dim_card`, `reverse_holo` si une carte a la variante reverse. Test unitaire `mart_price_baseline_resolves_fallback_chain` (seuil ramené à 2 par `overrides`), test singulier `assert_price_baseline_min_products`, R-PRX-15 et R-PRX-16. `inv ci` vert (159 dbt), `okflint` : mêmes 2 erreurs connues. `is_low_confidence` ne couvre ici que les replis `code` et `level` ; `promo` et `none` (étape 4). Build complet (`inv rebuild` puis `inv dbt`, snapshots jusqu'au 21 décembre) : 161 PASS, 1 avertissement connu (410 produits ambigus), `mart_price_baseline` 15 560 lignes sur 8 semaines (26 oct → 14 déc), 1 626 cibles (set, code, marché) toutes résolues la dernière semaine ; replis du dernier jour : set × code 1 475 lignes, série × code 303, code 159, niveau 8 (codes `common`, `uncommon`, `holo_rare`, `rare` en tête, `none` 2) ; durée du build 27 s.
- Plan dbt-06 — Étape 4 : `mart_price_baseline`, cas limites et fiabilité. `promo` et `none` s'arrêtent à série × code (jointure `code_groups` exclue) ; `is_low_confidence` vrai pour `code`, `level`, et `promo` / `none` du marché `europe`. Test unitaire `mart_price_baseline_limits_off_scale_codes` ; tests singuliers `assert_price_baseline_reverse_needs_variant` et `assert_price_marts_no_collected_price` ; R-PRX-17 et R-PRX-19 (nouvelle : aucune colonne de prix collecté dans les marts, hors liste du plan) dans `regles-metier.md`. `inv ci` vert (162 dbt), `okflint` : mêmes 2 erreurs. Effet attendu sur les données réelles (base non reconstruite depuis) : 3 lignes de la dernière semaine disparaissent (1 `promo` europe et 2 `none` japonais résolus par code), le reste est inchangé.
- Plan dbt-06 — Étape 5 : `mart_price_trends`. `dbt/models/marts/mart_price_trends.{sql,yml}` : indice de Jevons à base fixe (première semaine à `min_trend_products` produits, variable dbt ajoutée à 5), rapports au-delà de ×3 écartés, `weekly_change_pct` (variation depuis la semaine calendaire précédente, vide si elle est masquée ou absente), parts en hausse / stables / en baisse sur les produits appariés (stable sous 2,5 %, comparaison exacte en décimal), vides sous 5 produits appariés. Tests unitaires `mart_price_trends_computes_matched_index` (4 portées, attendus en `format: sql`) et `mart_price_trends_splits_scopes_markets_and_finishes`, tests singuliers `assert_price_trends_min_products` et `assert_price_trends_shares_valid`, R-PRX-18 ; `assert_price_marts_no_collected_price` relié au mart par `depends_on`. `inv ci` vert (179 dbt). Contrôle du SQL compilé sur `data/cartograph.duckdb` en lecture seule : 13 903 lignes, 8 semaines, minimum 5 produits suivis, aucun doublon ni part invalide, 1 s. Base non reconstruite (`inv dbt` à lancer).
- Plan dbt-06 — Étape 6 : Ordre des niveaux dans chaque set. Test singulier `assert_rarity_level_order_by_set` (avertissement) : produits européens `base`, dernière semaine, niveaux d'au moins 3 produits dans le set, part des sets où le niveau n+1 dépasse le niveau n, alerte sous 70 % par paire voisine, aucun prix dans le message. R-RAR-07 ajoutée, R-RAR-02 n'est plus « provisoire », ligne DBT-06 RAR de « À venir » retirée. Contrôle du SQL compilé sur `data/cartograph.duckdb` (lecture seule) : aucune alerte, parts de 76 % (1 < 2) à 100 % (4 < 5) ; avec un seuil relevé à 101 % le test remonte bien les 7 paires, sans prix. `inv ci` vert (180 dbt), `okflint` : mêmes 2 erreurs.
- Plan dbt-06 — Étape 7 : Documents (cinq tâches faites sur sept). Spec maîtresse (F14, tableau des couches, référence à battre, écran Marché), `roadmap-lots.md` (DBT-06 réécrit, case laissée décochée jusqu'à la validation ; ANO-01 modèle privé séparé ; INF-02 renvoie à `mart_price_baseline`), `infra-cloud-donnees-app.md` (D14, D20), `dbt-03-intermediate-rarete.md` (échelle contrôlée, plus provisoire), `CONTRIBUTING.md` (paragraphe sur les deux marts privés), `CLAUDE.md` (tables). `inv regles` : 82 règles, 0 écart. Règles validées par Antoaneta le 21 décembre : `regles-metier.md` à `statut: fait`, DBT-06 coché dans la roadmap, critères de la spec cochés. Reste : la durée de `Qualité` après son premier run avec DBT-06 (`green-it.md` seulement si les minutes facturées changent).
- Échantillon inchangé : ses variantes sont réelles (reverse vrai et faux) ; le cas sans variantes est couvert par le test unitaire, aucune carte réelle n'en manque.

### Reste à faire

- Point ouvert (après DBT-06) : mesurer si les variantes TCGdex `firstEdition` et `wPromo` faussent les médianes de `mart_price_baseline` (sets WotC) ; le cas échéant, exclure ces produits ou en faire des finitions. Compter d'abord les cartes concernées dans `cards-*.parquet`.
- Premier run de `Qualité` avec DBT-06 : `quality.yml` installe `code_ref` (`main` par défaut), donc lancer à la main avec `code_ref=develop` après le push (ou attendre la release), mesurer la durée, mettre à jour `docs/gouvernance/green-it.md` seulement si les minutes facturées changent, puis `statut: fait` sur le plan et la spec DBT-06.
- Lancer `uv run inv dbt` sur la vraie base avant le push : les tests des étapes 4 à 6 n'y ont été vérifiés que par leur SQL compilé en lecture seule.
- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Secret `B2_ENDPOINT` de `cartograph-prices` gardé pour INF-02 (API compatible S3, inutile au backend natif `b2` de `backup.yml`) ; le supprimer si INF-02 ne lit pas le bucket en S3.
- Corrections de documents restantes, à faire avec INF-01 et INF-02 : `CONTRIBUTING.md` (contrat de `Qualité`, « aucun artefact »), note INF dans le plan et la spec QUA-02 (critère « Aucun artefact »), `regles-metier.md` (règle « aucun prix collecté visible », R-COL-23), `green-it.md` si les minutes changent ; recompter les P1 ouverts de `calendrier.md` ; markdownlint non lancé sur les fichiers modifiés (pre-commit).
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

- Plan `docs/plans/dbt-06-reference-tendances.md`, spec `docs/specs/dbt-06-reference-tendances.md` ; `dbt/models/staging/tcgdex/stg_tcgdex__cards.{sql,yml}`, `dbt/models/marts/dim_card.{sql,yml}`, `docs/gouvernance/regles-metier.md` (R-CAT-10, R-PRX-13, R-PRX-14), `dbt/models/intermediate/int_price_{products,weekly}.{sql,yml}`, `dbt/tests/assert_price_product_single_{market,group}.{sql,yml}`, `dbt/models/marts/mart_price_{baseline,trends}.{sql,yml}`, `dbt/tests/assert_price_trends_{min_products,shares_valid}.{sql,yml}`, `dbt/tests/assert_rarity_level_order_by_set.{sql,yml}`, `dbt/tests/assert_price_baseline_{min_products,reverse_needs_variant}.{sql,yml}`, `dbt/tests/assert_price_marts_no_collected_price.{sql,yml}`, variable `min_baseline_products` de `dbt/dbt_project.yml`.

## [2026-12-11] — Fin d'INF-01, DBT-06 planifié

### Fait

- Session ouverte (`/workspace-init`).
- INF-01 fini : PR #57 (v0.13.0) fusionnée le 10/12 ; `Qualité` vert (run 48748239393, `status.json` à `tests_failed: 0`) ; `Copie B2` vert (run 48808418654, 0 différence) ; plan à `statut: fait`.
- DBT-06 instruit sur la vraie base (44 jours) puis planifié : `docs/specs/dbt-06-reference-tendances.md` et `docs/plans/dbt-06-reference-tendances.md` créés. Décisions actées dans la spec : clé `rarity_code` avec repli set → série → code → niveau (seuil 5 produits), médiane hebdomadaire de `trend_price`, finitions selon les variantes TCGdex, marché `ja` / `europe`, `is_low_confidence`, indices de Jevons et parts sans niveau de prix, échelle inchangée (contrôle d'ordre dans chaque set), ANO-01 en modèle privé.
- Spec et plan DBT-06 modifiés hors session à 16:45 (mise en forme) : 7 étapes et `statut: en cours` inchangés, l'étape 1 reste la prochaine.

### Reste à faire

- Exécuter docs/plans/dbt-06-reference-tendances.md — Étape 2 : Produits de référence et prix hebdomadaires.
- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Secret `B2_ENDPOINT` de `cartograph-prices` gardé pour INF-02 (API compatible S3, inutile au backend natif `b2` de `backup.yml`) ; le supprimer si INF-02 ne lit pas le bucket en S3.
- Corrections de documents restantes, à faire avec INF-01 et INF-02 : `CONTRIBUTING.md` (contrat de `Qualité`, « aucun artefact »), note INF dans le plan et la spec QUA-02 (critère « Aucun artefact »), `regles-metier.md` (règle « aucun prix collecté visible », R-COL-23), `green-it.md` si les minutes changent ; recompter les P1 ouverts de `calendrier.md` ; markdownlint non lancé sur les fichiers modifiés (pre-commit).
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

- [../docs/specs/dbt-06-reference-tendances.md](../docs/specs/dbt-06-reference-tendances.md)
- [../docs/plans/dbt-06-reference-tendances.md](../docs/plans/dbt-06-reference-tendances.md)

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

- Fin d'INF-01 (`../docs/plans/lot-inf-01-copie-statut.md`, étape 5), le 11 décembre : si pas encore fait, commit des documents (dont `docs/gouvernance/suivi/2026-12.md`, brouillon commenté au 10 décembre) et `inv release` ; fusionner la PR `develop` → `main` ; dans `cartograph-prices`, `gh workflow run quality.yml` (sans `code_ref`) vert et `status.json` à `tests_failed: 0` (remplace l'échec volontaire `assert_broken`), `gh workflow run backup.yml` vert, 0 différence ; puis plan à `statut: fait`. Ensuite `/workspace-plan` DBT-06. Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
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
