"""Game-free tests of the V3 download and install checks."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import prewater_mh3uv3 as v3
import prewater_mh3uv3_em as em


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.zip = self.root / "example.zip"
        self.folder = self.root / "example"
        self.folder.mkdir()
        self.changes = {}
        with ZipFile(self.zip, "w") as z:
            for name in ["exefs/subsdk1", "romfs/demo"]:
                payload = name.encode()
                z.writestr("example/" + name, payload)
                path = self.folder / name
                path.parent.mkdir()
                path.write_bytes(payload)
                self.changes[name] = ["sample", len(payload), sha256(payload).hexdigest()]
        self.info = dict(folder="example", entries=2, changes=self.changes,
                         size=self.zip.stat().st_size, sha256=sha256(self.zip.read_bytes()).hexdigest())

    def test_catalog(self):
        self.assertEqual(v3.catalog()["folder"], "MHGU Definitive Edition-MH3uV2.5")

    def test_actor_modules(self):
        self.assertEqual(set(em.PACKAGES), {*v3.MONSTERS, "jhen_mohran", "hallowed_jhen_mohran"})
        sources = em.sources()
        index = (v3.ROOT / "notes/prewater-em.md").read_text(encoding="utf-8")
        for key, actor in em.PACKAGES.items():
            expected = v3.ROOT / "monsters/3u" / key / "module" / (actor + ".c")
            self.assertEqual(sources[actor], expected)
            self.assertIn("../" + expected.relative_to(v3.ROOT).as_posix(), index)
            self.assertIn("../module/" + expected.name,
                          (expected.parents[1] / "notes/README.md").read_text(encoding="utf-8"))
        end = 0
        rows = sorted(em.layout(), key=lambda row: row[2])
        self.assertEqual(len(rows), 57)
        for actor, _, pc, length in rows:
            self.assertIn(actor, sources)
            self.assertGreaterEqual(pc, end)
            self.assertGreater(length, 0)
            end = pc + length

    def test_monster_pages(self):
        for key, (title, _, _, _) in v3.MONSTERS.items():
            portrait = v3.ROOT / v3.paths.package_toml(key)["portrait"]
            note = v3.ROOT / "monsters/3u" / key / "notes/README.md"
            self.assertIn(f"# {title}\n", note.read_text(encoding="utf-8"))
            for name in ("README.md", "monsters/README.md", "monsters/3u/README.md",
                         "notes/prewater.md", "notes/prewater-em.md", "notes/mh3uv3.md",
                         "maps/3u/tundra/notes/README.md", note):
                page = v3.ROOT / name
                with self.subTest(monster=key, page=name):
                    text = page.read_text(encoding="utf-8")
                    images = re.findall(r'<img [^>]*src="([^"]+)"', text)
                    self.assertIn(portrait, [(page.parent / p).resolve() for p in images])
                    if page != note:
                        links = re.findall(r'\]\(([^)]+)\)', text)
                        self.assertIn(note, [(page.parent / p).resolve() for p in links if "://" not in p])

    def test_swapped_portrait(self):
        info = v3.catalog()
        with patch.object(Path, "read_bytes", return_value=(v3.ROOT / ".github/icons/Giggi.png").read_bytes()):
            with self.assertRaisesRegex(ValueError, "Wrong portrait for Gigginox"):
                v3.check_monsters(info["changes"])

    def test_distinct_quests(self):
        info = v3.catalog()
        del info["changes"]["romfs/nativeNX/loc/arc/quest/q0011163.arc"]
        with self.assertRaisesRegex(ValueError, "Missing Baleful Gigginox"):
            v3.check_monsters(info["changes"])

    def test_archive(self):
        v3.archive(self.zip, self.info)
        for key, value in (("sha256", "0" * 64), ("folder", "wrong"), ("entries", 1)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                v3.archive(self.zip, {**self.info, key: value})

    def test_install(self):
        v3.installed(self.folder, self.info)
        (self.folder / "romfs/demo").write_bytes(b"x" * len(b"romfs/demo"))
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            v3.installed(self.folder, self.info)
        with self.assertRaisesRegex(ValueError, "Missing file"):
            v3.installed(self.root, self.info)


if __name__ == "__main__":
    unittest.main()
