import dataclasses
import json
import shutil
from pathlib import Path

import duckdb
import pytest
from dagster import Definitions
from dagster_dbt import DbtCliResource

from cartograph.dbt_project import (
    DBT_DIR,
    DUCKDB_VARIABLE,
    DbtMode,
    DbtSettings,
)
from cartograph.orchestration.assets import build_definitions

FAILING_TEST = "select * from {{ ref('dim_set') }}"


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
