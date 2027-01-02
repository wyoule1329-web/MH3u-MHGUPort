"""Small Baggi build checks with synthetic records and no private game data."""
import struct
import unittest

import arcpack
from prewater_baggi import archive, replace_rows, update_spawns


class TestBaggi(unittest.TestCase):
    def setUp(self):
        # Two actors sharing area 6. Only the second row is Baggi.
        self.data = bytearray(64 + 10 + 72)
        struct.pack_into('<I', self.data, 8 + 5 * 4, 64)
        struct.pack_into('<H', self.data, 72, 2)
        struct.pack_into('<HB', self.data, 74, 0x100d, 2)
        struct.pack_into('<HB', self.data, 110, 0x1022, 2)
        self.masks = [0] * 10
        self.masks[6] = 2

    def test_only_host_changes(self):
        new, n = update_spawns(self.data, 0x1022, 3, self.masks)
        self.assertEqual(n, 1)
        self.assertEqual(new, self.data[:112] + b'\x03' + self.data[113:])

    def test_reject_wrong_host_or_slot(self):
        with self.assertRaises(ValueError):
            update_spawns(self.data, 0x1d22, 3, self.masks)
        self.masks[6] = 1
        with self.assertRaises(ValueError):
            update_spawns(self.data, 0x1022, 3, self.masks)

    def test_reject_truncated_group(self):
        with self.assertRaises(ValueError):
            update_spawns(self.data[:-1], 0x1022, 3, self.masks)

    def test_repack_changed_streams(self):
        rows = [('example', 1, b'abc'), ('example', 2, b'unchanged'), ('metadata', 3, b'xyz')]
        original = arcpack.build(rows)
        with self.assertRaises(ValueError):
            replace_rows(original, rows.copy(), {0: (('example', 2), b'wrong type')})
        updates = {0: (('example', 1), bytes(range(200))), 2: (('metadata', 3), b'new')}
        result = replace_rows(original, rows.copy(), updates)
        self.assertEqual(archive(result), [('example', 1, bytes(range(200))), rows[1], ('metadata', 3, b'new')])


if __name__ == '__main__':
    unittest.main()
