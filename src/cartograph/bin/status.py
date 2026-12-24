"""
Statut public du dernier run de qualité, sans aucun prix.

Lu après ``dagster asset materialize`` : ``run_results.json`` de dbt donne les tests
réussis et échoués. Le fichier produit n'a que des clés fixes ; il ne reprend jamais
les messages dbt, qui peuvent citer des valeurs de prix (R-COL-23). Seuls les noms des
nœuds échoués sont gardés, et uniquement s'ils ont la forme d'un identifiant.

Lancé par ``quality.yml`` (``python -m cartograph.bin.status``) ; ``quality.yml``
publie ensuite le fichier dans la Release ``status`` de ``DATA_REPO``.
"""

import argparse
import json
import logging
import re
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cartograph.config import DATA_DIR, LOG_DIR
from cartograph.dbt_project import DBT_DIR
from cartograph.log import setup_logging

BUILD_FAILED = "dbt_build"
PASSED = frozenset({"pass", "success"})
FAILED = frozenset({"fail", "error"})
TEST_KINDS = frozenset({"test", "unit_test"})
SAFE_NAME = re.compile(r"[A-Za-z0-9_.]{1,200}")
PRICE_FILE = re.compile(r"prices-(\d{4}-\d{2}-\d{2})\.parquet")

# Nom fixe : lancé par `-m`, `__name__` vaut `__main__`, hors du logger `cartograph`.
logger = logging.getLogger("cartograph.bin.status")


def find_run_results(target_dir: Path) -> Path | None:
    """
    Trouve le ``run_results.json`` le plus récent sous le dossier de sortie de dbt.

    Parameters
    ----------
    target_dir : Path
        ``dbt/target`` ; Dagster écrit dans un sous-dossier par exécution.

    Returns
    -------
    Path or None
        Fichier modifié en dernier, ``None`` s'il n'y en a aucun.
    """
    found = target_dir.glob("**/run_results.json")
    return max(found, key=lambda p: p.stat().st_mtime, default=None)


def last_collect_date(snapshot_dir: Path) -> str | None:
    """
    Date du dernier Parquet de prix.

    Parameters
    ----------
    snapshot_dir : Path
        Dossier des snapshots.

    Returns
    -------
    str or None
        Date ``AAAA-MM-JJ`` du plus récent ``prices-AAAA-MM-JJ.parquet``,
        ``None`` s'il n'y en a pas.
    """
    dates = (
        match.group(1)
        for path in snapshot_dir.glob("prices-*.parquet")
        if (match := PRICE_FILE.fullmatch(path.name))
    )
    return max(dates, default=None)


def count_results(run_results: Mapping[str, Any]) -> tuple[int, list[str]]:
    """
    Compte les tests réussis et nomme les nœuds en échec.

    Parameters
    ----------
    run_results : Mapping[str, Any]
        Contenu de ``run_results.json``.

    Returns
    -------
    tuple[int, list[str]]
        Nombre de tests réussis et noms des nœuds échoués.
    """
    passed = 0
    failed: list[str] = []
    for result in run_results["results"]:
        kind, status = result["unique_id"].split(".", 1)[0], result["status"]
        if kind in TEST_KINDS and status in PASSED:
            passed += 1
        elif status in FAILED:
            failed.append(_node_name(result["unique_id"]))
    return passed, failed


def build_status(
    run_results: Mapping[str, Any] | None, snapshot_dir: Path, now: datetime
) -> dict[str, object]:
    """
    Construit le statut public.

    Parameters
    ----------
    run_results : Mapping[str, Any] or None
        Contenu de ``run_results.json`` ; ``None`` si dbt n'en a pas écrit
        (le build est alors compté en échec).
    snapshot_dir : Path
        Dossier des snapshots.
    now : datetime
        Heure de génération.

    Returns
    -------
    dict[str, object]
        Clés ``generated_at``, ``last_collect_date``, ``tests_passed``,
        ``tests_failed`` et ``failed_tests`` : aucun message, aucune valeur.
        Un modèle ou un seed en erreur compte comme un échec, ses tests sautés
        n'en ont pas.
    """
    passed, failed = (
        (0, [BUILD_FAILED]) if run_results is None else count_results(run_results)
    )
    return {
        "generated_at": now.astimezone(UTC).isoformat(timespec="seconds"),
        "last_collect_date": last_collect_date(snapshot_dir),
        "tests_passed": passed,
        "tests_failed": len(failed),
        "failed_tests": sorted(failed),
    }


def main(argv: Sequence[str] | None = None) -> int:
    """
    Écrit le statut public depuis la ligne de commande.

    Parameters
    ----------
    argv : Sequence[str] | None, optional
        Arguments, par défaut ceux de la ligne de commande.

    Returns
    -------
    int
        0 une fois le fichier écrit, même si des tests ont échoué : le verdict
        du run reste celui de l'étape de build.
    """
    parser = argparse.ArgumentParser(
        prog="python -m cartograph.bin.status",
        description="Écrit status.json à partir de run_results.json de dbt.",
    )
    parser.add_argument("--target-dir", type=Path, default=DBT_DIR / "target")
    parser.add_argument("--snapshot-dir", type=Path, default=DATA_DIR / "snapshots")
    parser.add_argument("--output", type=Path, default=Path("status.json"))
    args = parser.parse_args(argv)
    setup_logging("cartograph", log_dir=LOG_DIR)
    path = find_run_results(args.target_dir)
    run_results = json.loads(path.read_text()) if path else None
    status = build_status(run_results, args.snapshot_dir, datetime.now(UTC))
    args.output.write_text(json.dumps(status, indent=2) + "\n")
    logger.info(
        "Statut écrit : %s réussis, %s échoués",
        status["tests_passed"],
        status["tests_failed"],
    )
    return 0


def _node_name(unique_id: str) -> str:
    """Nom du nœud dbt sans type, paquet ni empreinte, ou son type s'il est suspect."""
    kind, _, rest = unique_id.partition(".")
    parts = rest.split(".")[1:]
    name = ".".join(parts if kind == "unit_test" else parts[:1])
    return name if SAFE_NAME.fullmatch(name) else kind


if __name__ == "__main__":
    sys.exit(main())
