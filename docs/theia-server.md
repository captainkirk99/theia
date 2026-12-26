# The Theia Server

Author: Edward Hartnett, Intelligent Data Design, Inc.

A high-level discussion of the `theia` server software — what it does, how
it is organized, and how it grows. Interfaces and technology choices follow
`docs/design.md`; product definitions live in `docs/theia_products.md`.

## Role

`theia` is a long-running Python service that manages the data system: it
receives product deliveries from stations and other producers, validates
them against the ingestion contract, catalogs them, kicks off downstream
processing, and makes products available to consumers. Downstream hosting
is open: on-premises, cloud, and hybrid placements are compared in TS-01
(`docs/trade-studies.md`). Boulder remains the engineering/staging site;
its role does not mandate where production DMS services run. Logical roles
are distinct from physical hosting:

- **Data-center role**: ingest, archive management, cross-instrument
  product generation, reprocessing campaigns, catalog, and the
  discovery/delivery APIs.
- **Engineering role**: the same stack configured for test/staging — new
  product types are registered and exercised here before promotion, and
  deliveries from observing-station development land here first.

Observing stations do not run `theia`; their pipelines (owned by
acquisition/HLS) deliver products with `theia-client` (see
`docs/theia-client.md`) under the custody contract.

## Core components

### Ingestion / receiving (Stage C gateway)

The Stage C ingestion gateway per `docs/design.md`. Receives deliveries —
initially files written to a designated directory by the `theia-client`
CLI (see `docs/theia-client.md`), later also a network endpoint (HTTPS
chunked upload/API on the Stage B transport). For each delivery it:

1. Reads the JSON manifest and verifies envelope metadata (delivery
   UUID, station ID, product type, version, timestamps, SHA-256
   checksum, size, priority tier) per the Station interface model in
   `docs/design.md`.
2. Verifies each file's checksum and conformance to the format/metadata
   schema registered for that product and interface. FITS arrivals require
   FITS conformance and required header keywords; approved netCDF/HDF5
   arrivals use their registered validators. FITS is required at community
   output, not at every internal ingress/processing boundary (TS-03).
3. Deduplicates by station + delivery UUID and stable per-file identities/
   checksums — retries return the recorded outcome; conflicting content
   under the same identity is rejected (DMS-03, DMS-25).
4. Checks cadence gaps and sensor-health flags and feeds the
   completeness/latency dashboard (DMS-10, DMS-23).
5. Commits raw files to the immutable WORM archive with provenance
   metadata *before* acknowledging custody; unacknowledged deliveries
   remain the sender's responsibility (DMS-02, DMS-04).

### Catalog / metadata service

A database holding product records: envelope fields, format-aware metadata
extraction (including FITS headers where applicable), provenance (inputs,
software/config/calibration versions, DMS-09), quality state (DMS-08), and
revision/supersession links (DMS-14).
This is the system of record for "what exists, where it is, and where it
came from."

### Product registry

The versioned, machine-readable product-type registry described in
`docs/design.md`. The server validates incoming products against it; new
product types and versions are registered here (engineers/scientists),
staged at the engineering site, and promoted to production.

### Workflow dispatch (Stage D)

Dual-path dispatch per `docs/design.md`. Arrival of Priority 1 frames
triggers containerized calibration workers (the real-time stream path);
arrival of complete Priority 2 datasets or updated calibration tables
triggers deterministic batch reprocessing workflows. Registered steps
include merging into synoptic maps, far-side map generation (needs all
stations' Doppler data — central only), reprocessing campaigns, and NRT
product assembly. Jobs are restartable and idempotent — repeating a job
must not duplicate or corrupt released products (DMS-25). The workflow
engine itself is an open decision; the server treats it as a replaceable
component behind an internal job API.

Event-driven vs. batch is an orchestration choice, not a fixed mapping of
priority to execution mode: an arrival event can initiate a batch, and
Priority 2 input can contribute to incremental processing. Real-time jobs
use explicit event-time windows, deadlines, and science-approved
missing-input/provisional policies. Batch runs pin bounded datasets and
versions, checkpoint completed steps, and define window closure. Late data
produces traceable revisions or repair runs, never silent replacement.
Separate pools or equivalent quotas protect live work; catalog-to-job
reconciliation recovers missed events and restart gaps.

### Reliability and schema control

Apply the cross-cutting contracts in `docs/design.md` (DMS-25, DMS-28 through
DMS-32) at each receiving, dispatch, publication, and distribution boundary:

- **Backpressure:** bound pending bytes/jobs and worker concurrency, reserve
  live capacity, pause bulk claims/dispatch at high watermarks, and resume
  below low watermarks. Expose pressure to directory-mode edge agents and
  return retry guidance from network endpoints; do not acknowledge custody
  merely because a request entered a queue.
- **Dead-letter queues:** distinguish transient retries from permanent
  failures; persist poison or retry-exhausted work with original identity,
  payload reference, schema versions, stage, attempt history, and diagnostics.
  Alert the responsible operator and provide authorized, audited replay.
  A rejected pre-custody delivery remains the sender's responsibility; a
  failed job after accepted custody remains the server's responsibility.
- **Circuit breakers:** time out calls and isolate archive/catalog services
  and individual consumer endpoints. Open on configured failures, defer
  work, probe in half-open state, and close on recovery. Breakers never turn
  unavailable storage into a successful custody acknowledgment.
- **Idempotency:** durably enforce station + delivery UUID and per-file
  identity/checksum uniqueness, returning the saved receipt for identical
  retries and rejecting conflicting content. Persist workflow keys covering
  inputs, step/software/config/calibration versions, and output revision;
  publish through conditional/atomic commit. Track per-consumer keys and
  receipts, documenting duplicate risks where consumers cannot deduplicate.
- **Schema evolution:** validate explicit envelope/event schema versions
  independently of product versions; preserve immutable historical schemas.
  Support compatible optional-field additions, reject unsupported versions
  before dispatch, stage breaking versions with overlap/deprecation, and
  rehearse expand/migrate/contract catalog upgrades and rollback.

Commit archive custody, catalog state, and pending dispatch through a
recoverable protocol: a transactional outbox or equivalent reconciliation
must close the crash gap between durable ingest and event publication.
Acknowledged inputs must remain discoverable and dispatchable after restart;
at-least-once events are safe because workers and publication are idempotent.

### Archive and storage management

Tracks file placement across the on-premises stores, enforces retention
policy per data class (DMS-13), runs integrity checks (periodic checksum
verification), and supports restore. Manages revision storage so
superseded products remain discoverable.

### Distribution / API

- NRT delivery: pushes contracted products to operational consumers
  (NOAA SWPC, USAF 557th, NASA CCMC, UK Met Office, NICT) with freshness
  and completeness guarantees and observable receipt (DMS-16, DMS-18).
- Research access: discovery and retrieval API (JSON over HTTPS) with
  query by time, station/instrument, product type, version, and quality
  state (DMS-17).
- Community scientific output is available as FITS regardless of internal
  processing/archive encoding ([FMT-OUTPUT], DMS-16). Generate and validate
  FITS from non-FITS products with preserved values, metadata, quality,
  identity, and provenance; record conversion versions and budget export
  latency/storage. Compare precomputed versus on-demand export in TS-03.
- Browse/quicklook serving for JPEG/PNG and MP4 products.
- Delivery may run on premises, in the cloud, or across both, independently
  of archive/processing placement where interfaces and objectives permit.
  TS-01 in `docs/trade-studies.md` compares these options, including cloud
  authoritative storage and processing; no hosting decision is assumed.

### Monitoring / operations

Exposes ingest completeness, processing backlog, product latency, service
health, and actionable failures (DMS-23); distinguishes observing gaps
from ingestion/processing/delivery failures in completeness reporting
(DMS-10). Also expose queue depth/bytes and oldest age, disk watermarks,
backlog drain estimates, retry counts/budget exhaustion, DLQ arrivals/age,
breaker state/transitions, identity conflicts, unsupported schema versions,
and dispatch reconciliation gaps. Alerts carry an owner and recovery action.

## Evolution path

The v0.1 roadmap starts with a no-op server, then grows in order:

1. No-op `theia` server + venv/pyproject + CI (sprint 2).
2. Directory-watching ingest receiving `theia-client` deliveries;
   manifest parsing (UUID, station ID, SHA-256, priority); format-aware
   validation; filesystem catalog (or SQLite). This is the seed of the
   Stage C gateway.
3. Custody acknowledgment after durable commit; dedup by UUID; QA /
   completeness tracking.
4. Product registry + dual-path dispatch (Priority 1 real-time
   triggers, Priority 2 batch workflows) for one real pipeline.
5. Archive/retention (WORM raw store), then NRT distribution and the
   discovery API.

Each stage keeps the components above behind stable internal interfaces so
the workflow engine, database, and storage technology can be chosen later
without redesigning the service.
