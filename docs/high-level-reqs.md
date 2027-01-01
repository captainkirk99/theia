# ngGONG DMS: Candidate High-Level Requirements

Date: 2026-12-03
Updated: 2026-12-21
Status: Independent working draft for architecture discussion, not an approved NSO baseline.

## 1. Purpose and evidence

Define candidate high-level requirements for the Data Management System (DMS) described in the NSO Data Systems Architect advertisement. Requirements below distinguish source statements from engineering deductions. They do not describe an existing implementation or claim access to internal project documents.

Sources consulted:

- **[AD]** [Local job advertisement](dsa), especially lines 2-25 and 37-43.
- **[WEB]** [NSO ngGONG project page](https://nso.edu/telescopes/nggong/), accessed 2026-12-03. Relevant sections: About ngGONG, Project Overview and Table 1, network duty-cycle caption, and benefits of a ground-based network. The page was read in a browser because direct retrieval returned HTTP 403.
- **[WP19]** [ngGONG Astro2020 white paper](ngGONG_whitepaper.pdf) (Hill et al. 2019): instrument set, cadences, site data rates, station-side processing model, partner agencies.
- **[WP22]** [Helio2024 ngGONG science white paper](pevtsov2022_nggong_helio2024.pdf) (Pevtsov et al. 2022) and companion papers in this directory: seven-site layout, per-site instrument allocation, science objectives, consumer agencies, and operational lifetime.

- **[FMT-OUTPUT]** Requirement provided by Ed on 2026-12-21: FITS is required for scientific output to the community, not for internal processing. Internal processing/storage choices remain open. Evidence category: user-provided project requirement; formal approval reference is unspecified.

Evidence labels:

- **Explicit**: Directly supported by the ad. Wording here is a proposed requirement formulation, not a quotation.
- **Derived**: Reasonably follows from the ad or public project goals; requires stakeholder validation.
- **Proposed**: Recommended engineering behavior, not established by either source.
- **User-provided**: Requirement supplied by Ed; [FMT-OUTPUT] requires community FITS output without mandating internal FITS processing/storage.
- **Meeting-reported**: Requirement communicated to Ed in a project meeting and reported by him on 2026-12-21; not inferred from public sources. [MTG-QUEUE] requires a 30-day station transport queue. The meeting date, minutes, and formal approval reference have not been supplied; reporting date is not meeting date. Capture that traceability in the controlled requirements baseline without treating the duration as an open design choice.

“Shall” identifies a candidate obligation, not project approval. All numeric acceptance thresholds marked TBD require allocation by the responsible stakeholders. Verification notes describe intended evidence, not completed tests.

## 2. Mission context and boundaries

The ad describes a six-station global network serving scientific research and near-real-time operational space-weather consumers. The public page describes a successor to GONG and SOLIS, with Doppler, magnetic-field, polarized spectral, coronal, and Sun-as-a-star observations. Table 1 is a planning input, not evidence of a frozen instrument complement or DMS product list.

The page states that a six-site network provides a 90% observing duty cycle. This is not a DMS availability or delivery SLA. Weather, daylight, instrument availability, and DMS failures must be accounted for separately.

The page describes observations over two solar magnetic cycles and operation over decades. The 2022 Helio2024 papers are more specific: Bertello et al. states ngGONG will collect observations over two Hale solar magnetic cycles, about 44 years. We adopt ~44 years as the working operational-lifetime assumption for sizing preservation, migration, and lifecycle cost, pending confirmation of the funded operating lifetime for the DMS. [WP22]

The ad specifies Conceptual Design Review in summer 2027, Preliminary Design Review in summer 2028, and design-phase funding through September 2028. The broader public page mentions PDR/FDR objectives without that schedule. Use the ad for this role's planning milestones; confirm the controlled project schedule before baselining.

### Responsibility boundaries

- Scientists own scientific algorithms and acceptance criteria. DMS owns their integration into reliable, traceable workflows. [AD:6]
- Data acquisition, High-Level Software (HLS), Data Center, IT, and DMS share interfaces and operational responsibilities that need explicit agreement. Their detailed subsystem boundaries are not public. [AD:6,13,20]
- DMS includes ingestion, processing, archival, discovery, distribution, and programmatic access. Telescope control and creation of forecasting models are not established DMS responsibilities. [AD:2,16]
- Station-side buffering, delivery acknowledgments, and custody transfer are interface concerns; their implementation owners remain TBD.

## 3. Candidate requirements

### 3.1 Acquisition interfaces and ingestion

| ID | Candidate requirement | Evidence | Verification approach |
| --- | --- | --- | --- |
| DMS-01 | The DMS shall support data ingestion from all six stations and the approved instrument/product complement, retaining source station and instrument identity. | Derived: [AD:2,13], [WEB: Project Overview, Table 1] | Interface review and representative multi-station ingest demonstration. |
| DMS-02 | The DMS shall define versioned ingestion contracts covering data structure, required metadata, transfer protocol, custody transfer, acknowledgment, error reporting, and compatibility policy with acquisition owners. | Explicit scope; contract details derived: [AD:13] | Approved ICDs and producer/consumer contract tests. |
| DMS-03 | The DMS shall detect and record incomplete, corrupt, duplicate, and out-of-order arrivals, with a defined disposition and recovery policy for each. | Derived: [AD:16-17,20] | Inject damaged, interrupted, repeated, and reordered transfers. |
| DMS-04 | Each station shall provide a persistent transport queue sized to hold 30 days of data at its allocated data rate. The DMS shall support delayed-arrival recovery after station connectivity loss, with buffering and replay responsibilities agreed across the custody boundary. | Meeting-reported duration: [MTG-QUEUE]; recovery/interface scope derived: [AD:13,17] | Verify usable queue capacity against 30 days of representative station arrivals, including allocated overhead and margins; simulate a 30-day disconnection, restart, reconnection, prioritized backlog drain, and beyond-capacity exhaustion without silent loss of unacknowledged data. |

### 3.2 Processing, calibration, and scientific quality

| ID | Candidate requirement | Evidence | Verification approach |
| --- | --- | --- | --- |
| DMS-05 | The DMS shall execute science-approved processing and calibration workflows with reference datasets, quality metrics, and acceptance tests supplied or approved by science stakeholders. | Explicit: [AD:6,14] | Reference-data regression tests against scientist-approved tolerances. |
| DMS-06 | The DMS shall support consistent products across stations and preserve scientific continuity with designated legacy datasets. | Explicit: [AD:14] | Cross-station comparison and legacy-overlap validation using agreed metrics. |
| DMS-07 | The DMS shall support the heterogeneous observation types and associated calibration dependencies selected for the approved science scope. | Derived: [WEB: Project Overview, Table 1] | Product/dependency inventory and representative workflow demonstrations. |
| DMS-08 | Each released product shall identify its quality state and applicable limitations, including missing inputs, failed quality checks, and provisional processing where permitted. | Derived: [AD:14,20] | Validate metadata and consumer behavior under degraded-input cases. |
| DMS-09 | The DMS shall support reproducible reprocessing by retaining or referencing the input identities, software versions, configuration, and calibration versions needed to regenerate a product. | Explicit goal; mechanism derived: [AD:14] | Replay a selected historical product and compare within approved tolerances. |
| DMS-10 | The DMS shall distinguish observing gaps from ingestion failures, processing failures, and delivery failures in completeness reporting. | Derived: [AD:20], [WEB: duty-cycle caption] | Simulate each gap category and inspect completeness reports. |

### 3.3 Metadata, provenance, and archive

| ID | Candidate requirement | Evidence | Verification approach |
| --- | --- | --- | --- |
| DMS-11 | The DMS shall define product identifiers, metadata schemas, and provenance relationships covering observations, derived products, processing runs, and calibration inputs. | Explicit scope; entities derived: [AD:13-14] | Schema review and end-to-end lineage queries. |
| DMS-12 | The metadata model shall represent observation time, processing time, publication time, station/instrument identity, units, and applicable coordinate and time conventions without ambiguity. | Derived: [AD:13-14,17], [WEB: multi-instrument observations] | Metadata conformance tests, including time-boundary cases. |
| DMS-13 | The DMS shall preserve approved data classes under documented retention, integrity-checking, recovery, and long-term accessibility policies. | Explicit: [AD:16,20] | Policy review, integrity audit, restore exercise, and format-readability test. |
| DMS-14 | The DMS shall distinguish product revisions and support discovery of superseded, withdrawn, and replacement products without silently changing scientific identity. | Proposed: supports [AD:14,16] | Reprocessing and correction-release demonstration. |
| DMS-15 | The design shall evaluate preservation and migration approaches appropriate to an assumed ~44-year operating lifetime and instrument evolution. | Derived: [AD:16], [WEB: lifetime, upgrades and maintenance], [WP22: Bertello et al.] | Lifecycle assessment including migration, readability, and operating costs. |

### 3.4 Discovery and delivery

| ID | Candidate requirement | Evidence | Verification approach |
| --- | --- | --- | --- |
| DMS-16 | The DMS shall provide discovery, distribution, programmatic access, and automated delivery to approved operational consumers. Community scientific outputs shall be available as FITS regardless of internal processing/storage format, preserving scientific metadata, quality state, identity, and provenance. | Explicit service scope: [AD:16]; user-provided format boundary: [FMT-OUTPUT] | End-to-end research and operational consumer demonstrations; export representative non-FITS internal products to FITS, validate with independent readers and scientist-approved comparisons, and verify delivery budgets include export/conformance checks. |
| DMS-17 | Discovery shall support selection by observation interval, station/instrument, product type, version, and quality state, subject to the approved product model. | Derived: [AD:13,16] | Query acceptance tests using representative research tasks. |
| DMS-18 | Operational delivery contracts shall define product identity, freshness, completeness, delivery semantics, and failure notification; consumer receipt shall be observable where contractually supported. | Derived: [AD:13,16-17,20] | Contract review and delivery interruption/recovery tests. |
| DMS-19 | The design shall document access and reuse policies and evaluate metadata and interfaces against FAIR principles. | Derived: [AD:16,43] | Stakeholder policy approval and FAIR-oriented design assessment. |

### 3.5 Performance, resilience, and operations

| ID | Candidate requirement | Evidence | Verification approach |
| --- | --- | --- | --- |
| DMS-20 | The design shall allocate end-to-end latency budgets by operational product class, from an agreed observation-time reference through availability at the contracted delivery boundary. | Explicit budget; boundaries derived: [AD:17] | Instrumented end-to-end benchmark; thresholds and percentiles TBD. |
| DMS-21 | The design shall model compute, storage, network, and archive growth for nominal load, peaks, delayed arrivals, reprocessing, and retained product versions, including explicit margins. | Explicit: [AD:17-18,25] | Capacity model reconciled with representative measurements. |
| DMS-22 | The DMS shall enforce workload priorities and resource limits so reprocessing, research access, and backlog recovery do not violate allocated operational delivery objectives. | Derived: [AD:17,19] | Concurrent live, backfill, reprocessing, and access stress test. |
| DMS-23 | The DMS shall expose data completeness, processing backlog, product latency, service health, and actionable failures to operators. | Explicit core; service-health detail derived: [AD:20] | Monitoring demonstration and alert injection. |
| DMS-24 | The design shall define service availability, recovery-time and recovery-point objectives, degraded modes, and responsibilities for DMS and shared infrastructure. | Explicit availability/recovery scope; objective types derived: [AD:20] | Failure-mode review and selected fault/recovery exercises. |
| DMS-25 | Ingestion, processing, publication, and delivery shall be restartable or safely replayable using durable idempotency keys and recorded outcomes, without silently duplicating or corrupting released products; external duplicate-delivery limitations shall be explicit. | Proposed: supports [AD:14,17,20] | Replay concurrent deliveries/jobs, lose receipts, interrupt workers at commit boundaries, and inject identity/content conflicts; verify single committed effects and documented consumer behavior. |
| DMS-26 | The DMS shall permit pipeline evolution and reprocessing in development/test environments without disrupting operational delivery. | Explicit: [AD:19] | Release rehearsal with operational-workload simulation. |
| DMS-27 | The DMS shall implement allocated NSO cybersecurity controls, with documented responsibility boundaries across DMS, IT, and infrastructure providers. | Explicit: [AD:20] | Control mapping, security review, and control-specific verification. |

The following reliability and evolution requirements are proposed design
commitments, not capabilities established by the public sources. Contracts
and recovery behavior are detailed in `docs/design.md`.

| ID | Candidate requirement | Evidence | Verification approach |
| --- | --- | --- | --- |
| DMS-28 | The DMS shall enforce bounded queues, admission control, and upstream backpressure, reserving resources for operational traffic and defining explicit buffer-exhaustion behavior without silent loss of unacknowledged data. | Proposed: supports DMS-04, DMS-21, DMS-22 | Saturate processing/storage while ingesting live and bulk traffic; verify throttling, overload signals, bounded resource use, custody retention, and recovery. |
| DMS-29 | The DMS shall classify permanent and transient failures, bound retries, and isolate permanently failed or retry-exhausted deliveries/jobs in durable dead-letter queues with ownership, retention, diagnostics, alerts, and audited replay. | Proposed: supports DMS-03, DMS-23, DMS-25 | Inject invalid schemas and poison jobs, exhaust transient retries, restart services, and replay corrected work without duplicates or custody loss. |
| DMS-30 | The DMS shall isolate failing dependencies and consumers using timeouts, circuit breakers, concurrency limits, and retry budgets, preserving queued work and truthful custody status. | Proposed: supports DMS-18, DMS-22, DMS-24 | Fail one dependency/consumer; verify open, half-open, and closed transitions, bounded probes, unaffected consumers, and eventual recovery. |
| DMS-31 | The DMS shall version envelope, event, product, and API schemas independently, preserve historical schemas, define compatibility/deprecation windows, and support staged upgrades and recoverable catalog migrations. | Proposed: supports DMS-02, DMS-11, DMS-15, DMS-26 | Run mixed-version producer/consumer contract tests, reject unsupported versions, read historical manifests, and rehearse migration rollback. |
| DMS-32 | The DMS shall define event-driven incremental and bounded batch orchestration, including readiness, event-time windows, late/missing-input policy, durable dispatch, reconciliation, and shared provenance/publication rules. | Proposed: supports DMS-05, DMS-09, DMS-22, DMS-25 | Reorder/duplicate events, lose a dispatch notification, interrupt a batch, and introduce late inputs; verify recovery, revisions, lineage, and live-workload isolation. |

### 3.6 Design-phase deliverables and governance

| ID | Candidate requirement | Evidence | Verification approach |
| --- | --- | --- | --- |
| DES-01 | The design effort shall maintain alignment among the conceptual design, PBS, DRD, subsystem specifications, ICDs, and verification plans under project change control. | Explicit: [AD:6,12-13,21] | Configuration audit and requirements-to-verification traceability review. |
| DES-02 | Technology and hosting decisions shall be supported by scientific, performance, cost, and operational analysis, prototypes, benchmarks, and decision records. | Explicit scope; evidence types derived: [AD:4,18] | Review decision records and representative evidence. |
| DES-03 | The design effort shall deliver a coherent conceptual design for summer 2027 review and mature designs, interfaces, selections, and verification plans for summer 2028 PDR. | Explicit: [AD:25] | Review package acceptance and finding closure. |
| DES-04 | The design effort shall demonstrate latency feasibility and margins and produce estimates, risks, procurement inputs, and a scoped execution/cost plan for final design and construction. | Explicit: [AD:21,25] | Benchmark review and cost/schedule/risk assessment. |
| DES-05 | The design effort shall incorporate experience from existing observatory operations and data-processing teams. | Explicit: [AD:15] | Operational scenarios, lessons learned, and disposition records. |

## 4. Values to establish before baselining

| Topic | Required decision or measurement |
| --- | --- |
| Product inventory | Instruments per station; raw/calibrated/derived product definitions; mandatory vs. optional operational products; dependency graph. |
| Acquisition characteristics | Dimensions, spectral channels, cadence, encoding, typical/peak bytes, station concurrency, calibration frequency, and compression constraints. |
| Operational latency | Deadline and percentile per product class; observation-time reference; delivery boundary; treatment of missing inputs and late revisions. |
| Observation quality | Science-approved tolerances, cross-station consistency metrics, calibration validity, legacy continuity criteria, and acceptable gap handling. |
| Transfer and custody | Required station transport queue duration: 30 days [MTG-QUEUE], not TBD. Establish byte capacity, overhead/growth margins, implementation ownership, acknowledgment point, retry/backpressure rules, and buffer-exhaustion policy; capture meeting/approval traceability in the controlled baseline. Keep separate from the white paper's ≥6-month raw-retention model. |
| Recovery | Availability measurement windows, planned maintenance policy, RTO/RPO by service/data class, failure domains, and acceptable degraded modes. |
| Flow and fault control | Queue byte/age limits, watermarks, reserved live capacity, retry budgets, breaker thresholds/cooldowns, DLQ ownership/retention, and replay authorization. |
| Compatibility and identity | Supported schema versions, overlap/deprecation and replay windows, deduplication retention, identity conflict rules, and migration/rollback procedures. |
| Orchestration | Event-time windows, dataset readiness/closure, late/missing-input policies, batch quotas, reconciliation frequency, and revision publication rules. |
| Archive | Retention by data class; replica/backup policy; recovery location; migration obligations; metadata and provenance retention. |
| Access | Consumers, access restrictions, publication policy, API/query needs, download concurrency, notification/subscription requirements, and delivery guarantees. |
| Scale and cost | Daily/annual ingest, processing cost, retained volume, reprocessing frequency, backlog-clearance time, growth margins, staffing, and total lifecycle cost. |
| Legacy transition | Which GONG/SOLIS datasets and interfaces require continuity; coexistence, cross-calibration, migration, and retirement responsibilities. |

The public sources reviewed do not establish a numeric DMS SLA, approved instrument cadence, daily volume, petabyte total, archive replication factor, or recovery objective. Separately, [MTG-QUEUE] establishes the meeting-reported 30-day station transport queue requirement; its byte capacity still depends on allocated station data rates and margins. The ad's preference for petabyte-scale experience is not a stated ngGONG storage requirement.

## 5. Initial sizing and latency model

Use measured or allocated inputs, not invented project numbers:

- Daily ingest = sum over stations and instruments of bytes per observation × observations per day, including auxiliary/calibration data and measured encoding effects.
- Retained capacity = retained source data + retained product versions + metadata/provenance + staging/reprocessing workspace + redundancy/backup overhead under the selected policy.
- Product latency = acquisition accumulation time + transfer/queue time + processing critical-path time + validation/publication time + contracted delivery time. Account for overlapping stages rather than blindly summing unrelated tasks.
- Backlog recovery must be modeled alongside live load. For a simplified shared queue, net drain rate = sustainable processing rate minus live arrival rate; if nonpositive, the backlog cannot clear. Real sizing must include storage and network bottlenecks and product dependencies.
- Benchmarks must state representative inputs, hardware, concurrency, fault assumptions, tail behavior, and margins. Average throughput alone does not verify deadlines.

## 6. Decisions deliberately left open

- Workflow engine, messaging system, database/catalog, storage technology, and deployment platform.
- Push vs. pull distribution, replication topology, scheduling implementation, and public authentication policy.
- Exact product levels, calibration algorithms, assimilation/forecast-model responsibilities, and whether provisional/final releases are required.

Select these through requirements analysis, prototypes, and benchmarks, not as requirements themselves. In particular, scientific capability goals on the public page do not mean DMS owns every inversion, reconstruction, or forecasting algorithm.

FITS is required as a community scientific output format, not as an internal processing or archive format [FMT-OUTPUT]. Images, spectra, maps, and scientific tables released to the community must be available as FITS; internal processing, station handoff, and archive representations remain choices evaluated by TS-03 in `docs/trade-studies.md`. Non-FITS paths must provide validated FITS export within delivery budgets while preserving scientific metadata, quality, identity, and provenance. Plain-text derived time series, JPEG/PNG + MP4 browse products, and JSON service metadata remain additional representations for their respective uses, not replacements for required scientific FITS output. See `docs/design.md`.

Hosting placement is open: compare on-premises, cloud-hosted, and hybrid processing, authoritative archive, catalog, distribution, and recovery under TS-01 in `docs/trade-studies.md`. Hardware ownership, shared services, and operating responsibilities require agreement with infrastructure owners. All alternatives retain the required 30-day station transport queue (DMS-04); cloud is not limited to distribution/backup. The white paper's local-processing model is an input to the comparison, not a hosting mandate.

## 7. Highest-value early validation

1. Review the inherited reference design, controlled requirements, product inventory, and existing operator pain points before proposing a replacement architecture.
2. Walk one priority operational product end to end with acquisition, scientists, HLS, Data Center, IT, and its external consumer. Agree on custody and latency boundaries.
3. Prototype multi-station ingestion and processing with representative sizes and calibrated science kernels. Measure critical-path latency and resource use.
4. Exercise station disconnection and delayed replay while live products remain prioritized; measure backlog drain and completeness reporting.
5. Reprocess a historical interval with changed calibration/software and demonstrate lineage, version distinction, and reproducibility.
6. Test recovery and archive restore, then compare on-premises, cloud, and hybrid architectures on lifecycle cost, recoverability, performance, staffing, and portability (TS-01). Include the required 30-day station transport queue in every alternative and evaluate cloud processing/archive authority as well as distribution/backup.

These activities should produce evidence for the requirements baseline and design reviews, not imply delivery of the full operational DMS during the funded design phase.
