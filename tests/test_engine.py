import tempfile
import unittest
from pathlib import Path

from pydb.errors import PageTooLargeError
from pydb.storage.engine import KeyValueEngine


class KeyValueEngineTests(unittest.TestCase):
    def test_set_get_and_reload(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = KeyValueEngine(tmp)
            engine.set("project", "PyDB")
            engine.set("status", "scaffold")
            engine.close()

            recovered = KeyValueEngine(tmp)
            self.assertEqual(recovered.get("project"), "PyDB")
            self.assertEqual(recovered.get("status"), "scaffold")

    def test_delete_is_persisted(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = KeyValueEngine(tmp)
            engine.set("key", "value")
            self.assertTrue(engine.delete("key"))
            engine.close()

            recovered = KeyValueEngine(tmp)
            self.assertIsNone(recovered.get("key"))

    def test_recovers_from_missing_page_using_wal(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = KeyValueEngine(tmp)
            engine.set("key", "value")
            engine.close()

            (Path(tmp) / "data.pages").unlink()
            recovered = KeyValueEngine(tmp)
            self.assertEqual(recovered.get("key"), "value")

    def test_recovers_from_corrupt_page_using_wal(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = KeyValueEngine(tmp)
            engine.set("key", "value")
            engine.close()

            path = Path(tmp) / "data.pages"
            with path.open("r+b") as handle:
                handle.seek(8)
                original = handle.read(1)
                handle.seek(8)
                handle.write(bytes([original[0] ^ 0xFF]))

            recovered = KeyValueEngine(tmp)
            self.assertEqual(recovered.get("key"), "value")

    def test_oversized_snapshot_is_rejected_before_wal_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = KeyValueEngine(tmp)
            with self.assertRaises(PageTooLargeError):
                engine.set("key", "x" * 5000)
            self.assertIsNone(engine.get("key"))
            self.assertEqual(engine.state, {})
