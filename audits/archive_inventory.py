#!/usr/bin/env python3
"""Inspect ZIP/TAR archive members without extracting or executing anything."""
from __future__ import annotations

import argparse
import tarfile
import zipfile
from pathlib import Path


def unsafe_member(name: str) -> bool:
    path = Path(name)
    return path.is_absolute() or ".." in path.parts or (len(name) >= 2 and name[1] == ":")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--max-members", type=int, default=500)
    args = parser.parse_args()
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        parser.error(f"not a file: {source}")
    members: list[tuple[str, int, bool]] = []
    try:
        if zipfile.is_zipfile(source):
            with zipfile.ZipFile(source) as archive:
                members = [(info.filename, info.file_size, unsafe_member(info.filename)) for info in archive.infolist()]
        elif tarfile.is_tarfile(source):
            with tarfile.open(source, mode="r:*") as archive:
                members = [(info.name, info.size, unsafe_member(info.name)) for info in archive.getmembers()]
        else:
            parser.error("file is not a supported ZIP or TAR archive")
    except (OSError, EOFError, tarfile.TarError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(f"{source}: {len(members):,} member(s)")
    unsafe_count = 0
    for name, size, unsafe in members[: max(1, args.max_members)]:
        flag = "  [UNSAFE PATH]" if unsafe else ""
        unsafe_count += unsafe
        print(f"{size:>12,}  {name}{flag}")
    unsafe_count += sum(unsafe for _, _, unsafe in members[max(1, args.max_members):])
    if len(members) > args.max_members:
        print(f"... {len(members) - args.max_members} additional member(s) omitted")
    print(f"\nPath traversal-style members: {unsafe_count}. No files were extracted.")
    return 1 if unsafe_count else 0


if __name__ == "__main__":
    raise SystemExit(main())
