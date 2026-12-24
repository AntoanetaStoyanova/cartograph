"""
Export du Parquet public des valeurs par carte.

Lu après ``dagster asset materialize`` : rien n'est écrit sans des tests dbt tous verts
(R-PRX-23). Les lignes déjà publiées sont reprises telles quelles (R-PRX-22).

Lancé par ``quality.yml`` (``python -m cartograph.bin.export``).

Attributes
----------
MODEL : str
    Seul modèle dbt publié.
COLUMNS : tuple[str, ...]
    Liste blanche des colonnes publiées (R-PRX-20).
KEY : tuple[str, ...]
    Grain du fichier : une ligne publiée pour cette clé ne change plus.
"""

import argparse
import json
import logging
import os
import sys
from collections.abc import Sequence
from pathlib import Path

import duckdb

from cartograph.bin.status import count_results, find_run_results
from cartograph.config import LOG_DIR, SNAPSHOT_COMPRESSION
from cartograph.dbt_project import DBT_DIR, DbtSettings
from cartograph.log import setup_logging

MODEL = "mart_public_card_values"
KEY = ("card_id", "language_code", "finish", "week_start")
COLUMNS = (
    *KEY,
    "value_band",
    "value_low_band",
    "value_high_band",
    "change_band",
    "is_low_confidence",
)

# Nom fixe : lancé par `-m`, `__name__` vaut `__main__`, hors du logger `cartograph`.
logger = logging.getLogger("cartograph.bin.export")


def check_tests_passed(target_dir: Path) -> None:
    """
    Vérifie que le dernier run de dbt n'a que des tests verts.

    Parameters
    ----------
    target_dir : Path
        ``dbt/target``.

    Raises
    ------
    ValueError
        Sans ``run_results.json``, avec un nœud en échec ou sans aucun test réussi.
    """
    path = find_run_results(target_dir)
    if path is None:
        raise ValueError(f"Aucun run_results.json sous {target_dir}.")
    passed, failed = count_results(json.loads(path.read_text()))
    if failed or not passed:
        raise ValueError(f"Tests non verts : {passed} réussis, {len(failed)} échoués.")


def export(database: Path, output: Path, published: Path | None = None) -> int:
    """
    Écrit le Parquet public, d'un seul tenant.

    Parameters
    ----------
    database : Path
        Base DuckDB construite par dbt.
    output : Path
        Parquet écrit ; peut être ``published``.
    published : Path or None, optional
        Parquet déjà publié, ``None`` pour le premier export.

    Returns
    -------
    int
        Nombre de lignes écrites.

    Raises
    ------
    ValueError
        Si le modèle ou le fichier publié n'a pas exactement les colonnes de la liste
        blanche.
    duckdb.Error
        Si la base, le modèle ou le fichier publié est illisible.
    """
    columns = ", ".join(COLUMNS)
    temporary = output.with_name(f"{output.name}.tmp")
    with duckdb.connect(database, read_only=True) as connection:
        model = connection.table(MODEL)
        _check_columns(model.columns, MODEL)
        query = f"select {columns} from {MODEL}"
        if published is not None:
            previous = connection.read_parquet(str(published))
            _check_columns(previous.columns, published.name)
            connection.register("published", previous)
            query = (
                f"select {columns} from published union all "
                f"{query} anti join published using ({', '.join(KEY)})"
            )
        rows = connection.sql(f"{query} order by {', '.join(KEY)}")
        try:
            rows.write_parquet(str(temporary), compression=SNAPSHOT_COMPRESSION)
            count = connection.read_parquet(str(temporary)).shape[0]
            os.replace(temporary, output)
        finally:
            temporary.unlink(missing_ok=True)
    return count


def main(argv: Sequence[str] | None = None) -> int:
    """
    Exporte depuis la ligne de commande.

    Parameters
    ----------
    argv : Sequence[str] | None, optional
        Arguments, par défaut ceux de la ligne de commande.

    Returns
    -------
    int
        0 une fois le fichier écrit, 1 si l'export est refusé ou échoue.
    """
    parser = argparse.ArgumentParser(
        prog="python -m cartograph.bin.export",
        description=f"Écrit le Parquet public à partir de {MODEL}.",
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--published", type=Path, help="Parquet déjà publié")
    parser.add_argument(
        "--database", type=Path, default=DbtSettings.from_env().database
    )
    parser.add_argument("--target-dir", type=Path, default=DBT_DIR / "target")
    args = parser.parse_args(argv)
    setup_logging("cartograph", log_dir=LOG_DIR)
    try:
        check_tests_passed(args.target_dir)
        count = export(args.database, args.output, args.published)
    except (OSError, ValueError, duckdb.Error) as exc:
        logger.error("Export refusé : %s", exc)
        return 1
    logger.info("Export écrit : %s lignes", count)
    return 0


def _check_columns(found: list[str], source: str) -> None:
    """Refuse toute colonne en plus ou en moins de la liste blanche."""
    if sorted(found) != sorted(COLUMNS):
        raise ValueError(f"Colonnes de {source} hors liste blanche : {found}.")


if __name__ == "__main__":
    sys.exit(main())
