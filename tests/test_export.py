import json
from pathlib import Path

import duckdb
import pytest

from cartograph.bin.export import COLUMNS, main

WEEK_1 = ("c1", "fr", "base", "2026-11-02", 1.00)
WEEK_2 = ("c1", "fr", "base", "2026-11-09", 1.10)


def write_model(
    database: Path,
    rows: list[tuple[str, str, str, str, float]],
    extra_column: str = "",
) -> None:
    values = ", ".join(
        f"('{card}', '{lang}', '{finish}', date '{week}',"
        f" {value}::decimal(12, 2), 0.91::decimal(12, 2), 1.22::decimal(12, 2),"
        f" null::decimal(6, 1), false{', 1.0' if extra_column else ''})"
        for card, lang, finish, week, value in rows
    )
    names = ", ".join((*COLUMNS, extra_column) if extra_column else COLUMNS)
    with duckdb.connect(database) as connection:
        connection.execute(
            "create or replace table mart_public_card_values as"
            f" select * from (values {values}) as t ({names})"
        )


def write_results(target: Path, status: str) -> None:
    target.mkdir(exist_ok=True)
    result = {"unique_id": "test.cartograph.not_null_x.abc", "status": status}
    (target / "run_results.json").write_text(json.dumps({"results": [result]}))


def export(tmp_path: Path, *extra: str) -> int:
    return main(
        [
            "--database", str(tmp_path / "base.duckdb"),
            "--target-dir", str(tmp_path / "target"),
            "--output", str(tmp_path / "public.parquet"),
            *extra,
        ]
    )  # fmt: skip


def read(tmp_path: Path) -> list[tuple[str, str, float]]:
    rows = duckdb.execute(
        "select card_id, week_start::varchar, value_band::double"
        " from read_parquet(?) order by all",
        [str(tmp_path / "public.parquet")],
    ).fetchall()
    return [(card, week, value) for card, week, value in rows]


@pytest.fixture
def green(tmp_path: Path) -> Path:
    write_model(tmp_path / "base.duckdb", [WEEK_1])
    write_results(tmp_path / "target", "pass")
    return tmp_path


def test_export_writes_exactly_the_whitelisted_columns(green: Path) -> None:
    assert export(green) == 0

    described = duckdb.execute(
        "describe select * from read_parquet(?)", [str(green / "public.parquet")]
    ).fetchall()
    assert tuple(row[0] for row in described) == COLUMNS
    assert read(green) == [("c1", "2026-11-02", 1.00)]


@pytest.mark.regle("R-PRX-22")
def test_published_week_is_kept_unchanged(green: Path) -> None:
    export(green)
    write_model(green / "base.duckdb", [(*WEEK_1[:4], 2.00), WEEK_2])

    assert export(green, "--published", str(green / "public.parquet")) == 0

    assert read(green) == [("c1", "2026-11-02", 1.00), ("c1", "2026-11-09", 1.10)]


@pytest.mark.regle("R-PRX-22")
def test_published_row_survives_its_card_leaving_the_model(green: Path) -> None:
    export(green)
    write_model(green / "base.duckdb", [("c2", "fr", "base", "2026-11-09", 1.10)])

    export(green, "--published", str(green / "public.parquet"))

    assert read(green) == [("c1", "2026-11-02", 1.00), ("c2", "2026-11-09", 1.10)]


@pytest.mark.regle("R-PRX-23")
@pytest.mark.parametrize("status", ["fail", "error", "skipped"])
def test_export_refuses_without_green_tests(green: Path, status: str) -> None:
    write_results(green / "target", status)

    assert export(green) == 1
    assert not (green / "public.parquet").exists()


@pytest.mark.regle("R-PRX-23")
def test_export_refuses_without_run_results(green: Path) -> None:
    (green / "target" / "run_results.json").unlink()

    assert export(green) == 1
    assert not (green / "public.parquet").exists()


def test_missing_published_file_is_refused(green: Path) -> None:
    assert export(green, "--published", str(green / "absent.parquet")) == 1
    assert not (green / "public.parquet").exists()


@pytest.mark.regle("R-PRX-20")
def test_model_with_another_column_is_refused(green: Path) -> None:
    write_model(green / "base.duckdb", [WEEK_1], extra_column="trend_price")

    assert export(green) == 1
    assert not (green / "public.parquet").exists()


@pytest.mark.regle("R-PRX-20")
def test_published_file_with_another_column_is_refused(green: Path) -> None:
    published = green / "old.parquet"
    duckdb.execute(f"copy (select 1.0 as trend_price) to '{published}'")

    assert export(green, "--published", str(published)) == 1
    assert not (green / "public.parquet").exists()


def test_failed_write_leaves_the_previous_file(
    green: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    export(green)
    before = (green / "public.parquet").read_bytes()

    def broken(source: Path, target: Path) -> None:
        raise OSError("disque plein")

    monkeypatch.setattr("cartograph.bin.export.os.replace", broken)

    assert export(green) == 1
    assert (green / "public.parquet").read_bytes() == before
    assert not list(green.glob("*.tmp"))
