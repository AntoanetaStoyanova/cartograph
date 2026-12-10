import hashlib
import json
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from cartograph.bin.backup import (
    default_remote,
    main,
    manifest,
    restore,
    verify,
    write_manifest,
)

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


def backed_up(tmp_path: Path, files: dict[str, bytes]) -> tuple[Path, Path]:
    folder = snapshots(tmp_path / "snapshots", files)
    manifest_path = tmp_path / "manifest.json"
    write_manifest(folder, manifest_path, NOW)
    return folder, manifest_path


FILES = {"cards-a.parquet": b"cartes", "prices-b.parquet": b"prix"}


def test_verify_conforming_folder(tmp_path: Path) -> None:
    folder, manifest_path = backed_up(tmp_path, FILES)

    assert verify(folder, manifest_path) == []


def test_verify_reports_missing_altered_and_extra(tmp_path: Path) -> None:
    folder, manifest_path = backed_up(tmp_path, FILES)
    (folder / "cards-a.parquet").unlink()
    (folder / "prices-b.parquet").write_bytes(b"autres prix")
    (folder / "sets-c.parquet").write_bytes(b"sets")

    assert verify(folder, manifest_path) == [
        "manquant : cards-a.parquet",
        "altéré : prices-b.parquet",
        "en trop : sets-c.parquet",
    ]


def fake_rclone(
    monkeypatch: pytest.MonkeyPatch, source: Path | None, error: Exception | None = None
) -> list[list[str]]:
    calls: list[list[str]] = []

    def run(args: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append(args)
        if error:
            raise error
        assert source is not None
        shutil.copytree(source, args[-1], dirs_exist_ok=True)
        return subprocess.CompletedProcess(args, 0, stdout="")

    monkeypatch.setattr(subprocess, "run", run)
    return calls


def bucket(tmp_path: Path) -> Path:
    folder, manifest_path = backed_up(tmp_path, FILES)
    shutil.move(manifest_path, folder / "manifest.json")
    return folder


def test_restore_copies_with_checksum_then_verifies(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    calls = fake_rclone(monkeypatch, bucket(tmp_path))
    dest = tmp_path / "restored"

    assert restore("b2:bucket/snapshots", dest) == []
    assert calls == [["rclone", "copy", "--checksum", "b2:bucket/snapshots", str(dest)]]


def test_restore_reports_gap_of_altered_copy(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    source = bucket(tmp_path)
    (source / "prices-b.parquet").write_bytes(b"corrompu")
    fake_rclone(monkeypatch, source)

    assert restore("b2:bucket/snapshots", tmp_path / "restored") == [
        "altéré : prices-b.parquet"
    ]


def test_restore_fails_clearly_when_rclone_fails(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    error = subprocess.CalledProcessError(1, [], stderr="401 unauthorized\n")
    fake_rclone(monkeypatch, None, error)

    with pytest.raises(RuntimeError, match="rclone copy b2:x : 401 unauthorized"):
        restore("b2:x", tmp_path)


def test_restore_fails_clearly_without_rclone(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_rclone(monkeypatch, None, FileNotFoundError("rclone"))

    with pytest.raises(RuntimeError, match="rclone introuvable"):
        restore("b2:x", tmp_path)


def test_restore_fails_without_manifest(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_rclone(monkeypatch, snapshots(tmp_path / "bucket", FILES))

    with pytest.raises(RuntimeError, match="n'a pas de manifest.json"):
        restore("b2:x", tmp_path / "restored")


def test_main_restore_exit_codes(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    source = bucket(tmp_path)
    fake_rclone(monkeypatch, source)
    assert main(["restore", str(tmp_path / "ok"), "--remote", "b2:x"]) == 0

    (source / "prices-b.parquet").write_bytes(b"corrompu")
    assert main(["restore", str(tmp_path / "ko"), "--remote", "b2:x"]) == 1

    fake_rclone(monkeypatch, None, FileNotFoundError("rclone"))
    assert main(["restore", str(tmp_path / "absent"), "--remote", "b2:x"]) == 1


def test_default_remote_reads_bucket_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("B2_BUCKET", "mon-bucket")

    assert default_remote() == "b2:mon-bucket/snapshots"


def test_main_restore_fails_without_bucket(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.delenv("B2_BUCKET", raising=False)
    calls = fake_rclone(monkeypatch, None)

    assert main(["restore", str(tmp_path)]) == 1
    assert calls == []
