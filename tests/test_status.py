import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cartograph.bin.status import build_status, find_run_results, main

NOW = datetime(2026, 12, 9, 16, 0, tzinfo=UTC)
KEYS = {
    "generated_at",
    "last_collect_date",
    "tests_passed",
    "tests_failed",
    "failed_tests",
}


def result(unique_id: str, status: str, message: str | None = None) -> dict[str, Any]:
    return {"unique_id": unique_id, "status": status, "message": message}


def run_results(*results: dict[str, Any]) -> dict[str, Any]:
    return {"results": list(results)}


GREEN = run_results(
    result("model.cartograph.dim_card", "success"),
    result("test.cartograph.not_null_dim_card_id.abc123", "pass"),
    result("unit_test.cartograph.dim_card.test_rarity", "pass"),
)


def test_green_run_counts_tests_not_models(tmp_path: Path) -> None:
    status = build_status(GREEN, tmp_path, NOW)

    assert status["tests_passed"] == 2
    assert status["tests_failed"] == 0
    assert status["failed_tests"] == []
    assert status["generated_at"] == "2026-12-09T16:00:00+00:00"


def test_failed_test_keeps_name_and_drops_message(tmp_path: Path) -> None:
    secret = "Got 12.34 results"
    failing = run_results(
        result("test.cartograph.assert_price_fresh.f00", "fail", secret),
        result("test.cartograph.not_null_dim_card_id.abc123", "pass"),
    )

    status = build_status(failing, tmp_path, NOW)

    assert status["tests_failed"] == 1
    assert status["failed_tests"] == ["assert_price_fresh"]
    assert "12.34" not in json.dumps(status)


def test_unit_test_failure_keeps_model_and_test_name(tmp_path: Path) -> None:
    failing = run_results(result("unit_test.cartograph.dim_card.test_rarity", "fail"))

    assert build_status(failing, tmp_path, NOW)["failed_tests"] == [
        "dim_card.test_rarity"
    ]


def test_model_error_counts_as_failure(tmp_path: Path) -> None:
    broken = run_results(result("model.cartograph.dim_card", "error", "prix 9.99"))

    status = build_status(broken, tmp_path, NOW)

    assert status["failed_tests"] == ["dim_card"]
    assert status["tests_failed"] == 1


def test_skipped_tests_are_neither_passed_nor_failed(tmp_path: Path) -> None:
    skipped = run_results(result("test.cartograph.not_null_x.abc", "skipped"))

    status = build_status(skipped, tmp_path, NOW)

    assert (status["tests_passed"], status["tests_failed"]) == (0, 0)


def test_unsafe_node_name_is_replaced_by_its_kind(tmp_path: Path) -> None:
    odd = run_results(result("test.cartograph.prix 9.99 € trop haut.abc", "fail"))

    assert build_status(odd, tmp_path, NOW)["failed_tests"] == ["test"]


def test_missing_run_results_is_a_failed_build(tmp_path: Path) -> None:
    status = build_status(None, tmp_path, NOW)

    assert status["failed_tests"] == ["dbt_build"]
    assert status["tests_failed"] == 1


def test_keys_are_a_fixed_allowlist(tmp_path: Path) -> None:
    assert set(build_status(GREEN, tmp_path, NOW)) == KEYS


def test_last_collect_date_is_the_latest_price_parquet(tmp_path: Path) -> None:
    for name in (
        "prices-2026-12-07.parquet",
        "prices-2026-12-08.parquet",
        "cards-2026-12-09.parquet",
        "prices-bad.parquet",
    ):
        (tmp_path / name).touch()

    assert build_status(GREEN, tmp_path, NOW)["last_collect_date"] == "2026-12-08"


def test_folder_without_price_parquet_gives_no_date(tmp_path: Path) -> None:
    (tmp_path / "cards-2026-12-09.parquet").touch()

    assert build_status(GREEN, tmp_path, NOW)["last_collect_date"] is None


def test_find_run_results_takes_the_most_recent(tmp_path: Path) -> None:
    old, new = (tmp_path / d / "run_results.json" for d in ("run_a", "run_b"))
    for index, path in enumerate((old, new)):
        path.parent.mkdir()
        path.write_text("{}")
        os.utime(path, (1_000 + index, 1_000 + index))

    assert find_run_results(tmp_path) == new
    assert find_run_results(tmp_path / "absent") is None


def test_main_writes_the_status_file(tmp_path: Path) -> None:
    target = tmp_path / "target" / "run_x"
    target.mkdir(parents=True)
    (target / "run_results.json").write_text(json.dumps(GREEN))
    output = tmp_path / "status.json"

    code = main(
        [
            "--target-dir",
            str(tmp_path / "target"),
            "--snapshot-dir",
            str(tmp_path),
            "--output",
            str(output),
        ]
    )

    assert code == 0
    assert set(json.loads(output.read_text())) == KEYS


def test_main_without_run_results_still_writes_a_red_status(tmp_path: Path) -> None:
    output = tmp_path / "status.json"

    main(
        [
            "--target-dir",
            str(tmp_path),
            "--snapshot-dir",
            str(tmp_path),
            "--output",
            str(output),
        ]
    )

    assert json.loads(output.read_text())["failed_tests"] == ["dbt_build"]
