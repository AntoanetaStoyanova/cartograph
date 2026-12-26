"""
Projet dbt : emplacements et mode d'exécution (échantillon ou données réelles).

Module sans dépendance à ``cartograph.config`` : les tâches ``inv`` l'importent sans
``.env``.

Attributes
----------
PROJECT_ROOT : pathlib.Path
    Racine du dépôt.
DBT_DIR : pathlib.Path
    Projet et profil dbt.
DATABASE : pathlib.Path
    Base complète, relative à la racine.
SNAPSHOT_DIR : pathlib.Path
    Snapshots Parquet réels, relatifs à la racine.
SAMPLE_DIR : pathlib.Path
    Snapshots de l'échantillon à prix fictifs, relatifs à la racine.
SAMPLE_DATABASE : pathlib.Path
    Base de l'échantillon, relative à la racine.
SAMPLE_COLLECTION : pathlib.Path
    Journal de collection d'exemple, relatif à la racine.
REAL_DATA_TAG : str
    Tag des tests qui exigent des données réelles.
MODE_VARIABLE : str
    Variable d'environnement qui choisit le mode.
DUCKDB_VARIABLE : str
    Variable d'environnement lue par ``dbt/profiles.yml``.
"""

import json
import os
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DBT_DIR = PROJECT_ROOT / "dbt"
DATABASE = Path("data/cartograph.duckdb")
SNAPSHOT_DIR = Path("data/snapshots")
SAMPLE_DIR = Path("dbt/sample/snapshots")
SAMPLE_DATABASE = Path("data/cartograph.sample.duckdb")
SAMPLE_COLLECTION = Path("dbt/sample/collection/collection_events.parquet")
REAL_DATA_TAG = "donnees_reelles"
MODE_VARIABLE = "CARTOGRAPH_DBT_MODE"
DUCKDB_VARIABLE = "CARTOGRAPH_DUCKDB"


class DbtMode(StrEnum):
    """Données sur lesquelles dbt travaille."""

    REAL = "real"
    SAMPLE = "sample"


@dataclass(frozen=True)
class DbtSettings:
    """
    Réglages d'une exécution dbt, fixés ensemble par le mode.

    Attributes
    ----------
    mode : DbtMode
        Mode d'exécution.
    snapshot_dir : pathlib.Path
        Dossier des Parquet, absolu : dbt est lancé depuis ``dbt/``.
    database : pathlib.Path
        Base DuckDB, absolue.
    excluded_tags : tuple[str, ...]
        Tags dont les tests sont exclus.
    collection_path : pathlib.Path
        Journal de collection, absolu ; l'exemple dans les deux modes, la collection
        d'un testeur n'est jamais calculée ailleurs qu'en local.
    """

    mode: DbtMode
    snapshot_dir: Path
    database: Path
    excluded_tags: tuple[str, ...]
    collection_path: Path = PROJECT_ROOT / SAMPLE_COLLECTION

    @classmethod
    def for_mode(cls, mode: DbtMode) -> "DbtSettings":
        """
        Réglages du mode.

        Parameters
        ----------
        mode : DbtMode
            Mode d'exécution.

        Returns
        -------
        DbtSettings
            ``sample`` : échantillon sans les tests réels ; ``real`` : données de
            production, tous les tests.
        """
        if mode is DbtMode.SAMPLE:
            return cls(
                mode,
                PROJECT_ROOT / SAMPLE_DIR,
                PROJECT_ROOT / SAMPLE_DATABASE,
                (REAL_DATA_TAG,),
            )
        return cls(mode, PROJECT_ROOT / SNAPSHOT_DIR, PROJECT_ROOT / DATABASE, ())

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> "DbtSettings":
        """
        Réglages du mode donné par ``CARTOGRAPH_DBT_MODE`` (``real`` par défaut).

        Parameters
        ----------
        environ : Mapping[str, str] or None
            Environnement lu, ``os.environ`` par défaut.

        Returns
        -------
        DbtSettings
            Réglages du mode.

        Raises
        ------
        ValueError
            Si la valeur n'est ni ``real`` ni ``sample``.
        """
        value = (os.environ if environ is None else environ).get(
            MODE_VARIABLE, DbtMode.REAL
        )
        try:
            return cls.for_mode(DbtMode(value))
        except ValueError:
            modes = ", ".join(mode.value for mode in DbtMode)
            raise ValueError(
                f"{MODE_VARIABLE}={value!r} inconnu : valeurs permises {modes}."
            ) from None

    def build_args(self) -> list[str]:
        """
        Arguments de ``dbt build`` pour ces réglages.

        Returns
        -------
        list[str]
            Variables ``snapshot_dir`` et ``collection_path``, exclusions de tags.
        """
        variables = {
            "snapshot_dir": str(self.snapshot_dir),
            "collection_path": str(self.collection_path),
        }
        args = ["build", "--vars", json.dumps(variables)]
        for tag in self.excluded_tags:
            args += ["--exclude", f"tag:{tag}"]
        return args
