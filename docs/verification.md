# Verification criteria

This file states what "done" means. Tolerances and crash points marked
*proposed* are frozen in the test that enforces them before the milestone is
claimed.

## Reference policy

1. Analytic or reference implementation first.
2. Published benchmark second, cited next to the expected values in the test.
3. Another database may be used only as an independent checker.
4. Every reported number must be reproducible by `scripts/verify.sh` or a named
   test.

## Scaffold baseline

| Item | Evidence |
| --- | --- |
| Page checksum round-trip and corruption detection | `tests/test_pager.py` |
| WAL round-trip, truncated tail, checksum failure | `tests/test_wal.py` |
| Key-value commit, reload, and recovery from missing/corrupt page | `tests/test_engine.py` |
| Full suite green | `sh scripts/verify.sh` |

## Acceptance criteria

| ID | Case | Reference | Tolerance | Milestone |
| --- | --- | --- | --- | --- |
| V1 | Page integrity | Checksummed page format | torn page rejected | M1 |
| V2 | WAL recovery | Append-only records | truncated tail ignored; bad CRC rejected | M1 |
| V3 | Key-value persistence | Scaffold engine | exact values after reload | M0 |
| V4 | B+tree invariants | Reference in-memory map | exact match after random sequences | M2 |
| V5 | SQL semantics | Reference evaluator | exact result match | M3 |
| V6 | Crash consistency | Deterministic crash injection | committed survives; uncommitted absent | M4 |
| V7 | Isolation anomalies | Documented isolation level | fixed anomaly campaign | M4, M6 |
| V8 | Scale and determinism | Measured on target desktop | 100k rows, 1M operations, fixed seed hash | M8 |

## What does not count

- A screenshot without the CSV or JSON that produced it.
- A SQL test that only checks row counts without column values.
- A crash claim without a named injection point and seed.
- A B+tree claim without invariant checks after deletes.
- A scale claim without measured time, memory, and result hash.

## Reproduce

```bash
python3 -m unittest discover -s tests -v
```

or:

```bash
sh scripts/verify.sh
```
