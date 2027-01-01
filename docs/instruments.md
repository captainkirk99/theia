# ngGONG Candidate Instruments and Data Volumes

Author: Edward Hartnett, Intelligent Data Design, Inc.

The instrument complement for ngGONG is not frozen. The table below combines
the two primary public sources: the Astro2020 white paper
(`docs/ngGONG_whitepaper.pdf`, Hill et al. 2019), which specifies cadences,
spectral lines, and site data rates; and the Helio2024 science white paper
(`docs/pevtsov2022_nggong_helio2024.pdf`, Pevtsov et al. 2022), which updates
the network to seven sites and distributes instruments across them by science
objective. Supporting observational requirements come from the companion
Helio2024 papers listed in the README. All figures are planning estimates.

## Network layout (Pevtsov et al. 2022)

- Six observing stations — initial consideration to the existing GONG sites
  (Big Bear CA, Mauna Loa HI, Learmonth AU, Udaipur IN [possibly relocating
  to Ladakh], Teide ES, Cerro Tololo CL) — plus a seventh **engineering site
  in Boulder, CO** used to test operational performance, updated calibration
  schemes, and instrument upgrades.
- Instrument allocation is **not uniform** (Pevtsov 2022 cost baseline):
  - All 7 sites: helioseismology (Doppler), broadband imaging, H-alpha
    Doppler velocity.
  - 4 of 7 sites: full-disk IR polarimetry (vector magnetic field,
    photosphere and chromosphere).
  - 3 of 7 sites: coronagraphic instruments.
  - 4 of 7 sites: Sun-as-a-star instrumentation.

## Candidate instrument table

| Instrument | Observation type | Sites | Community output format | Cadence | Detector | Spectral detail | Est. daily volume |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dopplergraph (filter-based, e.g. Fabry-Perot) | Full-disk Doppler velocity for helioseismology and far-side mapping | All 7 | FITS | 60 s (2019); 30 s proposed (Tripathy 2022) | 2048x2048; 4k for 1 arc-sec synoptic work | >=3 lines (Ni I 676.8, Fe I 617.3, plus a Lande g=0 line such as Fe I 709.0/553.4 nm; Ca II 854.2 nm candidate for chromosphere), 10 samples/line | ~173 GB (60 s, 16-bit) |
| Vector spectromagnetograph (VSM, spectrograph-based) | Full-disk vector magnetic field, photosphere and chromosphere (multi-height) | 4 of 7 | FITS | 1 image / 30 min (slower cadence acceptable per Tripathy 2022) | 2048x2048 | >=2 lines (Fe I 1564.8 nm photospheric, He I 1083.0 nm chromospheric), 20 samples/line | ~31 GB |
| H-alpha intensity/Doppler filtergraph | Full-disk intensity; tunable to line wings for erupting-filament velocity | All 7 | FITS | 1 image / 10 s | 2048x2048 | H-alpha, 3 spectral points | ~105 GB combined with He I |
| He I 1083.0 nm intensity filtergraph | Full-disk intensity | All 7 | FITS | 1 image / 5 min | 2048x2048 | He I 1083.0 nm | (included above) |
| Coronagraph, white light (K-Cor based) | Polarized brightness, halo-CME detection | 3 of 7 | FITS | 1 image / 10 min | 2048x2048 | Polarized white light; two designs span 1.05-3 and 2.5-6 R_sun | Not sized in sources |
| Coronagraph, coronal emission lines (CoMP/UCoMP or ChroMag-type polarimeter) | Coronal magnetic topology and plasma properties | 3 of 7 | FITS | TBD | TBD | Coronal emission lines | Not sized in sources |
| Sun-as-a-star spectrometer | Disk-integrated high-resolution spectra (Ca II H&K priority proxy) | 4 of 7 | FITS | ~daily, low cadence | Spectrograph | R >= 100,000 (SOLIS ISS: R~300,000) | Small (~GB/day) |
| **Total per observing site (2019 baseline)** | | | | | | | **~309 GB/day** |

Volume caveat: the 309 GB/day figure is from the 2019 white paper for a
12-hour clear day at 60 s Doppler cadence with 2048x2048 detectors. The 2022
papers propose 30 s cadence and possibly 4k detectors for synoptic work —
either change could roughly double or quadruple that figure at affected
instruments. Coronagraph and Sun-as-a-star volumes are not sized in any
public source. Network total at the 2019 baseline: ~10 TB/month/site,
~0.7-0.8 PB/year across six observing sites.

## Derived products

Site/central processing produces: helioseismology products, far-side active
region maps (12-hour cadence; needs ~85% duty cycle — GONG achieves 93.5%),
vector magnetograms, intensity time series, synoptic magnetic flux maps for
WSA-Enlil/ADAPT and PFSS model boundaries, and near-real-time space-weather
products (including K-Cor-based CME alerts). Products are a much smaller
volume than raw data.

## Data handling model (2019 white paper)

- Each site carries substantial local processing and storage: sites compute
  space-weather products and return those in near real-time; raw data
  accumulates at ~10 TB/month and is retained at the site for at least six
  months, then discarded or physically shipped to the data center.
- Separate current transport requirement: each station's transport queue
  must hold 30 days of data at the allocated station data rate (DMS-04;
  [MTG-QUEUE] in `docs/high-level-reqs.md`, meeting requirement reported by
  Ed on 2026-12-21). This does not replace or establish approval of the
  white paper's ≥6-month raw-retention model above.
- Rationale: at ~8 Mbit/s (2019 average internet speed), one day of raw data
  takes ~3.5 days to return — an unbounded backlog.

## Observational requirements from the 2022 companion papers

- **Tripathy et al.**: full-disk simultaneous Doppler + vector magnetic
  field photosphere-to-chromosphere at ~2 arc-sec; ~30 s Doppler cadence
  (time-distance work needs continuous ~8 h runs); 20-40 cm apertures for
  velocity/polarimetric sensitivity; 4k detectors for 1 arc-sec synoptic
  observations.
- **Bertello et al.**: vector field at multiple heights (photosphere +
  chromosphere), cadences of minutes; robust 180-degree ambiguity
  resolution; cross-calibration for merged multi-instrument synoptic maps.
- **Jain et al.**: far-side helioseismic maps at 12 h cadence for 1-7+ day
  space-weather forecast extension; needs ~85% network duty cycle.
- **Criscuoli et al.**: daily disk-integrated spectra at R >= 100,000 with
  high photometric stability over solar-cycle timescales; Ca II H&K
  monitoring is the highest-priority proxy.
- **Petrie et al.**: polar fields are transverse-field-dominated and
  photon-starved — requires >=0.5 m aperture (ngGONG's 50-cm feed) and IR
  lines for adequate sensitivity.

## Sources and assumptions

- `docs/ngGONG_whitepaper.pdf` — cadences, spectral lines, 309 GB/day site
  rate, station-processing model, site list.
- `docs/pevtsov2022_nggong_helio2024.pdf` — 7-site layout, instrument
  allocation per site, science objectives SO1-SO6, ~$208M construction
  estimate, 65% research / 35% operations split, GONG end-of-life ~FY2030,
  ~44-year operational lifetime (Bertello et al. 2022).
- Companion Helio2024 papers in `docs/` — observational requirements above.
- FITS is required for community scientific output, not for internal
  processing or storage ([FMT-OUTPUT] in `docs/high-level-reqs.md`). The
  instrument table's FITS entries describe community output representations,
  not mandated acquisition, handoff, processing, or archive encodings.
  TS-03 evaluates internal FITS/netCDF/HDF5 choices and FITS export costs.
  Derived scalar time series may also be distributed as plain text, and
  browse products as JPEG/PNG and MP4; these do not replace required
  scientific FITS output. See `docs/design.md`.
- Operational consumers named across the papers: NOAA SWPC, USAF 557th
  Weather Wing, UK Met Office, Japan's NICT, NASA CCMC. GONG is designated
  by NOAA as national critical infrastructure for operational space weather.
