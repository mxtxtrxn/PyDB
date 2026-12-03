# PyDB

An embedded relational storage engine written from scratch in Python, built
around pages, a write-ahead log, and eventually a B+tree and a small SQL
subset.

**Repository:** https://github.com/mxtxtrxn/PyDB

The scaffold contains a checksummed page store, an append-only WAL, and a
small crash-consistent key-value engine used as the first vertical slice. It
is not the final B+tree engine, and it does not claim to be a SQLite
replacement. The larger milestones are planned, not complete.

## Problem

A storage engine can run a happy-path query suite while losing committed data
after a crash, accepting a torn page, or violating isolation under a rare
interleaving. The hard part is not writing a parser; it is proving that state
survives failures and that the query results still mean what they claim.

## Hard problem

**Make a B+tree-backed relational store crash-consistent and transactionally
correct under simulated crashes and interleavings, while preserving query
semantics, storage invariants, and a documented isolation level.**

## Status

| Part | State |
| --- | --- |
| Scaffold, offline Python, page checksums, WAL, key-value smoke tests | In place |
| B+tree tables, SQL subset, transactions, crash recovery | Planned, not implemented |
| Secondary indexes, joins, MVCC, measured scale | Planned, not implemented |

Nothing in this repository claims that the planned milestones are already done.

## Build and run

No installation is required. The project uses only the Python 3.10+ standard
library.

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=. python3 apps/pydb_info.py
```

The full local verification pipeline is:

```bash
sh scripts/verify.sh
```

On systems where `python3` is not available, use `PYTHON=python sh scripts/verify.sh`.

## Repository layout

```text
pydb/                  Package
  errors.py            Exception hierarchy
  storage/             Pager, WAL, scaffold engine
tests/                 unittest suite
apps/                  Small executables
docs/                  Roadmap, verification criteria, methods
scripts/               Verification pipeline
data/                  Synthetic inputs only
results/               Generated outputs (not committed)
```

## Roadmap

| Cycle | Milestone | Deliverable |
| --- | --- | --- |
| 0 | M0 | Scaffold, page store, WAL, key-value smoke tests |
| 1 | M1 | Pager/WAL hardening and crash-injection tests |
| 1 | M2 | B+tree tables and tuple encoding |
| 1 | M3 | Closed SQL subset and catalog |
| 1 | M4 | Transactions, commit/rollback, recovery |
| 2 | M5 | Secondary indexes, joins, aggregates |
| 2 | M6 | MVCC and documented isolation |
| 3 | M7 | Concurrent-session simulation |
| 3 | M8 | Compaction, measured scale, final report |

Details and exit criteria are in [`docs/roadmap.md`](docs/roadmap.md) and
[`docs/verification.md`](docs/verification.md).

## Verification policy

1. Analytic or reference implementation first.
2. Published benchmark second, cited next to the test.
3. Another database may be used only as an independent checker.
4. Every reported number must be reproducible by a named test or
   `scripts/verify.sh`.

## Scope and limits

- Target: offline Linux desktop, Python 3.10+, standard library only.
- No GPU, Docker, network, external database, or package manager required.
- Data is synthetic only. No real personal, medical, or financial data is
  used.
- No machine learning component; this is a storage and verification project.
- The committed scale target is 100k rows and 1M operations, measured and
  reported honestly. It is not claimed until the target desktop produces it.
- This is not a SQLite replacement and does not claim full SQL compatibility.

## License

MIT. See [`LICENSE`](LICENSE). Third-party notices are in
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
