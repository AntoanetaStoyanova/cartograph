"""
Copie des snapshots Parquet hors de GitHub, vers Backblaze B2 (D16).

Le manifeste donne l'heure de la copie et le SHA-256 de chaque Parquet : copié
avec eux, il permet de vérifier qu'une restauration rend exactement les mêmes
fichiers. Il ne contient que des noms de fichiers et des empreintes, aucun prix.

Lancé par ``backup.yml`` (``python -m cartograph.bin.backup manifest``) après
``python -m cartograph.bin.rebuild`` ; la copie elle-même est faite par ``rclone``.
"""

import argparse
import json
import logging
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from cartograph.bin.rebuild import file_sha256
from cartograph.config import DATA_DIR, LOG_DIR
from cartograph.log import setup_logging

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
        0 si la commande a abouti, 1 si le dossier n'a aucun Parquet.
    """
    parser = argparse.ArgumentParser(
        prog="python -m cartograph.bin.backup",
        description="Prépare la copie des snapshots Parquet vers B2.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    manifest_cmd = commands.add_parser("manifest", help="écrit le manifeste SHA-256")
    manifest_cmd.add_argument(
        "--snapshot-dir", type=Path, default=DATA_DIR / "snapshots"
    )
    manifest_cmd.add_argument("--output", type=Path, default=Path("manifest.json"))
    args = parser.parse_args(argv)
    setup_logging("cartograph", log_dir=LOG_DIR)
    count = write_manifest(args.snapshot_dir, args.output, datetime.now(UTC))
    if not count:
        logger.error("Aucun Parquet dans %s : copie annulée", args.snapshot_dir)
        return 1
    logger.info("Manifeste écrit : %s fichiers", count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
