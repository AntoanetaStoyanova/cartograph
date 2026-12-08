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

TEST_ID = "test.cartograph.assert_rarity_mapped"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    copy = tmp_path / "dbt"
    shutil.copytree(
        DBT_DIR, copy, ignore=shutil.ignore_patterns("target", "sample", "logs")
    )
    return copy


def _build(
    project: Path, tmp_path: Path, *selection: str, snapshots: Path | None = None
) -> tuple[str, dict[str, str]]:
    snapshot_dir = snapshots or DBT_DIR.parent / SAMPLE_DIR
    variables = json.dumps({"snapshot_dir": str(snapshot_dir)})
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


def _snapshots_with_translation(tmp_path: Path, rarity: str) -> Path:
    """Échantillon où une carte `Common` en anglais existe aussi en français."""
    snapshots = tmp_path / "snapshots"
    shutil.copytree(DBT_DIR.parent / SAMPLE_DIR, snapshots)
    target = snapshots / "cards-2026-11-18.parquet"
    extended = tmp_path / "extended.parquet"
    with duckdb.connect() as con:
        con.execute(
            "copy (select * from read_parquet($1) union all by name"
            " (select * replace ('fr' as language, $2 as rarity) from read_parquet($1)"
            " where language = 'en' and rarity = 'Common' limit 1))"
            f" to '{extended}'",
            [str(target), rarity],
        )
    shutil.move(extended, target)
    return snapshots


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
    assert "ligne CSV proposée : Common,common,1 (niveau : common)" in stdout


@pytest.mark.regle("R-RAR-05")
def test_translated_rarity_line_takes_code_and_level_of_the_other_language(
    project: Path, tmp_path: Path
) -> None:
    snapshots = _snapshots_with_translation(tmp_path, "Commune ultra")
    stdout, statuses = _build(project, tmp_path, snapshots=snapshots)
    assert statuses[TEST_ID] == "fail"
    assert "ligne CSV proposée : Commune ultra,common,1 (niveau : traduction)" in stdout


@pytest.mark.regle("R-RAR-05")
def test_hostile_rarity_name_is_escaped_in_the_proposed_line(
    project: Path, tmp_path: Path
) -> None:
    model = project / "models" / "intermediate" / "int_rarity_unmapped.sql"
    model.write_text(
        "select 'A, \"B\"' as rarity, 'rarete_absente_du_seed' as motif,"
        " 1::bigint as nb_cartes, ['s']::varchar[] as set_ids,"
        " ['en']::varchar[] as langues, null::varchar as code_suggere,"
        " []::struct(rarity_code varchar, nb_cartes bigint, rarity_level integer)[]"
        " as codes_candidats, null::integer as niveau_suggere,"
        " 'aucune_regle' as regle_niveau\n"
    )
    stdout, statuses = _build(
        project,
        tmp_path,
        "--select", "int_rarity_unmapped", "assert_rarity_mapped",
        "--exclude-resource-type", "unit_test",
    )  # fmt: skip
    assert statuses[TEST_ID] == "fail"
    assert 'ligne CSV proposée : "A, ""B""",a_b,' in stdout
