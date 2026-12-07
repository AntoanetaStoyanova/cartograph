"""Assets Dagster du projet dbt et de la collecte."""

import os
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

from dagster import (
    AssetExecutionContext,
    AssetKey,
    AssetSpec,
    Definitions,
)
from dagster_dbt import (
    DagsterDbtTranslator,
    DbtCliResource,
    dbt_assets,
)

from cartograph.dbt_project import DBT_DIR, DUCKDB_VARIABLE, DbtSettings

COLLECT_GROUP = "collecte"
EXTERNAL_ASSETS = {
    "cards": "Fiches des cartes : Parquet `cards-*` de la Release `catalogue`.",
    "sets": "Extensions : Parquet `sets-*` de la Release `catalogue`.",
    "prices": (
        "Prix quotidiens : Parquet `prices-*` des Releases mensuelles `data-AAAA-MM` "
        "du dépôt privé."
    ),
}


class CartographTranslator(DagsterDbtTranslator):
    """Relie les sources dbt aux assets externes de la collecte."""

    def get_asset_spec(
        self,
        manifest: Mapping[str, Any],
        unique_id: str,
        project: Any,
    ) -> AssetSpec:
        """
        Spec de l'asset d'un nœud dbt.

        Parameters
        ----------
        manifest : Mapping[str, Any]
            Manifeste dbt.
        unique_id : str
            Identifiant du nœud.
        project : Any
            Projet dbt, transmis tel quel.

        Returns
        -------
        dagster.AssetSpec
            Spec par défaut ; une source ``tcgdex.<table>`` prend la clé
            ``collecte/<table>`` de l'asset externe.
        """
        spec = super().get_asset_spec(manifest, unique_id, project)
        node = manifest.get("sources", {}).get(unique_id)
        if node is None:
            return spec
        return spec.replace_attributes(
            key=AssetKey([COLLECT_GROUP, node["name"]]), group_name=COLLECT_GROUP
        )


def manifest_path() -> Path:
    """
    Manifeste dbt produit par ``dbt parse``.

    Returns
    -------
    pathlib.Path
        ``dbt/target/manifest.json``.

    Raises
    ------
    FileNotFoundError
        Si ``dbt parse`` n'a pas été lancé.
    """
    path = DBT_DIR / "target" / "manifest.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} absent : lancer `uv run dbt parse --project-dir dbt "
            "--profiles-dir dbt` d'abord."
        )
    return path


def build_definitions(
    manifest: Path, settings: DbtSettings, project_dir: Path = DBT_DIR
) -> Definitions:
    """
    Assets dbt, contrôles d'assets (tests dbt) et assets externes.

    Parameters
    ----------
    manifest : pathlib.Path
        Manifeste dbt.
    settings : DbtSettings
        Réglages du mode.
    project_dir : pathlib.Path
        Projet et profil dbt, ``dbt/`` par défaut.

    Returns
    -------
    dagster.Definitions
        Definitions exécutables sans serveur.
    """

    def run_dbt(context: AssetExecutionContext, dbt: DbtCliResource) -> Iterator[Any]:
        # dbt hérite de l'environnement du processus : profiles.yml y lit la base.
        os.environ[DUCKDB_VARIABLE] = str(settings.database)
        settings.database.parent.mkdir(parents=True, exist_ok=True)
        yield from dbt.cli(settings.build_args(), context=context).stream()

    # Sans syntaxe de décorateur : beartype (claw) envelopperait l'AssetsDefinition.
    cartograph_dbt_assets = dbt_assets(
        manifest=manifest, dagster_dbt_translator=CartographTranslator()
    )(run_dbt)
    external = [
        AssetSpec(
            AssetKey([COLLECT_GROUP, table]),
            description=description,
            group_name=COLLECT_GROUP,
        )
        for table, description in EXTERNAL_ASSETS.items()
    ]
    return Definitions(
        assets=[cartograph_dbt_assets, *external],
        resources={
            "dbt": DbtCliResource(project_dir=project_dir, profiles_dir=project_dir)
        },
    )
