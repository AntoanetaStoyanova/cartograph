# Contributing to cartograph

Standards de développement du projet. Ces règles s'appliquent à tout contributeur humain ou IA (Claude Code inclus).

---

## Type hints

Obligatoires partout — arguments, valeurs de retour, variables ambiguës.

```python
def process(data: list[str], limit: int = 10) -> dict[str, int]: ...
```

- `mypy --strict` doit passer sans erreur
- Pas de `Any`, sauf pour du JSON externe non typé (réponses d'API : `dict[str, Any]`) ; tout autre usage est justifié par un commentaire

---

## Docstrings

Obligatoires sur tous les modules, classes et fonctions publiques. Format NumPy, résumé sur la ligne qui suit les guillemets, types repris de la signature :

```python
def fetch(url: str, timeout: int = 30) -> bytes:
    """
    Télécharge le contenu d'une URL.

    Parameters
    ----------
    url : str
        URL cible.
    timeout : int
        Délai max en secondes.

    Returns
    -------
    bytes
        Contenu brut de la réponse.

    Raises
    ------
    ValueError
        Si l'URL est invalide.
    """
```

Classes : section `Attributes` au même format. Doctests : section `Examples`.

Fonctions privées (`_nom`) : docstring courte en une ligne suffit.

---

## Style & formatage

Outil unique : **Ruff** (formatage + lint).

```bash
uv run ruff format .   # formate
uv run ruff check .    # lint
```

- Longueur de ligne : 88 caractères
- Guillemets doubles
- Imports triés automatiquement (isort via Ruff)

---

## Tests

```bash
uv run pytest          # lance tous les tests + coverage
```

- Couverture minimale : **88%** (bloquant en CI)
- Les doctests comptent (`--doctest-modules` activé)
- Un test = un comportement précis, pas une fonction
- Nommage : `test_<comportement>.py`, fonctions `test_<ce_qui_est_verifie>()`
- Un test qui garantit une règle de `docs/gouvernance/regles-metier.md` porte `@pytest.mark.regle("R-COL-02")` (un marqueur par règle, `--strict-markers` actif)
- Un test qui lance dbt ou Dagster porte `@pytest.mark.dbt` (`pytestmark = pytest.mark.dbt` pour un fichier entier) : `inv finish` le saute quand la branche ne touche pas dbt (environ 415 s sur les 440 de pytest, mesure du 8 décembre 2026)

---

## Contrôles

Une fois après le clonage :

```bash
uv sync
uv run inv hooks       # installe le hook pre-commit
```

À chaque `git commit`, pre-commit contrôle les fichiers du commit (`.pre-commit-config.yaml`) :

| Fichiers | Contrôles |
| --- | --- |
| Tous | fins de ligne LF, fin de fichier, espaces en fin de ligne, BOM, gros fichiers, casse des noms |
| Python | `ruff check`, `ruff format` |
| Markdown | markdownlint (`.markdownlint-cli2.yaml`) |
| YAML, JSON, TOML | validité ; prettier formate le YAML et le JSON |
| Workflows (`.github/workflows/`) | actionlint, zizmor (`--persona=pedantic`) |
| SQL de `dbt/models/` et `dbt/analyses/` | sqlfluff (`.sqlfluff`, voir « Standard SQL ») |

- Si un contrôle corrige un fichier, le commit est refusé : relire la correction, `git add`, recommencer le commit.
- « Stashing unstaged files » : les modifications hors du commit sont mises de côté pendant les contrôles, puis remises.
- `git commit --no-verify` saute les contrôles pour un commit de travail ; `inv finish` ne les relance pas, la CI de la pull request les rattrape (`inv lint` pour les lancer avant).
- Les réponses d'API enregistrées dans `tests/fixtures/` gardent leur structure ; leurs prix sont fictifs (`4000 + n + 0.37`, vérifié par `tests/test_fixtures_prices.py`), comme ceux des `prices-*.parquet` de `dbt/sample/snapshots/` (`0` ou `4000 + n + 0.37`, même test).

Avant une pull request, depuis la branche `feature/…` :

```bash
uv run inv finish      # mypy et pytest (dbt si la branche y touche), push, puis pull request vers develop
```

`inv finish` refuse une autre branche qu'une `feature/…` et un arbre de travail non propre ; si la pull request existe déjà, il affiche son lien. Si la branche modifie `src/`, `tasks/`, `dbt/models/` ou `dbt/macros/` sans aucun commit `feat`, `fix`, `refactor` ou `perf` (seuls préfixes qui font monter la version), il affiche les commits et demande confirmation avant le push ; « n » ou Entrée arrête la tâche, le temps d'un `git commit --amend`. Contrôles : mypy, puis `pytest -m "not dbt"` ; si la branche modifie `dbt/`, `src/cartograph/orchestration…`, `src/cartograph/dbt_project.py`, `tests/test_dbt_…`, `tests/test_orchestration…` ou `uv.lock` (montée de dbt ou de Dagster), pytest complet et `inv dbt --sample` à la place. Ni pre-commit sur tous les fichiers (le hook contrôle chaque commit) ni okflint : la CI de la pull request lance `inv ci` complet. Les contrôles se lancent aussi seuls :

```bash
uv run inv ci          # pre-commit sur tous les fichiers, mypy, pytest, dbt build sur l'échantillon, inv dagster-check, inv regles
uv run inv okflint     # en-tête et liens des specs et plans locaux de docs/
uv run inv regles      # lien entre regles-metier.md et les tests (dbt parse, puis contrôle) ; --no-parse réutilise dbt/target/manifest.json
```

`uv run inv clean` supprime les fichiers générés (caches, couverture, `dbt/target/`, base échantillon, `docs/_build/`) déclarés dans `.clean`, à la racine : un motif glob par ligne, relatif à la racine, `/` final pour un dossier, `#` pour un commentaire. Pour nettoyer un nouveau fichier généré, ajouter son motif à `.clean` plutôt qu'écrire un `rm`. La tâche échoue sans rien supprimer si un motif touche un fichier suivi par Git, sort du dépôt ou atteint un chemin protégé (`.env`, `.venv/`, `.git/`, `data/snapshots/`, `data/raw/`, `data/cartograph.duckdb`, `docs/plans/`, `docs/specs/`). `inv finish` et `inv release` la lancent à la fin ; `inv ci` non, pour garder `htmlcov/` et `dbt/target/` après un échec.

Sur GitHub, le workflow `CI` (`.github/workflows/ci.yml`) lance `uv run inv ci` sur chaque pull request vers `develop` et `main` (de une à trois minutes sur un poste, dbt et Dagster compris) ; un nouveau push sur la branche annule l'exécution en cours. La variable GitHub Actions `TCGDEX_USER_AGENT` du dépôt doit exister : `cartograph.config` l'exige à l'import.

Les specs et plans de `docs/` (locaux, non suivis par Git) commencent par un en-tête vérifié par okflint (`okf-base.yaml`) :

```yaml
---
type: plan             # spec, plan, note ou reference
statut: en cours       # brouillon, en cours, fait ou abandonné
redige_le: 2026-10-30
lot: CI-00             # facultatif
---
```

---

## Organisation du code

```text
src/cartograph/
├── __main__.py     # python -m cartograph : journalise le démarrage et les langues
├── bin/            # modules métier (fonctions), importés en cartograph.bin.<module>
├── config/         # constantes et paramètres
├── data/           # chargement / sauvegarde de données
├── log/            # configuration des logs (jamais print() en production)
└── notebook/       # utilitaires pour notebooks Jupyter
```

Les transformations dbt (dbt-duckdb) vivent dans `dbt/`, hors du paquet Python :

```text
dbt/
├── dbt_project.yml     # matérialisations par couche, variable snapshot_dir
├── profiles.yml        # profil DuckDB versionné, sans secret
├── sample/snapshots/   # échantillon du catalogue et prix fictifs pour la CI (recettes dans sample/README.md)
├── sample/collection/  # journal de collection d'exemple, prix payés fictifs
├── analyses/           # requêtes lancées à la demande, sans table créée
├── macros/             # fonctions Jinja partagées (snapshot_date, is_new_cards, not_pocket_set, rarity_level_rule, test générique non_negative)
├── seeds/              # tables relues à la main, chargées par dbt build (rarity_levels, rarity_level_rules, accepted_gaps)
├── tests/              # tests singuliers (une requête qui renvoie les lignes fautives)
└── models/
    ├── staging/        # stg_<source>__<entité> : nettoyage des sources, en vue
    ├── intermediate/   # int_ : jointures et règles métier, en vue
    └── marts/          # fct_, dim_, mart_ : tables lues par l'application (fct_price_snapshot incrémentale)
```

Chaque modèle, analyse ou macro `<nom>.sql` a son fichier de propriétés `<nom>.yml` à côté (description, colonnes, tests) ; les sources sont déclarées dans `sources.yml`. Chaque colonne déclare son `data_type` ; les modèles ont un contrat (`contract: enforced: true`) : un type qui ne correspond plus fait échouer `dbt build`. Une règle de calcul (dernière version, `is_current`…) est couverte par un test unitaire dbt (`unit_tests:`, données en `format: sql`, car dbt-duckdb ne lit pas les colonnes d'une source externe). Les modèles de staging du catalogue (`staging/tcgdex/`) sont `stg_tcgdex__cards` (une ligne par carte et par langue, dernière version vue dans un catalogue `cards-*` ou un `new-cards`, `is_current` vrai si la carte est sans `removed_on` dans le dernier catalogue ou dans un `new-cards` postérieur) et `stg_tcgdex__sets` (une ligne par set et par langue, avec date de sortie et série, tirée des `sets-*.parquet`) ; ceux des prix, un par marché, `stg_tcgdex__cardmarket_prices` (finitions `base` et `reverse_holo`, colonnes `cm_*` et `cm_*_holo`) et `stg_tcgdex__tcgplayer_prices` (finitions dépliées de `tcgplayer_json` : toutes les clés sauf `unit` et `updated`), au grain produit Cardmarket × finition × date, `0` lu comme absent et sans ligne pour une finition sans prix.

Le seed `rarity_levels.csv` associe chaque nom de rareté collecté (toutes langues) à un code canonique (`rarity_code`, nom anglais en `snake_case`) et à un niveau de 1 à 8 (`rarity_level`, vide pour `none`, `promo` et `pocket`) ; un code n'a qu'un niveau (`tests/assert_rarity_code_single_level.sql`) et seuls `none`, `promo` et `pocket` ont un niveau vide (`tests/assert_rarity_level_empty_iff_off_scale.sql`). `int_rarity_mapping` part des noms réellement collectés (`coalesce(rarity, 'None')`) en jointure gauche sur le seed. Un nom collecté absent du seed ne bloque rien : `int_rarity_unmapped` le liste avec un code et un niveau proposés, et `assert_rarity_mapped` échoue (voir « Nouvelle rareté absente du seed »).

Les marts du catalogue, `dim_set` et `dim_card`, sont par langue et écartent TCG Pocket (sets de série `tcgp` dans une langue au moins, macro `not_pocket_set`, seule définition de la règle) ; `dim_card` joint la rareté sur `coalesce(rarity, 'None')` et reprend `is_ambiguous_product` de `int_cardmarket_products` (une ligne par produit Cardmarket ; ambigu quand ses cartes courantes ont plusieurs noms ou codes de rareté dans une langue, compté en avertissement par `tests/assert_no_ambiguous_product.sql`). `tests/assert_card_set_exists.sql` vérifie que chaque carte a son set dans sa langue, avec une seule exclusion nommée : `pl4` en `fr`, set absent chez TCGdex dont les 9 cartes `AR` ont un prix. L'étendre seulement pour un set absent de la source dont les cartes ont un produit Cardmarket, après vérification dans les fiches de sets ; la retirer quand TCGdex publie `pl4` en `fr`.

`fct_price_snapshot` (une ligne par produit Cardmarket, finition et date) est incrémentale par ajout : chaque build charge les dates du staging absentes de la table, donc tous les jours manqués après un build arrêté et un fichier plus ancien arrivé après coup. Elle ne relit jamais une date déjà chargée : après un fichier `prices-` remplacé (collecte relancée le même jour), lancer `uv run inv dbt --args "build --full-refresh --select fct_price_snapshot"`, ou `uv run inv rebuild`, qui part d'une base neuve. `dim_card` n'est pas unique sur `cardmarket_product_id` : tout agrégat de prix part de produits distincts.

`int_price_products` (produits non ambigus à carte courante, avec marché `ja` ou `europe`) et `int_price_weekly` (médiane hebdomadaire de `trend_price` par produit et finition, semaines d'au moins 4 jours de collecte, semaine en cours exclue) préparent deux marts privés : `mart_price_baseline` (valeur estimée par semaine, marché, set, code de rareté et finition, avec repli et seuil `min_baseline_products`) et `mart_price_trends` (indices de Jevons, seuil `min_trend_products`). INF-02 n'en publie que des paliers : `assert_price_marts_no_collected_price` interdit toute colonne de prix collecté dans ces deux marts.

La collection se calcule sur un journal par ajout seulement (variable `collection_path`, l'exemple par défaut) : `stg_collection` (un événement par ligne, cohérence vérifiée par `assert_collection_events_consistent`), `fct_collection` (un exemplaire par ligne : valeur publique de la dernière semaine et marge) et `fct_collection_value` (par utilisateur et semaine). C'est la référence que l'application devra reproduire ; une collection réelle ne se calcule qu'en local, par `--vars` (R-PRX-28).

La qualité des prix a trois niveaux. Le test générique `non_negative` (`macros/non_negative.sql`) couvre les colonnes de prix de `stg_tcgdex__cardmarket_prices` et de `fct_price_snapshot`. `fct_price_completeness` (une ligne par date : produits distincts du catalogue courant, produits avec `trend_price`, ratio) et `fct_price_history_status` (une ligne : couverture des jours et fraîcheur, hors les jours du seed `accepted_gaps`) portent la logique, vérifiée par des tests unitaires ; `assert_price_completeness`, `assert_price_history_coverage` et `assert_price_fresh` n'en lisent que le résultat, avec les seuils `min_completeness`, `min_coverage` et `max_staleness_days` de `dbt_project.yml`. Ces trois tests portent le tag `donnees_reelles` : `inv dbt --sample` (donc `inv ci`) les exclut des commandes `build` et `test`, car l'échantillon est figé ; `inv dbt` les lance sur la vraie base, comme le run Dagster de `quality.yml` (QUA-02) ; `inv rebuild` les exclut, voulu : des snapshots de plus de deux jours feraient échouer la fraîcheur et la base ne serait pas remplacée, la barrière est le workflow quotidien. Un trou d'historique passé et expliqué s'ajoute à `dbt/seeds/accepted_gaps.csv` (`gap_date`, `reason`). `uv run inv couverture-tests` lit `dbt/target/manifest.json` et liste les colonnes sans test et les clés sans `relationships` (après un `inv dbt`).

Les règles métier de la collecte et de dbt sont listées dans `docs/gouvernance/regles-metier.md`. Un lot qui ajoute, change ou retire une règle met ce document à jour dans la même pull request : nouvelle ligne avec un identifiant `R-<FAMILLE>-<nn>` jamais réutilisé, test qui la garantit (ou « aucun ») et lot d'origine, et règle retirée déplacée dans « Règles retirées » avec sa date et ce qui la remplace.

`uv run inv regles` (dans `inv ci`) relie ce document aux tests et échoue si un test cite une règle absente, si une règle avec test n'en a aucun, si un modèle ou une colonne cite une règle sans test (ni contrat pour `regles_contrat`), si une règle « aucun » en a un, ou si un identifiant est en double. Côté dbt, un test (unitaire, singulier dans `dbt/tests/<nom>.yml`) ou un modèle, une colonne ou un seed qui a un test porte `config: meta: regles: [R-…]` ; une règle que seul le contrat d'un modèle garantit (R-QUA-03, R-HIS-03) se cite sous `meta: regles_contrat`, qui ne compte que si `contract.enforced` est vrai. Côté Python, un test porte `@pytest.mark.regle("R-…")`. Un lot qui ajoute une règle la relie à son test dans la même pull request ; un test qui reçoit une règle « aucun » change sa ligne du document en même temps.

Un lot qui ajoute, déplace ou publie un jeu de données met `docs/gouvernance/pgd.md` à jour dans la même pull request.

La matrice (`docs/gouvernance/risques.md`) et la check-list (`docs/gouvernance/conformite.md`) sont revues à chaque porte, après un incident, et dans la pull request qui change un risque ou un point contrôlé. Un lot terminé, ajouté ou abandonné met à jour `docs/gouvernance/lots.md`.

### Standard SQL

Le SQL de `dbt/models/` et `dbt/analyses/` suit le style de dbt Labs, vérifié par sqlfluff (`.sqlfluff`, dialecte `duckdb`) à chaque commit, donc dans `inv ci` :

- tout en minuscules (mots-clés, fonctions, types, noms) ; 4 espaces ; 88 caractères par ligne, comme Ruff ;
- un modèle enchaîne des CTE (`source`, `renamed`…) et finit par `select * from <dernière CTE>` ;
- alias toujours explicites avec `as`, y compris pour une sous-requête ; virgules en fin de ligne ;
- `group by` et `order by` par noms de colonnes, jamais par numéros ; dans un `order by` à plusieurs colonnes, le sens (`asc`, `desc`) est donné pour toutes ou pour aucune ;
- aucun nom de colonne n'est un mot-clé SQL (règle RF04) : `language_code`, `card_name`, `pokemon_types`, `evolution_stage` plutôt que `language`, `name`, `types`, `stage`. Les colonnes des Parquet gardent leur nom d'origine et sont renommées dans le staging ;
- l'ordre des colonnes d'un `select` suit leur sens (identité, description, images, dates), le même que dans le `.yml` : la règle ST06 (colonnes simples avant les calculs) est désactivée.

sqlfluff lit les balises `{{ }}` avec son lecteur `jinja` (fonctions de dbt simulées, macros chargées depuis `dbt/macros/`) : pas besoin de compiler le projet dbt, le contrôle prend une à deux secondes. Les macros ne sont pas contrôlées (`.sqlfluffignore`).

```bash
uv run inv sql-fmt     # corrige ce que sqlfluff sait corriger (mise en page, casse)
```

Le reste (alias manquant, `group by 1`, nom de colonne réservé) se corrige à la main ; relire les corrections avant `git add`.

```bash
uv run inv dbt                    # dbt build sur data/snapshots/
uv run inv dbt --sample           # dbt build sur l'échantillon, base data/cartograph.sample.duckdb
uv run inv dbt --args debug       # autre commande dbt (debug, docs generate…)
uv run inv dbt --args "show --select catalogue_changes"  # changements entre catalogues successifs
```

La source `tcgdex.cards` lit `*cards-*.parquet` (catalogues complets `cards-` et nouvelles cartes `new-cards-`, distingués par la macro `is_new_cards`) la source `tcgdex.sets` lit `sets-*.parquet` et la source `tcgdex.prices` lit `prices-*.parquet` (un staging par marché : `stg_tcgdex__cardmarket_prices`, `stg_tcgdex__tcgplayer_prices`), dans le dossier de la variable dbt `snapshot_dir` (`data/snapshots` par défaut) ; la date du snapshot vient de la fin du nom du fichier (macro `snapshot_date`). Chaque motif doit trouver au moins un fichier, sinon `read_parquet` échoue. `inv dbt --sample` la fait pointer vers `dbt/sample/snapshots/` et écrit dans `data/cartograph.sample.duckdb` : c'est ce que lancent `inv ci`, et `inv finish` et `inv release` quand ils contrôlent dbt, sans `data/snapshots/` ni appel aux APIs, et sans toucher à `data/cartograph.duckdb`. L'échantillon contient du catalogue public et des prix fictifs, jamais de vrais prix ; si le schéma des snapshots change, le régénérer avec les recettes de `dbt/sample/README.md`.

La base est `data/cartograph.duckdb` (jamais versionnée, reconstruite à la demande) ; la variable `CARTOGRAPH_DUCKDB` en désigne une autre. `dbt/target/` et `dbt/logs/` sont recréés à chaque commande et ignorés par Git.

Pour reconstruire la base depuis les données collectées :

```bash
uv run inv rebuild                  # snapshots des Releases, puis dbt build
uv run inv rebuild --skip-download  # dbt build sur les snapshots déjà présents
```

`inv rebuild` rapatrie dans `data/snapshots/` les `*.parquet` de la Release `catalogue` de `cartograph-data` et des Releases `data-AAAA-MM` de `cartograph-prices` (dépôt privé : la session `gh auth` doit y avoir accès). Les JSON bruts ne sont pas téléchargés. Un fichier n'est téléchargé que s'il manque ou si son SHA-256 diffère de celui de GitHub (collecte relancée le même jour), et son empreinte est recontrôlée après téléchargement ; une erreur arrête la commande avant dbt. Un Parquet local absent des Releases est gardé (sauvegarde) et signalé. dbt (sans les tests `donnees_reelles`) construit une base temporaire, `data/cartograph.rebuild.duckdb`, qui ne remplace `data/cartograph.duckdb` qu'en cas de succès : un échec laisse l'ancienne base intacte, sauf quand le seul test en échec est `assert_rarity_mapped` (rareté absente du seed : les cartes restent dans `dim_card` avec `is_rarity_mapped` faux, la base est remplacée et le test nomme la ligne à ajouter à `dbt/seeds/rarity_levels.csv`).

---

### Nouvelle rareté absente du seed

Une rareté TCGdex absente de `dbt/seeds/rarity_levels.csv` ne bloque pas la construction (ses cartes gardent `is_rarity_mapped` faux) mais fait échouer `assert_rarity_mapped`, donc le workflow `Qualité` de `cartograph-prices` : l'e-mail « Run failed » est le signal. Ce workflow ouvre alors une PR vers `develop` (`cartograph.bin.rarity_pr`, secret `CODE_PR_TOKEN`) et met son lien dans le résumé du run ; une PR déjà ouverte pour la rareté est réutilisée. La PR est à ton nom : GitHub ne notifie pas son auteur (voir ci-dessous pour l'alerte sur le téléphone). Elle ne contient aucun prix et n'est jamais fusionnée seule. dbt propose la ligne (`int_rarity_unmapped`), le script ne fait que la mettre en forme : A, traduction (les mêmes cartes portent un seul code du seed dans une autre langue) : code et niveau repris ; B, rareté nouvelle : code en `snake_case` du nom, niveau par la règle de plus haute priorité de `dbt/seeds/rarity_level_rules.csv` dont le mot-clé est un mot du nom, vide sans règle ; C, plusieurs codes candidats : code en `snake_case`, niveau vide exprès, candidats listés. Si le nom est déjà dans le seed de `develop` (PR fusionnée, `main` pas encore à jour), aucune PR de rareté : le résumé donne le lien de la PR `develop` → `main` ouverte, ou dit qu'aucune n'est ouverte (lancer « PR vers main » ou fusionner à la main). Parcours : 1. vérifier le code et le niveau proposés (règle ou traduction indiquée dans la PR) ; les écrire à la main seulement dans le cas C ou sans règle (la CI reste rouge tant que le niveau est vide) ; 2. fusionner la PR vers `develop` ; 3. la fusion d'une PR `rarity/…` dans `develop` lance `release-pr.yml` (`cartograph.bin.release_pr`, secret `CODE_PR_TOKEN` aussi dans ce dépôt) : il ouvre la PR `develop` vers `main`, sans jamais la fusionner et sans nouvelle version (réutilisée si elle existe, lien dans le résumé du run) ; elle embarque tout `develop` : relire la liste des commits, puis la fusionner le jour même (téléphone possible), sinon la rareté reste signalée. `uv run inv release` reste le chemin pour publier une version ; 4. relancer `Qualité` une fois (voir ci-dessous) ou attendre la prochaine collecte, qui la lance seule. `quality.yml` installe `main` : il reste rouge tant que `main` n'a pas la ligne.

### Contrôle qualité après collecte

Le workflow `Qualité` (`quality.yml` du dépôt privé `cartograph-prices`) n'a pas de `schedule` : la dernière étape de `Collecte` (`collect.yml` de `cartograph-data`), en `if: always()`, le lance même si la collecte échoue, par `gh workflow run quality.yml -f code_ref=…` (secret `PRICES_TOKEN`, `actions: write` sur `cartograph-prices`). Contrat : nom du fichier `quality.yml` et une seule entrée, `code_ref` (branche ou tag de ce dépôt, `main` par défaut, repris de la collecte) ; vérifier les deux workflows avant de changer l'un. Le job installe `code_ref`, `uv sync --frozen --no-dev --group orchestration`, télécharge les Parquet (`cartograph.bin.rebuild`), parse dbt puis lance `dagster asset materialize --select 'kind:dbt'` : base reconstruite et tous les tests, `donnees_reelles` compris. Un test en échec fait échouer le run (R-QUA-14) ; seule l'étape de PR de rareté tourne alors (section précédente). Aucun artefact sauf la Release des données dérivées et le statut, et aucun prix dans le résumé : le journal reste dans le dépôt privé. Étape de statut, en `if: always()` : `cartograph.bin.status` lit le `run_results.json` le plus récent de `dbt/target/` et écrit `status.json` (`generated_at`, `last_collect_date`, `tests_passed`, `tests_failed`, `failed_tests` : noms des tests seulement, jamais de message ni de valeur), puis `gh release upload --clobber` le dépose dans la Release `status` de `cartograph-data` (secret `STATUS_TOKEN`, `contents: write` sur `cartograph-data`) ; la Release, hors « Latest », a été créée une fois à la main. Le fichier, toujours à la même adresse, ne garde que le dernier run ; l'étape ne change pas le verdict du build. Si les tests sont verts, l'export publie ensuite les valeurs (section suivante). Un run dure de 2 à 3 min 30 s, 3 ou 4 minutes facturées sur le quota privé (`docs/gouvernance/green-it.md`).

Alertes : GitHub envoie l'e-mail « Run failed » ; pour l'avoir sur le téléphone, activer les notifications Actions dans GitHub Mobile (*Settings*, *Notifications*), car la PR automatique, ouverte à ton nom, ne te notifie pas. Relance : onglet *Actions* de `cartograph-prices`, `Qualité`, *Run workflow* (`code_ref` à `main`, ou une branche pour essayer un correctif) ; une relance attend la fin du run en cours (`concurrency`).

### Export public des valeurs

L'étape « Publier les valeurs par carte » de `quality.yml`, en `if: success()`, dépose `card_values.parquet` dans la Release `values` de `cartograph-data` (secret `STATUS_TOKEN`), lisible sans jeton : `https://github.com/AntoanetaStoyanova/cartograph-data/releases/download/values/card_values.parquet`. `cartograph.bin.export` ne lit que `mart_public_card_values` (liste blanche, valeurs par paliers, aucun prix collecté : R-PRX-20, R-PRX-21), reprend telles quelles les lignes déjà publiées (R-PRX-22) et refuse d'écrire sans des tests verts (R-PRX-23).

Le fichier publié est obligatoire dans le workflow : sans lui l'étape échoue, pour ne pas repartir d'un historique vide. Avant de le remplacer, elle le dépose sous `card_values.previous.parquet`. Si `card_values.parquet` manque (envoi interrompu), télécharger cette copie, la renommer et la renvoyer avec `gh release upload values card_values.parquet -R AntoanetaStoyanova/cartograph-data`. Ne pas la recalculer : les semaines figées changeraient, et la copie B2 ne la garde pas. Premier export, à la main après `uv run inv rebuild` puis `uv run inv dbt` : `uv run python -m cartograph.bin.export --output data/card_values.parquet`.

### Copie B2 et restauration

Le workflow `Copie B2` (`backup.yml` de `cartograph-prices`) tourne le 5 de chaque mois à 11:43 UTC, ou à la main (`code_ref`). Il télécharge les Parquet publiés (`cartograph.bin.rebuild`), écrit `manifest.json` (`generated_at` et SHA-256 de chaque Parquet, `cartograph.bin.backup manifest`), copie le tout sans rien supprimer vers `b2:<bucket>/snapshots` (`rclone copy --checksum`, backend `b2`), puis `rclone check --one-way` fait échouer le run si un fichier manque ou diffère (e-mail « Run failed »). Secrets de `cartograph-prices` : `B2_KEY_ID`, `B2_APPLICATION_KEY` (clé limitée au bucket, lecture et écriture) et `B2_BUCKET`. Hors copie : le JSON brut (local et Releases privées) et les Parquet locaux absents des Releases.

Restauration, sur le poste (`rclone` installé, `B2_BUCKET` dans `.env`) :

```bash
read -rsp "keyID: " RCLONE_CONFIG_B2_ACCOUNT; echo
read -rsp "applicationKey: " RCLONE_CONFIG_B2_KEY; echo
export RCLONE_CONFIG_B2_TYPE=b2 RCLONE_CONFIG_B2_ACCOUNT RCLONE_CONFIG_B2_KEY
uv run python -m cartograph.bin.backup restore <dossier vide>
unset RCLONE_CONFIG_B2_ACCOUNT RCLONE_CONFIG_B2_KEY
```

`restore` télécharge la copie puis compare le dossier au manifeste : code 0 si conforme, 1 avec la liste des fichiers `manquant`, `altéré` ou `en trop`, ou si `rclone` échoue (un `401` est une clé mal saisie). Pour reconstruire la base, copier les Parquet restaurés dans `data/snapshots/` puis `uv run inv rebuild --skip-download`. Essai du 10 décembre 2026 : 102 Parquet, 122 Mo, conformes, tous lus par DuckDB.

### Jetons et secrets

| Secret | Dépôt | Droits | Expiration |
| --- | --- | --- | --- |
| `PRICES_TOKEN` | `cartograph-data` | `contents: write` et `actions: write` sur `cartograph-prices` | 28 octobre 2027 |
| Jeton cron-job.org (hors secrets GitHub : en-tête de la tâche cron-job.org) | cron-job.org | `actions: write` sur `cartograph-data` | 30 octobre 2027, 22:00 UTC |
| `HEALTHCHECKS_PING_URL` | `cartograph-data` | adresse de ping | aucune |
| `CODE_PR_TOKEN` | `cartograph-prices`, `cartograph` | `contents` et `pull-requests: write` sur `cartograph` | 7 décembre 2027 |
| `STATUS_TOKEN` | `cartograph-prices` | `contents: write` sur `cartograph-data` (statut et valeurs) | 9 décembre 2027 |
| `B2_KEY_ID`, `B2_APPLICATION_KEY`, `B2_BUCKET` | `cartograph-prices` | clé B2 limitée au bucket, lecture et écriture | aucune (créée le 10 décembre 2026) |

Dates relevées sur GitHub le 26 décembre 2026. Tout renouveler avant octobre 2027, la clé B2 comprise : régénérer le jeton, `gh secret set <NOM> -R <dépôt>` (pour cron-job.org, remplacer `Bearer <jeton>` dans la tâche), puis relancer le workflow qui s'en sert. Un jeton expiré arrête son workflow sans autre alerte que l'e-mail d'échec. Une clé B2 ne montre sa partie secrète qu'à sa création : la ranger aussitôt dans un gestionnaire de mots de passe.

### Alertes Dependabot

Activées sur les trois dépôts depuis le 26 décembre 2026. Elles se lisent dans l'onglet « Security » de chaque dépôt, ou avec `gh api "repos/AntoanetaStoyanova/<dépôt>/dependabot/alerts?state=open&per_page=100"`. Une alerte ne change rien au code : corriger avec `uv lock --upgrade-package <paquet>`, puis `uv run inv ci`. Les actions GitHub épinglées par SHA ne déclenchent pas d'alerte.

### Dagster

`cartograph.orchestration` expose `dbt/` comme assets Dagster (les tests dbt deviennent des contrôles d'assets) et les Parquet de la collecte comme assets externes (`collecte/cards`, `collecte/sets`, `collecte/prices`). Il n'y a ni serveur, ni démon, ni planification : Dagster ne sert qu'à exécuter, de façon éphémère, le run de production dans GitHub Actions (QUA-02), et à développer ou démontrer en local (`uv run dagster dev -m cartograph.orchestration`). `inv dbt` et `inv rebuild` restent le chemin du poste ; un seul projet dbt sert les deux.

Les dépendances (`dagster`, `dagster-dbt`) sont dans le groupe `orchestration`, inclus dans `dev` : `uv sync --frozen --no-dev` (la collecte) ne les installe pas. Le module lit `dbt/target/manifest.json` : lancer `dbt parse` d'abord, sinon l'erreur dit quelle commande lancer. Le mode vient de `CARTOGRAPH_DBT_MODE` : `real` (défaut) pointe sur `data/snapshots/` et `data/cartograph.duckdb` avec tous les tests ; `sample` sur l'échantillon, sans les tests `donnees_reelles`. `cartograph.dbt_project` fixe ces réglages ensemble, en chemins absolus (Dagster lance dbt depuis `dbt/`). La qualité n'est décidée que par dbt (tests, seuils, tags) : `uv run dagster asset materialize -m cartograph.orchestration --select 'kind:dbt'` sort en code non nul si un test dbt échoue, et ce code est le seul verdict du workflow ; l'étape de PR de rareté, lancée seulement sur cet échec, lit `int_rarity_unmapped` sans rien décider (R-QUA-15). `uv run inv dagster-check`, dans `inv ci`, parse dbt sur l'échantillon et valide les definitions.

## Git

- Branches : `feature/<sujet>` (développement, créée depuis `develop`), `develop` (qualité), `main` (production, jamais modifiée en local)
- Cycle :
  1. `feature/…` se pousse librement et rejoint `develop` par une pull request, ouverte par `uv run inv finish` ;
  2. sur `develop` : `uv run inv release --dry-run` (version suivante et changelog, sans rien modifier), puis `uv run inv release` (pull, contrôles si un commit poussé directement sur `develop` depuis le dernier tag de version touche `src/`, `tasks/`, `dbt/`, `tests/`, `pyproject.toml`, `uv.lock` ou `.pre-commit-config.yaml`, ou s'il n'y a aucun tag : les PR fusionnées sont passées par la CI ; `cz bump`, documentation, push avec le tag, puis pull request `develop` → `main` titrée `Release vX.Y.Z`, avec la section de la version dans `CHANGELOG.md`) ;
  3. la pull request `develop` → `main` est fusionnée une fois le check `ci` vert.
- Protection (ruleset `.github/rulesets/develop-main.json`, appliqué par `gh api --method POST repos/AntoanetaStoyanova/cartograph/rulesets --input …`) : sur `develop` et `main`, pull request obligatoire, check `ci` vert requis, merge commit seul, ni force-push ni suppression. Le rôle admin peut passer outre : c'est ce qui laisse `inv release` pousser sur `develop`. Ne jamais cocher « bypass rules » pour fusionner une pull request rouge.
- Pull requests fusionnées en **merge commit** uniquement : un squash réduirait le changelog à une ligne et, comme un rebase, laisserait le commit tagué hors de `main`
- Mettre une branche feature à jour après une release : `git fetch origin && git merge origin/develop`
- Fin de lot : `uv run inv clean-branches` liste les branches locales dont la pull request est fusionnée (`gh pr list --state merged`, qui reconnaît aussi un squash) et, après confirmation (o/N), les supprime en local puis sur `origin` si elles y sont encore, puis `git fetch --prune`. Une seule branche : `uv run inv delete-branch <nom>`, refusée sans pull request fusionnée sauf `--force`. `main`, `develop` et la branche courante ne sont jamais supprimées, même avec `--force`.
- Le réglage GitHub `delete-branch-on-merge` reste désactivé : une branche fusionnée reste sur `origin`, consultable, jusqu'à `inv clean-branches`. `develop` et `main` sont de toute façon protégées par le ruleset.
- Les specs et plans de `docs/` ne sont pas suivis par Git : `git clean -fdx` les effacerait, il est interdit
- Format des commits — **Conventional Commits**, vérifié par le hook `commit-msg`. Chaque message devient une ligne du `CHANGELOG.md` : l'écrire pour être relu.

| Préfixe | Usage | Version (0.x) | Changelog |
| --- | --- | --- | --- |
| `feat:` | nouvelle fonctionnalité | mineure | Nouveautés |
| `fix:` | correction de bug | correctif | Corrections |
| `refactor:` | réécriture sans changement de comportement | correctif | Réécritures |
| `perf:` | performance | correctif | Performances |
| `docs:` | documentation uniquement | aucune | Documentation |
| `test:` | ajout ou correction de tests | aucune | Tests |
| `chore:` | maintenance, dépendances, config | aucune | Maintenance |

- `!` après le type (`feat!:`) marque un changement cassant : mineure tant que la version est en 0.x
- Une release ne contenant que `docs`, `test` ou `chore` ne crée pas de version ; ces commits partent dans la suivante
- `bump:` est réservé au commit créé par `inv release`

---

## Invariants

- Aucun prix réel dans un fichier commité : les fixtures publiques et l'échantillon dbt n'ont que des prix fictifs.
- Aucun prix dans le résumé de collecte ni dans les logs : seulement identifiants, nombres et messages d'erreur, comme `run.py` et `client.py`.
- Les options de `cartograph.bin.collect.run`, `report` et `manifest`, et le format du résumé et du manifeste, sont un contrat avec le workflow `Collecte` de `cartograph-data` : vérifier les commandes de `../cartograph-data/.github/workflows/collect.yml` avant de les changer. De même, le nom de `quality.yml` et son entrée `code_ref` sont un contrat avec la dernière étape de `collect.yml`.

---

## Règles générales

- Commenter le **pourquoi**, jamais le **quoi** (le code doit se lire seul)
- Pas de code mort commenté — git conserve l'historique
- Pas de `print()` en production — passer par `log/`
- Pas de gestion d'erreurs pour des cas impossibles — ne pas sur-défendre le code
- Pas d'abstraction prématurée — trois lignes similaires valent mieux qu'une abstraction inutile
