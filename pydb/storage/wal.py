"""Append-only write-ahead log with record checksums.

Each record is:

    length     4 bytes, big endian
    crc32      4 bytes, big endian, over the payload
    payload    length bytes

A truncated tail is ignored during replay, which models a crash during the
last write. A complete record with a bad checksum is reported as corruption.
"""

from __future__ import annotations

import os
import struct
import zlib
from pathlib import Path

from pydb.errors import WalCorruptionError

_HEADER = struct.Struct(">II")
_MAX_RECORD_BYTES = 64 * 1024 * 1024


class WriteAheadLog:
    """Append records durably and replay them on startup."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.touch()

    def append(self, payload: bytes) -> None:
        checksum = zlib.crc32(payload) & 0xFFFFFFFF
        header = _HEADER.pack(len(payload), checksum)
        with self.path.open("ab") as handle:
            handle.write(header)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())

    def replay(self) -> list[bytes]:
        records: list[bytes] = []
        with self.path.open("rb") as handle:
            while True:
                header = handle.read(_HEADER.size)
                if not header:
                    break
                if len(header) < _HEADER.size:
                    break
                length, expected = _HEADER.unpack(header)
                if length > _MAX_RECORD_BYTES:
                    raise WalCorruptionError("WAL record length exceeds the limit")
                payload = handle.read(length)
                if len(payload) < length:
                    break
                actual = zlib.crc32(payload) & 0xFFFFFFFF
                if actual != expected:
                    raise WalCorruptionError("WAL record checksum mismatch")
                records.append(payload)
        return records
