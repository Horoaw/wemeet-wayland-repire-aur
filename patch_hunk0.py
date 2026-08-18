#!/usr/bin/env python3
"""Apply only the DBus ordering fix (Hunk 0) to Wemeet 3.26.10.401.

The patch is deliberately strict: every byte must be either entirely original or
entirely patched. Mixed or unknown binaries are rejected without modification.
"""

from __future__ import annotations

import argparse
import hashlib
import mmap
import os
import shutil
import sys
import tempfile
from pathlib import Path


PATCHES: tuple[tuple[int, bytes, bytes], ...] = (
    (0x43D2FA, bytes.fromhex("00"), bytes.fromhex("5d")),
    (0x43D331, bytes.fromhex("88f7"), bytes.fromhex("60fb")),
    (
        0x43D336,
        bytes.fromhex("83c718488b8588f7ffff48"),
        bytes.fromhex("89fe4883c618e910000000"),
    ),
    (0x43D357, bytes.fromhex("0000"), bytes.fromhex("e208")),
    (0x43DC38, bytes.fromhex("e8c305d9"), bytes.fromhex("e9ecf6ff")),
)


class PatchError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect(path: Path) -> str:
    """Return ``original`` or ``patched``; reject mixed/unknown inputs."""
    if not path.is_file():
        raise PatchError(f"file not found: {path}")

    size = path.stat().st_size
    required = max(offset + max(len(old), len(new)) for offset, old, new in PATCHES)
    if size < required:
        raise PatchError(f"file is too small ({size} bytes; need at least {required})")

    states: list[str] = []
    with path.open("rb") as stream:
        for offset, original, patched in PATCHES:
            stream.seek(offset)
            actual = stream.read(max(len(original), len(patched)))
            if actual[: len(original)] == original:
                states.append("original")
            elif actual[: len(patched)] == patched:
                states.append("patched")
            else:
                raise PatchError(
                    f"unsupported bytes at 0x{offset:x}: {actual.hex()} "
                    f"(expected {original.hex()} or {patched.hex()})"
                )

    unique = set(states)
    if len(unique) != 1:
        raise PatchError(f"partially patched binary rejected: {states}")
    return states[0]


def patch(source: Path, output: Path) -> str:
    source_state = inspect(source)

    if source_state == "patched":
        if source.resolve() != output.resolve():
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, output)
        return "already-patched"

    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=f".{output.name}.", dir=output.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "wb") as target, source.open("rb") as origin:
            shutil.copyfileobj(origin, target)
            target.flush()
            os.fsync(target.fileno())
        shutil.copymode(source, temporary)

        with temporary.open("r+b") as stream:
            with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_WRITE) as mapped:
                for offset, _original, replacement in PATCHES:
                    mapped[offset : offset + len(replacement)] = replacement
                mapped.flush()

        if inspect(temporary) != "patched":
            raise PatchError("post-patch verification failed")
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)

    return "patched"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true", help="validate only")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        state = inspect(args.source)
        if args.check:
            print(f"state={state} sha256={sha256(args.source)} file={args.source}")
            return 0
        if args.output is None:
            raise PatchError("--output is required unless --check is used")
        result = patch(args.source, args.output)
        print(f"state={result} sha256={sha256(args.output)} file={args.output}")
        return 0
    except (OSError, PatchError) as error:
        print(f"patch_hunk0: error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
