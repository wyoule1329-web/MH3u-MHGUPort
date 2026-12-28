"""Run beside port.py with Python 3.11+ using the original, user-provided project ZIP."""
import sys
import unittest
import zipfile
from pathlib import Path

from port import FIX, NX, QUESTS, index, quest, replacement, check_links, arc


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = zipfile.ZipFile(original)
        cls.files = index(cls.archive)

    @classmethod
    def tearDownClass(cls):
        cls.archive.close()

    def read(self, path):
        return self.archive.read(self.files[path])

    def test_known_mismatch(self):
        with self.assertRaisesRegex(ValueError, 'Loose/packed mismatch'):
            quest(self.read, 11158)

    def test_corrected_quests(self):
        fixed = replacement(self.read)
        before = self.read(FIX)
        self.assertEqual(len(fixed), len(before))
        self.assertEqual([i for i in range(len(fixed)) if fixed[i] != before[i]], list(range(196,202)))
        def corrected(path):
            return fixed if path == FIX else self.read(path)
        for number in QUESTS:
            with self.subTest(number=number):
                self.assertEqual(quest(corrected,number)[-2:], [9,15])

    def test_reward_reference(self):
        keys = {(kind,name.split('/')[-1]) for name, kind, _ in
                arc(self.read(NX+'loc/arc/quest/q0011158.arc'))}
        self.assertEqual(check_links(self.read(FIX),keys), ['rem_230156'])
        self.assertEqual(check_links(replacement(self.read),keys), [])

    def test_reject_other_revision(self):
        def modified(path):
            return bytes(308) if path == FIX else self.read(path)
        with self.assertRaisesRegex(ValueError,'Unexpected Jade'):
            replacement(modified)


if __name__ == '__main__':
    original = Path(sys.argv.pop(1))
    unittest.main()
