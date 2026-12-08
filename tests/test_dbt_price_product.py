import json
import os
import shutil
import subprocess
from pathlib import Path

import duckdb
import pytest

from cartograph.dbt_project import DBT_DIR, DUCKDB_VARIABLE, REAL_DATA_TAG, SAMPLE_DIR

pytestmark = pytest.mark.dbt

UNKNOWN_PRODUCT = 999_999_999
TEST_ID = "test.cartograph.assert_price_product_in_catalogue"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    copy = tmp_path / "dbt"
    shutil.copytree(
        DBT_DIR, copy, ignore=shutil.ignore_patterns("target", "sample", "logs")
    )
    return copy


def _snapshots_with_unknown_product(tmp_path: Path, prices_file: str) -> Path:
    snapshots = tmp_path / "snapshots"
    shutil.copytree(DBT_DIR.parent / SAMPLE_DIR, snapshots)
    target = snapshots / prices_file
    renamed = tmp_path / "renamed.parquet"
    with duckdb.connect() as con:
        con.execute(
            "copy (select * replace ("
            " case when row_number() over () = 1 then ? else id_product end"
            f" as id_product) from read_parquet(?)) to '{renamed}'",
            [UNKNOWN_PRODUCT, str(target)],
        )
    shutil.move(renamed, target)
    return snapshots


def _build(project: Path, tmp_path: Path, snapshots: Path) -> dict[str, str]:
    subprocess.run(
        [
            "uv", "run", "--no-sync", "dbt", "build",
            "--project-dir", str(project), "--profiles-dir", str(project),
            "--exclude", f"tag:{REAL_DATA_TAG}",
            "--vars", json.dumps({"snapshot_dir": str(snapshots)}),
        ],
        env={**os.environ, DUCKDB_VARIABLE: str(tmp_path / "prices.duckdb")},
        capture_output=True,
        text=True,
        check=False,
    )  # fmt: skip
    results = json.loads((project / "target" / "run_results.json").read_text())
    return {r["unique_id"]: r["status"] for r in results["results"]}


def _with_status(statuses: dict[str, str], *wanted: str) -> set[str]:
    return {k for k, v in statuses.items() if v in wanted}


def _relationships(statuses: dict[str, str]) -> str:
    (status,) = [v for k, v in statuses.items() if k == TEST_ID]
    return status


@pytest.mark.regle("R-PRX-09")
def test_product_removed_before_last_price_date_passes(
    project: Path, tmp_path: Path
) -> None:
    snapshots = _snapshots_with_unknown_product(tmp_path, "prices-2026-11-17.parquet")
    statuses = _build(project, tmp_path, snapshots)
    assert _relationships(statuses) == "pass"
    assert _with_status(statuses, "fail", "error", "skipped") == set()


@pytest.mark.regle("R-PRX-09")
def test_unknown_product_on_last_price_date_fails_only_this_test(
    project: Path, tmp_path: Path
) -> None:
    snapshots = _snapshots_with_unknown_product(tmp_path, "prices-2026-11-18.parquet")
    statuses = _build(project, tmp_path, snapshots)
    assert _relationships(statuses) == "fail"
    assert len(_with_status(statuses, "fail", "error")) == 1
