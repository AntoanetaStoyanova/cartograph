"""
Orchestration Dagster : projet dbt et sorties de la collecte, sans serveur.

Lancer ``dbt parse`` d'abord, puis par exemple
``dagster asset materialize -m cartograph.orchestration --select 'kind:dbt'`` ; le mode
(``real`` ou ``sample``) vient de ``CARTOGRAPH_DBT_MODE``.
"""

from dagster import Definitions, definitions

from cartograph.dbt_project import DbtSettings
from cartograph.orchestration.assets import build_definitions, manifest_path


def _load() -> Definitions:
    """
    Definitions chargées par Dagster, au premier accès seulement.

    Returns
    -------
    dagster.Definitions
        Assets dbt et assets externes du mode courant.
    """
    return build_definitions(manifest_path(), DbtSettings.from_env())


# Sans syntaxe de décorateur : beartype (claw) envelopperait l'objet de Dagster.
defs = definitions(_load)
