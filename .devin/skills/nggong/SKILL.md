---
name: nggong
description: Domain knowledge for the ngGONG project and the Theia data management system — stations, instruments, data products, project milestones, and where the repo's docs live.
---

# ngGONG and Theia

## ngGONG

The Next-Generation Ground-Based Observing Network (ngGONG) is an NSO project:
a seven-site network, successor to GONG and SOLIS, providing
continuous solar observations for research and operational space-weather
consumers. Six observing stations (candidates: the existing GONG sites —
Big Bear CA, Mauna Loa HI, Learmonth AU, Udaipur IN possibly relocating to
Ladakh, Teide ES, Cerro Tololo CL) plus a seventh engineering site in
Boulder, CO for testing operations, calibration, and upgrades. Median
network duty cycle ~0.91-0.935. Instruments are not uniform across sites
(Pevtsov et al. 2022): all 7 get Doppler/imaging; 4 of 7 get IR vector
polarimetry; 3 of 7 get coronagraphs; 4 of 7 get Sun-as-a-star
spectrometers. Planned operations span ~44 years — two Hale solar magnetic cycles
(Bertello et al. 2022); GONG end-of-life ~FY2030.

Status: design phase, funded through September 2028. Conceptual Design Review
summer 2027; Preliminary Design Review summer 2028. Best public sources:
`docs/ngGONG_whitepaper.pdf` (2019, instrument specs and data rates) and
`docs/pevtsov2022_nggong_helio2024.pdf` (2022, site layout and science
objectives SO1-SO6). Estimated construction cost ~$208M (2022); roughly 65%
research / 35% space-weather operations.

Named operational consumers: NOAA SWPC, USAF 557th Weather Wing, NASA CCMC,
UK Met Office, Japan's NICT. GONG is designated by NOAA as national critical
infrastructure for operational space weather.

## Theia

Theia is this repository: the proposed Data Management System (DMS) for ngGONG.
It covers the scientific data lifecycle — ingestion, calibration/processing
workflows, provenance, archival, discovery, and near-real-time delivery to
research and space-weather consumers. Theia is Python-based, free and
open-source software.

Responsibility boundaries (from the NSO job ad, `docs/dsa`):

- Scientists own scientific algorithms and acceptance criteria; the DMS owns
  their integration into reliable, traceable workflows.
- Telescope control and forecasting-model creation are not DMS
  responsibilities.
- Data acquisition, HLS, Data Center, and IT share interfaces with the DMS;
  custody boundaries are interface concerns. Working assumption: Theia
  interfaces with stations at the product boundary (product files +
  machine-readable metadata); station-internal processing is out of scope.
  See the "Station interface model" section of `docs/design.md`.

## Instruments and products

Candidate instrument set: a filter-based Dopplergraph (60 s cadence, 30 s
proposed; helioseismology incl. far-side maps at 12 h cadence), a
spectrograph-based vector spectromagnetograph (multi-height photosphere +
chromosphere), H-alpha and He I 1083 nm intensity filtergraphs, white-light
(K-Cor-based) and coronal-emission-line (CoMP/UCoMP-based) coronagraphs, and
a Sun-as-a-star spectrometer (daily, R>=100,000). Estimated ~309 GB/day raw
per site (2019 baseline), ~10 TB/month — could grow with 30 s cadence or 4k
detectors. Key architectural fact: stations carry substantial local
processing and storage — sites return derived space-weather products in near
real-time and retain raw data >=6 months before discard or physical shipment
to the data center. See `docs/instruments.md`.

## Key documents

- `docs/roadmap.md` — version/sprint roadmap.
- `docs/high-level-reqs.md` — candidate high-level requirements (DMS-xx,
  DES-xx IDs) with evidence labels.
- `docs/instruments.md` — candidate instrument table and volume estimates.
- `docs/prd.md` — product requirements document for Theia.
- `docs/theia_products.md` — planned data products by instrument and
  service class.
- `docs/theia-server.md` / `docs/theia-client.md` — server architecture and
  the delivery CLI design.
- `docs/design.md` — high-level architecture sketch.
- `docs/prfaq.md` — press release + FAQ.
- `docs/ngGONG_whitepaper.pdf` — Hill et al. 2019 Astro2020 white paper;
  instrument specs, site data rates, station-processing model, partner
  agencies.
- Other white papers in `docs/` (Helio2024 decadal submissions):
  `pevtsov2022_nggong_helio2024.pdf` (updated ngGONG science case),
  `gosain2022_synoptic_studies.pdf` (synoptic context rationale),
  `bertello2022_multiheight_vector_field.pdf` (multi-height vector field
  measurements), `jain2022_far_hemisphere_seismic.pdf` (far-side
  helioseismology for space weather), `petrie2022_polar_fields.pdf`
  (polar field observation requirements; abstract only),
  `criscuoli2022_spectral_lines.pdf` (Sun-as-a-star spectral monitoring),
  `tripathy2022_subsurface_active_regions.pdf` (helioseismology of active
  regions).
- `docs/dsa` — the NSO Data Systems Architect job ad (primary source).
- `docs/plan/` — per-sprint implementation plans.

## Caveats

Quantitative figures (cadences, volumes, capacities) are public-source
estimates unless identified otherwise. The station transport queue must
hold 30 days of data at allocated station rates: this is a meeting
requirement reported by Ed on 2026-12-21 ([MTG-QUEUE], DMS-04 in
`docs/high-level-reqs.md`), not a sizing estimate. Keep it separate from the
white paper's ≥6-month local raw-retention model.

FITS is required for community scientific output, not for internal
processing or storage ([FMT-OUTPUT], DMS-16). Internal FITS/netCDF/HDF5
representations and station handoff encodings remain choices in TS-03 of
`docs/trade-studies.md`; non-FITS paths must provide validated FITS output
with scientific metadata/provenance and include export cost/latency.
Plain-text time series, JPEG/PNG + MP4 browse products, and JSON metadata
are additional interfaces, not substitutes for required scientific FITS.

Hosting is open: TS-01 compares on-premises, cloud, and hybrid processing,
authoritative archive, catalog, delivery, and recovery, retaining the
30-day local station queue in every case. Cloud is not restricted to
backup/distribution; ownership and support must be agreed with
infrastructure owners. Workflow engine, storage technology, and deployment
platform also remain open. Study effort estimates assume AI-assisted
coding with human validation; no benchmark outcomes are implied.
