import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from cartograph.dbt_project import (
    DBT_DIR,
    DUCKDB_VARIABLE,
    REAL_DATA_TAG,
    SAMPLE_DIR,
)

TEST_ID = "test.cartograph.assert_rarity_mapped"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    copy = tmp_path / "dbt"
    shutil.copytree(
        DBT_DIR, copy, ignore=shutil.ignore_patterns("target", "sample", "logs")
    )
    return copy


def _build(
    project: Path, tmp_path: Path, *selection: str
) -> tuple[str, dict[str, str]]:
    variables = json.dumps({"snapshot_dir": str(DBT_DIR.parent / SAMPLE_DIR)})
    process = subprocess.run(
        [
            "uv", "run", "--no-sync", "dbt", "build",
            "--project-dir", str(project), "--profiles-dir", str(project),
            "--exclude", f"tag:{REAL_DATA_TAG}", "--vars", variables, *selection,
        ],
        env={**os.environ, DUCKDB_VARIABLE: str(tmp_path / "quarantine.duckdb")},
        capture_output=True,
        text=True,
        check=False,
    )  # fmt: skip
    results = json.loads((project / "target" / "run_results.json").read_text())
    statuses = {r["unique_id"]: r["status"] for r in results["results"]}
    return process.stdout, statuses


def _drop_seed_rows(project: Path, *names: str) -> None:
    seed = project / "seeds" / "rarity_levels.csv"
    lines = seed.read_text().splitlines()
    kept = [ln for ln in lines if not ln.startswith(tuple(f"{n}," for n in names))]
    assert len(kept) < len(lines)
    seed.write_text("\n".join(kept) + "\n")


@pytest.mark.regle("R-RAR-05")
def test_complete_seed_passes(project: Path, tmp_path: Path) -> None:
    _, statuses = _build(project, tmp_path)
    assert statuses[TEST_ID] == "pass"


@pytest.mark.regle("R-RAR-05")
def test_rarity_missing_from_seed_fails_only_this_test_and_names_the_line(
    project: Path, tmp_path: Path
) -> None:
    _drop_seed_rows(project, "Common")
    stdout, statuses = _build(project, tmp_path)
    failed = {k for k, v in statuses.items() if v in {"fail", "error", "skipped"}}
    assert failed == {TEST_ID}
    assert statuses["model.cartograph.dim_card"] == "success"
    assert 'Rareté absente du seed rarity_levels : "Common"' in stdout
    assert "ligne CSV proposée : Common,common," in stdout


@pytest.mark.regle("R-RAR-05")
def test_hostile_rarity_name_is_escaped_in_the_proposed_line(
    project: Path, tmp_path: Path
) -> None:
    model = project / "models" / "intermediate" / "int_rarity_unmapped.sql"
    model.write_text(
        "select 'A, \"B\"' as rarity, 'rarete_absente_du_seed' as motif,"
        " 1::bigint as nb_cartes, ['s']::varchar[] as set_ids,"
        " ['en']::varchar[] as langues\n"
    )
    stdout, statuses = _build(
        project,
        tmp_path,
        "--select", "int_rarity_unmapped", "assert_rarity_mapped",
        "--exclude-resource-type", "unit_test",
    )  # fmt: skip
    assert statuses[TEST_ID] == "fail"
    assert 'ligne CSV proposée : "A, ""B""",a_b,' in stdout
