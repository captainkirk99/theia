# Path to Conceptual Design Review (CoDR)

Target: **Summer 2027** (ngGONG project milestone; per `docs/dsa` the DMS must
"deliver a coherent conceptual design for Conceptual Design Review in Summer
2027"). Preliminary Design Review follows in Summer 2028; the funded design
phase ends September 2028.

Assuming a review window of roughly June–August 2027, the work below spans
~6–9 months from December 2026. Priorities and the detailed schedule are to be
agreed with the Software and Controls Manager after assessing the inherited
reference design and remaining risks.

## What CoDR must show

Per the DSA job description, a credible conceptual design package requires:

1. A coherent **DMS architecture** and subsystem designs covering ingestion,
   processing, archival, discovery, and distribution.
2. A **Product Breakdown Structure (PBS)**, **Design Requirements Document
   (DRD)**, and subsystem specifications that are mutually aligned.
3. **Interface Control Documents (ICDs)** and data contracts with data
   acquisition, HLS, Data Center, and IT — including agreed data-custody
   boundaries at the station product boundary.
4. **Measurable requirements** and verification plans.
5. **Latency budgets and capacity models** with demonstrated feasibility —
   supported by prototypes and benchmarks, not just analysis.
6. **Trade studies and decision records** for the open technology choices.
7. **Estimates, schedules, risks, and procurement inputs** — the review
   evidence package.

## Workstream breakdown

### WS1 — Assess the inherited reference design (first)

- Inventory the existing reference design: what is decided, what is assumed,
  what is missing.
- Map gaps against the responsibility list in `docs/dsa` and the candidate
  requirements in `docs/high-level-reqs.md`.
- Produce the initial risk register and agree priorities/schedule with the
  Software and Controls Manager.
- Existing repo assets to build on: `docs/design.md` (architecture sketch),
  `docs/instruments.md`, `docs/theia_products.md`, `docs/prd.md`.

### WS2 — Requirements and structure

- Baseline the DRD from `docs/high-level-reqs.md`: convert candidate DMS-xx /
  DES-xx requirements into measurable, verifiable statements.
- Resolve the "values to establish before baselining" — latency SLA numbers,
  retention periods, completeness thresholds (high-level-reqs §4).
- Build the PBS: decompose the DMS into subsystems (station interface,
  transport, ingestion gateway, processing, archive, catalog, discovery/
  delivery, monitoring — mirroring the stages in `docs/design.md`).
- Write subsystem specifications and verification plans for each PBS element.

### WS3 — Interfaces and data custody

- Draft ICDs for each shared boundary:
  - Station / data acquisition: product files + machine-readable metadata at
    the product boundary (see "Station interface model" in `docs/design.md`).
  - HLS, Data Center, IT: shared services and custody responsibilities.
- Define APIs, data contracts, and the metadata/provenance model.
- Agree custody-transfer mechanics: checksums, acknowledgments, and purge
  authorization for station buffers (the zero-data-loss mandate in
  `docs/roadmap.md` Sprint 3).

### WS4 — Processing and calibration workflows

- With scientists (who own algorithms and acceptance criteria): define
  reference datasets, quality metrics, and acceptance tests per instrument.
- Specify workflows for the two latency classes — near-real-time
  space-weather products vs. full-cadence calibrated science data.
- Address multi-station product consistency, reproducible reprocessing, and
  continuity with GONG/SOLIS datasets.
- Consult current GONG/SOLIS operations and data-processing teams to fold
  operational experience into the design.

### WS5 — Performance evidence (prototypes and benchmarks)

This is the long-lead item — it needs real measurements, so start early.

- Build the end-to-end latency budget: station edge → WAN transport →
  ingestion → processing → delivery, per latency class.
- Build the capacity model: ~309 GB/day/site raw (2019 baseline, likely
  higher), reprocessing load, delayed-arrival bursts after link outages.
- Run representative prototypes/benchmarks to validate:
  - NRT deadlines with margin under constrained bandwidth.
  - Recovery and backlog drain after connectivity loss.
  - Reprocessing throughput without disrupting operational delivery.
- The Theia repo's sprint work (server/client skeleton, SQLite catalog,
  transport CLI) feeds this evidence base.

### WS6 — Technology trade studies and hosting

Open decisions (per `docs/design.md` §"Open decisions" and `docs/dsa`):

- Workflow engine / orchestration (event-driven vs. batch per stage).
- Storage technology for archive and station buffers.
- Deployment platform details within the decided on-premises model
  (stations process locally; cloud only for distribution/backup).
- For each: alternatives, criteria (scientific, performance, cost,
  operational), analysis/prototype evidence, decision record.
- Environments plan: dev/test/ops supporting pipeline evolution and
  reprocessing.

### WS7 — Operations, reliability, and cybersecurity

- Availability targets, monitoring (data completeness, backlog, product
  latency), and recovery approach.
- Incorporate allocated NSO cybersecurity controls; agree shared operational
  responsibilities with IT and infrastructure providers.

### WS8 — Estimates, risks, and proposal inputs

- Effort and cost estimates, schedule, procurement inputs.
- Begin accumulating the DMS technical scope, execution plan, and cost basis
  for the final-design/construction proposal (needed by PDR, but the
  estimating machinery must exist at CoDR).
- Contribute the DMS sections of the Software Development Plan.

## Suggested phasing

| Phase | Window | Focus |
|-------|--------|-------|
| 0. Orientation | Dec 2026 – Jan 2027 | WS1: assess inherited design, risk register, agreed schedule; confirm CoDR date and expected content |
| 1. Requirements & structure | Jan – Mar 2027 | WS2: DRD baseline, PBS, subsystem specs; WS3: ICD drafts circulated for comment; WS5 prototypes started |
| 2. Design consolidation | Mar – May 2027 | WS4 workflow designs with scientists; WS6 trade studies decided; WS7 ops/reliability design; WS5 benchmark results land |
| 3. Review preparation | May – Jun 2027 | Freeze conceptual design baseline; assemble evidence package; internal dry-run review; resolve findings |
| 4. CoDR | Summer 2027 | Present; capture and disposition review findings into the PDR plan |

## Cross-cutting obligations

- Keep Conceptual Design, PBS, DRD, and subsystem specs **aligned** — changes
  to one propagate to the others under change control.
- Maintain controlled design artifacts; every major choice gets a decision
  record.
- Consult operations teams continuously rather than once.
- Mentor contributing engineers; lead internal technical reviews ahead of the
  formal review.

## Exit criteria for CoDR

- Coherent conceptual architecture covering the full data lifecycle.
- Baselined PBS, DRD, and subsystem specs with verification plans.
- ICD drafts agreed in principle with acquisition, HLS, Data Center, IT.
- Latency feasibility demonstrated by benchmark, with quantified margins.
- Open technology questions narrowed to decided or scheduled-for-PDR.
- Cost/schedule/risk inputs accepted as a basis for the PDR maturation phase.
