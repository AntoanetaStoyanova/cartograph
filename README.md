# cartograph

[![CI](https://github.com/AntoanetaStoyanova/cartograph/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/AntoanetaStoyanova/cartograph/actions/workflows/ci.yml)

Une plateforme de données qui suit les prix des cartes Pokémon, identifie une carte à partir d’une photo et estime sa valeur.

## Auteur

Antoaneta Stoyanova

## Prérequis

Le projet se développe sous **WSL 2 (Ubuntu)**, le même système que la CI (GitHub Actions sur Ubuntu) :
mêmes chemins, mêmes fins de ligne, mêmes paquets compilés ; dbt, DuckDB et OpenCV s'y installent
sans contournement. Toutes les commandes (`uv`, `inv`, `git`, `dbt`) se lancent dans le terminal WSL,
jamais dans PowerShell.

- WSL 2 + Ubuntu, avec `git`, `curl`, `build-essential`
- Accès GitHub par SSH
- [uv](https://docs.astral.sh/uv/) (installe Python 3.13 depuis `.python-version`)
- VS Code + extension WSL (extensions Python et Ruff installées côté WSL)
- [cruft](https://cruft.github.io/cruft/) — pour mettre à jour le template

## Installation

```bash
git clone git@github.com:AntoanetaStoyanova/cartograph.git
cd cartograph
uv sync
cp .env.example .env
```

## État du projet

- **En service** : collecte quotidienne des prix, des sets et du catalogue (mis à jour chaque jour, cartes disparues gardées) depuis [TCGdex](https://tcgdex.dev), en français, anglais et japonais (voir « Collecte » et « Collecte automatique ») ; base locale reconstruite avec dbt et DuckDB, catalogue et historique des prix Cardmarket (voir « Base de données ») ; calcul de référence d'une collection (valeur estimée et marge) sur un journal d'exemple.
- **À venir** : identification d'une carte à partir d'une photo, modèle d'estimation du prix, application Windows et Android.
- **Pilotage** : calendrier, rapports de suivi mensuels (`inv suivi`), bilan Green IT, [plan de gouvernance des données](docs/gouvernance/pgd.md), [matrice des risques](docs/gouvernance/risques.md), [surveillance de la collecte](docs/gouvernance/surveillance.md), [check-list de conformité](docs/gouvernance/conformite.md), [liste des lots](docs/gouvernance/lots.md) et [règles métier](docs/gouvernance/regles-metier.md) dans [`docs/gouvernance/`](docs/gouvernance/).

## Collecte

```bash
uv run inv collect                            # sets, nouvelles cartes, prix puis mise à jour du dernier catalogue
uv run inv collect --catalogue                # collecte complète du catalogue, sets puis prix
uv run inv collect --catalogue --no-prices    # catalogue et sets
uv run inv collect --languages fr,ja --data-dir /tmp/cartograph
```

Les sorties vont dans `data/` (ignoré par Git), un fichier par jour, remplacé si on relance le même jour :

- `data/snapshots/` : `cards-AAAA-MM-JJ.parquet` (catalogue complet, cartes disparues gardées avec `removed_on`), `card-changes-AAAA-MM-JJ.parquet` (cartes nouvelles, modifiées, disparues ou revenues du jour), `sets-AAAA-MM-JJ.parquet` (sets avec date de sortie), `new-cards-AAAA-MM-JJ.parquet` (cartes absentes du catalogue de la veille, seulement s'il y en a), tous sans aucun prix, et `prices-AAAA-MM-JJ.parquet` (prix du catalogue et des nouvelles cartes) ;
- `data/raw/` : réponses brutes de l'API en JSON gzip, **prix compris : jamais publiées** ;
- `data/runs/` : résumé `collect-AAAA-MM-JJ.json` (statut, nombres, fichiers écrits, sans prix).

Sans `--catalogue`, le catalogue du jour est celui de la veille mis à jour (fiches reçues avec les prix, nouvelles cartes, rotation de 1 000 fiches : option `--rotation N` de `python -m cartograph.bin.collect.run`, 0 pour aucune). Le code de sortie vaut 1 si une étape échoue ; les logs vont dans `logs/`.

Les règles de la collecte (catalogue de la veille, empreinte, cartes disparues, échecs, prix privés) sont dans [`docs/gouvernance/regles-metier.md`](docs/gouvernance/regles-metier.md), famille COL. Chaque règle est reliée à ses tests (`@pytest.mark.regle` côté Python, `meta: regles` côté dbt) et `uv run inv regles`, lancé par `inv ci`, échoue au moindre écart avec le document.

## Collecte automatique

Le workflow `Collecte` du dépôt public [`cartograph-data`](https://github.com/AntoanetaStoyanova/cartograph-data) installe ce dépôt depuis `main` et lance la collecte. Il est déclenché chaque jour à 03:17 UTC par [cron-job.org](https://cron-job.org), qui appelle l'API GitHub `workflow_dispatch` : le cron de GitHub Actions ne garantit pas ses déclenchements. À chaque exécution :

- sets chaque jour (`/<langue>/sets`, avec date de sortie, quelques minutes), après le catalogue s'il est collecté : un set sorti en semaine est daté le jour même ;
- prix chaque jour (1 h à 1 h 30), avec le dernier catalogue publié antérieur au jour : avant les prix, les listes de cartes de chaque langue sont comparées à ce catalogue et seules les fiches des cartes absentes sont téléchargées (`new_cards`), leurs prix tirés de ces fiches ;
- catalogue chaque jour : celui de la veille mis à jour avec les fiches reçues par les prix, les nouvelles cartes et une rotation de 1 000 fiches (quelques minutes), puis `card-changes-*` ;
- collecte complète du catalogue seulement à la main (paramètre `catalogue` à `oui`, 2 h 30 à 3 h 15 selon les erreurs 503 de TCGdex), pour un amorçage ou une réparation, les prix étant lus dans ses fiches ;
- résumé écrit après chaque étape suivie d'une autre, puis à la fin : une exécution coupée pendant les sets, les nouvelles cartes ou les prix publie quand même ce qui est écrit ;
- `cards-*`, `card-changes-*`, `sets-*` et `new-cards-*.parquet` publiés dans la Release `catalogue` de `cartograph-data`, dont seuls les `cards-*` sont purgés (le plus récent, celui du jour et ceux des lundis sont gardés) ;
- prix et brut envoyés dans la Release `data-AAAA-MM` du dépôt privé `cartograph-prices` (secret `PRICES_TOKEN`) ;
- les appels aux Releases (téléchargement du catalogue, publications, envoi des prix) sont tentés 5 fois, avec 5 minutes d'attente au plus, pour absorber une coupure vers l'API GitHub ; si l'ancien catalogue reste injoignable, l'exécution s'arrête avant la collecte et doit être relancée le jour même, faute de quoi les prix du jour manquent ;
- résumé et log gardés 7 jours en artefact, sans aucun prix ;
- manifeste `manifest/AAAA/AAAA-MM-JJ.json` commité dans `cartograph-data`, même si la collecte échoue : statut des étapes, fichiers envoyés (Release, lignes, octets, SHA-256) et taille du dépôt, sans aucun prix. Il est calculé avant les envois et donne la Release de chaque fichier ; `sha256sum` d'un fichier téléchargé doit redonner son `sha256`.

Surveillance :

- bilan de chaque exécution dans sa page (*Summary*) : statut par étape, nombres, cartes en échec, fichiers écrits, durée, sans aucun prix ;
- [healthchecks.io](https://healthchecks.io) reçoit un signal au début et à la fin de chaque exécution, et envoie un e-mail si la collecte échoue ou si aucune collecte réussie n'arrive avant 08:17 UTC (collecte non lancée, exécution bloquée) ;
- GitHub envoie un e-mail quand une exécution échoue.
- cron-job.org envoie un e-mail quand son appel échoue ou que la tâche est désactivée.
- à la fin de chaque exécution, même en échec, le workflow `Qualité` du dépôt privé `cartograph-prices` est lancé (entrée `code_ref`, celle de la collecte) : il reconstruit la base et exécute tous les tests dbt, données réelles comprises ; un test en échec le fait échouer (e-mail de GitHub). Une rareté inconnue ne bloque pas la base : ses cartes sont mises à l'écart (`is_rarity_mapped`, `int_rarity_unmapped`) et le workflow ouvre une PR vers `develop` de ce dépôt qui propose la ligne du seed, sans aucun prix (détail dans `CONTRIBUTING.md`).
- `Qualité` publie ensuite, vert ou rouge, un statut public sans aucun prix : [`status.json`](https://github.com/AntoanetaStoyanova/cartograph-data/releases/download/status/status.json) (Release `status` de `cartograph-data`) donne l'heure du run, la date de la dernière collecte, le nombre de tests réussis et échoués et le nom des tests échoués.

Copie hors GitHub : le 5 de chaque mois, le workflow `Copie B2` de `cartograph-prices` copie vers Backblaze B2 tous les Parquet publiés (prix et catalogue) avec un manifeste daté de leurs SHA-256, puis vérifie la copie ; le JSON brut n'est pas copié. `uv run python -m cartograph.bin.backup restore <dossier>` restaure et vérifie la copie (procédure dans `CONTRIBUTING.md`).

Relance manuelle : onglet *Actions* de `cartograph-data`, `Collecte`, *Run workflow* (options `catalogue` : `non` par défaut, `oui` pour la collecte complète ; `prices`, `languages`, `code_ref`). Relancer le même jour remplace les fichiers du jour et repart du catalogue de la veille.

## Base de données

```bash
uv run inv rebuild    # fichiers des Releases, puis dbt build dans data/cartograph.duckdb
```

La base contient le catalogue par langue (`dim_card`, `dim_set`, hors TCG Pocket, cartes retirées gardées), la rareté ramenée à un code commun aux langues et l'historique des prix Cardmarket par produit, finition et date (`fct_price_snapshot`). Ses règles (catalogue, prix, rareté, historique, qualité) sont dans [`docs/gouvernance/regles-metier.md`](docs/gouvernance/regles-metier.md), avec le test qui garantit chacune, ou « aucun ».

Des tests de qualité portent sur les prix : prix négatif, complétude (au moins 98 % des produits du catalogue ont un prix de tendance), couverture de l'historique (au moins 98 % des jours, hors trous listés dans le seed `dbt/seeds/accepted_gaps.csv`) et fraîcheur (dernier snapshot de deux jours au plus). Les trois derniers dépendent des données réelles : ils portent le tag `donnees_reelles`, absent de `inv ci` et de `inv rebuild` (voulu : la barrière est le workflow quotidien), et tournent avec `uv run inv dbt` et dans le workflow `Qualité`, après chaque collecte. `uv run inv couverture-tests` liste les colonnes sans test et les clés sans `relationships`.

Le détail de chaque colonne et les tests sont dans le `.yml` de chaque modèle (`uv run inv dbt --args "docs generate"`), la construction de la base dans `CONTRIBUTING.md`, section dbt.

## Mettre à jour depuis le template

```bash
cruft update
```

## Données et licences

- **Catalogue** : il provient de [TCGdex](https://github.com/tcgdex/cards-database), sous licence MIT, © TCGdex. Il est republié sans images dans la Release `catalogue` de [`cartograph-data`](https://github.com/AntoanetaStoyanova/cartograph-data).
- **Prix** : les prix Cardmarket et TCGplayer et les réponses brutes de l'API ne sont jamais publiés. Les prix TCGplayer appartiennent à TCGplayer, et ceux de Cardmarket relèvent du droit des bases de données. Ils sont conservés dans un dépôt privé, `cartograph-prices`. Seuls le catalogue, le manifeste et des résultats dérivés, sans prix par carte, sont publics aujourd'hui. La Release `values` de `cartograph-data` donne par carte, finition, langue et semaine la valeur estimée du groupe de la carte et sa fourchette, par paliers ; jamais un prix collecté.

Classification, rétention et accès de chaque jeu de données : [`docs/gouvernance/pgd.md`](docs/gouvernance/pgd.md).

## Avertissement

Ce projet n'est ni produit ni soutenu par Nintendo, The Pokémon Company, Creatures ou Game Freak. Pokémon et les noms associés sont des marques de leurs propriétaires.

## Licence

Le code est sous licence MIT (voir [`LICENSE`](LICENSE)). Les données collectées gardent la licence de leur source.
