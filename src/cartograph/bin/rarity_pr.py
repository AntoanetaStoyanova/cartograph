"""
Pull requests qui proposent les raretés absentes du seed ``rarity_levels``.

Lu après ``dagster asset materialize`` : ``int_rarity_unmapped`` (dbt) liste les raretés
collectées absentes du seed avec le code et le niveau proposés ; une pull request vers
``develop`` par rareté ajoute la ligne au CSV, en commit ``fix``. dbt décide, ce module
ne fait que mettre en forme et ouvrir la PR : il ne fusionne jamais, et n'ouvre rien si
le nom est déjà dans le seed de ``develop``. Aucun prix, nulle part : le dépôt est
public (R-COL-23).

Le nom de rareté vient de TCGdex, donc n'est pas fiable : jamais de shell (``gh api``
avec une liste d'arguments), CSV échappé, Markdown en code, nom à caractères de
contrôle refusé.

Lancé par ``quality.yml`` (``python -m cartograph.bin.rarity_pr``) ; ``GH_TOKEN`` doit
pouvoir écrire du contenu et des pull requests sur ``CODE_REPO``.
"""

import argparse
import base64
import csv
import hashlib
import io
import json
import logging
import os
import re
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import duckdb

from cartograph.config import CODE_REPO, LOG_DIR
from cartograph.dbt_project import DbtSettings
from cartograph.log import setup_logging

SEED_PATH = "dbt/seeds/rarity_levels.csv"
BASE_BRANCH = "develop"
BRANCH_PREFIX = "rarity/"
MAX_NAME_LENGTH = 100
CONTROL_CHARACTERS = re.compile(r"[\x00-\x1f\x7f-\x9f  ]")

Runner = Callable[[Sequence[str]], str]

# Nom fixe : lancé par `-m`, `__name__` vaut `__main__`, hors du logger `cartograph`.
logger = logging.getLogger("cartograph.bin.rarity_pr")


@dataclass(frozen=True)
class Candidate:
    """
    Code du seed porté par les mêmes cartes dans une autre langue.

    Attributes
    ----------
    code : str
        Code canonique.
    cards : int
        Nombre de cartes qui le portent.
    level : int | None
        Niveau du code, vide hors échelle.
    """

    code: str
    cards: int
    level: int | None


@dataclass(frozen=True)
class Unmapped:
    """
    Rareté collectée absente du seed, avec la proposition de dbt.

    Attributes
    ----------
    name : str
        Nom tel que collecté.
    cards : int
        Nombre de cartes distinctes.
    sets : tuple[str, ...]
        Sets des cartes.
    languages : tuple[str, ...]
        Langues des fiches.
    code : str | None
        Code traduit (``code_suggere``), vide hors cas A.
    candidates : tuple[Candidate, ...]
        Codes des mêmes cartes dans une autre langue (``codes_candidats``).
    level : int | None
        Niveau proposé (``niveau_suggere``).
    rule : str
        Origine du niveau (``regle_niveau``).
    """

    name: str
    cards: int
    sets: tuple[str, ...]
    languages: tuple[str, ...]
    code: str | None = None
    candidates: tuple[Candidate, ...] = ()
    level: int | None = None
    rule: str = "aucune_regle"


@dataclass(frozen=True)
class Neighbour:
    """
    Rareté du seed présente dans les mêmes sets.

    Attributes
    ----------
    name : str
        Nom de la rareté.
    code : str
        Code canonique.
    level : int | None
        Niveau, vide hors échelle.
    """

    name: str
    code: str
    level: int | None


def rarity_code(name: str) -> str:
    """
    Code proposé : le nom en minuscules, chaque suite non alphanumérique en ``_``.

    Parameters
    ----------
    name : str
        Nom de rareté.

    Returns
    -------
    str
        Code en ``snake_case`` ASCII, vide si le nom n'a aucun caractère latin.
    """
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def branch_name(name: str) -> str:
    """
    Branche de la PR : ``rarity/<code>``, avec une empreinte si le code est vide.

    Parameters
    ----------
    name : str
        Nom de rareté.

    Returns
    -------
    str
        Nom de branche à caractères sûrs.
    """
    code = rarity_code(name) or hashlib.sha256(name.encode()).hexdigest()[:12]
    return f"{BRANCH_PREFIX}{code}"


def is_safe(name: str) -> bool:
    """
    Dit si un nom peut être écrit tel quel dans le CSV et la PR.

    Parameters
    ----------
    name : str
        Nom de rareté.

    Returns
    -------
    bool
        Faux pour un nom vide, trop long ou à caractères de contrôle.
    """
    return (
        bool(name.strip())
        and len(name) <= MAX_NAME_LENGTH
        and CONTROL_CHARACTERS.search(name) is None
    )


def csv_line(name: str, code: str, level: int | None) -> str:
    """
    Ligne du seed, échappée comme le fait ``csv``.

    Parameters
    ----------
    name : str
        Nom de rareté.
    code : str
        Code canonique.
    level : int | None
        Niveau, vide si inconnu.

    Returns
    -------
    str
        ``rarity,rarity_code,rarity_level`` sans fin de ligne.
    """
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="").writerow(
        [name, code, "" if level is None else level]
    )
    return buffer.getvalue()


def seed_names(content: str) -> set[str]:
    """
    Noms de rareté du seed.

    Parameters
    ----------
    content : str
        Contenu du CSV.

    Returns
    -------
    set[str]
        Valeurs de la colonne ``rarity``.
    """
    return {row[0] for row in csv.reader(content.splitlines()[1:]) if row}


def add_to_seed(content: str, line: str, name: str) -> str:
    """
    Insère la ligne au bon endroit du seed, trié sans tenir compte de la casse.

    Parameters
    ----------
    content : str
        Contenu actuel du CSV.
    line : str
        Ligne à ajouter.
    name : str
        Nom de rareté de la ligne.

    Returns
    -------
    str
        CSV avec la ligne ajoutée avant le premier nom qui la suit, à la fin sinon.

    Raises
    ------
    ValueError
        Si le nom est déjà dans le seed.
    """
    if name in seed_names(content):
        raise ValueError("rareté déjà dans le seed")
    lines = content.splitlines()
    names = [row[0] for row in csv.reader(lines[1:])]
    position = next(
        (i for i, other in enumerate(names) if other.lower() > name.lower()),
        len(names),
    )
    lines.insert(position + 1, line)
    return "\n".join(lines) + "\n"


def md_code(text: str) -> str:
    """
    Texte en code Markdown, sans que le contenu puisse en sortir.

    Parameters
    ----------
    text : str
        Texte non fiable.

    Returns
    -------
    str
        Code en ligne, délimité par plus de backticks que le texte n'en contient
        d'affilée, ``|`` protégé pour les tableaux.
    """
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * (longest + 1)
    return f"{fence} {text.replace('|', chr(92) + '|')} {fence}"


def read_unmapped(database: Path) -> list[Unmapped]:
    """
    Raretés listées par ``int_rarity_unmapped``.

    Parameters
    ----------
    database : pathlib.Path
        Base DuckDB construite par dbt.

    Returns
    -------
    list[Unmapped]
        Une entrée par rareté, triée par nom.
    """
    with duckdb.connect(database, read_only=True) as connection:
        rows = connection.execute(
            "select rarity, nb_cartes, set_ids, langues, code_suggere,"
            " codes_candidats, niveau_suggere, regle_niveau"
            " from int_rarity_unmapped order by rarity"
        ).fetchall()
    return [
        Unmapped(
            name=r[0],
            cards=r[1],
            sets=tuple(r[2]),
            languages=tuple(r[3]),
            code=r[4],
            candidates=tuple(
                Candidate(c["rarity_code"], c["nb_cartes"], c["rarity_level"])
                for c in r[5]
            ),
            level=r[6],
            rule=r[7],
        )
        for r in rows
    ]


def read_neighbours(database: Path, item: Unmapped) -> list[Neighbour]:
    """
    Raretés du seed présentes dans les mêmes sets.

    Parameters
    ----------
    database : pathlib.Path
        Base DuckDB construite par dbt.
    item : Unmapped
        Rareté absente du seed.

    Returns
    -------
    list[Neighbour]
        Raretés voisines, triées par niveau.
    """
    with duckdb.connect(database, read_only=True) as connection:
        rows = connection.execute(
            "select distinct rarity, rarity_code, rarity_level from dim_card"
            " where is_rarity_mapped and list_contains(?, set_id)"
            " order by rarity_level nulls last, rarity",
            [list(item.sets)],
        ).fetchall()
    return [Neighbour(*row) for row in rows]


def _level(level: int | None) -> str:
    """Niveau pour un tableau, vide hors échelle."""
    return "" if level is None else str(level)


def proposed_code(item: Unmapped) -> str:
    """
    Code de la ligne : le code traduit par dbt, sinon le nom en ``snake_case``.

    Parameters
    ----------
    item : Unmapped
        Rareté absente du seed.

    Returns
    -------
    str
        Code canonique proposé.
    """
    return item.code or rarity_code(item.name)


def level_note(item: Unmapped) -> str:
    """
    Origine du niveau proposé, d'après ``regle_niveau``.

    Parameters
    ----------
    item : Unmapped
        Rareté absente du seed.

    Returns
    -------
    str
        Paragraphe Markdown.
    """
    empty = (
        "Tant qu'il est vide, la CI refuse la ligne "
        "(`assert_rarity_level_empty_iff_off_scale`) : "
        "l'écrire dans le CSV de cette PR."
    )
    if item.rule == "traduction":
        (candidate,) = item.candidates
        return (
            "Code et niveau repris de la traduction : les mêmes cartes portent "
            f"{md_code(candidate.code)} dans une autre langue "
            f"({candidate.cards} cartes)."
        )
    if item.rule == "ambiguite":
        rows = "\n".join(
            f"| {md_code(c.code)} | {c.cards} | {_level(c.level)} |"
            for c in item.candidates
        )
        return (
            "Plusieurs codes portés par les mêmes cartes dans une autre langue : code "
            f"tiré du nom et niveau laissé vide exprès, à choisir. {empty}\n\n"
            "| Code candidat | Cartes | Niveau |\n| --- | --- | --- |\n"
            f"{rows}"
        )
    if item.rule == "aucune_regle":
        return (
            "Aucune règle de `rarity_level_rules` ne s'applique au nom : niveau vide, "
            f"à choisir. {empty}"
        )
    return (
        f"Niveau proposé par la règle du mot-clé {md_code(item.rule)} "
        "(`dbt/seeds/rarity_level_rules.csv`) : à vérifier."
    )


def pr_body(item: Unmapped, line: str, near: list[Neighbour]) -> str:
    """
    Description de la PR : cartes, sets, langues et raretés voisines, sans prix.

    Parameters
    ----------
    item : Unmapped
        Rareté absente du seed.
    line : str
        Ligne proposée.
    near : list[Neighbour]
        Raretés des mêmes sets.

    Returns
    -------
    str
        Markdown.
    """
    rows = "\n".join(
        f"| {md_code(n.name)} | {md_code(n.code)} | {_level(n.level)} |" for n in near
    )
    return (
        "Rareté collectée absente de `dbt/seeds/rarity_levels.csv`, signalée par "
        "`assert_rarity_mapped` dans le workflow `Qualité`.\n\n"
        f"- Rareté : {md_code(item.name)}\n"
        f"- Cartes : {item.cards}\n"
        f"- Sets : {', '.join(md_code(s) for s in item.sets)}\n"
        f"- Langues : {', '.join(md_code(s) for s in item.languages)}\n"
        f"- Ligne proposée : {md_code(line)}\n\n"
        f"{level_note(item)}\n\n"
        "Raretés déjà au seed dans les mêmes sets :\n\n"
        "| Rareté | Code | Niveau |\n| --- | --- | --- |\n"
        f"{rows}\n\n"
        "Après la fusion, la PR `develop` → `main` s'ouvre seule. Elle embarque tout "
        "`develop` : fusionne-la le jour même puis relance `Qualité`, sinon la rareté "
        "reste signalée.\n\n"
        "Cette PR est ouverte automatiquement et n'est jamais fusionnée seule."
    )


def gh(args: Sequence[str]) -> str:
    """
    Lance ``gh <args>`` sans shell.

    Parameters
    ----------
    args : Sequence[str]
        Arguments de ``gh``.

    Returns
    -------
    str
        Sortie standard.

    Raises
    ------
    RuntimeError
        Si ``gh`` échoue.
    """
    try:
        result = subprocess.run(
            ["gh", *args], capture_output=True, text=True, check=True
        )
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"gh {args[0]} : {exc.stderr.strip()}") from exc
    return result.stdout


def open_pr_url(run: Runner, repo: str, branch: str) -> str | None:
    """
    Lien de la PR ouverte pour cette branche.

    Parameters
    ----------
    run : Runner
        Exécuteur de ``gh``.
    repo : str
        Dépôt GitHub.
    branch : str
        Branche de la PR.

    Returns
    -------
    str or None
        Lien, ``None`` s'il n'y a pas de PR ouverte.
    """
    out = run(
        ["pr", "list", "-R", repo, "--head", branch, "--state", "open"]
        + ["--json", "url", "--jq", ".[0].url // empty"]
    )
    return out.strip() or None


def branch_exists(run: Runner, repo: str, branch: str) -> bool:
    """
    Dit si la branche existe déjà sur GitHub.

    Parameters
    ----------
    run : Runner
        Exécuteur de ``gh``.
    repo : str
        Dépôt GitHub.
    branch : str
        Nom de branche.

    Returns
    -------
    bool
        Vrai si la branche existe.

    Raises
    ------
    RuntimeError
        Pour toute erreur autre qu'une branche absente.
    """
    try:
        run(["api", f"repos/{repo}/git/ref/heads/{branch}"])
    except RuntimeError as exc:
        if "404" in str(exc) or "Not Found" in str(exc):
            return False
        raise
    return True


def read_seed(run: Runner, repo: str) -> dict[str, str]:
    """
    Seed ``rarity_levels`` de ``develop``.

    Parameters
    ----------
    run : Runner
        Exécuteur de ``gh``.
    repo : str
        Dépôt GitHub.

    Returns
    -------
    dict[str, str]
        ``content`` décodé et ``sha`` du fichier.
    """
    seed = json.loads(
        run(["api", f"repos/{repo}/contents/{SEED_PATH}?ref={BASE_BRANCH}"])
    )
    return {"content": base64.b64decode(seed["content"]).decode(), "sha": seed["sha"]}


def release_pr_url(run: Runner, repo: str) -> str | None:
    """
    Lien de la PR ``develop`` → ``main`` ouverte.

    Parameters
    ----------
    run : Runner
        Exécuteur de ``gh``.
    repo : str
        Dépôt GitHub.

    Returns
    -------
    str or None
        Lien, ``None`` s'il n'y en a pas.
    """
    out = run(
        ["pr", "list", "-R", repo, "--base", "main", "--head", BASE_BRANCH]
        + ["--state", "open", "--json", "url", "--jq", ".[0].url // empty"]
    )
    return out.strip() or None


def create_pr(
    run: Runner,
    repo: str,
    item: Unmapped,
    line: str,
    body: str,
    seed: dict[str, str],
) -> str:
    """
    Crée la branche, y ajoute la ligne du seed et ouvre la PR vers ``develop``.

    Parameters
    ----------
    run : Runner
        Exécuteur de ``gh``.
    repo : str
        Dépôt GitHub.
    item : Unmapped
        Rareté absente du seed.
    line : str
        Ligne à ajouter.
    body : str
        Description de la PR.
    seed : dict[str, str]
        Seed de ``develop`` (``read_seed``).

    Returns
    -------
    str
        Lien de la PR créée.
    """
    branch = branch_name(item.name)
    if not branch_exists(run, repo, branch):
        sha = run(
            ["api", f"repos/{repo}/git/ref/heads/{BASE_BRANCH}", "--jq", ".object.sha"]
        ).strip()
        run(
            ["api", "-X", "POST", f"repos/{repo}/git/refs"]
            + ["-f", f"ref=refs/heads/{branch}", "-f", f"sha={sha}"]
        )
        updated = add_to_seed(seed["content"], line, item.name)
        try:
            run(
                ["api", "-X", "PUT", f"repos/{repo}/contents/{SEED_PATH}"]
                + [
                    "-f",
                    f"message=fix(dbt): rareté {branch.removeprefix(BRANCH_PREFIX)}",
                ]
                + ["-f", f"content={base64.b64encode(updated.encode()).decode()}"]
                + ["-f", f"sha={seed['sha']}", "-f", f"branch={branch}"]
            )
        except RuntimeError:
            run(["api", "-X", "DELETE", f"repos/{repo}/git/refs/heads/{branch}"])
            raise
    title = f"fix(dbt): ajouter la rareté {item.name} au seed"
    created = run(
        ["api", "-X", "POST", f"repos/{repo}/pulls", "-f", f"title={title}"]
        + ["-f", f"head={branch}", "-f", f"base={BASE_BRANCH}", "-f", f"body={body}"]
        + ["--jq", ".html_url"]
    )
    return created.strip()


def already_in_develop(run: Runner, repo: str) -> str:
    """
    Résumé d'une rareté déjà dans le seed de ``develop`` mais pas encore sur ``main``.

    Parameters
    ----------
    run : Runner
        Exécuteur de ``gh``.
    repo : str
        Dépôt GitHub.

    Returns
    -------
    str
        Texte avec le lien de la PR ``develop`` → ``main``, ou la marche à suivre.
    """
    url = release_pr_url(run, repo)
    if url is not None:
        return f"déjà dans develop, en attente de main : {url}"
    return (
        "déjà dans develop, aucune PR vers main ouverte : lancer « PR vers main » "
        "(`workflow_dispatch`) ou fusionner à la main."
    )


def propose(database: Path, repo: str, run: Runner = gh) -> list[str]:
    """
    Ouvre une PR par rareté absente du seed, sans doublon.

    Parameters
    ----------
    database : pathlib.Path
        Base DuckDB construite par dbt.
    repo : str
        Dépôt GitHub des PR.
    run : Runner, optional
        Exécuteur de ``gh``.

    Returns
    -------
    list[str]
        Lignes de résumé, un lien de PR par rareté (ou de la PR ``develop`` → ``main``
        si le nom est déjà dans ``develop``) ; aucun prix.

    Raises
    ------
    RuntimeError
        Si GitHub refuse une opération.
    """
    summary = []
    for item in read_unmapped(database):
        if not is_safe(item.name):
            logger.warning("rareté au nom inutilisable ignorée (%d cartes)", item.cards)
            summary.append(f"- Une rareté au nom inutilisable ({item.cards} cartes).")
            continue
        branch = branch_name(item.name)
        url = open_pr_url(run, repo, branch)
        if url is not None:
            logger.info("PR déjà ouverte pour %s : %s", branch, url)
            summary.append(f"- {md_code(item.name)} : {url}")
            continue
        seed = read_seed(run, repo)
        if item.name in seed_names(seed["content"]):
            summary.append(f"- {md_code(item.name)} : {already_in_develop(run, repo)}")
            logger.info("%s déjà dans develop, aucune PR de rareté", branch)
            continue
        line = csv_line(item.name, proposed_code(item), item.level)
        body = pr_body(item, line, read_neighbours(database, item))
        url = create_pr(run, repo, item, line, body, seed)
        logger.info("PR ouverte pour %s : %s", branch, url)
        summary.append(f"- {md_code(item.name)} : {url}")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    """
    Ouvre les PR depuis la ligne de commande et écrit leurs liens dans le résumé.

    Parameters
    ----------
    argv : Sequence[str] | None, optional
        Arguments, par défaut ceux de la ligne de commande.

    Returns
    -------
    int
        0 si tout est ouvert ou s'il n'y a rien à proposer, 1 sinon.
    """
    parser = argparse.ArgumentParser(
        prog="python -m cartograph.bin.rarity_pr",
        description="Ouvre une PR par rareté absente du seed rarity_levels.",
    )
    parser.add_argument(
        "--database",
        type=Path,
        default=DbtSettings.from_env().database,
        help="base DuckDB construite par dbt",
    )
    parser.add_argument("--repo", default=CODE_REPO, help="dépôt des PR")
    args = parser.parse_args(argv)
    setup_logging("cartograph", log_dir=LOG_DIR)
    try:
        summary = propose(args.database, args.repo, gh)
    except (RuntimeError, duckdb.Error) as exc:
        logger.error("%s", exc)
        return 1
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary and target:
        with Path(target).open("a", encoding="utf-8") as file:
            file.write("## Raretés absentes du seed\n\n" + "\n".join(summary) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
