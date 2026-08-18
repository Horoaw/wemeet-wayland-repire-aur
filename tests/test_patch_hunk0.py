from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "patch_hunk0", ROOT / "patch_hunk0.py"
)
assert SPEC and SPEC.loader
PATCHER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PATCHER)


class PatchHunk0Tests(unittest.TestCase):
    def make_binary(self, directory: Path, state: str = "original") -> Path:
        size = max(
            offset + max(len(original), len(patched))
            for offset, original, patched in PATCHER.PATCHES
        )
        path = directory / "libscreen_share_module.so"
        path.write_bytes(b"\0" * size)
        with path.open("r+b") as stream:
            for offset, original, patched in PATCHER.PATCHES:
                stream.seek(offset)
                stream.write(original if state == "original" else patched)
        return path

    def test_patch_and_idempotence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            source = self.make_binary(directory)
            output = directory / "patched.so"
            self.assertEqual(PATCHER.inspect(source), "original")
            self.assertEqual(PATCHER.patch(source, output), "patched")
            self.assertEqual(PATCHER.inspect(output), "patched")
            self.assertEqual(PATCHER.patch(output, output), "already-patched")

    def test_unknown_bytes_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source = self.make_binary(Path(temporary))
            with source.open("r+b") as stream:
                stream.seek(PATCHER.PATCHES[0][0])
                stream.write(b"\xff")
            with self.assertRaises(PATCHER.PatchError):
                PATCHER.inspect(source)

    def test_partial_patch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source = self.make_binary(Path(temporary))
            offset, _original, patched = PATCHER.PATCHES[0]
            with source.open("r+b") as stream:
                stream.seek(offset)
                stream.write(patched)
            with self.assertRaises(PATCHER.PatchError):
                PATCHER.inspect(source)


if __name__ == "__main__":
    unittest.main()
