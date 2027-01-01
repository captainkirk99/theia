# Theia Architecture Diagrams

Author: Edward Hartnett, Intelligent Data Design, Inc.

Three views of the architecture sketched in `docs/design.md`: the station
(edge) side, the data-center server, and the end-to-end system. All are
conceptual — technology selections marked *open* in `docs/design.md` are
shown as contracts, not implementations. Requirement IDs (DMS-xx) match
`docs/high-level-reqs.md`.

Hosting remains open under TS-01 in `docs/trade-studies.md`. Server/data-center
boxes show logical roles, not mandatory Boulder/on-premises placement.
Cloud may host processing and the authoritative archive, not just delivery
or backup. Station transport queues remain local and hold 30 days of data.
Internal processing/storage formats remain open (TS-03); community scientific
outputs must be available as FITS ([FMT-OUTPUT], DMS-16). FITS export and
validation belong to publication/delivery, even when internal files use
netCDF/HDF5. Diagram product files and validators are format-aware, not
FITS-only ingress constraints.

## 1. Station client architecture (Stage A — per observing site)

One instance of this stack runs at each of the six observing stations
(candidate GONG sites: Big Bear, Mauna Loa, Learmonth, Udaipur/Ladakh,
Teide, Cerro Tololo). The Boulder engineering site runs the same stack
configured for staging (see "Station interface model" in `docs/design.md`).

![Station client architecture](images/architecture-station.svg)

```mermaid
flowchart TB
    subgraph SITE["Observing station site (local edge buffer)"]
        subgraph INSTR["Instruments (allocation varies by site)"]
            DG["Dopplergraph<br/>all 7 sites — 60 s cadence<br/>(30 s proposed), ~173 GB/day"]
            VSM["Vector spectromagnetograph<br/>4 of 7 — 30 min cadence, ~31 GB/day"]
            HA["H-alpha + He I 1083 nm<br/>filtergraphs — all 7<br/>10 s / 5 min, ~105 GB/day"]
            CG["Coronagraphs (K-Cor / CoMP type)<br/>3 of 7"]
            SAS["Sun-as-a-star spectrometer<br/>4 of 7 — daily, R ≥ 100,000"]
        end

        subgraph HLS["Acquisition / HLS (not DMS)"]
            ACQ["Telescope & camera control<br/>data acquisition"]
            QP["Station pipelines<br/>calibration + quick-look<br/>space-weather products (NRT)"]
        end

        STAGE["Staging directory<br/>Products + JSON manifest<br/>(HLS ↔ DMS custody boundary, DMS-02)"]

        subgraph DMS["Theia edge (DMS-owned)"]
            CLI["theia-client CLI<br/>· collect envelope metadata<br/>· SHA-256 + byte sizes<br/>· build manifest<br/>· atomic temp-dir + rename"]
            AGENT["Edge ingestion agent<br/>supervises sends / retries<br/>(owns durable attempt budget)"]
            RB[("Ring buffer<br/>persistent disk queue<br/>30 days raw (DMS-04)")]
            CB["Circuit breaker<br/>per-destination"]
            LDLQ[("Local DLQ / quarantine<br/>permanent rejects +<br/>exhausted retries")]
            WM["Disk watermarks<br/>high/low pause-resume<br/>+ operator alerts"]
        end
    end

    WAN["WAN<br/>P1 fast path — NRT products (reserved capacity)<br/>P2 bulk path — full-cadence raw, drain as able"]
    DC["Data-center ingestion<br/>(Stage C gateway)"]
    SHIP["Physical disk shipment<br/>degraded-mode fallback for P2<br/>(white-paper model)"]

    INSTR --> ACQ --> QP -->|raw frames +<br/>derived products| STAGE
    STAGE --> CLI --> AGENT
    AGENT <--> RB
    AGENT --- CB
    AGENT -->|permanent failure| LDLQ
    AGENT --- WM
    AGENT -->|"P1 / P2 sends<br/>delivery UUID (persisted, reused on retry)"| WAN
    WAN --> DC
    DC -.->|custody ACK after durable commit<br/>permits local eviction| AGENT
    RB -.->|buffer exhaustion| SHIP
```

Key contracts at the station:

- **Transport queue:** 30 days of data at the allocated station data rate
  (DMS-04; [MTG-QUEUE], meeting requirement reported by Ed on 2026-12-21).
  This is distinct from the white paper's ≥6-month station raw-retention model.

- **Envelope schema (versioned, ICD):** delivery UUID, station ID,
  instrument, product type + version, processing level, observation/
  processing/publication times, priority tier (P1/P2), quality state,
  SHA-256 + size, provenance pointer, envelope schema ID/version (DMS-31).
- **Custody:** a file is evictable only after the central gateway's
  checksum-verified durable commit; a drop-directory rename means
  *locally staged*, not accepted (DMS-02/DMS-04).
- **Idempotency:** the station-scoped delivery UUID is persisted before
  first send and reused across retries and restarts; identical replays
  return the recorded outcome, conflicts are rejected not overwritten
  (DMS-25).
- **Backpressure:** bounded queued bytes and concurrent sends; honors
  server overload/retry guidance; P2 drains pause before consuming
  reserved P1 capacity.
- **Client stays dumb about science:** format/product-specific validation is
  the server's job against the product registry.
- **No `theia` server at stations** — station pipelines are owned by
  acquisition/HLS and deliver with `theia-client`.

## 2. Data-center server architecture (`theia` service, Boulder)

One long-running Python service at Boulder covering both roles:
data-center production and engineering-site staging (same stack,
different configuration). Internal boundaries are stable interfaces so
the workflow engine, database, and object store remain replaceable
(open decisions).

![Data-center server architecture](images/architecture-server.svg)

```mermaid
flowchart TB
    subgraph EXTIN["Inputs"]
        P1["Station P1 stream<br/>NRT quick-look products"]
        P2["Station P2 stream<br/>full-cadence raw"]
        MEDIA["Shipped media ingest<br/>(degraded-mode fallback)"]
        CAL["Updated calibration tables<br/>flat-fields etc."]
        REG["Engineers / scientists<br/>register product types & versions"]
    end

    subgraph THEIA["theia server"]
        subgraph GW["Stage C ingestion gateway"]
            MAN["Manifest + envelope<br/>validation (schema version)"]
            FITS["Format validation<br/>checksum · conformance ·<br/>registry-required metadata"]
            DD["Dedup / idempotency<br/>station + delivery UUID<br/>per-file identities (DMS-25)"]
            QA["QA + completeness<br/>header checks · cadence gaps ·<br/>sensor-health flags (DMS-10)"]
        end

        WORM[("Immutable WORM raw archive<br/>commit before custody ACK<br/>(DMS-02/DMS-09)")]
        OUTBOX["Transactional outbox<br/>durable work-ready events<br/>(no crash gap ingest→dispatch)"]

        subgraph DISP["Stage D workflow dispatch (behind internal job API)"]
            RT["Real-time stream workers<br/>containerized calibration<br/>event-time windows · deadlines ·<br/>provisional-output rules (DMS-05)"]
            BATCH["Batch reprocessing<br/>pinned datasets/versions ·<br/>checkpoints · window closure<br/>(DMS-19/DMS-22)"]
        end

        subgraph SVC["Cross-cutting services"]
            CAT[("Catalog + provenance DB<br/>what exists · where · lineage<br/>(DMS-09/11/12/14)")]
            PREG[("Product-type registry<br/>versioned, machine-readable")]
            ARC["Archive & storage mgmt<br/>placement · retention per class ·<br/>integrity checks (DMS-13/15)"]
            MON["Monitoring / ops<br/>completeness · backlog · latency ·<br/>health (DMS-10/23/24)"]
        end

        subgraph DIST["Distribution"]
            NRT["NRT push<br/>contracted freshness/completeness<br/>+ observable receipts (DMS-16/18)"]
            API["Discovery & retrieval API<br/>JSON/HTTPS — time, station,<br/>type, version, quality (DMS-17)"]
            BRW["Browse / quicklook serving<br/>JPEG/PNG/MP4"]
        end

        REL["Reliability layer (all boundaries)<br/>backpressure+watermarks · DLQ ·<br/>circuit breakers per dependency ·<br/>idempotent publication (DMS-28–32)"]
        SDLQ[("Durable DLQs<br/>identity · payload ref · stage ·<br/>attempt history · diagnostics")]
    end

    subgraph OUT["Consumers"]
        OPS["Operational space-weather<br/>NOAA SWPC · USAF 557th ·<br/>NASA CCMC · UK Met Office · NICT"]
        RES["Research community<br/>portal + programmatic access"]
        CLD["Optional delivery/backup tier<br/>hosting evaluated in TS-01<br/>archive/compute placement also open"]
    end

    P1 & P2 & MEDIA --> MAN --> FITS --> DD --> QA
    QA -->|commit| WORM
    WORM -->|durable ACK| DD
    QA --> OUTBOX
    OUTBOX -->|P1 work-ready events| RT
    OUTBOX -->|P2 dataset complete| BATCH
    CAL --> BATCH
    REG --> PREG
    PREG -.->|validates against| FITS
    RT & BATCH -->|products + provenance<br/>+ revisions| CAT
    RT & BATCH --> WORM
    CAT --> NRT & API & BRW
    ARC <--> WORM
    NRT --> OPS
    API & BRW --> RES
    API -.-> CLD
    REL -.->|poison / exhausted work| SDLQ
    MON -.->|metrics| GW & DISP & DIST & REL
```

Server responsibilities in order of the data path:

1. **Ingest:** verify envelope + registered-format products, deduplicate, QA, commit raw to
   WORM *before* custody ACK — unacknowledged deliveries stay the
   sender's problem.
2. **Dispatch:** outbox emits durable events; P1 triggers real-time
   workers (merged multi-station products, far-side maps — central
   only), complete P2 datasets or new calibration trigger batch runs.
   Event-driven vs. batch is an orchestration choice, not a P1/P2
   mapping.
3. **Publish:** conditional/atomic commit against durable job keys
   (inputs + software/config/calibration versions + output revision);
   late data → traceable revisions, never silent replacement (DMS-25).
4. **Serve:** NRT push to the five named operational consumers;
   discovery API + browse for research users. Distribution may be hosted
   separately from processing/archive; all placements remain open in TS-01.
5. **Operate:** completeness dashboard distinguishes observing gaps
   from ingestion/processing/delivery failures; queue depth, DLQ
   arrivals, breaker state, and reconciliation gaps are all exposed
   with owner + recovery action.

## 3. Whole-system architecture (end-to-end)

![Whole-system architecture](images/architecture-system.svg)

```mermaid
%%{init: {'themeVariables': {'fontSize': '18px'}}}%%
flowchart TB
    subgraph NET["Observing network — 6 sites"]
        STN["Big Bear · Mauna Loa · Learmonth<br/>Udaipur/Ladakh · Teide · Cerro Tololo<br/><br/>per site: instruments → HLS pipelines →<br/>edge ring buffer (30 days) + theia-client"]
    end

    subgraph WAN["Stage B — WAN transport"]
        P1["P1 fast path<br/>NRT quick-look + alerts"]
        P2["P2 bulk path<br/>raw ~309 GB/day/site"]
        SH["shipped media<br/>(degraded-mode fallback)"]
    end

    subgraph DC["Boulder — theia data center (Stages C + D)"]
        GW["ingestion gateway<br/>dedup · QA · WORM archive"]
        DP["real-time + batch processing<br/>merged / synoptic / far-side /<br/>heliographic products"]
        CAT[("catalog<br/>+ provenance")]
        ARC[("archive (host TBD)")]
        GW --> DP --> CAT
        GW --> ARC
    end

    ENG["Boulder engineering instance<br/>(new product types staged → promoted)"]

    subgraph CONS["Consumers"]
        OP["space-weather ops<br/>SWPC · 557th · CCMC<br/>Met Office · NICT"]
        RS["research community<br/>API · portal · browse"]
        CL["cloud tier<br/>(optional distribution/backup)"]
    end

    STN --> P1 --> GW
    STN --> P2 --> GW
    STN -.-> SH -.-> GW
    ENG -.->|"dev deliveries"| GW
    DP -->|"NRT push — contracted latency"| OP
    CAT -->|"discovery API (JSON/HTTPS)"| RS
    DP --> RS
    ARC -.-> CL
```

System-level notes:

- **Scale:** ~309 GB/day raw per observing site (2019 baseline, could
  2–4× with 30 s cadence / 4k detectors), ~10 TB/month/site retained
  ≥6 months at the site, ~0.7–0.8 PB/year network-wide; median network
  duty cycle ~0.91–0.935.
- **Why the edge model:** at ~8 Mbit/s average links, a day's raw data
  takes ~3.5 days to return — an unbounded backlog — so stations compute
  and ship NRT products (P1) while raw data drains opportunistically
  (P2) or travels by shipped media.
- **Central-only products** (need all stations): far-side helioseismic
  maps (12 h cadence), merged synoptic flux maps (hourly), heliographic
  remaps (10 min), assimilation inputs for WSA-Enlil/ADAPT and PFSS.
- **Custody boundary:** the product/file boundary at the station
  staging directory — station-internal processing is out of DMS scope;
  telescope control and forecasting-model creation are not DMS
  responsibilities.
- **Hosting:** on-premises, cloud, and hybrid processing/archive/catalog/
  delivery/recovery are alternatives in TS-01; ownership and support are
  open. Every alternative retains the required 30-day station transport queue.
- **Operations split:** ~65% research / ~35% space-weather operations;
  GONG is NOAA-designated national critical infrastructure, so the P1
  path is protected first under every overload rule.
