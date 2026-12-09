import dataclasses
import json
import shutil
from pathlib import Path

import duckdb
import pytest
from dagster import Definitions, ExecuteInProcessResult, materialize
from dagster_dbt import DbtCliResource

from cartograph.dbt_project import (
    DBT_DIR,
    DUCKDB_VARIABLE,
    DbtMode,
    DbtSettings,
)
from cartograph.orchestration.assets import build_definitions

pytestmark = pytest.mark.dbt

FAILING_TEST = "select * from {{ ref('dim_set') }}"
DBT_SELECTION = "kind:dbt"


def _definitions(project: Path, database: Path) -> Definitions:
    settings = dataclasses.replace(
        DbtSettings.for_mode(DbtMode.SAMPLE), database=database
    )
    target = project / "target"
    DbtCliResource(project_dir=project, profiles_dir=project).cli(
        ["parse", "--vars", json.dumps({"snapshot_dir": str(settings.snapshot_dir)})],
        target_path=target,
    ).wait()
    return build_definitions(target / "manifest.json", settings, project)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    copy = tmp_path / "dbt"
    shutil.copytree(
        DBT_DIR, copy, ignore=shutil.ignore_patterns("target", "sample", "logs")
    )
    return copy


@pytest.fixture(autouse=True)
def _restore_duckdb_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(DUCKDB_VARIABLE, "restauré")


def test_materialization_builds_the_database_and_runs_sample_tests(
    project: Path, tmp_path: Path
) -> None:
    database = tmp_path / "data" / "sample.duckdb"
    result = (
        _definitions(project, database)
        .resolve_implicit_global_asset_job_def()
        .execute_in_process(raise_on_error=False)
    )
    assert result.success
    checks = {e.check_name for e in result.get_asset_check_evaluations()}
    assert any(name.startswith("not_null_") for name in checks)
    assert "assert_price_fresh" not in checks
    with duckdb.connect(database, read_only=True) as connection:
        rows = connection.execute("select count(*) from dim_set").fetchall()
    assert rows[0][0] > 0


@pytest.mark.regle("R-QUA-14")
def test_failing_dbt_test_fails_the_materialization(
    project: Path, tmp_path: Path
) -> None:
    (project / "tests" / "assert_broken.sql").write_text(FAILING_TEST)
    result = (
        _definitions(project, tmp_path / "broken.duckdb")
        .resolve_implicit_global_asset_job_def()
        .execute_in_process(raise_on_error=False)
    )
    assert not result.success
    assert _failed_checks(result) == {"assert_broken"}


def _failed_checks(result: ExecuteInProcessResult) -> set[str]:
    return {e.check_name for e in result.get_asset_check_evaluations() if not e.passed}


def _materialize(project: Path, database: Path) -> ExecuteInProcessResult:
    definitions = _definitions(project, database)
    return materialize(
        list(definitions.assets or []),
        selection=DBT_SELECTION,
        resources=definitions.resources,
        raise_on_error=False,
    )


@pytest.mark.regle("R-QUA-14")
def test_dbt_selection_fails_on_a_broken_test(project: Path, tmp_path: Path) -> None:
    (project / "tests" / "assert_broken.sql").write_text(FAILING_TEST)
    result = _materialize(project, tmp_path / "broken.duckdb")
    assert not result.success
    assert _failed_checks(result) == {"assert_broken"}


@pytest.mark.regle("R-RAR-05")
def test_rarity_missing_from_seed_fails_through_assert_rarity_mapped_only(
    project: Path, tmp_path: Path
) -> None:
    seed = project / "seeds" / "rarity_levels.csv"
    original = seed.read_text()
    kept = [ln for ln in original.splitlines() if not ln.startswith("Common,")]
    seed.write_text("\n".join(kept) + "\n")
    database = tmp_path / "quarantine.duckdb"
    result = _materialize(project, database)
    assert not result.success
    assert _failed_checks(result) == {"assert_rarity_mapped"}
    with duckdb.connect(database, read_only=True) as connection:
        rows = connection.execute(
            "select count(*) from dim_card where not is_rarity_mapped"
        ).fetchall()
    assert rows[0][0] > 0
    seed.write_text(original)
    assert _materialize(project, tmp_path / "fixed.duckdb").success
