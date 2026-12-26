import json
from pathlib import Path

import pytest
from dagster import AssetKey, Definitions
from dagster_dbt import DbtCliResource

from cartograph.dbt_project import (
    DBT_DIR,
    MODE_VARIABLE,
    PROJECT_ROOT,
    SAMPLE_COLLECTION,
    DbtMode,
    DbtSettings,
)
from cartograph.orchestration.assets import build_definitions, manifest_path

SAMPLE = DbtSettings.for_mode(DbtMode.SAMPLE)
REAL = DbtSettings.for_mode(DbtMode.REAL)


@pytest.fixture(scope="module")
def manifest(tmp_path_factory: pytest.TempPathFactory) -> Path:
    target = tmp_path_factory.mktemp("dbt-target")
    DbtCliResource(project_dir=DBT_DIR, profiles_dir=DBT_DIR).cli(
        ["parse", "--vars", json.dumps({"snapshot_dir": str(SAMPLE.snapshot_dir)})],
        target_path=target,
    ).wait()
    return target / "manifest.json"


@pytest.fixture(scope="module")
def defs(manifest: Path) -> Definitions:
    return build_definitions(manifest, SAMPLE)


@pytest.mark.dbt
def test_graph_has_dbt_models_and_external_assets(defs: Definitions) -> None:
    keys = {
        key.to_user_string() for key in defs.resolve_asset_graph().get_all_asset_keys()
    }
    assert {"dim_card", "dim_set", "fct_price_snapshot"} <= keys
    assert {"collecte/cards", "collecte/sets", "collecte/prices"} <= keys


@pytest.mark.dbt
def test_dbt_sources_are_the_external_assets(defs: Definitions) -> None:
    graph = defs.resolve_asset_graph()
    parents = graph.get(AssetKey("stg_tcgdex__cards")).parent_keys
    assert AssetKey(["collecte", "cards"]) in parents
    assert not graph.get(AssetKey(["collecte", "cards"])).is_executable


@pytest.mark.dbt
def test_dbt_tests_are_asset_checks(defs: Definitions) -> None:
    checks = defs.resolve_asset_graph().asset_check_keys
    assert any(check.name.startswith("not_null_") for check in checks)


def test_sample_mode_settings() -> None:
    assert SAMPLE.snapshot_dir == PROJECT_ROOT / "dbt/sample/snapshots"
    assert SAMPLE.database == PROJECT_ROOT / "data/cartograph.sample.duckdb"
    assert SAMPLE.build_args() == [
        "build",
        "--vars",
        json.dumps(
            {
                "snapshot_dir": str(SAMPLE.snapshot_dir),
                "collection_path": str(SAMPLE.collection_path),
            }
        ),
        "--exclude",
        "tag:donnees_reelles",
    ]


@pytest.mark.regle("R-QUA-13")
def test_real_mode_settings_exclude_nothing() -> None:
    assert REAL.snapshot_dir == PROJECT_ROOT / "data/snapshots"
    assert REAL.database == PROJECT_ROOT / "data/cartograph.duckdb"
    assert "--exclude" not in REAL.build_args()


@pytest.mark.regle("R-PRX-28")
def test_both_modes_compute_the_sample_collection_only() -> None:
    sample = PROJECT_ROOT / "dbt/sample/collection/collection_events.parquet"

    assert REAL.collection_path == sample
    assert SAMPLE.collection_path == sample
    default = f"collection_path: {SAMPLE_COLLECTION.as_posix()}\n"
    assert default in (DBT_DIR / "dbt_project.yml").read_text(encoding="utf-8")


def test_paths_are_absolute() -> None:
    for settings in (SAMPLE, REAL):
        assert settings.snapshot_dir.is_absolute()
        assert settings.database.is_absolute()
        assert settings.collection_path.is_absolute()


@pytest.mark.parametrize(
    ("environ", "expected"),
    [({}, REAL), ({MODE_VARIABLE: "real"}, REAL), ({MODE_VARIABLE: "sample"}, SAMPLE)],
)
def test_mode_comes_from_the_environment(
    environ: dict[str, str], expected: DbtSettings
) -> None:
    assert DbtSettings.from_env(environ) == expected


def test_unknown_mode_is_refused() -> None:
    with pytest.raises(ValueError, match="CARTOGRAPH_DBT_MODE='essai' inconnu"):
        DbtSettings.from_env({MODE_VARIABLE: "essai"})


def test_manifest_missing_names_the_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("cartograph.orchestration.assets.DBT_DIR", tmp_path)
    with pytest.raises(FileNotFoundError, match="dbt parse"):
        manifest_path()


def test_module_exposes_lazy_defs_for_dagster(
    monkeypatch: pytest.MonkeyPatch, manifest: Path
) -> None:
    import cartograph.orchestration as orchestration

    monkeypatch.setattr(orchestration, "manifest_path", lambda: manifest)
    monkeypatch.setenv(MODE_VARIABLE, "sample")
    loaded = orchestration.defs()
    assert isinstance(loaded, Definitions)
    assert AssetKey("dim_card") in loaded.resolve_asset_graph().get_all_asset_keys()
