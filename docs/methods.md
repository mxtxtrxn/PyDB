# Methods

This file records the storage format and the planned numerical or algorithmic
choices. The scaffold uses a checksummed page store, a WAL, and a full-snapshot
key-value engine. The B+tree and SQL layers are planned.

## Page format

Each page is fixed size (4096 bytes by default):

```text
page_id    4 bytes, big endian
length     4 bytes, big endian
payload    length bytes, zero padded
crc32      4 bytes, big endian, over header + payload + padding
```

A read validates the checksum before parsing the header. A torn page is
rejected with `CorruptPageError`.

## WAL format

Each record is:

```text
length     4 bytes, big endian
crc32      4 bytes, big endian, over the payload
payload    length bytes
```

Replay ignores a truncated final record. A complete record with a bad checksum
is reported as `WalCorruptionError`. The scaffold appends and fsyncs before
writing the page.

## Scaffold key-value engine

The scaffold stores a full JSON snapshot of a string-to-string map:

1. Serialize the next state.
2. Append it to the WAL and fsync.
3. Write the same snapshot to page 0 and fsync.

On startup, the engine reads page 0, then replays every WAL record in order.
If page 0 is corrupt or missing, the WAL still reconstructs the last committed
snapshot. This is a vertical slice, not the final storage layout.

## Planned B+tree

The B+tree will store encoded keys and row identifiers on pages, with split and
merge rules documented and tested against a reference map. Page allocation and
free-page tracking are part of M2.

## Planned transactions

The first transaction implementation will document one isolation level
(strict two-phase locking or snapshot isolation) and test its known anomalies.
Commit records go to the WAL before pages are updated. Recovery replays only
committed transactions.

## Crash injection

Crash tests will use deterministic injection points:

- before WAL append
- after WAL append but before page write
- during page write
- after page write but before checkpoint

A fixed seed and a fixed injection point must produce the same final state.

## Verification notes

- The scaffold's full-snapshot engine is intentionally simple; it is replaced
  by the B+tree layout in M2.
- No real data is used in tests.
- Performance is measured, not assumed.
