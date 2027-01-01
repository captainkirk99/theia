# Theia Press Release and FAQ

Author: Edward Hartnett, Intelligent Data Design, Inc.

## Press release

**FOR IMMEDIATE RELEASE — Boulder, CO**

*Theia data management system begins delivering continuous solar
observations from the ngGONG six-station network to researchers and
space-weather operators worldwide.*

The National Solar Observatory today announced that Theia, the data
management system for the Next-Generation Ground-Based Observing Network
(ngGONG), is serving calibrated solar data from all six network stations
to scientific and operational consumers.

Theia ingests observations from ngGONG's vector spectromagnetograph,
Dopplergraph, intensity filtergraphs, coronagraphs, and Sun-as-a-star
spectrometers; runs
science-approved calibration workflows; and delivers products within
minutes to space-weather forecasters while preserving every observation
with full provenance for decades of research use.

"Ground-based solar observation only works if the data system never loses
the thread — every image, from every station, traceable from detector to
archive," said the project team. "Theia makes a planet-spanning network of
telescopes behave like one dependable instrument for the scientists and
forecasters who depend on it."

Researchers can discover and retrieve data through Theia's programmatic
interfaces; operational consumers receive automated, contracted delivery
with defined freshness and completeness guarantees. Continuity with GONG
and SOLIS legacy datasets preserves long-baseline solar-cycle studies.

Theia is free and open-source software.

## FAQ

### Who consumes Theia data?

Two classes: research users (discovery, query, and bulk retrieval through
the API) and operational consumers (space-weather forecasters receiving
automated, contractually specified near-real-time delivery). The ngGONG
white papers name NOAA's Space Weather Prediction Center, the USAF 557th
Weather Wing, NASA's Community Coordinated Modeling Center, the UK Met
Office, and Japan's NICT as the operational consumers the network serves.
GONG today is NOAA-designated national critical infrastructure for
operational space weather; ngGONG inherits that role as GONG approaches
end-of-life (~FY2030).

### How fresh is the data for space-weather users?

Each operational product class carries an allocated end-to-end latency
budget, from observation time through availability at the delivery
boundary (requirement DMS-20). Specific deadlines are being allocated
during the design phase.

### How does data get from remote stations to the data center?

Two priority streams over the WAN: P1 carries the compact
near-real-time space-weather products; P2 carries full-cadence raw
data, which drains as bandwidth allows. At the 2019 baseline volume
(~309 GB/day/site) a full-rate P2 stream needs ~29 Mbps sustained —
more than many remote-site links deliver — so the design assumes
terrestrial primary links plus satellite backup (e.g., a single
Starlink Business dish per site at ~$55/month keeps P1 alive during
ISP outages; bonded dishes can carry near-full rate where no diverse
terrestrial link exists). Physical media shipment remains the fallback
for bulk raw data — GONG shipped tapes to headquarters until 2012. See
`docs/design.md` Stage B and `docs/starlink.md`.

### What happens when a station loses connectivity?

Each station runs a disk-backed ring buffer (Stage A in `docs/design.md`)
sized to hold 30 days of data at the allocated station data rate
(DMS-04; meeting requirement reported by Ed on 2026-12-21, recorded as
[MTG-QUEUE] in `docs/high-level-reqs.md`). This transport queue is separate
from the white paper's ≥6-month station raw-retention model. When
connectivity returns, live space-weather frames preempt backlog drains so operational latency never degrades while history
catches up (DMS-22). Because the backup link is sized for P1, a
terrestrial ISP outage need not become a connectivity loss for
operational consumers at all. For longer outages, bulk raw data can
still be physically shipped to the data center, per the ngGONG white
paper model.

### How is data quality handled?

Every released product identifies its quality state and limitations,
including missing inputs and failed quality checks (DMS-08). Products
processed provisionally are labeled as such.

### Can a product be reprocessed?

Yes. Theia retains the input identities, software versions, configuration,
and calibration versions needed to regenerate a product (DMS-09).
Reprocessed products are tracked as revisions — superseded and withdrawn
products remain discoverable without silently changing scientific identity
(DMS-14).

### What happens to GONG and SOLIS data?

Theia is designed for scientific continuity with designated legacy
datasets (DMS-06). Which specific GONG/SOLIS datasets and interfaces
require continuity is an open decision (see `docs/high-level-reqs.md`
section 4).

### What format is the data in?

Community scientific outputs must be available as FITS, including images,
spectra, maps, and scientific tables. FITS is not mandated for internal
processing or storage: TS-03 compares FITS, netCDF, HDF5, and mixed-format
paths, including validated FITS export and its cost/latency. Compression and
packaging must meet consumer contracts. Derived scalar time series may also
be distributed as plain text, browse products as JPEG/PNG and MP4, and
service metadata as JSON; these are not substitutes for required scientific
FITS output. See `docs/design.md` and [FMT-OUTPUT] in `docs/high-level-reqs.md`.

### Is Theia open source?

Yes. Theia is free and open-source software.

### How much data does Theia handle?

The ngGONG white paper estimates ~309 GB/day of raw data per station on a
clear 12-hour day (~173 GB Doppler velocity, ~105 GB intensity, ~31 GB
vector magnetograms), roughly 10 TB/month per site — before coronagraph
and Sun-as-a-star data, which are not sized in the white papers, and
before possible increases from a proposed 30 s Doppler cadence or 4k
detectors. See `docs/instruments.md`.

### Where does Theia run?

Hosting placement is open. TS-01 in `docs/trade-studies.md` compares
on-premises, cloud, and hybrid processing, authoritative archive, catalog,
distribution, and recovery. All alternatives retain the required 30-day
station transport queue. Ownership and support arrangements must be agreed
with infrastructure owners; cloud is not restricted to distribution or
backup. Selection depends on measured latency/connectivity, recovery,
lifecycle cost, staffing, controls, and portability. The observing network
has six stations plus the Boulder engineering site for operational and
calibration testing (Pevtsov et al. 2022); that layout alone does not decide
the physical location of downstream DMS services.
