"""Standard-library checks for the public source tree, with no game inputs."""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path

import r22


class CatalogTests(unittest.TestCase):
    def test_catalog_and_both_targets(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            data = r22.catalog()
        self.assertIn("Rathian", output.getvalue())
        self.assertIn("Nargacuga", output.getvalue())
        for quest, expected in [(11165, [751, 10461]), (11166, [752, 10462])]:
            self.assertEqual(
                [q["id"] for q in data["quests"] if q["base"] == quest], expected
            )

    def test_shared_tables(self):
        data = json.loads(r22.MANIFEST.read_text())
        ids = r22.load_toml(r22.ROOT / "allocations.toml")["prewater_r22"]
        for key in ("ui_icon", "record", "name_entry", "notes_entry", "roster"):
            self.assertEqual(len({ids[b][key] for b in r22.BIRDS}), 2)
        self.assertEqual(sum(not v["replace"] for v in data["files"].values()), 560)
        self.assertEqual(
            {x["counterpart"] for x in data["gear"]["armor"][:4]}, {"Kut-Ku S"}
        )

    def test_stage_order(self):
        self.assertEqual(len(set(r22.STAGES)), len(r22.STAGES))
        self.assertEqual(r22.STAGES[-3:], ("highrank", "board_r21", "armor_r22"))
        self.assertLess(r22.STAGES.index("revision10"), r22.STAGES.index("crimson"))
        self.assertLess(r22.STAGES.index("crimson"), r22.STAGES.index("revision12"))


class VerificationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "example.zip"
        self.data = {
            "files": {"test": {"size": 2, "sha256": hashlib.sha256(b"OK").hexdigest()}}
        }
        self.write(("test", b"OK"))

    def write(self, *entries):
        with warnings.catch_warnings(), zipfile.ZipFile(self.path, "w") as z:
            warnings.filterwarnings("ignore", "Duplicate name")
            for entry in entries:
                z.writestr(*entry)
        self.data["sha256"] = hashlib.sha256(self.path.read_bytes()).hexdigest()

    def test_valid_archive(self):
        with contextlib.redirect_stdout(io.StringIO()):
            r22.verify(self.path, self.data)

    def test_wrong_archive(self):
        self.path.write_bytes(b"other revision")
        with self.assertRaisesRegex(ValueError, "Wrong complete ZIP"):
            r22.verify(self.path, self.data)

    def test_wrong_member(self):
        self.write(("test", b"NO"))
        with self.assertRaisesRegex(ValueError, "Digest mismatch"):
            r22.verify(self.path, self.data)

    def test_wrong_length(self):
        self.write(("test", b"OK!"))
        with self.assertRaisesRegex(ValueError, "Size mismatch"):
            r22.verify(self.path, self.data)

    def test_duplicate_or_missing_member(self):
        for names in (("test", "test"), ("test", "extra"), ("other",), ()):
            self.write(*[(name, b"OK") for name in names])
            with (
                self.subTest(names=names),
                self.assertRaisesRegex(ValueError, "Duplicate, missing"),
            ):
                r22.verify(self.path, self.data)


if __name__ == "__main__":
    unittest.main()
