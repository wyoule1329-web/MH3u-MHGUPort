"""Game-free regression tests for the Jhen overlay and legacy package boundaries."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from struct import unpack
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import prewater_jhen as jhen


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.base, cls.manifest, cls.owners = jhen.catalog()

    def test_ownership(self):
        new = {n: v for n, v in self.owners.items() if n not in self.base}
        self.assertEqual(Counter(new.values()), {
            "jhen_mohran": 38, "hallowed_jhen_mohran": 33, "great_desert_night": 4})
        for name in set(self.base) & set(self.owners):
            self.assertEqual(self.owners[name], self.base[name][0])
            self.assertNotIn("/quest/", name)
        self.assertTrue(set(self.owners).isdisjoint(
            n for n, data in self.base.items() if data[0] == "ashen_lao_shan_lung"))
        self.assertEqual(len(self.base), 5513)

    def test_profile_scope(self):
        for key in self.owners.values():
            if key in jhen.MONSTERS or key == jhen.NIGHT:
                self.assertEqual(jhen.paths.package_toml(key)["overlay"], "jhen")
        self.assertNotIn(jhen.NIGHT, jhen.paths.maps())
        self.assertFalse(set(jhen.MONSTERS) & set(jhen.paths._names("monsters")))

    def test_portraits(self):
        for size, checksum in jhen.updates.PAGES.items():
            path = f"romfs/nativeNX/mhgu_de/micon_{size}.tex"
            self.assertEqual(self.manifest[path]["after"], checksum)
        self.assertEqual(set(jhen.updates.V5_DELTA), {
            "exefs/subsdk1", "romfs/nativeNX/arc/enemy/em092_13.arc",
            "romfs/nativeNX/arc/enemy/ems049_00.arc"})

    def test_gallery_and_stage(self):
        home = (jhen.ROOT / "README.md").read_text(encoding="utf-8")
        for owner, (filename, _) in jhen.ART.items():
            path = ".github/icons/" + filename
            if owner == jhen.NIGHT:
                self.assertFalse((jhen.ROOT / path).exists())
                path = "maps/3u/great_desert_night/notes/" + filename
                self.assertEqual(jhen.paths.package_toml(owner)["preview"], path)
                for doc in ("README.md", "notes/prewater-jhen.md", "notes/prewater.md",
                            "maps/3u/README.md", "maps/3u/great_desert_night/README.md"):
                    page = jhen.ROOT / doc
                    relative = (jhen.ROOT / path).resolve()
                    matches = [item.split('"')[0] for item in page.read_text(encoding="utf-8").split('src="')[1:]
                               if item.split('"')[0].endswith(filename)]
                    self.assertEqual([(page.parent / ref).resolve() for ref in matches], [relative], doc)
            self.assertIn(path, home)
            header = (jhen.ROOT / path).read_bytes()[:24]
            self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
            size = 512 if owner == jhen.NIGHT else 144
            self.assertEqual(unpack(">II", header[16:24]), (size, size))
        for image in ("ship.png", "showdown.png"):
            self.assertTrue((jhen.NIGHT_DIR / "notes" / image).is_file())
        self.assertEqual({n for n, owner in self.owners.items() if owner == jhen.NIGHT},
                         {jhen.NIGHT_PATH + arc for arc in jhen.NIGHT_FILES})
        self.assertTrue(all(jhen.NIGHT_PATH.replace("m43d", "m33d") + arc.replace("m43d", "m33d")
                            in self.base for arc in jhen.NIGHT_FILES))
        compile(jhen.NIGHT_SOURCE.read_bytes(), str(jhen.NIGHT_SOURCE), "exec")

    def test_restore_night_archives(self):
        with TemporaryDirectory() as tmp:
            patch = Path(tmp).resolve() / "Patch"
            package = patch.parent / "map"
            stage = package / jhen.NIGHT_PATH
            (patch / jhen.NIGHT_PATH).mkdir(parents=True)
            manifest = {}
            for arc in jhen.NIGHT_FILES:
                name = jhen.NIGHT_PATH + arc
                (patch / name).write_bytes(arc.encode())
                manifest[name] = {"after": sha256(arc.encode()).hexdigest()}
            jhen.export_map(patch, manifest, package)
            self.assertEqual({p.name for p in stage.iterdir()}, set(jhen.NIGHT_FILES))
            (stage / "a01.arc").unlink()
            jhen.export_map(patch, manifest, package)
            self.assertEqual((stage / "a01.arc").read_bytes(), b"a01.arc")
            (stage / "a02.arc").write_bytes(b"local edit")
            with self.assertRaisesRegex(ValueError, "Preserving modified"):
                jhen.export_map(patch, manifest, package)
            self.assertEqual((stage / "a02.arc").read_bytes(), b"local edit")
            (patch / jhen.NIGHT_PATH / "a00.arc").write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "Missing or changed"):
                jhen.export_map(patch, manifest, package)

    def test_restore_is_data_only(self):
        # Use synthetic members, with an untrusted script outside the Patch folder.
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            output = root / "Patch"
            archive = root / "example.zip"
            manifest = {"romfs/sample": {"after": sha256(b"sample").hexdigest()}}
            with ZipFile(archive, "w") as z:
                z.writestr("Patch/romfs/sample", b"sample")
                z.writestr("apply_to_copy.py", "raise RuntimeError()")
            jhen.restore(archive, output, manifest)
            jhen.verify(output, manifest)
            self.assertFalse((root / "apply_to_copy.py").exists())
            (output / "romfs/sample").write_bytes(b"edited")
            with self.assertRaises(ValueError):
                jhen.verify(output, manifest)
            with ZipFile(archive, "a") as z:
                z.writestr("Patch/extra", b"no")
            with self.assertRaises(ValueError):
                jhen.restore(archive, root / "refused", manifest)
            self.assertFalse((root / "refused").exists())


if __name__ == "__main__":
    unittest.main()
