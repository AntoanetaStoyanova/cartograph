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
    PROJECT_ROOT,
    SAMPLE_COLLECTION,
)

pytestmark = pytest.mark.dbt

TEST_ID = "test.cartograph.assert_collection_events_consistent"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    copy = tmp_path / "dbt"
    shutil.copytree(
        DBT_DIR, copy, ignore=shutil.ignore_patterns("target", "sample", "logs")
    )
    return copy


def _status(project: Path, tmp_path: Path, extra_events: str | None) -> str:
    """Statut du test de cohérence sur le journal d'exemple, plus des événements."""
    journal = tmp_path / "collection_events.parquet"
    query = f"select * from '{PROJECT_ROOT / SAMPLE_COLLECTION}'"
    if extra_events is not None:
        query = f"{query} union all {extra_events}"
    with duckdb.connect() as con:
        con.execute(f"copy ({query}) to '{journal}'")
    subprocess.run(
        [
            "uv", "run", "--no-sync", "dbt", "build",
            "--project-dir", str(project), "--profiles-dir", str(project),
            "--vars", json.dumps({"collection_path": str(journal)}),
            "--select", "+assert_collection_events_consistent",
        ],
        env={**os.environ, DUCKDB_VARIABLE: str(tmp_path / "collection.duckdb")},
        capture_output=True,
        text=True,
        check=False,
    )  # fmt: skip
    results = json.loads((project / "target" / "run_results.json").read_text())
    return {r["unique_id"]: r["status"] for r in results["results"]}[TEST_ID]


def _event(item: str, kind: str, recorded_at: str, user: str = "testeur-1") -> str:
    return (
        f"select 'x', '{user}', '{item}', '{kind}', timestamptz '{recorded_at}',"
        " date '2026-11-26', 'hgss3-42', 'fr', 'normal', null, null, 'manuel'"
    )


def test_sample_journal_is_consistent(project: Path, tmp_path: Path) -> None:
    assert _status(project, tmp_path, None) == "pass"


@pytest.mark.parametrize(
    "event",
    [
        _event("i1", "add", "2026-11-26 12:00:00+00"),
        _event("i5", "correct", "2026-11-26 12:00:00+00"),
        _event("i9", "correct", "2026-11-26 12:00:00+00"),
        _event("i1", "correct", "2026-11-01 12:00:00+00"),
        _event("i1", "correct", "2026-11-16 12:01:00+00"),
        _event("i1", "correct", "2026-11-26 12:00:00+00", user="testeur-2"),
    ],
    ids=[
        "second-add",
        "after-remove",
        "no-add",
        "before-add",
        "same-time",
        "two-users",
    ],
)
def test_impossible_history_fails_the_test(
    project: Path, tmp_path: Path, event: str
) -> None:
    assert _status(project, tmp_path, event) == "fail"
