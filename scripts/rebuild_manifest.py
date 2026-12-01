#!/usr/bin/env python3
"""Rebuild registry-manifest.json with LF-normalized hashes and validate the snapshot.

Usage:
    python scripts/rebuild_manifest.py
    python scripts/rebuild_manifest.py --keep-sequence
    python scripts/rebuild_manifest.py --hash path/to/MyPlugin.macroDeckPlugin path/to/icon.png
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import validate_registry


ROOT = validate_registry.ROOT
MANIFEST_PATH = validate_registry.MANIFEST_PATH
TEXT_SUFFIXES = {".json", ".md", ".sig"}

IMAGE_CONTENT_TYPES = {
    ".avif": "image/avif",
    ".gif": "image/gif",
    ".jpeg": "image/jpeg",
    ".jpg": "image/jpeg",
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".webp": "image/webp",
}


def print_file_hashes(paths: list[str]) -> int:
    exit_code = 0
    for raw in paths:
        path = Path(raw)
        if not path.is_file():
            print(f"Error: file not found: {raw}", file=sys.stderr)
            exit_code = 1
            continue
        data = path.read_bytes()
        info: dict[str, object] = {
            "file": path.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        }
        content_type = IMAGE_CONTENT_TYPES.get(path.suffix.lower())
        if content_type is not None:
            info["contentType"] = content_type
        print(json.dumps(info, indent=2))
    return exit_code


def normalize_lf(path: Path) -> bool:
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return False
    raw = path.read_bytes()
    if b"\r\n" not in raw and b"\r" not in raw:
        return False
    normalized = raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    path.write_bytes(normalized)
    return True


def verify_index_references() -> list[str]:
    errors: list[str] = []
    index = validate_registry.load_json(ROOT / "index.json")
    if not isinstance(index, dict):
        return ["index.json must contain a JSON object"]

    checks = [
        ("plugins", "plugins"),
        ("iconPacks", "icon-packs"),
    ]
    for index_key, folder_name in checks:
        ids = index.get(index_key, [])
        if not isinstance(ids, list):
            errors.append(f"index.json '{index_key}' must be an array")
            continue
        if ids != sorted(ids):
            errors.append(f"index.json '{index_key}' should be sorted alphabetically")
        if len(ids) != len(set(ids)):
            errors.append(f"index.json '{index_key}' contains duplicate package IDs")
        for pkg_id in ids:
            pkg_manifest_path = ROOT / folder_name / pkg_id / "manifest.json"
            if not pkg_manifest_path.is_file():
                errors.append(
                    f"index.json references '{pkg_id}' but {pkg_manifest_path.relative_to(ROOT).as_posix()} does not exist"
                )
                continue
            pkg_manifest = validate_registry.load_json(pkg_manifest_path)
            if not isinstance(pkg_manifest, dict):
                errors.append(f"{pkg_manifest_path.relative_to(ROOT).as_posix()} must be a JSON object")
                continue
            if pkg_manifest.get("id") != pkg_id:
                errors.append(
                    f"{pkg_manifest_path.relative_to(ROOT).as_posix()} id '{pkg_manifest.get('id')}' does not match folder '{pkg_id}'"
                )
            latest = pkg_manifest.get("latestVersion")
            if not isinstance(latest, str) or not latest:
                errors.append(f"{pkg_manifest_path.relative_to(ROOT).as_posix()} is missing 'latestVersion'")
                continue
            release_manifest = ROOT / folder_name / pkg_id / "versions" / latest / "manifest.json"
            if not release_manifest.is_file():
                errors.append(
                    f"{pkg_id} latestVersion '{latest}' is missing {release_manifest.relative_to(ROOT).as_posix()}"
                )
    return errors


def rebuild(keep_sequence: bool) -> int:
    files = validate_registry.registry_files()

    normalized_count = 0
    json_errors: list[str] = []
    for path in files:
        if normalize_lf(path):
            normalized_count += 1
        if path.suffix.lower() == ".json":
            try:
                validate_registry.load_json(path)
            except ValueError as error:
                json_errors.append(str(error))

    json_errors.extend(verify_index_references())
    if json_errors:
        for error in json_errors:
            print(f"Error: {error}", file=sys.stderr)
        return 1

    current_sequence = 0
    if MANIFEST_PATH.is_file():
        existing = validate_registry.load_json(MANIFEST_PATH)
        if isinstance(existing, dict) and isinstance(existing.get("sequence"), int):
            current_sequence = existing["sequence"]

    next_sequence = current_sequence if (keep_sequence and current_sequence >= 1) else max(1, current_sequence + 1)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.0000000+00:00")

    entries = []
    for path in files:
        content = path.read_bytes()
        entries.append(
            {
                "path": path.relative_to(ROOT).as_posix(),
                "sha256": hashlib.sha256(content).hexdigest(),
                "size": len(content),
            }
        )

    manifest = {
        "$schema": "schemas/registry-manifest.schema.json",
        "schemaVersion": 1,
        "sequence": next_sequence,
        "generatedAt": generated_at,
        "files": entries,
    }

    output = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    MANIFEST_PATH.write_bytes(output.encode("utf-8"))

    if normalized_count:
        print(f"Normalized LF line endings on {normalized_count} file(s).")
    print(f"Wrote registry-manifest.json (sequence={next_sequence}, files={len(entries)}).")

    return validate_registry.main()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Rebuild registry-manifest.json or compute SHA-256/size for release artifacts."
    )
    parser.add_argument(
        "--keep-sequence",
        action="store_true",
        help="Keep the existing sequence number instead of incrementing it.",
    )
    parser.add_argument(
        "--hash",
        nargs="+",
        metavar="FILE",
        help="Compute SHA-256, byte size, and image contentType for one or more artifact files.",
    )
    args = parser.parse_args()

    if args.hash:
        return print_file_hashes(args.hash)
    return rebuild(keep_sequence=args.keep_sequence)


if __name__ == "__main__":
    raise SystemExit(main())
