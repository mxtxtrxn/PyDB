"""Exception hierarchy for PyDB."""


class PyDBError(Exception):
    """Base class for all PyDB errors."""


class StorageError(PyDBError):
    """Base class for storage-layer errors."""


class CorruptPageError(StorageError):
    """Raised when a page fails validation."""


class PageTooLargeError(StorageError):
    """Raised when a payload does not fit in one page."""


class WalCorruptionError(StorageError):
    """Raised when a complete WAL record fails validation."""
