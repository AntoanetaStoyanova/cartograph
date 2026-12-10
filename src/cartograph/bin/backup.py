"""
Copie des snapshots Parquet hors de GitHub, vers Backblaze B2 (D16).

Le manifeste donne l'heure de la copie et le SHA-256 de chaque Parquet : copié
avec eux, il permet de vérifier qu'une restauration rend exactement les mêmes
fichiers. Il ne contient que des noms de fichiers et des empreintes, aucun prix.

Lancé par ``backup.yml`` (``python -m cartograph.bin.backup manifest``) après
``python -m cartograph.bin.rebuild`` ; la copie elle-même est faite par ``rclone``.
``restore`` télécharge le bucket ``B2_BUCKET`` (lu dans ``.env``, jamais écrit dans
le code) avec ``rclone`` (remote ``b2`` configuré par ``rclone config`` ou les
variables ``RCLONE_CONFIG_B2_*``) puis vérifie le dossier.
"""

import argparse
import json
import logging
import os
import subprocess
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from cartograph.bin.rebuild import file_sha256
from cartograph.config import DATA_DIR, LOG_DIR
from cartograph.log import setup_logging

MANIFEST = "manifest.json"

# Nom fixe : lancé par `-m`, `__name__` vaut `__main__`, hors du logger `cartograph`.
logger = logging.getLogger("cartograph.bin.backup")


def manifest(snapshot_dir: Path) -> dict[str, str]:
    """
    Empreinte de chaque Parquet du dossier.

    Parameters
    ----------
    snapshot_dir : Path
        Dossier des snapshots.

    Returns
    -------
    dict[str, str]
        Nom du fichier vers son SHA-256 en hexadécimal, trié par nom ;
        vide si le dossier n'a aucun Parquet.
    """
    return {
        path.name: sha
        for path in sorted(snapshot_dir.glob("*.parquet"))
        if (sha := file_sha256(path))
    }


def write_manifest(snapshot_dir: Path, path: Path, now: datetime) -> int:
    """
    Écrit le manifeste du dossier en JSON.

    Parameters
    ----------
    snapshot_dir : Path
        Dossier des snapshots.
    path : Path
        Fichier écrit, remplacé s'il existe ; clés ``generated_at`` (heure UTC
        de la copie) et ``files`` (sortie de :func:`manifest`).
    now : datetime
        Heure de génération.

    Returns
    -------
    int
        Nombre de fichiers du manifeste.
    """
    entries = manifest(snapshot_dir)
    content = {
        "generated_at": now.astimezone(UTC).isoformat(timespec="seconds"),
        "files": entries,
    }
    path.write_text(json.dumps(content, indent=2) + "\n")
    return len(entries)


def verify(snapshot_dir: Path, manifest_path: Path) -> list[str]:
    """
    Compare les Parquet d'un dossier à un manifeste.

    Parameters
    ----------
    snapshot_dir : Path
        Dossier à vérifier.
    manifest_path : Path
        Manifeste écrit par :func:`write_manifest`.

    Returns
    -------
    list[str]
        Écarts triés par fichier (``manquant``, ``altéré``, ``en trop``) ;
        vide si le dossier est conforme.
    """
    expected: dict[str, str] = json.loads(manifest_path.read_text())["files"]
    actual = manifest(snapshot_dir)
    gaps = {
        name: "manquant" if name not in actual else "altéré"
        for name, sha in expected.items()
        if actual.get(name) != sha
    }
    gaps |= dict.fromkeys(actual.keys() - expected.keys(), "en trop")
    return [f"{gaps[name]} : {name}" for name in sorted(gaps)]


def default_remote() -> str:
    """
    Chemin ``rclone`` de la copie, d'après ``B2_BUCKET``.

    Returns
    -------
    str
        ``b2:<bucket>/snapshots``.

    Raises
    ------
    RuntimeError
        Si ``B2_BUCKET`` est absente ou vide.
    """
    bucket = os.environ.get("B2_BUCKET")
    if not bucket:
        raise RuntimeError("Variable B2_BUCKET absente : la définir dans .env")
    return f"b2:{bucket}/snapshots"


def restore(remote: str, snapshot_dir: Path) -> list[str]:
    """
    Télécharge la copie B2 dans un dossier et la vérifie.

    Parameters
    ----------
    remote : str
        Chemin ``rclone`` de la copie (``b2:<bucket>/snapshots``).
    snapshot_dir : Path
        Dossier de destination, créé s'il manque.

    Returns
    -------
    list[str]
        Écarts donnés par :func:`verify` ; vide si la restauration est conforme.

    Raises
    ------
    RuntimeError
        Si ``rclone`` est absent ou échoue, ou si la copie n'a pas de manifeste.
    """
    try:
        subprocess.run(
            ["rclone", "copy", "--checksum", remote, str(snapshot_dir)],
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("rclone introuvable : l'installer d'abord") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"rclone copy {remote} : {exc.stderr.strip()}") from exc
    manifest_path = snapshot_dir / MANIFEST
    if not manifest_path.is_file():
        raise RuntimeError(f"{remote} n'a pas de {MANIFEST}")
    return verify(snapshot_dir, manifest_path)


def main(argv: Sequence[str] | None = None) -> int:
    """
    Lance une sous-commande de copie depuis la ligne de commande.

    Parameters
    ----------
    argv : Sequence[str] | None, optional
        Arguments, par défaut ceux de la ligne de commande.

    Returns
    -------
    int
        0 si la commande a abouti ; 1 si ``manifest`` ne trouve aucun Parquet,
        ou si ``restore`` échoue ou trouve un écart.
    """
    parser = argparse.ArgumentParser(
        prog="python -m cartograph.bin.backup",
        description="Copie des snapshots Parquet vers B2 et restauration.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    manifest_cmd = commands.add_parser("manifest", help="écrit le manifeste SHA-256")
    manifest_cmd.add_argument(
        "--snapshot-dir", type=Path, default=DATA_DIR / "snapshots"
    )
    manifest_cmd.add_argument("--output", type=Path, default=Path(MANIFEST))
    restore_cmd = commands.add_parser("restore", help="télécharge et vérifie la copie")
    restore_cmd.add_argument("snapshot_dir", type=Path, help="dossier de destination")
    restore_cmd.add_argument("--remote", help="par défaut b2:$B2_BUCKET/snapshots")
    args = parser.parse_args(argv)
    setup_logging("cartograph", log_dir=LOG_DIR)
    if args.command == "manifest":
        return _manifest(args.snapshot_dir, args.output)
    return _restore(args.remote, args.snapshot_dir)


def _manifest(snapshot_dir: Path, output: Path) -> int:
    """Écrit le manifeste ; 1 si le dossier n'a aucun Parquet."""
    count = write_manifest(snapshot_dir, output, datetime.now(UTC))
    if not count:
        logger.error("Aucun Parquet dans %s : copie annulée", snapshot_dir)
        return 1
    logger.info("Manifeste écrit : %s fichiers", count)
    return 0


def _restore(remote: str | None, snapshot_dir: Path) -> int:
    """Restaure et journalise chaque écart ; 1 en cas d'échec ou d'écart."""
    try:
        gaps = restore(remote or default_remote(), snapshot_dir)
    except RuntimeError as exc:
        logger.error("%s", exc)
        return 1
    for gap in gaps:
        logger.error("Restauration : %s", gap)
    if gaps:
        return 1
    logger.info("Restauration conforme au manifeste dans %s", snapshot_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
