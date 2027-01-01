# Theia Data Products

Author: Edward Hartnett, Intelligent Data Design, Inc.

The data products Theia will produce, as best known from the ngGONG white
papers (`docs/ngGONG_whitepaper.pdf`, `docs/pevtsov2022_nggong_helio2024.pdf`
and companions) and the products of the predecessor programs (GONG, SOLIS,
MLSO) that ngGONG replaces. Product levels, names, and file organization are
not frozen; formats follow the decisions in `docs/design.md`.

Format labels describe **community delivery**, not internal processing or
archive encodings. **FITS** is required for community scientific outputs
(images, spectra, maps, and scientific tables); **Text** is an additional
plain-text representation of derived time series; **Browse** means
JPEG/PNG/MP4; **JSON** means service/API metadata; **Unknown** denotes an
unresolved ancillary representation or packaging choice. FITS is not
required internally: TS-03 evaluates FITS/netCDF/HDF5 processing/storage
and validated export to FITS ([FMT-OUTPUT], `docs/high-level-reqs.md`).
Text/browse/JSON interfaces do not replace the scientific FITS deliverable.

Products are grouped by source instrument, then cross-instrument and
service products. "NRT" marks products with near-real-time delivery to
operational space-weather consumers.

## Dopplergraph products (all sites)

- Calibrated Doppler velocity images (Dopplergrams), full disk, ~60 s
  cadence (30 s proposed). — FITS
- Derived velocity products for helioseismology: oscillation mode
  frequencies and splitting coefficients, ring diagrams, subsurface flow
  maps (GONG pipeline precedent). — FITS (including a FITS binary-table
  representation for community scientific tables; additional text output
  and exact packaging remain open)
- Calibration frames and per-site quality metrics. — FITS
- Quicklook images and movies. — Browse

## Vector spectromagnetograph products (4 of 7 sites)

- Full-disk vector magnetograms, photosphere (Fe I 1564.8 nm) and
  chromosphere (He I 1083.0 nm), ~30 min cadence. — FITS
- Multi-height vector field products: disambiguated transverse fields
  (180-degree ambiguity resolved), free-energy/helicity proxies for active
  regions (Bertello et al. 2022). — FITS
- Zeropoint-corrected line-of-sight magnetograms. — FITS
- Quicklook images and movies. — Browse

## Intensity filtergraph products (all sites)

- Calibrated H-alpha intensity images, ~10 s cadence (1-min NRT product per
  GONG/SWPC `haf` precedent). — FITS (NRT variant fpack-compressed)
- He I 1083.0 nm intensity images, ~5 min cadence. — FITS
- Filament/prominence products derived from tunable H-alpha line-wing
  observations (erupting-filament velocity). — FITS images; any derived
  numeric catalogs Unknown
- Quicklook images and movies (NRT). — Browse

## Coronagraph products (3 of 7 sites)

- White-light polarized brightness (pB) images, 1.05-3 R_sun
  (internally-occulted) and 2.5-6 R_sun (externally-occulted), ~10 min
  cadence (K-Cor precedent: 15 s pB images at MLSO). — FITS
- Coronal emission-line products (CoMP/UCoMP precedent): intensity,
  line-of-sight Doppler velocity, FWHM line width, weighted-average Stokes
  I/Q/U/V, linear polarization, magnetic field azimuth, noise masks —
  per emission line. — FITS
- NRT CME detection/alert products (K-Cor-based alerts per Pevtsov et al.
  2022). — FITS imagery + Unknown for machine-readable alert format
- Daily average and extended-average images; quicklooks and movies. — FITS
  + Browse

## Sun-as-a-star products (4 of 7 sites)

- Daily disk-integrated high-resolution spectra (R >= 100,000) in the
  monitored spectral bands (ISS precedent: nine bands incl. Ca II H&K,
  H-alpha, He I 1083, Ca II 854.2, Na D, Mn I, C I, CN bandhead). — FITS
- Derived index time series: Ca II K and Ca II H 1-angstrom emission
  indices, other activity proxies; monthly-averaged variants (ISS
  precedent). — Text
- Quicklook plots. — Browse

## Cross-instrument and network products

- **Synoptic magnetic flux maps**: hourly, Carrington-coordinate
  cylindrical maps of the photospheric magnetic field (GONG/SWPC `zqs`
  precedent; zeropoint-corrected and uncorrected variants). NRT input to
  WSA-Enlil/ADAPT and PFSS model boundaries. — FITS
- **Heliographic remaps**: 10-min-cadence remaps of magnetic flux, temporal
  variance, continuum intensity, and contributing pixel counts per site
  (GONG/SWPC `cqe` precedent). NRT. — FITS
- **Far-side active region maps**: helioseismic (acoustic holography /
  time-distance) maps at 12 h cadence of far-hemisphere activity, for
  1-7+ day forecast extension (Jain et al. 2022). NRT. — FITS (GONG far-side
  maps are FITS); any accompanying active-region list Unknown
- **Merged multi-instrument synoptic maps**: cross-calibrated full-surface
  maps (Bertello et al. 2022 — requires per-instrument cross-calibration
  metadata). — FITS
- **Data assimilation inputs**: full-Sun boundary data packages for
  consumer heliospheric models. — FITS; packaging/delivery manifest Unknown

## Service and operational products

- Near-real-time product streams to NOAA SWPC, USAF 557th Weather Wing,
  NASA CCMC, UK Met Office, and NICT — contracted delivery with defined
  freshness and completeness (DMS-16/DMS-18). — FITS payloads (GONG/SWPC
  precedent); delivery manifests/notifications Unknown
- Quality-state metadata on every released product, incl. degraded-input
  and provisional flags (DMS-08). — FITS headers + JSON in catalog API
- Completeness reports distinguishing observing gaps from ingestion,
  processing, and delivery failures (DMS-10). — JSON (operator/dashboard);
  any published report format Unknown
- Provenance records per product: input identities, software/config/
  calibration versions for reproducible reprocessing (DMS-09). — JSON
  (catalog); also embedded FITS header history
- Revision records for superseded, withdrawn, and replacement products
  (DMS-14). — JSON (catalog)
- Operator-facing metrics: ingest completeness, processing backlog,
  product latency, service health (DMS-23). — JSON (monitoring API)

## Open questions

- Coronagraph and Sun-as-a-star product volumes are not sized in any public
  source.
- Whether the Boulder engineering site produces released products or only
  test data.
- Exact NRT product list and latency budgets per product class — to be
  allocated with consumers (DMS-20; `docs/high-level-reqs.md` section 4).
- Provisional vs. final release policy for reprocessed products.
- Formats marked Unknown above: helioseismic parameter table split
  (required FITS table representation plus any additional text output),
  filament/CME machine-readable alert formats, active-region list format,
  assimilation package manifests, published
  completeness-report format.
