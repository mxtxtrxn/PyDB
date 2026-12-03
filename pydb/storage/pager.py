"""Fixed-size page storage with checksums.

The page format is deliberately simple:

    page_id    4 bytes, big endian
    length     4 bytes, big endian
    payload    length bytes, followed by zero padding
    crc32      4 bytes, big endian, over header + payload + padding

Every read validates the checksum before returning the payload. A torn or
partially written page is rejected instead of being silently accepted.
"""

from __future__ import annotations

import os
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

from pydb.errors import CorruptPageError, PageTooLargeError

PAGE_SIZE = 4096
_HEADER = struct.Struct(">II")
_TRAILER = struct.Struct(">I")


@dataclass(frozen=True)
class Page:
    page_id: int
    payload: bytes


class Pager:
    """Manage a file of fixed-size checksummed pages."""

    def __init__(self, path: str | Path, page_size: int = PAGE_SIZE) -> None:
        if page_size <= _HEADER.size + _TRAILER.size:
            raise ValueError("page_size is too small")
        self.path = Path(path)
        self.page_size = page_size
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.touch()

    @property
    def max_payload(self) -> int:
        return self.page_size - _HEADER.size - _TRAILER.size

    @property
    def page_count(self) -> int:
        size = self.path.stat().st_size
        if size % self.page_size != 0:
            raise CorruptPageError("page file size is not a multiple of page size")
        return size // self.page_size

    def read_page(self, page_id: int) -> Page:
        if page_id < 0:
            raise ValueError("page_id must be non-negative")
        with self.path.open("rb") as handle:
            handle.seek(page_id * self.page_size)
            raw = handle.read(self.page_size)
        if len(raw) != self.page_size:
            raise CorruptPageError("page is missing or truncated")
        return self._decode(page_id, raw)

    def write_page(self, page_id: int, payload: bytes) -> Page:
        if page_id < 0:
            raise ValueError("page_id must be non-negative")
        if len(payload) > self.max_payload:
            raise PageTooLargeError(
                f"payload of {len(payload)} bytes exceeds page capacity {self.max_payload}"
            )
        raw = self._encode(page_id, payload)
        with self.path.open("r+b") as handle:
            handle.seek(page_id * self.page_size)
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        return Page(page_id, payload)

    def _encode(self, page_id: int, payload: bytes) -> bytes:
        header = _HEADER.pack(page_id, len(payload))
        padding = b"\x00" * (self.page_size - _HEADER.size - _TRAILER.size - len(payload))
        body = header + payload + padding
        checksum = zlib.crc32(body) & 0xFFFFFFFF
        return body + _TRAILER.pack(checksum)

    def _decode(self, page_id: int, raw: bytes) -> Page:
        body = raw[: -_TRAILER.size]
        expected = _TRAILER.unpack(raw[-_TRAILER.size :])[0]
        actual = zlib.crc32(body) & 0xFFFFFFFF
        if actual != expected:
            raise CorruptPageError("page checksum mismatch")

        stored_id, length = _HEADER.unpack(body[: _HEADER.size])
        if stored_id != page_id:
            raise CorruptPageError("page id mismatch")
        if length > self.max_payload:
            raise CorruptPageError("page payload length is invalid")

        payload = body[_HEADER.size : _HEADER.size + length]
        return Page(stored_id, payload)
