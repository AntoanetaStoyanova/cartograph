import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from cartograph.bin.backup import main, manifest, write_manifest

NOW = datetime(2026, 12, 10, 11, 43, tzinfo=UTC)


def snapshots(folder: Path, files: dict[str, bytes]) -> Path:
    folder.mkdir(exist_ok=True)
    for name, content in files.items():
        (folder / name).write_bytes(content)
    return folder


def test_manifest_gives_sha256_of_each_parquet_only(tmp_path: Path) -> None:
    folder = snapshots(
        tmp_path,
        {"prices-2026-12-10.parquet": b"prix", "cards-2026-12-10.parquet": b"cartes"},
    )
    (folder / "notes.txt").write_text("ignoré")

    assert manifest(folder) == {
        "cards-2026-12-10.parquet": hashlib.sha256(b"cartes").hexdigest(),
        "prices-2026-12-10.parquet": hashlib.sha256(b"prix").hexdigest(),
    }


def test_modified_file_changes_its_sha(tmp_path: Path) -> None:
    folder = snapshots(tmp_path, {"prices-2026-12-10.parquet": b"prix"})
    before = manifest(folder)

    (folder / "prices-2026-12-10.parquet").write_bytes(b"autres prix")

    assert manifest(folder) != before


def test_empty_folder_gives_empty_manifest(tmp_path: Path) -> None:
    assert manifest(tmp_path) == {}


def test_order_is_stable_by_name(tmp_path: Path) -> None:
    names = ["sets-a.parquet", "cards-b.parquet", "prices-c.parquet"]
    folder = snapshots(tmp_path, dict.fromkeys(names, b"x"))

    assert list(manifest(folder)) == sorted(names)


def test_write_manifest_records_copy_time_and_files(tmp_path: Path) -> None:
    folder = snapshots(tmp_path / "snapshots", {"prices-2026-12-10.parquet": b"prix"})
    output = tmp_path / "manifest.json"

    count = write_manifest(folder, output, NOW)

    assert count == 1
    assert json.loads(output.read_text()) == {
        "generated_at": "2026-12-10T11:43:00+00:00",
        "files": manifest(folder),
    }


def test_main_writes_manifest(tmp_path: Path) -> None:
    folder = snapshots(tmp_path / "snapshots", {"prices-2026-12-10.parquet": b"prix"})
    output = tmp_path / "manifest.json"

    code = main(["manifest", "--snapshot-dir", str(folder), "--output", str(output)])

    assert code == 0
    assert json.loads(output.read_text())["files"] == manifest(folder)


def test_main_fails_without_parquet(tmp_path: Path) -> None:
    output = tmp_path / "manifest.json"

    code = main(["manifest", "--snapshot-dir", str(tmp_path), "--output", str(output)])

    assert code == 1
