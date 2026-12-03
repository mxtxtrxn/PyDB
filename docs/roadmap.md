# Roadmap

This roadmap defines the intended scope of PyDB. It is a plan, not a status
report. A milestone is complete only when its exit criteria in
[`verification.md`](verification.md) pass and the whole suite is green.

## Ground rules

1. A feature lands with a test in the same change.
2. No number is reported before `scripts/verify.sh` or a named test produces it.
3. The baseline suite stays green at every milestone.
4. Tolerances and crash points live in tests, not only in prose.
5. A failed target is reported with the measured value and the reason; it is
   not hidden by tuning.

## Cycle 1: verified storage core

### M0 - Scaffold (done)

Repository structure, page store with checksums, append-only WAL, a small
crash-consistent key-value engine, smoke tests, and verification script.

Exit criterion: clean `python3 -m unittest` run and `scripts/verify.sh` pass.

### M1 - Pager and WAL hardening

Deliverables:
- Deterministic crash injection at WAL and page boundaries.
- Torn-page and truncated-WAL tests.
- Page allocation policy and free-page tracking plan.

Exit criteria: V1, V2.

### M2 - B+tree tables

Deliverables:
- On-disk B+tree with split/merge and a documented key encoding.
- Table heap or row-store layout on top of pages.
- Invariant tests after random insert/delete sequences with fixed seeds.

Exit criteria: V3, V4.

### M3 - SQL subset and catalog

Deliverables:
- Closed SQL subset: `CREATE TABLE`, `INSERT`, `SELECT` with `WHERE`.
- Catalog with table and column metadata.
- Reference evaluator for generated queries.

Exit criteria: V5.

### M4 - Transactions and recovery

Deliverables:
- Commit/rollback protocol with WAL records.
- Documented isolation level for the first cycle.
- Crash tests proving committed transactions survive and uncommitted ones
  disappear.

Exit criteria: V6, V7.

## Cycle 2: query features

### M5 - Indexes, joins, aggregates

Deliverables:
- Secondary indexes and join execution.
- Aggregates and ordering with documented semantics.
- Query plans compared against the reference evaluator.

### M6 - MVCC

Deliverables:
- Snapshot isolation or a documented equivalent.
- Visibility rules, garbage collection, and anomaly tests.

## Cycle 3: concurrency and scale

### M7 - Concurrent-session simulation

Deliverables:
- Deterministic scheduler for multiple sessions.
- Isolation-anomaly campaigns with fixed seeds.

### M8 - Compaction and scale

Deliverables:
- Log compaction or checkpointing.
- Measured 100k-row and 1M-operation case.
- Final verification report and known limitations.

## Risks

| Risk | Mitigation |
| --- | --- |
| SQL parser grows without bound | Freeze a small documented subset in M3 |
| Crash tests are not reproducible | Use deterministic injection points and fixed seeds |
| Isolation semantics drift | Choose one level, document it, test its anomalies |
| Python performance is insufficient | Measure early; report the largest measured case honestly |
| B+tree invariants are subtly wrong | Test random sequences and compare against a reference map |
