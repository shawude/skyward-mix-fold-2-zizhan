"""Offline tests using only synthetic build inputs."""

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prepare_inputs as inputs


class PrepareInputsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.rom = self.root / "rom"
        self.manifest = self.root / "checksums/inputs.sha256"
        self.manifest.parent.mkdir()
        self.lines = []
        for dest, (_, src) in inputs.INPUTS.items():
            data = src.encode()
            path = self.rom / src
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            self.lines.append(f"{hashlib.sha256(data).hexdigest()}  {dest}")
        self.manifest.write_text("\n".join(self.lines), encoding="ascii")

    def prepare(self):
        return inputs.prepare(self.root, partitions=self.rom)

    def test_both_system_layouts_and_repeated_runs(self):
        self.assertEqual(self.prepare(), (len(inputs.INPUTS), len(inputs.INPUTS)))
        inner = self.rom / "system/system"
        inner.mkdir()
        (self.rom / "system/lib64").rename(inner / "lib64")
        self.assertEqual(self.prepare(), (len(inputs.INPUTS), 0))
        self.assertFalse((self.root / inputs.FONT).exists())

    def test_rejects_bad_manifests_before_writing(self):
        for bad in (self.lines[:-1], self.lines + self.lines[:1],
                    self.lines[:-1] + ["0" * 64 + "  ../outside"]):
            self.manifest.write_text("\n".join(bad), encoding="ascii")
            with self.assertRaises(ValueError):
                self.prepare()
            self.assertFalse((self.root / "resources").exists())

    def test_corrupt_input_leaves_no_partial_output(self):
        (self.rom / "system/lib64/libvintf.so").write_bytes(b"wrong build")
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertFalse((self.root / "resources").exists())

    def test_preserves_existing_files(self):
        existing = self.root / "resources/lib64/zizhan/libvintf.so"
        existing.parent.mkdir(parents=True)
        existing.write_bytes(b"local copy")
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertEqual(existing.read_bytes(), b"local copy")
        self.assertFalse((self.root / "resources/modules").exists())

    def test_rejects_redirected_output(self):
        other = self.root / "other"
        other.mkdir()
        try:
            (self.root / "resources").symlink_to(other, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertEqual(list(other.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
