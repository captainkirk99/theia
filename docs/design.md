# Theia Design Sketch

Author: Edward Hartnett, Intelligent Data Design, Inc.

This is a high-level architecture sketch, not a committed design. It is
organized as four stages along the data path — station edge handoff (A),
priority-tiered WAN transport (B), central ingestion and validation (C),
and dual-path processing (D) — plus the catalog, archive, delivery, and
operations services that span them. Data formats are decided (see Data
formats); remaining technology selections are listed under Open
decisions.

An architectural input from the ngGONG white paper
(`docs/ngGONG_whitepaper.pdf`): raw ingest is ~309 GB/day per station —
too much to backhaul continuously over modest WAN links. The design
therefore buffers aggressively at the edge (Stage A ring buffer sized
for multi-day outages), prioritizes the space-weather path (Stage B
Priority 1), and treats Priority 2 full-cadence raw data as a
drain-as-bandwidth-allows stream, with the white paper's physical
disk-shipment model retained as the degraded-mode fallback.

## Data path

```
Stations (6 + 1 eng.)                                   Data center
┌──────────────────┐  Stage B    ┌───────────────────────────────────┐
│ Stage A: edge    │  WAN        │ Stage C: ingestion gateway        │
│  ring buffer     │ ══════════▶ │  dedup · QA · completeness        │
│  (HLS↔DMS ICD)   │  P1 fast ──▶│  WORM raw archive                 │
└──────────────────┘  P2 bulk ──▶└───────┬───────────────────┬───────┘
                                        │                   │
                              Stage D:  ▼ real-time         ▼ batch
                                  ┌────────────┐    ┌──────────────┐
                                  │ calib      │    │ reprocessing │
                                  │ workers    │    │ workflows    │
                                  └─────┬──────┘    └──────┬───────┘
                                        ▼                  ▼
                                  ┌──────────────────────────────┐
                                  │ Catalog / provenance         │
                                  │ Discovery & delivery         │
                                  │ Monitoring & operations      │
                                  └──────────────────────────────┘
                                              │            │
                                        research      ops space-
                                        portal/API    weather push
```

## Stage A: Station edge buffer and handoff boundary (HLS↔DMS ICD)

- **Explicit data contract.** Station acquisition/HLS writes raw frames
  plus instrument/pointing telemetry into a staging directory using the
  stable envelope schema (see Station interface model): FITS files with
  immutable UUIDs, observation timestamps, station ID, and SHA-256
  checksums in a JSON manifest (DMS-02).
- **Local ring buffer (store-and-forward).** An edge ingestion agent at
  each station maintains a persistent disk-backed queue sized for 3–7
  days of raw data, covering multi-day network outages (DMS-04).
- **Custody transfer.** A file becomes eligible for local eviction only
  after the central ingestion gateway verifies its checksum and commits
  it to durable storage — custody semantics per DMS-02/DMS-04.

## Stage B: Priority-tiered transport over WAN

Two logical streams over encrypted, resumable transfer (HTTPS chunked
transfer or equivalent; see Open decisions):

- **Priority 1 (space-weather fast path):** lightweight quick-look
  magnetograms, Dopplergrams, and compressed summaries needed for
  near-real-time operational products (DMS-16 latency budgets).
- **Priority 2 (full-cadence science path):** full-resolution raw /
  level-0 data streams, draining as bandwidth allows.
- **Backpressure and catch-up.** Bounded queues and admission control
  propagate downstream pressure to station senders. Reserve bandwidth,
  worker slots, and staging capacity for live Priority 1 traffic; throttle
  Priority 2 backlog drains first. This protects allocated space-weather
  latency objectives but does not guarantee them during overload or outage.
  See the cross-cutting reliability contracts below.

## Stage C: Central DMS ingestion and validation gateway

- **Idempotent ingestion.** Retries over flaky WANs cause duplicates;
  the gateway deduplicates by station + delivery UUID and stable per-file
  identities/checksums. Repeating an arrival returns the recorded outcome;
  conflicting content is rejected, not overwritten (DMS-25).
- **Automated QA and completeness tracking.** On arrival, a lightweight
  validator checks headers, cadence gaps, and sensor-health flags, and
  updates the real-time completeness and latency dashboard (DMS-10,
  DMS-23) so operators spot a stuck station immediately.
- **Immutable raw archive.** Raw files are written immediately to
  immutable WORM object/archive storage with full provenance metadata
  (DMS-09) before any transformation runs.

## Stage D: Dual-path processing

- **Real-time stream path.** Arrival of Priority 1 frames triggers
  containerized calibration workers running scientist-approved
  algorithms (DMS-05); they generate multi-station merged products and
  push them via API/pubsub to operational consumers (NOAA SWPC, USAF
  557th, NASA CCMC, UK Met Office, NICT) under contracted freshness and
  completeness guarantees (DMS-16/DMS-18).
- **Batch reprocessing path.** Arrival of complete Priority 2 station
  datasets — or updated flat-fields/calibration tables — triggers
  deterministic workflow orchestration that records exact software
  versions, calibration inputs, and parameters in the catalog for FAIR
  reproducibility (DMS-09, DMS-19). Workload priorities ensure
  reprocessing never violates operational delivery objectives (DMS-22).

### Event-driven vs. batch orchestration

Event-driven dispatch serves low-latency incremental products; batch
orchestration serves bounded observation windows, complete datasets,
calibration-driven reprocessing, and operator-requested backfills. An event
may start a batch workflow: trigger mechanism and execution mode are separate
choices, not synonyms for Priority 1 and Priority 2. Both use the same
versioned science steps, provenance model, and publication rules.

- Emit durable work-ready events only after input custody is committed.
  Use a transactional outbox or equivalent recoverable handoff so a crash
  cannot leave committed inputs permanently undispatched. Assume at-least-once
  delivery and out-of-order events, not end-to-end exactly-once execution.
- Real-time workflows define event-time windows, dependency readiness,
  deadlines, and science-approved missing-input/provisional-output rules.
  Late inputs create traceable revisions or a batch repair; they do not
  silently replace a published product.
- Batch workflows snapshot input identities, observation intervals, software,
  configuration, and calibration versions. Checkpoint completed steps and
  resume failed work; dataset readiness and window closure are explicit,
  rather than waiting indefinitely for every station.
- Separate live and batch resource pools or enforce equivalent reservations
  and quotas. Reconcile the durable catalog against dispatch/job state to
  recover missed work. Workflow engine and messaging technology remain open.

## Cross-cutting reliability contracts

These proposed contracts apply across ingestion, workflow execution, and
consumer delivery (DMS-25, DMS-28 through DMS-32). Numeric limits and support
windows require allocation before baselining; no broker or workflow engine
is selected by these contracts.

### Backpressure and bounded capacity

Bound disk and memory queues, in-flight bytes, and worker concurrency per
station, priority, and downstream dependency. Use high/low watermarks to
pause and resume admissions without oscillation. Network endpoints return
retryable overload responses with retry guidance; directory receivers pause
claims and expose pressure to the edge agent. Senders retain unacknowledged
files and apply bounded exponential backoff with jitter. Queue acceptance
alone is not a custody acknowledgment.

Pause bulk transfers and batch dispatch before exhausting reserved live
capacity. Alert on queue age, bytes, disk watermarks, and estimated drain
time. At buffer exhaustion, invoke the agreed station retention/physical
shipment procedure and report any unavoidable loss explicitly; never silently
overwrite unacknowledged data. A finite buffer cannot guarantee zero loss
through an unlimited outage.

### Retries and dead-letter queues

Classify failures: transient timeouts and unavailable dependencies receive
bounded retries with backoff and jitter; invalid schemas, conflicting
identities, and other permanent failures go directly to a durable dead-letter
queue (DLQ) or quarantine. Exhausted transient retries also enter the DLQ.
Isolate poison deliveries/jobs so unrelated work continues.

A DLQ record retains original identity, payload or durable payload reference,
schema versions, failing stage, attempt history, timestamps, and diagnostics.
Define ownership, retention, access controls, and alerts for each queue;
protected payloads must not be copied into unrestricted logs. Quarantine is
not successful publication or custody acceptance: invalid station deliveries
remain the sender's responsibility unless a separate durable custody receipt
explicitly accepts them. Failures after accepted custody remain the DMS's
responsibility. Authorized, audited replay after correction preserves the
original idempotency key; changed inputs or content require a new identity
and an explicit correction/revision link. No automatic infinite replay loop.

### Circuit breakers and dependency isolation

Use timeouts and circuit breakers around remote ingest endpoints, archive
and catalog dependencies, and each external consumer. After a configured
failure threshold, open the circuit and defer calls; allow limited half-open
probes after cooldown, closing only on recovery. Keep state scoped per
dependency/endpoint so one unavailable consumer cannot block others. Combine
breakers with concurrency limits and retry budgets to prevent retry storms.
A breaker does not discard queued work or acknowledge undurable inputs.
Expose transitions, deferred work, and time open to operators; sustained
outages escalate through backpressure and the DLQ policy.

### End-to-end idempotency

Persist a station-scoped delivery UUID before the first send and reuse it
for every retry, including after client restart or a lost receipt. Per-file
identities and checksums remain stable within a multi-file delivery. An
identical replay returns the recorded custody outcome; reuse of an identity
with different bytes or immutable metadata is a conflict, never an overwrite.

Enforce durable uniqueness at ingest and publication boundaries, not only
in worker memory. Derive job keys from workflow/step and software versions,
ordered input identities, configuration, calibration versions, and intended output
revision. Concurrent retries converge on one committed result through
conditional/atomic publication and durable job state. Corrected scientific
results get new revision identities. Record per-consumer delivery keys and
receipts; require consumer deduplication where supported, and document
possible duplicate notifications where the remote interface cannot provide
it. Exactly-once effects cannot be promised for an arbitrary external API.
Retain deduplication records for at least the supported replay window and
preserve archived product identity/uniqueness throughout its retention.

### Schema evolution

Version the delivery envelope, internal event schemas, product definitions,
and public API contracts independently; product version is not envelope
version. Carry explicit envelope/event schema identifiers and versions in
messages, and pin schemas used by archived manifests and processing runs.
The registry retains immutable historical schemas and compatibility tests.

Within a compatible version, add only optional fields with documented
defaults; readers tolerate unknown optional fields. Removing/renaming fields,
changing types, units, meanings, or required fields requires a breaking
version. Unsupported versions receive an actionable rejection/quarantine
before dispatch, not best-effort reinterpretation. Deploy compatible readers
before writers, support an agreed overlap/deprecation window, and test old
producers with new consumers and vice versa. Stage changes at Boulder before
production rollout. Catalog migrations use expand/migrate/contract with
backup and rollback rehearsal; migration must not rewrite immutable source
manifests or erase original schema/provenance information.

## Cross-cutting services

### Metadata and provenance catalog

Product identifiers, metadata schemas, and provenance relationships
across observations, products, processing runs, and calibration inputs
(DMS-11). Unambiguous representation of observation/processing/
publication time, station/instrument identity, units, and coordinate
conventions (DMS-12). The system of record for "what exists, where it
is, and where it came from."

### Archive and preservation

Retention, integrity-checking, recovery, and long-term accessibility
policies per data class (DMS-13). Distinguishes revisions, superseded,
and withdrawn products (DMS-14). Evaluated for multi-decade readability
and migration (DMS-15).

### Discovery and delivery

Research-facing discovery by interval, station/instrument, product type,
version, and quality state (DMS-17), JSON over HTTPS. Programmatic
access plus contracted push delivery to operational consumers (Stage D
real-time path; DMS-16, DMS-18). FAIR-oriented access and reuse
policies (DMS-19).

### Monitoring and operations

Exposes data completeness, processing backlog, product latency, service
health, and actionable failures to operators (DMS-23); the Stage C
completeness dashboard distinguishes observing gaps from ingestion,
processing, and delivery failures (DMS-10). Defined availability,
RTO/RPO, and degraded modes (DMS-24).

## Station interface model

Custody transfers at the product/file boundary: stations hand Theia a
stream of files plus machine-readable metadata. To survive continual
science evolution, the interface separates a stable envelope from a
variable product catalog.

**Stable envelope** (in the ICD, versioned as a whole):

- Delivery identity: immutable frame/delivery UUID, station ID,
  instrument, product type and version, processing level.
- Observation time, processing time, publication time (DMS-12).
- Priority tier (P1 fast path or P2 bulk) and quality state /
  provisional flag (DMS-08).
- SHA-256 checksum, byte size, filename convention.
- Provenance pointer: input identities, software/config/calibration
  versions (DMS-09).
- Delivery semantics: custody-acknowledgment point (durable commit),
  retry/backpressure, duplicate handling (UUID dedup), error reporting,
  compatibility policy (DMS-02).
- Explicit envelope schema identifier/version, independent of product version
  (see Schema evolution; DMS-31).

**Variable part** (scientists iterate without contract changes):

- A product-type registry — a versioned, machine-readable catalog (not
  ICD prose) where registering a new product records its type name,
  FITS structure, required extra header keywords, level, and cadence.
  New or revised products are new registry entries, not contract
  revisions.
- Science metadata beyond the envelope lives inside FITS headers
  (self-describing files, GONG/SOLIS precedent); a small JSON manifest
  per delivery lists files + envelope fields.
- Consumers bind to product type + version; revised products ship as
  `type-vN+1` alongside `vN` under a semver-style compatibility policy.

**Staging path**: new products are registered and exercised first at
the Boulder engineering site, then promoted to production stations —
matching the site's chartered role in testing operational performance,
calibration schemes, and upgrades (Pevtsov et al. 2022).

## Data formats (decided)

- **FITS** for all image data and spectra — raw frames, calibrated
  images, magnetograms, Dopplergrams, intensity maps, coronagraph
  products, synoptic/heliographic/far-side maps, and Sun-as-a-star
  spectra. This matches every relevant precedent: GONG (incl. SWPC
  near-real-time delivery, gzip/fpack compressed), SOLIS/VSM and ISS,
  SDO/HMI, and MLSO K-Cor/CoMP/UCoMP.
- **Plain-text time series** (CSV or whitespace tables) for derived
  scalar index products, e.g. Ca II K 1-angstrom emission index records
  (SOLIS ISS precedent), alongside FITS binary tables where tabular
  structure matters.
- **JPEG/PNG quicklooks and MP4 movies** for browse products
  (GONG/SOLIS/MLSO precedent); these are derived products, not archive
  formats.
- **JSON over HTTP(S)** for delivery manifests, the metadata/discovery
  API, and machine-readable service interfaces.
- Physical transfer media for station bulk raw data remain a permitted
  degraded-mode fallback for Priority 2 (the white paper's
  disk-shipping model), format still FITS.

## Hosting and ownership (decided)

- **On-premises processing everywhere.** Stations run the Stage A edge
  buffer on their own hardware; the data center runs its own ingest,
  archive, and processing hardware. No cloud compute or storage for
  production data processing.
- **Cloud permitted only for final distribution and possibly backup** —
  e.g., a public-facing delivery tier or an off-site backup replica,
  never the authoritative archive or processing path.
- **Everyone owns their own computers and disks.** Each site/subsystem
  (stations, data center, consumer-facing services) procures and
  operates its own hardware; Theia does not assume a centrally managed
  shared compute platform.

## Open decisions

The following are explicitly *not* decided here:

- Transfer protocol for Stage B (Globus/GridFTP, HTTPS chunked
  transfer, or S3 multipart over WAN) and its resumption semantics.
- Transport substrate at stations: staging directory (per current
  `theia-client` model) vs. a local message queue.
- Ring-buffer sizing within the 3–7 day range per site, and when
  disk-shipment fallback preempts WAN backlog drain.
- Which products are computed at stations vs. centrally (the Stage D
  real-time path assumes Priority 1 summaries come from station-side
  quick-look pipelines).
- Workflow engine (Airflow/Prefect/Dagster or other), pubsub
  technology, database/catalog, storage/object-store technology,
  deployment platform.
- Push vs. pull distribution, replication topology, authentication
  policy.
- Product levels, calibration algorithms, provisional/final release
  model.

## Implementation language

Theia is a Python-based system. Component interfaces should be defined
so performance-critical kernels (e.g., calibration numerics) can be
replaced without changing contracts.
