import json
import os
import shutil
import subprocess
from pathlib import Path

import duckdb
import pytest

from cartograph.dbt_project import (
    DBT_DIR,
    DUCKDB_VARIABLE,
    REAL_DATA_TAG,
    SAMPLE_DIR,
)

pytestmark = pytest.mark.dbt

MODEL = "mart_public_card_values"
NO_PRICE = "test.cartograph.assert_public_no_collected_price"
ON_SCALE = "test.cartograph.assert_public_values_on_scale"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    copy = tmp_path / "dbt"
    shutil.copytree(
        DBT_DIR, copy, ignore=shutil.ignore_patterns("target", "sample", "logs")
    )
    return copy


def _tamper(project: Path, final_select: str) -> None:
    """Remplace la dernière sélection du modèle public et lève son contrat."""
    sql = project / "models" / "marts" / f"{MODEL}.sql"
    sql.write_text(sql.read_text().replace("select * from final", final_select))
    yml = project / "models" / "marts" / f"{MODEL}.yml"
    yml.write_text(yml.read_text().replace("enforced: true", "enforced: false"))


def _statuses(project: Path, tmp_path: Path) -> dict[str, str]:
    variables = json.dumps({"snapshot_dir": str(DBT_DIR.parent / SAMPLE_DIR)})
    subprocess.run(
        [
            "uv", "run", "--no-sync", "dbt", "build",
            "--project-dir", str(project), "--profiles-dir", str(project),
            "--exclude", f"tag:{REAL_DATA_TAG}", "--vars", variables,
            "--select", f"+{MODEL}", "assert_public_no_collected_price",
            "assert_public_values_on_scale",
            "--exclude-resource-type", "unit_test",
        ],
        env={**os.environ, DUCKDB_VARIABLE: str(tmp_path / "quarantine.duckdb")},
        capture_output=True,
        text=True,
        check=False,
    )  # fmt: skip
    results = json.loads((project / "target" / "run_results.json").read_text())
    return {r["unique_id"]: r["status"] for r in results["results"]}


@pytest.mark.regle("R-PRX-20")
@pytest.mark.regle("R-PRX-21")
def test_public_model_passes_both_tests(project: Path, tmp_path: Path) -> None:
    statuses = _statuses(project, tmp_path)
    assert statuses[NO_PRICE] == "pass"
    assert statuses[ON_SCALE] == "pass"


@pytest.mark.regle("R-PRX-20")
def test_collected_price_column_fails_the_whitelist_test(
    project: Path, tmp_path: Path
) -> None:
    _tamper(project, "select *, 1.0::decimal(12, 4) as trend_price from final")
    statuses = _statuses(project, tmp_path)
    assert statuses[NO_PRICE] == "fail"


@pytest.mark.regle("R-PRX-21")
def test_off_scale_value_fails_the_scale_test(project: Path, tmp_path: Path) -> None:
    _tamper(
        project,
        "select * from final union all select 'c', 'fr', 'base', date '2026-11-02',"
        " 1.01::decimal(12, 2), 1.00::decimal(12, 2), 1.05::decimal(12, 2),"
        " 1.1::decimal(6, 1), false",
    )
    statuses = _statuses(project, tmp_path)
    assert statuses[ON_SCALE] == "fail"


def test_sample_publishes_two_weeks_with_a_change(
    project: Path, tmp_path: Path
) -> None:
    _statuses(project, tmp_path)
    with duckdb.connect(tmp_path / "quarantine.duckdb", read_only=True) as con:
        rows = con.execute(
            f"select count(distinct week_start), count(change_band) from {MODEL}"
        ).fetchone()
    assert rows is not None
    assert rows[0] == 2
    assert rows[1] > 0
