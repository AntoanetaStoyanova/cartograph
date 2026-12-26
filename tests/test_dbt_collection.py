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
    SAMPLE_DIR,
)

pytestmark = pytest.mark.dbt

CONSISTENT = "assert_collection_events_consistent"
CARD_KNOWN = "assert_collection_card_known"
REVERSE = "assert_collection_reverse_has_variant"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    copy = tmp_path / "dbt"
    shutil.copytree(
        DBT_DIR, copy, ignore=shutil.ignore_patterns("target", "sample", "logs")
    )
    return copy


def _status(
    project: Path, tmp_path: Path, extra_events: str | None, test: str = CONSISTENT
) -> str:
    """Statut d'un test sur le journal d'exemple, plus des événements."""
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
            "--vars", json.dumps(
                {
                    "snapshot_dir": str(PROJECT_ROOT / SAMPLE_DIR),
                    "collection_path": str(journal),
                }
            ),
            "--select", f"+{test}",
        ],
        env={**os.environ, DUCKDB_VARIABLE: str(tmp_path / "collection.duckdb")},
        capture_output=True,
        text=True,
        check=False,
    )  # fmt: skip
    results = json.loads((project / "target" / "run_results.json").read_text())
    return {r["unique_id"]: r["status"] for r in results["results"]}[
        f"test.cartograph.{test}"
    ]


def _event(
    item: str,
    kind: str,
    recorded_at: str,
    user: str = "testeur-1",
    card: str = "hgss3-42",
    finish: str = "normal",
    day: str = "2026-11-26",
) -> str:
    return (
        f"select 'x', '{user}', '{item}', '{kind}', timestamptz '{recorded_at}',"
        f" date '{day}', '{card}', 'fr', '{finish}', null, null, 'manuel'"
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
        _event("i1", "remove", "2026-11-26 12:00:00+00", day="2026-11-15"),
    ],
    ids=[
        "second-add",
        "after-remove",
        "no-add",
        "before-add",
        "same-time",
        "two-users",
        "removed-before-acquired",
    ],
)
def test_impossible_history_fails_the_test(
    project: Path, tmp_path: Path, event: str
) -> None:
    assert _status(project, tmp_path, event) == "fail"


@pytest.mark.parametrize(
    ("test", "card", "finish", "expected"),
    [
        (CARD_KNOWN, "inconnue-1", "normal", "warn"),
        (CARD_KNOWN, "hgss3-42", "normal", "pass"),
        (REVERSE, "hgss3-87", "reverse", "warn"),
    ],
    ids=["unknown-card", "known-card", "reverse-without-variant"],
)
def test_added_item_is_checked_against_the_catalogue(
    project: Path, tmp_path: Path, test: str, card: str, finish: str, expected: str
) -> None:
    event = _event("i9", "add", "2026-11-26 12:00:00+00", card=card, finish=finish)

    assert _status(project, tmp_path, event, test) == expected
