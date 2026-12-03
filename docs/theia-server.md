# The Theia Server

Author: Edward Hartnett, Intelligent Data Design, Inc.

A high-level discussion of the `theia` server software — what it does, how
it is organized, and how it grows. Interfaces and technology choices follow
`docs/design.md`; product definitions live in `docs/theia_products.md`.

## Role

`theia` is a long-running Python service that manages the data system: it
receives product deliveries from stations and other producers, validates
them against the ingestion contract, catalogs them, kicks off downstream
processing, and makes products available to consumers. It runs at the
Boulder site — which is both the data center and the engineering site
(Pevtsov et al. 2022) — not at the observing stations:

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
2. Verifies each FITS file: checksum, FITS conformance, required header
   keywords for the registered product type.
3. Deduplicates by frame UUID + station ID — retries over flaky WANs
   produce duplicate arrivals, and repeating an arrival must not
   duplicate or corrupt state (DMS-03, DMS-25).
4. Checks cadence gaps and sensor-health flags and feeds the
   completeness/latency dashboard (DMS-10, DMS-23).
5. Commits raw files to the immutable WORM archive with provenance
   metadata *before* acknowledging custody; unacknowledged deliveries
   remain the sender's responsibility (DMS-02, DMS-04).

### Catalog / metadata service

A database holding product records: envelope fields, FITS header
extraction, provenance (inputs, software/config/calibration versions,
DMS-09), quality state (DMS-08), and revision/supersession links (DMS-14).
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
- Browse/quicklook serving for JPEG/PNG and MP4 products.
- Cloud tier permitted here only — final public distribution and possibly
  backup; the authoritative archive stays on premises (see `docs/design.md`
  hosting decision).

### Monitoring / operations

Exposes ingest completeness, processing backlog, product latency, service
health, and actionable failures (DMS-23); distinguishes observing gaps
from ingestion/processing/delivery failures in completeness reporting
(DMS-10).

## Evolution path

The v0.1 roadmap starts with a no-op server, then grows in order:

1. No-op `theia` server + venv/pyproject + CI (sprint 2).
2. Directory-watching ingest receiving `theia-client` deliveries;
   manifest parsing (UUID, station ID, SHA-256, priority); FITS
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
