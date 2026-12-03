"""Small executable that exercises the scaffold engine."""

from pathlib import Path
import tempfile

from pydb.storage.engine import KeyValueEngine


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        engine = KeyValueEngine(Path(tmp))
        engine.set("project", "PyDB")
        engine.set("status", "scaffold")

        print("PyDB scaffold")
        print("project =", engine.get("project"))
        print("status =", engine.get("status"))
        print("keys =", sorted(engine.state))

        engine.close()
        recovered = KeyValueEngine(Path(tmp))
        print("recovered status =", recovered.get("status"))
        print("recovered keys =", sorted(recovered.state))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
