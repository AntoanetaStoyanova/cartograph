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

## [2026-12-24] — INF-02 : export, figeage et publication

### Fait

- Session ouverte (`/workspace-init`).
- Plan lot-inf-02-export-public — Étape 4 : Export et figeage (code écrit, 11 tests de `test_export.py` et `test_status.py` verts, `inv ci` vert, 570 tests, 86 règles sans écart ; `okflint` : 2 erreurs connues). Créés : `src/cartograph/bin/export.py`, `tests/test_export.py` ; `status.py` expose `count_results` ; règles R-PRX-22 (figeage) et R-PRX-23 (refus sans tests verts), à relire par Antoaneta. Refus aussi sans aucun test réussi, avec un fichier publié absent ou des colonnes hors liste blanche.
- Plan lot-inf-02-export-public — Étape 5 : Publication par `Qualité` (partielle). Étape « Publier les valeurs par carte » écrite dans `../cartograph-prices/.github/workflows/quality.yml` (non commitée ; actionlint et zizmor verts, jamais exécutée). `STATUS_TOKEN` réutilisé (expire le 9 décembre 2027). Release `values`, fichier `card_values.parquet` ; le fichier publié est obligatoire (premier export à la main), l'ancien gardé en `card_values.previous.parquet`.

### Reste à faire

- Exécuter `docs/plans/lot-inf-02-export-public.md` — Étape 5, à la suite, par Antoaneta ou avec son accord : (1) premier export et création de la Release publique : `uv run inv dbt`, `uv run python -m cartograph.bin.export --output data/card_values.parquet`, `gh release create values data/card_values.parquet -R AntoanetaStoyanova/cartograph-data --title "Valeurs par carte" --notes "Valeurs estimées par paliers." --latest=false` ; (2) pousser le code et le workflow sur une branche, `gh workflow run quality.yml -R AntoanetaStoyanova/cartograph-prices --ref <branche> -f code_ref=<branche>` ; (3) lecture DuckDB sans jeton et durée notée ici.
- Ne fusionner `quality.yml` dans `main` de `cartograph-prices` qu'une fois `cartograph.bin.export` dans `main` de `cartograph` : sinon chaque `Qualité` quotidien échoue.
- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Secret `B2_ENDPOINT` de `cartograph-prices` gardé pour INF-02 (API compatible S3, inutile au backend natif `b2` de `backup.yml`) ; le supprimer si INF-02 ne lit pas le bucket en S3.
- Corrections de documents restantes, à faire avec INF-01 et INF-02 : `CONTRIBUTING.md` (contrat de `Qualité`, « aucun artefact »), note INF dans le plan et la spec QUA-02 (critère « Aucun artefact »), `regles-metier.md` (règle « aucun prix collecté visible », R-COL-23), `green-it.md` si les minutes changent ; recompter les P1 ouverts de `calendrier.md` ; markdownlint non lancé sur les fichiers modifiés (pre-commit).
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

## [2026-12-23] — DBT-06 terminé, plan INF-02 rédigé

### Fait

- `/workspace-plan lot-inf-02-export-public` : `docs/specs/lot-inf-02-export-public.md` et `docs/plans/lot-inf-02-export-public.md` créés (5 étapes). Décidé : Parquet seul (JavaScript attend Q7). Paliers tranchés après mesure (écart produit-médiane du groupe : 35 % en médiane) : valeur au palier de 5 %, variation par pas de 2,5 %. Figeage de l'historique retenu (Antoaneta).
- Plan dbt-06 — Étape 7 : dernière tâche. Premier run de `Qualité` avec DBT-06 : 2 min 40 s, soit 3 minutes facturées comme avant ; `green-it.md` inchangé. `inv dbt` sur la vraie base fait et données contrôlées ; `develop` poussé, pull request vers `main` ouverte. Plan et spec DBT-06 à `statut: fait`.
- Revue `/cr` : `int_price_products` ne choisit plus de `min()` entre cartes divergentes ; set, série, code et niveau sont vides quand elles divergent (R-PRX-13 mise à jour, test unitaire étendu, filtres `set_id is not null` dans `mart_price_baseline`, `mart_price_trends`, `assert_rarity_level_order_by_set`). `firstEdition` et `wPromo` mesurés : `wPromo` vrai nulle part ; `firstEdition` sur 1 193 cartes, tous les produits des sets WotC, donc rien à comparer par set ; replis code et niveau +23 % (`rare`), +11 %, +7 % pour 33 lignes sur 875, laissés tels quels (limite notée dans R-PRX-17). Suivi : `assert_price_product_single_group` (avertissement) compte les produits exclus, 4 au 23 décembre (297254, 297255, 297257, 297258 : `tk-sm-l` et `tk-sm-r`). `inv dbt` : 180 PASS, 2 WARN, 0 ERROR.

- Plan lot-inf-02-export-public — Étape 1 : Fourchette du groupe. `mart_price_baseline` expose `value_low` et `value_high` (`quantile_cont` 0,25 et 0,75, même repli que `estimated_value`) ; yml, test singulier `assert_price_baseline_range_order`, tests unitaires étendus, R-PRX-15 et R-PRX-16 complétées. Percentiles 25–75 gardés (10–90 reste possible). `inv dbt` : 183 PASS, 2 WARN connus ; `inv ci` vert ; `okflint` : 2 erreurs connues.

- Plan lot-inf-02-export-public — Étape 2 : Paliers et modèle public. Créés : `dbt/macros/price_band.sql` et `.yml`, `dbt/models/marts/mart_public_card_values.sql` et `.yml` (contrat, `unique`, `not_null`, test unitaire). Variation calculée sur la valeur exacte du groupe puis arrondie à 2,5 ; vide si le repli change. Pas d'indice de palier (inutile). Vraie base : 592 216 lignes, 34 874 cartes, fourchettes toutes ordonnées. `inv dbt` : 195 PASS, 2 WARN connus ; `inv ci` vert (82 règles, 0 écart) ; `okflint` : 2 erreurs connues.

- Plan lot-inf-02-export-public — Étape 3 : Aucun prix brut visible. Tests singuliers `assert_public_no_collected_price` (liste blanche) et `assert_public_values_on_scale` (paliers 1,05^k, variation multiple de 2,5) ; règles R-PRX-20 et R-PRX-21 (à relire par Antoaneta) ; `tests/test_dbt_public_no_price.py` (nominal, colonne `trend_price` ajoutée, valeur hors échelle ; l'échantillon n'a aucune ligne publique, la ligne fausse est injectée).

### Reste à faire

- Exécuter `docs/plans/lot-inf-02-export-public.md` — Étape 4 : Export et figeage.
- Rapport de décembre à régénérer en fin de mois (`--force`, commentaire gardé).
- Test instable préexistant : `tests/test_orchestration_run.py` (`test_failing_dbt_test_fails_the_materialization`, `test_dbt_selection_fails_on_a_broken_test`) échoue 1 fois sur 3 lancements (dbt signale bien `assert_broken` en erreur, mais Dagster ne remonte aucun contrôle en échec) ; à corriger à part, sans lien avec `backup.py`.
- Secret `B2_ENDPOINT` de `cartograph-prices` gardé pour INF-02 (API compatible S3, inutile au backend natif `b2` de `backup.yml`) ; le supprimer si INF-02 ne lit pas le bucket en S3.
- Corrections de documents restantes, à faire avec INF-01 et INF-02 : `CONTRIBUTING.md` (contrat de `Qualité`, « aucun artefact »), note INF dans le plan et la spec QUA-02 (critère « Aucun artefact »), `regles-metier.md` (règle « aucun prix collecté visible », R-COL-23), `green-it.md` si les minutes changent ; recompter les P1 ouverts de `calendrier.md` ; markdownlint non lancé sur les fichiers modifiés (pre-commit).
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

- Séance tutorat (sujet 1 : but et schéma global) : 12 termes ajoutés à « Le vocabulaire en bref » de `docs/prise-en-main/fiche-metier.md` (TCGdex, API, Collecte, Parquet, Release GitHub, SHA-256, DuckDB, dbt, couches dbt, test de qualité, public/privé, valeur estimée).
- Séance tutorat (sujet 2 : fil de `swsh11-130`, carte à produit ambigu `670816`) : 5 termes ajoutés au vocabulaire de `fiche-metier.md` (grain, dépivoter, produit ambigu, `is_current`, `removed_on`).
- Séance tutorat (sujet 3 : staging) : 5 termes ajoutés au vocabulaire de `fiche-metier.md` (vue, `qualify`, `null`, finition TCGplayer, `non_negative`).

### Reste à faire

- Tutorat : sujet 4 (intermediate) ensuite. Écart à corriger : spec maîtresse et `cadrage-flux.md` disent « catalogue hebdomadaire », le code le met à jour chaque jour.
- Point ouvert (après DBT-06) : mesurer si les variantes TCGdex `firstEdition` et `wPromo` faussent les médianes de `mart_price_baseline` (sets WotC) ; le cas échéant, exclure ces produits ou en faire des finitions. Compter d'abord les cartes concernées dans `cards-*.parquet`.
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
