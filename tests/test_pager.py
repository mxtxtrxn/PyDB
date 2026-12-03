import tempfile
import unittest
from pathlib import Path

from pydb.errors import CorruptPageError, PageTooLargeError
from pydb.storage.pager import Pager


class PagerTests(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            pager = Pager(Path(tmp) / "data.pages")
            pager.write_page(0, b"hello")
            page = pager.read_page(0)
            self.assertEqual(page.page_id, 0)
            self.assertEqual(page.payload, b"hello")

    def test_page_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            pager = Pager(Path(tmp) / "data.pages")
            self.assertEqual(pager.page_count, 0)
            pager.write_page(0, b"a")
            pager.write_page(1, b"b")
            self.assertEqual(pager.page_count, 2)

    def test_missing_page_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            pager = Pager(Path(tmp) / "data.pages")
            with self.assertRaises(CorruptPageError):
                pager.read_page(0)

    def test_corruption_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.pages"
            pager = Pager(path)
            pager.write_page(0, b"hello")
            with path.open("r+b") as handle:
                handle.seek(8)
                original = handle.read(1)
                handle.seek(8)
                handle.write(bytes([original[0] ^ 0xFF]))
            with self.assertRaises(CorruptPageError):
                pager.read_page(0)

    def test_oversized_payload_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            pager = Pager(Path(tmp) / "data.pages")
            with self.assertRaises(PageTooLargeError):
                pager.write_page(0, b"x" * (pager.max_payload + 1))
