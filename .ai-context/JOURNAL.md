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
> - Plan qua-02-dbt-apres-collecte — Étape 5 : PR automatique. Créés : `src/cartograph/bin/rarity_pr.py` (lit `int_rarity_unmapped` ; code = `snake_case` ; niveau repris du code s'il existe au seed ; CSV échappé, ligne insérée dans l'ordre alphabétique ; `gh api` sans shell, nom à caractères de contrôle refusé, Markdown en code ; branche `rarity/<code>` ; PR vers `develop` ; PR ouverte réutilisée ; branche existante sans PR : seule la PR est créée ; lien dans `$GITHUB_STEP_SUMMARY` ; aucun prix ; jamais de fusion), `tests/test_rarity_pr.py` (19 tests), `CODE_REPO` dans `cartograph.config`, étape `if: failure() && steps.build.conclusion == 'failure'` dans `quality.yml` (à pousser). `actionlint` propre ; `zizmor --persona=pedantic` propre, `auditor` signale `secrets-outside-env` (comme `PRICES_TOKEN` dans `collect.yml`). `inv ci` (476 tests) et `inv okflint` verts. Limites connues : plusieurs raretés manquantes = plusieurs PR qui modifient le même CSV (conflits possibles, insertions à des endroits différents) ; le seed lu est celui de `develop`.

### Reste à faire
> - ce qu'il reste à faire
>
> ### Références
> - fichiers, specs, plans

---

## [2026-12-07] — QUA-02 et ORC-03 planifiés (Dagster sans serveur)

### Fait

- Session ouverte (`/workspace-init`).
- `docs/specs/orc-03-dagster-sans-serveur.md` et `docs/plans/orc-03-dagster-sans-serveur.md` créés (5 étapes) ; `docs/specs/qua-02-dbt-apres-collecte.md` et `docs/plans/qua-02-dbt-apres-collecte.md` créés (5 étapes). Roadmap : ORC-03 ajouté, QUA-02 réécrit, ordre d'exécution à jour.
- Plan orc-03-dagster-sans-serveur — Étape 1 : Dépendances et essai de compatibilité. `pyproject.toml` (groupe `orchestration`, inclus dans `dev`) et `uv.lock` modifiés. `--no-dev` n'installe pas Dagster. Essai réel : dagster 1.13.32 + dagster-dbt 0.29.32 + dbt-core 1.12.7 compatibles (108 PASS sur l'échantillon, `dim_set` seul OK). Constats : dbt tourne depuis `dbt/`, donc `snapshot_dir` et `CARTOGRAPH_DUCKDB` doivent être absolus ; un build en échec sort en code 1 ; `--select '*'` ignore les assets externes (les sélectionner explicitement est refusé).
- Plan orc-03-dagster-sans-serveur — Étape 2 : Module `cartograph.orchestration`. Créés : `src/cartograph/dbt_project.py` (constantes, `DbtSettings`, mode `CARTOGRAPH_DBT_MODE`), `src/cartograph/orchestration/{__init__,assets}.py`, `tests/test_orchestration.py` ; `tasks/__init__.py` importe les constantes. Décisions : constantes dans `dbt_project.py` et non `cartograph.config` (qui exige `TCGDEX_USER_AGENT`) ; `defs` et `dbt_assets` appliqués par appel, pas en décorateur (beartype claw enveloppe l'objet Dagster) ; sources dbt renommées `collecte/<table>` par le translator ; la base est passée à dbt par `os.environ` (`DbtCliResource.cli` n'a pas d'argument `env`).
- Plan orc-03-dagster-sans-serveur — Étape 3 : Matérialisation et code de sortie. Créé `tests/test_orchestration_run.py` (copie du projet dbt en dossier temporaire : matérialisation sur base temporaire avec tests hors `donnees_reelles` ; test dbt cassé = échec) ; `build_definitions` prend `project_dir` (`assets.py`). Vérifié à la main : `dagster asset materialize -m cartograph.orchestration --select '*'` sort en code 1 sur un test dbt cassé, 0 sinon. Ces deux tests ajoutent environ une minute à `inv ci`.
- Plan orc-03-dagster-sans-serveur — Étape 4 : `inv ci`. `tasks/__init__.py` : tâche `dagster_check` (`dbt parse` en mode échantillon, puis `dagster definitions validate -m cartograph.orchestration` avec `CARTOGRAPH_DBT_MODE=sample`), placée dans les `pre` de `ci` entre `dbt` et `regles` ; testée dans `tests/test_tasks_dbt.py`. Vérifiée depuis un `dbt/target` vide. mypy strict propre sur `orchestration` et `dbt_project`.
- Plan orc-03-dagster-sans-serveur — Étape 5 : Documentation. `docs/gouvernance/veille.md` (ligne Dagster et révision du 7 décembre 2026), spec maîtresse (question Dagster tranchée, retiré de la ligne P3), `CONTRIBUTING.md` (section Dagster, `inv dagster-check` dans `inv ci`), roadmap (ORC-03 coché). ORC-03 terminé : plan et spec en `statut: fait`, `inv ci` et `inv okflint` verts.
- Plan qua-02-dbt-apres-collecte — Étape 1 : `inv rebuild` sans les tests réels. `tasks/__init__.py` (`build --exclude tag:donnees_reelles`), `tests/test_tasks_rebuild.py` (`test_rebuild_excludes_real_data_tests`), règle R-QUA-11 dans `regles-metier.md`, `CONTRIBUTING.md` et `README.md`. `inv ci` et `inv okflint` verts.
- Plan qua-02-dbt-apres-collecte — Étape 2 (partielle) : `../cartograph-prices/.github/workflows/quality.yml` écrit (`workflow_dispatch` + `code_ref`, `permissions: {}` et `contents: read` au job, 30 min, concurrency, actions épinglées comme `collect.yml`, `TCGDEX_USER_AGENT` littéral exigé par `cartograph.config`). `actionlint` et `zizmor --persona=pedantic` sans alerte. Premier run (7 décembre 2026, `main`, 2 min 38 s dont téléchargement 1 min 38 s) : installation, téléchargement avec le `GITHUB_TOKEN`, `dbt parse` OK ; échec voulu de dbt : `not_null_int_rarity_mapping_rarity_code`, la rareté « Rare Shining » (9 cartes, set SM3p) est absente du seed `rarity_levels`. Constat réel, pas un défaut du workflow ; `inv rebuild` échoue aussi (86 PASS, 1 ERROR).
- QUA-02 replanifié (9 étapes) : quarantaine des raretés absentes du seed (`dim_card.is_rarity_mapped`, `int_rarity_unmapped`), test `assert_rarity_mapped` à la place des `not_null` sur `rarity_code`, PR automatique vers `cartograph` (jamais fusionnée seule, sans prix dans le texte : dépôt public, R-COL-23), essai de bout en bout à l'étape 7 ; spec, plan et roadmap (QUA-02, DBT-06) mis à jour. Contrainte « le workflow ne lit que le code de sortie » reformulée : dbt seul décide, le script ne fait que mettre en forme.
- Décisions actées : dbt tourne dans le dépôt privé `cartograph-prices` (`quality.yml`), lancé par une dernière étape `if: always()` de `collect.yml` ; Dagster éphémère dans GitHub Actions, groupe de dépendances séparé ; deux lots (ORC-03 puis QUA-02) ; `inv dbt` / `inv rebuild` séparés de Dagster, un seul projet dbt. Objectif : tout automatisé et gratuit, sans le poste (Dagster+ et VM écartés).
- Plans ORC-03 et QUA-02 relus et corrigés : mode explicite `CARTOGRAPH_DBT_MODE` (`real` / `sample`) et constantes déplacées dans `cartograph.config` ; `dbt parse` avant Dagster (`inv dagster-check`, `quality.yml`) ; sélection des seuls assets dbt (pas `--select '*'`) ; `code_ref` de `collect.yml` transmis à `quality.yml` ; ORC-03 publié sur `main` avant les essais de QUA-02.
- Décisions QUA-02 (discussion) : la PR étant créée avec `PRICES_TOKEN` (au nom d'Antoaneta), GitHub ne la notifie pas ; le signal est l'e-mail « Run failed » du workflow en échec (`assert_rarity_mapped`), plus les notifications Actions de GitHub Mobile. Le lien de la PR est écrit dans `$GITHUB_STEP_SUMMARY` ; pas de PR en double si celle de la rareté est encore ouverte (lien de l'existante remis dans le résumé). Aucun prix, ni dans la PR ni dans le journal du workflow ; nom de rareté échappé dans le Markdown. Si `'*'` est gardé pour Dagster, consigner pourquoi. Ligne QUA-02 de `docs/plans/roadmap-lots.md` complétée en ce sens.
- Plan QUA-02 complété : aucun prix nulle part (PR, journal, résumé) ; nom de rareté échappé ; PR créée avec `PRICES_TOKEN` donc sans notification pour toi, le signal est l'e-mail « Run failed » et le lien de la PR dans `$GITHUB_STEP_SUMMARY` (PR existante réutilisée, pas de doublon) ; notifications Actions de GitHub Mobile à documenter dans `CONTRIBUTING.md` (étape 9). La vérification complète (run rouge, e-mail, lien) se fait à l'étape 7, la PR n'existant qu'après l'étape 5.
- Plan qua-02-dbt-apres-collecte — Étape 2 : sélection Dagster. `quality.yml` : `--select 'kind:dbt'` (au lieu de `'*'`) ; `CONTRIBUTING.md`, docstring de `orchestration/__init__.py`, nouveau test `test_dbt_selection_fails_on_rarity_missing_from_seed_then_passes` (seed sans « Common » : échec, puis succès). `group:default` marche aussi, `key:` refusé. `inv ci` (450 tests) et `inv okflint` verts ; `actionlint` et `zizmor` propres. Le run vert et le test cassé sur GitHub restent à l'étape 7.
- Plan qua-02-dbt-apres-collecte — Étape 3 : quarantaine des raretés inconnues. Créés : `dbt/models/intermediate/int_rarity_unmapped.{sql,yml}` (vue, contrat, test unitaire) ; `dim_card.is_rarity_mapped` (sql, yml, test unitaire « Rare Shining ») ; `not_null` retirés de `int_rarity_mapping.rarity_code` et `dim_card.rarity_code`. R-RAR-05 reformulée provisoirement (étape 4 la complète) ; `tests/test_orchestration_run.py` : `test_dbt_selection_fails_on_a_broken_test` et `test_rarity_missing_from_seed_does_not_block_the_build` (remplacent l'essai « Common », devenu faux sans `not_null`). Décisions : pas de `premiere_vue_le` (le staging ne garde que la dernière ligne par carte) ; périmètre de `int_rarity_unmapped` = cartes hors TCG Pocket, comme `dim_card`. `inv ci` (451 tests) et `inv okflint` verts.
- Plan qua-02-dbt-apres-collecte — Étape 4 : test `assert_rarity_mapped`, règles, `inv rebuild`. Créés : `dbt/tests/assert_rarity_mapped.{sql,yml}` (`log` + `run_query` OK sur dbt-core 1.12.7 ; ligne CSV `nom,code,` avec échappement CSV, nom journalisé en JSON, retours à la ligne neutralisés) ; `tests/test_dbt_rarity_mapped.py` (jeu complet passe ; seed sans « Common » : seul ce test échoue, `dim_card` en succès, ligne proposée `Common,common,` ; nom hostile `A, "B"` échappé) ; `tasks/__init__.py` : `rebuild` remplace la base si seul `assert_rarity_mapped` échoue (lecture de `dbt/target/run_results.json`, supprimé avant le build) + 3 tests ; `tests/test_orchestration_run.py` : la rareté absente fait échouer la matérialisation par ce seul test ; R-RAR-05 réécrite ; `CONTRIBUTING.md` (`inv rebuild`). `inv ci` et `inv okflint` verts.
- Prise en main : `docs/prise-en-main/fiche-metier.md` créée (besoin, chemin de la donnée, glossaire, 10 règles clés, avancement), tirée de la spec maîtresse, de `cadrage-flux.md` et de `regles-metier.md`. Dossier ajouté au `.gitignore`.

### Reste à faire

- Exécuter docs/plans/qua-02-dbt-apres-collecte.md — Étape 6 : déclenchement depuis `collect.yml` (prérequis : `actions: write` sur `PRICES_TOKEN`, à régler à la main). Avant l'étape 7 : créer le secret `CODE_PR_TOKEN` dans `cartograph-prices` (`contents` et `pull-requests` : write sur `cartograph`) et pousser `quality.yml`.
- « Rare Shining » n'est pas ajoutée à la main : la première PR automatique (étape 7) la propose, Antoaneta choisit le niveau. Le run vert de `quality.yml` et le test cassé suivent (étape 7) ; `actions: write` sur `PRICES_TOKEN` et jeton de PR requis avant les étapes 5 et 6.
- Lors de l'essai de bout en bout de QUA-02 : vérifier que le run est rouge, que l'e-mail d'échec arrive, que le résumé contient le lien de la PR et que ce lien s'ouvre dans GitHub Mobile.
- GOV-07 corrigé après `/cr` : `inv finish` (pull request vers `develop`).
- Éventuel : test `relationships` de `dim_card.cardmarket_product_id` vers `int_cardmarket_products` (seul trou réel du rapport de couverture).
- Avant la porte 1 : relire dans un navigateur les conditions de Cardmarket et de TCGplayer (veille).
- Rapport de novembre à régénérer en fin de mois (`inv suivi --mois 2026-11 --force`, commentaire gardé), puis `statut: fait` ; mettre à jour les chiffres de `docs/gouvernance/green-it.md`. Chaque début de mois : `inv ci` puis `inv suivi`, commentaire.
- Antoaneta : avant PRO-02, demander aux testeurs leur logiciel de caisse et un fichier d'import exemple.
- `cadrage-flux.md` : flux d'export pro (FX7 et FX8, écrans) à ajouter quand PRO-01 et PRO-02 seront planifiés.

### Références

- [../docs/specs/orc-03-dagster-sans-serveur.md](../docs/specs/orc-03-dagster-sans-serveur.md), [../docs/plans/orc-03-dagster-sans-serveur.md](../docs/plans/orc-03-dagster-sans-serveur.md)
- [../docs/specs/qua-02-dbt-apres-collecte.md](../docs/specs/qua-02-dbt-apres-collecte.md), [../docs/plans/qua-02-dbt-apres-collecte.md](../docs/plans/qua-02-dbt-apres-collecte.md)
- [../docs/prise-en-main/fiche-metier.md](../docs/prise-en-main/fiche-metier.md)
