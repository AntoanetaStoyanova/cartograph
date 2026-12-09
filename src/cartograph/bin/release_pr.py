"""
Pull request ``develop`` vers ``main``, ouverte après la fusion d'une PR de rareté.

Lancé par ``release-pr.yml`` quand une PR ``rarity/…`` est fusionnée dans ``develop`` :
``quality.yml`` installe ``main``, qui doit donc recevoir la ligne du seed. Ce module
ouvre la PR et s'arrête là : il ne fusionne jamais, car la PR embarque tout
``develop`` et c'est à Antoaneta de relire les commits. Pas de version : ``inv release``
reste le seul chemin qui change la version.

Les sujets de commit ne sont pas fiables : écrits en bloc de code indenté, ``@``
neutralisé, caractères de contrôle remplacés. Jamais de shell (``gh api`` avec une liste
d'arguments).
"""

import argparse
import logging
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from cartograph.bin.rarity_pr import CONTROL_CHARACTERS, Runner, gh
from cartograph.config import CODE_REPO, LOG_DIR
from cartograph.log import setup_logging

SOURCE_BRANCH = "develop"
TARGET_BRANCH = "main"
MAX_SUBJECT_LENGTH = 120
MAX_SUBJECTS = 50

# Nom fixe : lancé par `-m`, `__name__` vaut `__main__`, hors du logger `cartograph`.
logger = logging.getLogger("cartograph.bin.release_pr")


def ahead_subjects(run: Runner, repo: str) -> list[str]:
    """
    Sujets des commits de ``develop`` absents de ``main``.

    Parameters
    ----------
    run : Runner
        Exécuteur de ``gh``.
    repo : str
        Dépôt GitHub.

    Returns
    -------
    list[str]
        Première ligne de chaque message, du plus ancien au plus récent ; vide si
        ``develop`` n'a pas d'avance.
    """
    out = run(
        [
            "api",
            f"repos/{repo}/compare/{TARGET_BRANCH}...{SOURCE_BRANCH}",
            "--paginate",
            "--jq",
            '.commits[].commit.message | split("\\n")[0]',
        ]
    )
    return [line for line in out.splitlines() if line.strip()]


def open_release_url(run: Runner, repo: str) -> str | None:
    """
    Lien de la PR ``develop`` vers ``main`` déjà ouverte.

    Parameters
    ----------
    run : Runner
        Exécuteur de ``gh``.
    repo : str
        Dépôt GitHub.

    Returns
    -------
    str or None
        Lien, ``None`` s'il n'y a pas de PR ouverte.
    """
    out = run(
        ["pr", "list", "-R", repo, "--base", TARGET_BRANCH, "--head", SOURCE_BRANCH]
        + ["--state", "open", "--json", "url", "--jq", ".[0].url // empty"]
    )
    return out.strip() or None


def clean_subject(subject: str) -> str:
    """
    Sujet de commit sûr pour un bloc de code Markdown.

    Parameters
    ----------
    subject : str
        Première ligne d'un message de commit.

    Returns
    -------
    str
        Caractères de contrôle remplacés par une espace, ``@`` suivi d'une espace
        insécable de largeur nulle, longueur limitée.
    """
    text = CONTROL_CHARACTERS.sub(" ", subject).replace("@", "@\u200b")
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > MAX_SUBJECT_LENGTH:
        text = text[: MAX_SUBJECT_LENGTH - 1] + "…"
    return text


def pr_body(subjects: Sequence[str]) -> str:
    """
    Description de la PR : consigne de relecture et commits embarqués.

    Parameters
    ----------
    subjects : Sequence[str]
        Sujets des commits de ``develop`` absents de ``main``.

    Returns
    -------
    str
        Markdown ; les commits sont dans un bloc de code indenté.
    """
    shown = subjects[-MAX_SUBJECTS:]
    hidden = len(subjects) - len(shown)
    lines = [f"    {clean_subject(subject)}" for subject in shown]
    more = f"(+ {hidden} commits plus anciens non listés)\n\n" if hidden else ""
    return (
        "PR ouverte automatiquement après la fusion d'une PR de rareté dans `develop`. "
        "`quality.yml` installe `main` : tant qu'elle n'est pas fusionnée, "
        "le workflow `Qualité` reste rouge.\n\n"
        f"**Cette PR embarque tout `develop` ({len(subjects)} commits) : "
        "relis la liste avant de fusionner.** Elle n'est jamais fusionnée seule et ne "
        "publie aucune version (`inv release` reste facultatif).\n\n"
        f"{more}" + "\n".join(lines) + "\n"
    )


def propose(repo: str, run: Runner = gh) -> str:
    """
    Ouvre la PR ``develop`` vers ``main``, sans doublon.

    Parameters
    ----------
    repo : str
        Dépôt GitHub.
    run : Runner, optional
        Exécuteur de ``gh``.

    Returns
    -------
    str
        Ligne de résumé : lien de la PR, ou constat que ``develop`` n'a pas d'avance.

    Raises
    ------
    RuntimeError
        Si GitHub refuse une opération.
    """
    subjects = ahead_subjects(run, repo)
    if not subjects:
        return (
            f"Rien à publier : `{SOURCE_BRANCH}` n'a pas d'avance sur "
            f"`{TARGET_BRANCH}`."
        )
    url = open_release_url(run, repo)
    if url is not None:
        return f"PR déjà ouverte : {url}"
    title = f"Publier develop sur main ({len(subjects)} commits)"
    created = run(
        ["api", "-X", "POST", f"repos/{repo}/pulls", "-f", f"title={title}"]
        + ["-f", f"head={SOURCE_BRANCH}", "-f", f"base={TARGET_BRANCH}"]
        + ["-f", f"body={pr_body(subjects)}", "--jq", ".html_url"]
    )
    return f"PR ouverte : {created.strip()}"


def main(argv: Sequence[str] | None = None) -> int:
    """
    Ouvre la PR depuis la ligne de commande et écrit son lien dans le résumé.

    Parameters
    ----------
    argv : Sequence[str] | None, optional
        Arguments, par défaut ceux de la ligne de commande.

    Returns
    -------
    int
        0 si la PR est ouverte, existe déjà ou n'a pas lieu d'être, 1 sinon.
    """
    parser = argparse.ArgumentParser(
        prog="python -m cartograph.bin.release_pr",
        description="Ouvre la PR develop vers main, sans la fusionner.",
    )
    parser.add_argument("--repo", default=CODE_REPO, help="dépôt des PR")
    args = parser.parse_args(argv)
    setup_logging("cartograph", log_dir=LOG_DIR)
    try:
        line = propose(args.repo, gh)
    except RuntimeError as exc:
        logger.error("%s", exc)
        return 1
    logger.info("%s", line)
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with Path(target).open("a", encoding="utf-8") as file:
            file.write(f"## develop vers main\n\n{line}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
