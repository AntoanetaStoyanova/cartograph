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
- Décisions actées : dbt tourne dans le dépôt privé `cartograph-prices` (`quality.yml`), lancé par une dernière étape `if: always()` de `collect.yml` ; Dagster éphémère dans GitHub Actions, groupe de dépendances séparé ; deux lots (ORC-03 puis QUA-02) ; `inv dbt` / `inv rebuild` séparés de Dagster, un seul projet dbt. Objectif : tout automatisé et gratuit, sans le poste (Dagster+ et VM écartés).
- Plans ORC-03 et QUA-02 relus et corrigés : mode explicite `CARTOGRAPH_DBT_MODE` (`real` / `sample`) et constantes déplacées dans `cartograph.config` ; `dbt parse` avant Dagster (`inv dagster-check`, `quality.yml`) ; sélection des seuls assets dbt (pas `--select '*'`) ; `code_ref` de `collect.yml` transmis à `quality.yml` ; ORC-03 publié sur `main` avant les essais de QUA-02.

### Reste à faire

- Exécuter docs/plans/qua-02-dbt-apres-collecte.md — Étape 2 : workflow privé `quality.yml`. Prérequis : cloner `cartograph-prices` en `../cartograph-prices`, ajouter `actions: write` à `PRICES_TOKEN`, ORC-03 publié sur `main` par `inv release`.
- GOV-07 corrigé après `/cr` : `inv finish` (pull request vers `develop`).
- Éventuel : test `relationships` de `dim_card.cardmarket_product_id` vers `int_cardmarket_products` (seul trou réel du rapport de couverture).
- Avant la porte 1 : relire dans un navigateur les conditions de Cardmarket et de TCGplayer (veille).
- Rapport de novembre à régénérer en fin de mois (`inv suivi --mois 2026-11 --force`, commentaire gardé), puis `statut: fait` ; mettre à jour les chiffres de `docs/gouvernance/green-it.md`. Chaque début de mois : `inv ci` puis `inv suivi`, commentaire.
- Antoaneta : avant PRO-02, demander aux testeurs leur logiciel de caisse et un fichier d'import exemple.
- `cadrage-flux.md` : flux d'export pro (FX7 et FX8, écrans) à ajouter quand PRO-01 et PRO-02 seront planifiés.

### Références

- [../docs/specs/orc-03-dagster-sans-serveur.md](../docs/specs/orc-03-dagster-sans-serveur.md), [../docs/plans/orc-03-dagster-sans-serveur.md](../docs/plans/orc-03-dagster-sans-serveur.md)
- [../docs/specs/qua-02-dbt-apres-collecte.md](../docs/specs/qua-02-dbt-apres-collecte.md), [../docs/plans/qua-02-dbt-apres-collecte.md](../docs/plans/qua-02-dbt-apres-collecte.md)
