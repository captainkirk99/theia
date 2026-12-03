# Theia Design Sketch

Author: Edward Hartnett, Intelligent Data Design, Inc.

This is a high-level architecture sketch, not a committed design. It names
the major subsystems and their responsibilities. Data formats are decided
(see Data formats); remaining technology selections are listed under Open
decisions.

A key architectural input from the ngGONG white paper
(`docs/ngGONG_whitepaper.pdf`): raw ingest is ~309 GB/day per station, too
much to backhaul over typical WAN links. The white paper's model puts
substantial processing and storage at each station — sites compute derived
space-weather products and return only those in near real-time, retain raw
data for at least six months, then discard it or ship it physically to the
data center. Theia adopts this model: stations are on-premises edge
processing sites, not dumb data sources (see Hosting and ownership below;
see also DMS-04 and the custody discussion in `docs/high-level-reqs.md`).

## Subsystems

```
Stations (6 + 1 eng.)           Theia                              Consumers
┌──────────┐   custody   ┌──────────────┐   ┌──────────────┐   ┌──────────┐
│ acq/buffer│ ────────▶ │  Ingestion   │──▶│  Metadata &  │   │ research │
└──────────┘   transfer  └──────┬───────┘   │  provenance  │   │ portal/  │
                                │           │  catalog     │   │ API      │
                                ▼           └──────┬───────┘   └──────────┘
                        ┌──────────────┐           │
                        │  Processing  │           │           ┌──────────┐
                        │  & calib.    │           │           │ ops      │
                        │  workflows   │           │           │ space-   │
                        └──────┬───────┘           │           │ weather  │
                               │                  │           │ delivery │
                               ▼                  ▼           └──────────┘
                        ┌──────────────────────────────┐
                        │  Archive & preservation      │
                        └──────────────────────────────┘
                        ┌──────────────────────────────┐
                        │  Monitoring & operations     │
                        └──────────────────────────────┘
```

### Ingestion

Receives data at the custody boundary with station acquisition systems.
Implements versioned ingestion contracts (DMS-02): data structure, required
metadata, transfer protocol, custody transfer, acknowledgment, error
reporting. Detects and dispositions incomplete, corrupt, duplicate, and
out-of-order arrivals (DMS-03). Supports buffered replay after station
outages (DMS-04).

### Processing and calibration workflows

Executes science-approved workflows with reference datasets, quality
metrics, and acceptance tests supplied by science stakeholders (DMS-05).
Produces consistent products across stations (DMS-06). Every released
product carries a quality state (DMS-08). Retains inputs, software
versions, configuration, and calibration versions for reproducible
reprocessing (DMS-09). Restartable/replayable without duplicating or
corrupting released products (DMS-25).

### Metadata and provenance catalog

Product identifiers, metadata schemas, and provenance relationships across
observations, products, processing runs, and calibration inputs (DMS-11).
Unambiguous representation of observation/processing/publication time,
station/instrument identity, units, and coordinate conventions (DMS-12).

### Archive and preservation

Retention, integrity-checking, recovery, and long-term accessibility
policies per data class (DMS-13). Distinguishes revisions, superseded, and
withdrawn products (DMS-14). Evaluated for multi-decade readability and
migration (DMS-15).

### Discovery and delivery

Research-facing discovery by interval, station/instrument, product type,
version, and quality state (DMS-17). Programmatic access and automated,
contracted delivery to operational consumers with defined freshness,
completeness, and failure notification (DMS-16, DMS-18). FAIR-oriented
access and reuse policies (DMS-19).

### Monitoring and operations

Exposes data completeness, processing backlog, product latency, service
health, and actionable failures to operators (DMS-23). Enforces workload
priorities so reprocessing and research access never violate operational
delivery objectives (DMS-22). Defined availability, RTO/RPO, and degraded
modes (DMS-24).

## Station interface model

Custody transfers at the product boundary: stations hand Theia a stream of
product files plus machine-readable metadata. To survive continual science
evolution, the interface separates a stable envelope from a variable
product catalog.

**Stable envelope** (in the ICD, versioned as a whole):

- Product identity: product type, version, instrument/site, processing
  level.
- Observation time, processing time, publication time (DMS-12).
- Quality state and provisional/final flag (DMS-08).
- Checksum, byte size, filename convention.
- Provenance pointer: input identities, software/config/calibration
  versions (DMS-09).
- Delivery semantics: acknowledgment point, retry/backpressure, error
  reporting, compatibility policy (DMS-02).

**Variable part** (scientists iterate without contract changes):

- A product-type registry — a versioned, machine-readable catalog (not ICD
  prose) where registering a new product records its type name, FITS
  structure, required extra header keywords, level, and cadence. New or
  revised products are new registry entries, not contract revisions.
- Science metadata beyond the envelope lives inside FITS headers
  (self-describing files, GONG/SOLIS precedent); a small JSON manifest per
  delivery lists files + envelope fields.
- Consumers bind to product type + version; revised products ship as
  `type-vN+1` alongside `vN` under a semver-style compatibility policy.

**Staging path**: new products are registered and exercised first at the
Boulder engineering site, then promoted to production stations — matching
the site's chartered role in testing operational performance, calibration
schemes, and upgrades (Pevtsov et al. 2022).

## Data formats (decided)

- **FITS** for all image data and spectra — raw frames, calibrated images,
  magnetograms, Dopplergrams, intensity maps, coronagraph products,
  synoptic/heliographic/far-side maps, and Sun-as-a-star spectra. This
  matches every relevant precedent: GONG (incl. SWPC near-real-time
  delivery, gzip/fpack compressed), SOLIS/VSM and ISS, SDO/HMI, and
  MLSO K-Cor/CoMP/UCoMP.
- **Plain-text time series** (CSV or whitespace tables) for derived scalar
  index products, e.g. Ca II K 1-angstrom emission index records (SOLIS ISS
  precedent), alongside FITS binary tables where tabular structure matters.
- **JPEG/PNG quicklooks and MP4 movies** for browse products (GONG/SOLIS/
  MLSO precedent); these are derived products, not archive formats.
- **JSON over HTTP(S)** for the metadata/discovery API and machine-readable
  service interfaces.
- Physical transfer media for station bulk raw data: decided per site at
  deployment (the white paper's disk-shipping model), format still FITS.

## Hosting and ownership (decided)

- **On-premises processing everywhere.** Stations run their own processing
  and storage (the white paper's edge model); the data center runs its own
  ingest, archive, and processing hardware. No cloud compute or storage for
  production data processing.
- **Cloud permitted only for final distribution and possibly backup** —
  e.g., a public-facing delivery tier or an off-site backup replica, never
  the authoritative archive or processing path.
- **Everyone owns their own computers and disks.** Each site/subsystem
  (stations, data center, consumer-facing services) procures and operates
  its own hardware; Theia does not assume a centrally managed shared
  compute platform.

## Open decisions

The following are explicitly *not* decided here:

- Which products are computed at stations vs. centrally, station raw-data
  retention window, and physical transport policy (the white paper
  proposes >=6 months retention then discard or disk shipment).
- Workflow engine, messaging, database/catalog, storage technology,
  deployment platform.
- Push vs. pull distribution, replication topology, authentication policy.
- Product levels, calibration algorithms, provisional/final release model.

## Implementation language

Theia is a Python-based system. Component interfaces should be defined so
performance-critical kernels (e.g., calibration numerics) can be replaced
without changing contracts.
