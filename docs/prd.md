# Theia Product Requirements Document

Author: Edward Hartnett, Intelligent Data Design, Inc.

## Purpose

Theia is the proposed Data Management System (DMS) for ngGONG, the
next-generation six-station ground-based solar observing network. This PRD
defines what Theia must do for the project to succeed. Quantitative
figures are public-source estimates unless explicitly identified otherwise.
The 30-day station transport queue is a meeting requirement reported by Ed
on 2026-12-21, recorded as [MTG-QUEUE] under DMS-04 in
`docs/high-level-reqs.md` (see also README).

## Background

ngGONG succeeds GONG and SOLIS as NSO's global solar observing network. Per
the Helio2024 science white paper (Pevtsov et al. 2022), the network is
seven sites: six observing stations (candidates: the existing GONG sites —
Big Bear CA, Mauna Loa HI, Learmonth AU, Udaipur IN, Teide ES, Cerro Tololo
CL) plus a seventh engineering site in Boulder, CO used for operational,
calibration, and upgrade testing. Instruments are distributed non-uniformly
across sites (see `docs/instruments.md`). GONG itself is expected to reach
end-of-life around FY2030 and is NOAA-designated national critical
infrastructure, so continuity of its operational products is a hard
constraint, not a preference. The DMS supports the data lifecycle from
ingestion through archival and user access, serving researchers and
near-real-time operational consumers — named across the white papers as
NOAA SWPC, the USAF 557th Weather Wing, NASA CCMC, UK Met Office, and
Japan's NICT. The project is in a funded design phase through September
2028, targeting CoDR summer 2027 and PDR summer 2028, with operations
planned for ~44 years — two Hale solar magnetic cycles (Bertello et al.
2022).

## Goals

1. Ingest all data from all six stations reliably, including delayed arrival
   after station connectivity loss (DMS-01 through DMS-04).
2. Execute science-approved calibration and processing workflows that
   produce consistent products across stations and continuity with
   designated GONG/SOLIS legacy datasets (DMS-05 through DMS-10).
3. Preserve data and full provenance for multi-decade scientific use
   (DMS-11 through DMS-15).
4. Provide discovery, programmatic access, and automated near-real-time
   delivery to operational consumers (DMS-16 through DMS-19).
5. Meet allocated latency budgets and capacity targets with explicit
   margins, observability, and defined recovery behavior (DMS-20 through
   DMS-32).
6. Produce the design-phase deliverables (requirements, ICDs, verification
   plans, decision records) for CoDR 2027 and PDR 2028 (DES-01 through DES-05).

## Non-goals

- Telescope control and data acquisition internals — owned by other
  subsystems; Theia defines the custody interface.
- Scientific algorithms themselves — scientists own algorithms and
  acceptance criteria; Theia owns their integration.
- Forecasting/space-weather prediction models — not a DMS responsibility.
- Selecting internal implementation technologies in this document —
  internal processing/archive formats (FITS/netCDF/HDF5), on-premises/cloud/
  hybrid hosting, workflow, storage technology, and deployment choices remain
  open. Community scientific outputs must be available as FITS [FMT-OUTPUT];
  that delivery requirement does not mandate FITS internally. Evaluate
  internal choices through TS-03 and TS-01 in `docs/trade-studies.md`.

## Functional requirements

The authoritative candidate requirements live in
`docs/high-level-reqs.md` sections 3.1-3.6 (DMS-01 through DMS-32, DES-01
through DES-05). Highlights by area:

- **Ingestion**: versioned ingestion contracts; detection of incomplete,
  corrupt, duplicate, and out-of-order arrivals; a required 30-day station
  transport queue and buffered replay after outages (DMS-04, [MTG-QUEUE]).
  Per the white paper, stations may hold substantial local processing and storage (>=6 months raw retention, products returned in
  near real-time), so the custody interface must support station-side edge
  processing as well as raw transfer. The WAN path itself is a single point
  of failure for operational delivery: ~29 Mbps sustained is needed to
  return the full baseline volume, so each site needs a provisioned primary
  link plus an independent backup (satellite options analyzed in
  `docs/starlink.md`) able to keep the P1 space-weather path alive during
  ISP outages, with physical media shipment — the model GONG used until
  2012 — as the fallback beyond queue capacity.
- **Processing**: science-approved workflows with reference datasets and
  acceptance tests; quality state on every released product; reproducible
  reprocessing with retained inputs, versions, and configuration.
- **Metadata & archive**: product identifiers, provenance schema,
  retention and integrity policies, revision/supersession tracking.
- **Discovery & delivery**: query by interval, station, product, version,
  quality state; required FITS availability for community scientific outputs
  independent of internal encoding ([FMT-OUTPUT], DMS-16); contracted
  operational delivery with observable receipt. Validate export fidelity and
  include export latency/resources in delivery and capacity budgets.
- **Operations**: latency budgets per product class; workload prioritization
  so reprocessing never violates operational delivery; completeness,
  backlog, and latency visibility for operators.

### Reliability, evolution, and orchestration

The proposed design builds in backpressure, dead-letter queues, circuit
breakers, end-to-end idempotency, schema evolution, and explicit event-driven
vs. batch orchestration (DMS-25, DMS-28 through DMS-32). These are design
requirements, not implemented features of the current skeleton.

- Bound queues and concurrency, propagate overload to producers, and throttle
  bulk/reprocessing work before consuming reserved operational capacity.
  Retain unacknowledged data and define an explicit buffer-exhaustion policy.
- Use bounded transient retries; quarantine invalid or retry-exhausted work
  in durable, operator-owned dead-letter queues with audited replay. Isolate
  failing dependencies/consumers with timeouts and circuit breakers.
- Persist stable delivery and job identities across restarts; identical replay
  converges on recorded outcomes. Conflicting content is rejected; scientific
  corrections receive new revisions. State external consumer deduplication
  limits rather than claiming universal exactly-once delivery.
- Version envelope, event, product, and API schemas independently, retain
  historical definitions, and rehearse compatible rollout and migration
  rollback before production upgrades.
- Use events for low-latency incremental dispatch and batch workflows for
  bounded windows, dataset assembly, and reprocessing. Both share science
  steps and provenance; readiness, late-input revisions, durable dispatch,
  and live/batch resource isolation are explicit contracts.

Acceptance includes overload and dependency-outage tests, poison-message
isolation/replay, crash-boundary duplicate tests, mixed-schema contract tests,
and late/out-of-order event and interrupted-batch recovery. Thresholds and
support windows remain TBD; see `docs/design.md` for mechanisms and
`docs/high-level-reqs.md` for verification traceability.

## Success metrics

- Candidate requirements reviewed and accepted as the basis for the DMS
  requirements baseline.
- Instrument inventory and sizing model reconciled with at least one
  end-to-end prototype measurement (per `docs/high-level-reqs.md` section 7).
- CoDR 2027 package accepted; findings tracked to closure.

## Open questions

All "values to establish before baselining" in
`docs/high-level-reqs.md` section 4 remain open: product inventory,
acquisition characteristics, latency deadlines, quality tolerances,
custody boundaries, recovery objectives, retention, access policy, scale
and cost, and legacy transition scope. Per-site WAN provisioning —
primary link capacity, backup link technology (single-dish vs. bonded
satellite), and which sites require P2 continuity during WAN outages —
is an open decision tracked in `docs/design.md` and `docs/starlink.md`.
