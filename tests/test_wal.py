import os
import tempfile
import unittest
from pathlib import Path

from pydb.errors import WalCorruptionError
from pydb.storage.wal import WriteAheadLog


class WriteAheadLogTests(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            wal = WriteAheadLog(Path(tmp) / "wal.log")
            wal.append(b"first")
            wal.append(b"second")
            self.assertEqual(wal.replay(), [b"first", b"second"])

    def test_truncated_tail_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wal.log"
            wal = WriteAheadLog(path)
            wal.append(b"first")
            wal.append(b"second")
            os.truncate(path, path.stat().st_size - 3)
            self.assertEqual(wal.replay(), [b"first"])

    def test_bad_checksum_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wal.log"
            wal = WriteAheadLog(path)
            wal.append(b"payload")
            with path.open("r+b") as handle:
                handle.seek(8)
                original = handle.read(1)
                handle.seek(8)
                handle.write(bytes([original[0] ^ 0xFF]))
            with self.assertRaises(WalCorruptionError):
                wal.replay()
