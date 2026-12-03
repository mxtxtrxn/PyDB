"""A small key-value engine used as the scaffold's vertical slice.

This is intentionally not the final B+tree storage engine. It writes a full
JSON snapshot to the WAL, then writes the same snapshot to page 0. On startup,
the page is read first and WAL records are replayed in order, so a crash after
the WAL write but before the page write still recovers the committed state.
"""

from __future__ import annotations

import json
from pathlib import Path

from pydb.errors import CorruptPageError, PageTooLargeError, PyDBError
from pydb.storage.pager import Pager
from pydb.storage.wal import WriteAheadLog


class KeyValueEngine:
    """A tiny crash-consistent string-to-string store."""

    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.pager = Pager(self.directory / "data.pages")
        self.wal = WriteAheadLog(self.directory / "wal.log")
        self._state = self._recover()

    @property
    def state(self) -> dict[str, str]:
        return dict(self._state)

    def get(self, key: str, default: str | None = None) -> str | None:
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        return self._state.get(key, default)

    def set(self, key: str, value: str) -> None:
        if not isinstance(key, str) or not isinstance(value, str):
            raise TypeError("key and value must be strings")
        next_state = dict(self._state)
        next_state[key] = value
        self._commit(next_state)
        self._state = next_state

    def delete(self, key: str) -> bool:
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        if key not in self._state:
            return False
        next_state = dict(self._state)
        del next_state[key]
        self._commit(next_state)
        self._state = next_state
        return True

    def close(self) -> None:
        """Keep the API symmetric; the scaffold has no open handles."""

    def _commit(self, state: dict[str, str]) -> None:
        payload = json.dumps(state, sort_keys=True, separators=(",", ":")).encode("utf-8")
        if len(payload) > self.pager.max_payload:
            raise PageTooLargeError(
                f"state snapshot of {len(payload)} bytes exceeds the scaffold page capacity"
            )
        self.wal.append(payload)
        self.pager.write_page(0, payload)

    def _recover(self) -> dict[str, str]:
        state: dict[str, str] = {}
        if self.pager.page_count > 0:
            try:
                page = self.pager.read_page(0)
                state = self._decode_state(page.payload)
            except CorruptPageError:
                state = {}

        for payload in self.wal.replay():
            state = self._decode_state(payload)
        return state

    @staticmethod
    def _decode_state(payload: bytes) -> dict[str, str]:
        try:
            data = json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise PyDBError("state payload is not valid JSON") from exc

        if not isinstance(data, dict):
            raise PyDBError("state payload must be a JSON object")
        if not all(isinstance(key, str) and isinstance(value, str) for key, value in data.items()):
            raise PyDBError("state payload must contain only string keys and values")
        return data
