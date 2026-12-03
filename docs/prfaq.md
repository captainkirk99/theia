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

### What happens when a station loses connectivity?

Stations carry substantial local processing and storage — the ngGONG white
paper calls for at least six months of raw-data retention at each site, with
derived products returned in near real-time and raw data later discarded or
physically shipped to the data center. Theia supports delayed-arrival
recovery with buffering and replay across the custody boundary (DMS-04).
Live operational products remain prioritized while backlogs drain (DMS-22).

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

FITS — for all image data, spectra, and map products, matching GONG,
SOLIS, SDO/HMI, and MLSO practice, with gzip/fpack compression as used in
today's SWPC deliveries. Derived scalar time series are also distributed as
plain text, and browse products as JPEG/PNG and MP4 (see `docs/design.md`).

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

On premises everywhere. Stations run their own processing and storage (per
the ngGONG white paper's edge model), the data center runs its own ingest,
archive, and processing hardware, and every site/subsystem owns its own
computers and disks. Cloud use is limited to final public distribution and
possibly backup — never the production processing path or authoritative
archive. The design covers seven sites: six observing stations plus the
Boulder engineering site used for operational and calibration testing
(Pevtsov et al. 2022).
