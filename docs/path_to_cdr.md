# Path to Conceptual Design Review (CoDR)

## Six-month path to CDR: January–July 2027

- **Goal:** review-ready in June; Conceptual Design Review in July (proposed, not confirmed).
- **Runway:** January–June preparation; assumed start January 15. Confirm submission deadline in January.
- **Scope:** conceptual design and feasibility evidence—not a production DMS.

| Month (2027) | Tasks | Exit deliverables |
| --- | --- | --- |
| **Jan (from 15th)** | • Assess inherited design and gaps.<br>• Meet stakeholders and operators.<br>• Confirm scope, dates, owners, and resources. | Gap assessment; risk register; agreed review checklist and schedule. |
| **Feb** | • Draft PBS, DRD, ICDs, and metadata model.<br>• Allocate latency, retention, and recovery targets.<br>• Start prototypes and technology trades. | Draft requirements/interfaces; benchmark plan and acceptance criteria. |
| **Mar** | • Baseline requirements and boundaries.<br>• Agree science workflows and test datasets.<br>• Benchmark an end-to-end product path. | PBS/DRD baseline; first subsystem specs; initial latency/capacity results. |
| **Apr** | • Consolidate architecture.<br>• Test outages, replay, backlog, and concurrent reprocessing.<br>• Compare technologies; draft operations/security design. | Design draft; benchmark margins; trade recommendations; initial costs. |
| **May** | • Close high-risk gaps.<br>• Obtain science/interface agreement.<br>• Record decisions or PDR deferrals; reconcile artifacts. | Complete package draft; ICD status; cost, schedule, procurement, and PDR plans. |
| **Jun** | • Hold dry-run review; disposition findings.<br>• Audit traceability and consistency.<br>• Freeze, submit, and rehearse by agreed deadlines. | Controlled review package; readiness decision; owned residual risks. |
| **Jul** | • Present at CDR.<br>• Assign findings and closure dates.<br>• Update baseline and Summer 2028 PDR plan. | Board decision; action register; agreed closure/PDR plan. |

**Throughout**
- Run interface negotiations and benchmarks in parallel from February.
- Scientists own algorithms/acceptance; DMS owns integration; manager owns priorities/resources.
- Keep risks, estimates, decisions, and traceability current.
- Validate assumptions: ~309 GB/day and ~10 TB/month are **per site**; instrument complements vary.
- Apply the required 30-day station transport queue (DMS-04; [MTG-QUEUE] in `docs/high-level-reqs.md`, meeting requirement reported by Ed on 2026-12-21). Size bytes and margins against station rates; distinguish this queue from assumed ≥6-month station raw retention and confirm custody boundaries.
- Use `docs/dsa`, `docs/high-level-reqs.md`, `docs/design.md`, `docs/instruments.md`, `docs/prd.md`, `docs/roadmap.md`, `docs/starlink.md`, and `docs/trade-studies.md` as inputs; candidate figures need confirmation.

Target: **Summer 2027** (ngGONG project milestone; per `docs/dsa` the DMS must
"deliver a coherent conceptual design for Conceptual Design Review in Summer
2027"). Preliminary Design Review follows in Summer 2028; the funded design
phase ends September 2028.

Assuming an earliest start date of **January 15, 2027** and a review window of
roughly June–August 2027, the work below spans ~6–7 months. That is compressed
relative to a full-year runway, so the phasing below overlaps workstreams
aggressively and front-loads the long-lead items (ICD negotiation, benchmarks).
Priorities and the detailed schedule are to be agreed with the Software and
Controls Manager after assessing the inherited reference design and remaining
risks.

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
  Include provisioned per-site WAN capacity — primary link plus backup —
  from the TS-21 survey (`docs/starlink.md`), since the station uplink is
  the narrowest Stage B bottleneck.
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
- Per-site WAN provisioning and backup links (TS-21 in
  `docs/trade-studies.md`): terrestrial primary capacity vs. single-dish
  satellite P1 backup (~$55/month/site baseline assumption) vs. bonded
  multi-dish links capable of carrying the full ~309 GB/day volume,
  including per-country availability for non-US sites. Options and costs
  are analyzed in `docs/starlink.md`; satellite backup is a best-effort
  resilience layer, not a contracted service tier.
- On-premises/cloud/hybrid placement and deployment platform (TS-01 in
  `docs/trade-studies.md`), including processing, authoritative archive,
  catalog, delivery, recovery, and agreed ownership/support. Every
  alternative retains the required 30-day station transport queue.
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
| 0. Orientation | Jan 15 – Feb 2027 | WS1: assess inherited design, risk register, agreed schedule; confirm CoDR date and expected content |
| 1. Requirements & structure | Feb – Apr 2027 | WS2: DRD baseline, PBS, subsystem specs; WS3: ICD drafts circulated for comment; WS5 prototypes started |
| 2. Design consolidation | Apr – Jun 2027 | WS4 workflow designs with scientists; WS6 trade studies decided; WS7 ops/reliability design; WS5 benchmark results land |
| 3. Review preparation | Jun – Jul 2027 | Freeze conceptual design baseline; assemble evidence package; internal dry-run review; resolve findings |
| 4. CoDR | Jul – Aug 2027 | Present; capture and disposition review findings into the PDR plan |

### Phase 0 — Orientation (Jan 15 – Feb 2027)

Goal: know exactly what was inherited and agree what "done" looks like before
committing design effort.

Specific work:

- **Read the inherited reference design end-to-end.** Produce a written gap
  assessment: which subsystems are specified, which are sketched, which are
  absent. Score each against the CoDR evidence list above.
- **Reconcile with existing repo docs.** `docs/design.md`,
  `docs/high-level-reqs.md`, `docs/instruments.md`, and
  `docs/theia_products.md` are candidate/estimate material — mark which
  figures (cadences, ~309 GB/day/site, retention periods) are assumptions
  needing project confirmation vs. usable baselines.
- **Meet the neighbors.** Introductory working sessions with the
  data-acquisition, HLS, Data Center, and IT leads to learn their interfaces,
  expectations, and schedules. Find out who signs ICDs.
- **Meet the scientists.** Identify the algorithm owners per instrument and
  how acceptance criteria will be expressed.
- **Consult GONG/SOLIS operators.** Collect operational lessons: real
  link reliability per site, actual data volumes, failure modes, reprocessing
  history. This calibrates every later estimate.
- **Survey per-site WAN connectivity.** Record each candidate site's
  terrestrial ISP capacity and the feasibility of a diverse backup —
  satellite options (single-dish P1-survival vs. bonded full-rate),
  per-country availability/licensing, and power requirements — as TS-21
  inputs for the capacity model (`docs/starlink.md`).
- **Draft the initial risk register.** Likely top entries: unconfirmed data
  volumes (30 s cadence / 4k detectors), WAN link characterization and
  backup-path feasibility at remote sites, ICD negotiation latency,
  staffing, scope of station-side processing.
- **Set the review contract.** Confirm the CoDR date, expected content,
  format, and review-board composition with the Software and Controls
  Manager; agree the detailed schedule and priorities backward from it.
- **Stand up change control** for design artifacts before baselining
  anything.

Deliverables: gap assessment, risk register v1, agreed schedule, CoDR content
checklist.

### Phase 1 — Requirements & structure (Feb – Apr 2027)

Goal: a baselined skeleton — PBS, DRD, and ICD drafts — that later work fills
in rather than restructures.

Specific work:

- **DRD baseline.** Convert the candidate DMS-xx/DES-xx requirements in
  `docs/high-level-reqs.md` into measurable, verifiable statements with
  verification method (inspection/analysis/test/demonstration) for each.
- **Close the open values.** Get decisions on the numbers in
  high-level-reqs §4: NRT latency SLA per product, station raw retention
  (>=6 months white-paper assumption, separate from the required 30-day
  transport queue), delivery completeness thresholds, reprocessing
  turnaround expectations. Each open value needs a stakeholder with authority
  to decide; carry the reported queue duration into the controlled baseline.
- **Build the PBS.** Decompose along the stages in `docs/design.md`:
  station edge buffer/handoff, transport, ingestion gateway, processing
  (NRT + batch paths), archive/preservation, metadata & provenance catalog,
  discovery/delivery, monitoring/operations. One owner and one spec per
  element.
- **Subsystem specification templates.** Write specs for the two or three
  most constrained elements first (station interface, ingestion gateway) to
  prove the template before rolling out to the rest.
- **ICD drafts.** Produce draft ICDs for all four external boundaries
  (acquisition/station, HLS, Data Center, IT) including the product-file +
  machine-readable-metadata contract, custody-transfer checksum/ack protocol,
  and buffer purge authorization. Circulate for comment — negotiation is
  slow, so drafts go out early even if imperfect.
- **Metadata & provenance model v0.** Data contracts, product schema
  approach (registered internal-format metadata + JSON manifests, mapped
  to required community FITS headers/tables), provenance granularity, and
  validated export contracts; internal FITS/netCDF/HDF5 choices remain open.
- **Start WS5 prototypes.** Instrument candidates: transport over a
  throttled/dropped link, ingest validation throughput on representative
  FITS/netCDF/HDF5 inputs and required community FITS export, custody ledger
  mechanics. Define what each prototype must
  demonstrate and the margin it must show.
- **Begin trade-study framing (WS6).** List alternatives and evaluation
  criteria for workflow engine, storage technology, deployment platform,
  WAN transfer mechanism (TS-04), and per-site WAN provisioning/backup
  (TS-21) — analysis happens in Phase 2.

Deliverables: PBS v1, DRD baseline (under change control), subsystem spec
template + first specs, ICD drafts in review, prototype plan, trade-study
plans.

### Phase 2 — Design consolidation (Apr – Jun 2027)

Goal: turn the skeleton into a defensible design — workflows designed with
scientists, trades decided, performance margins measured.

Specific work:

- **Workflow designs per instrument (WS4).** For each instrument in
  `docs/instruments.md`: input products, calibration steps, reference
  datasets needed, quality metrics, acceptance test definition — co-authored
  or signed by the responsible scientist. Cover both latency classes
  explicitly.
- **Multi-station consistency design.** How calibration versions,
  configuration, and product identity stay coherent across 7 sites with
  non-uniform instrument complements; continuity with GONG/SOLIS series.
- **Reprocessing design.** Trigger conditions, priority vs. live load,
  provenance of reprocessed products, how pipeline evolution happens without
  disrupting operational delivery (ties to the environments plan).
- **Trade studies decided (WS6).** Complete analysis + prototype evidence
  for workflow orchestration (event-driven vs. batch per stage —
  `docs/design.md` §Event-driven vs. batch), storage technology,
  deployment platform across on-premises, cloud, and hybrid hosting
  (TS-01), WAN transfer mechanism (TS-04), and per-site WAN provisioning/
  backup (TS-21 — fold backup-link costs into the TS-01/TS-07 ledgers).
  Each decision records alternatives, measured evidence, cost sensitivities,
  ownership/support, and rationale; no downstream placement is preselected.
- **Benchmark results (WS5).** Report measured margins: NRT delivery under
  degraded bandwidth, backlog drain time after multi-hour/days outages,
  ingest validation throughput vs. the ~10 TB/month/site planning figure,
  checksum/custody overhead. Where margins are thin, feed requirements back
  to WS2 — this is expected and healthy.
- **Ops & reliability design (WS7).** Availability targets per service,
  monitoring model (completeness, backlog, product-latency dashboards),
  recovery procedures, and incorporation of allocated NSO cybersecurity
  controls with agreed IT responsibilities.
- **Environments plan.** Dev/test/ops topology, how pipeline versions are
  staged and promoted, reprocessing sandbox approach.
- **First cost pass (WS8).** Rough-order magnitude on staffing, hardware,
  and procurement; schedule for the maturation phase; contribute DMS content
  to the Software Development Plan.

Deliverables: per-instrument workflow designs with science sign-off, decision
records for all open trades, benchmark report with margin analysis, ops/
reliability design section, environments plan, ROM estimates.

### Phase 3 — Review preparation (Jun – Jul 2027)

Goal: a frozen, internally consistent package that survives hostile reading.

Specific work:

- **Consistency sweep.** Trace every DRD requirement to a PBS element and a
  verification method; check every ICD reference is consistent with the
  architecture; confirm every open risk has an owner and mitigation. This is
  where "keep PBS, DRD, and specs aligned" gets enforced mechanically.
- **Freeze the conceptual baseline.** Everything under change control;
  changes after this point need explicit disposition.
- **Assemble the evidence package.** Design description, PBS, DRD, subsystem
  specs, ICD drafts with negotiation status, trade-study decision records,
  benchmark/prototype reports, latency & capacity models, risk register,
  estimates and schedule.
- **Internal dry-run review.** Run a mock board with engineers and
  scientists not on the design thread; capture findings as review items.
- **Resolve findings.** Disposition each dry-run item: fix, defer to PDR
  with justification, or accept as documented risk.
- **Prepare presentation material** and rehearse; pre-brief the Software and
  Controls Manager and external stakeholders so there are no surprises.

Deliverables: frozen baseline, complete evidence package, dry-run findings
all dispositioned.

### Phase 4 — CoDR (Jul – Aug 2027)

- Present the conceptual design to the review board.
- Capture all Requests for Action / review findings with owners.
- Disposition findings: those affecting conceptual soundness get resolved
  immediately; the rest feed the PDR maturation plan.
- Output: approved conceptual design (conditional or clean), and the
  agreed scope for maturing interfaces, technology selections, and
  verification plans toward PDR Summer 2028.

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
