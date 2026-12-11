#Theia 

Theia is a proposed data management system for ngGONG, supporting multi-station solar data ingestion, calibration workflows, provenance, archival, and near-real-time delivery for research and space-weather applications. Theia is free and open-source software.

## Version 1.0

## Version 0.6
AI!

### Sprint 1 - How Can AI Help?
- Summaries and reporting.
- Interactive status and debugging of system.
- What else?

## Version 0.5
Databases!

### Sprint 1 - SQLite
- Add SQLite to the project.
- Write init code to create a database for this app.
- On startup, the theia-server should create the database if it does not exist, or connect to it, if it exists.
- The databse should have tables: sites, products, what else?
- Create the tables but table design and contents will be in the next sprint.
- This must be accomondated in the CI.

### Sprint 2 - Tables and Fields
- We need fields for all these tables.
- Some fields, like site names, we can fill at initialization.
- We will fill up the product fields and some others with fake data for demo purposes.


## Version 0.1
Get ready for development of Theia system.

### Sprint 1 - Initial Documentation and Planning
- Create `.devin/skills/nggong/SKILL.md` capturing ngGONG/Theia domain knowledge.
- Create docs/instruments.md: candidate instrument table with estimated data formats and per-instrument daily volumes from GONG/SOLIS analogs.
- Create docs/prd.md, docs/design.md, and docs/prfaq.md (requirements drawn from docs/high-level-reqs.md; no technology selections).
- Update README with Theia summary, estimate disclaimer, and links to all docs.
- Out of scope: any implementation (Sprint 2), technology choices, confirmed instrument/volume figures.
- Plan: [docs/plan/v0.1-sprint1-initial-documentation.md](plan/v0.1-sprint1-initial-documentation.md)

### Sprint 2 - Infrastructure
- Create one `theia` package (src layout, hatchling, pyproject.toml, `.venv`) with two console scripts.
- `theia-server`: no-op daemon — logs startup, idles until SIGINT/SIGTERM, exits 0; `--version`/`--config` stubs.
- `theia-client`: no-op CLI — full `send` argument skeleton per `docs/theia-client.md`, validates and exits, delivers nothing.
- pytest suite under `test/` plus a GitHub Actions workflow (ubuntu-latest × Python 3.11–3.13) running tests and entry-point smoke checks.
- Out of scope: real ingestion, delivery, manifests, FITS validation, network endpoints.
- Plan: [docs/plan/v0.1-sprint2-infrastructure.md](plan/v0.1-sprint2-infrastructure.md)

### Sprint 3 - Two Latencies
- Two competing latency classes: Near-real-time space-weather products (strict minute-level SLAs for NOAA SWPC / operational consumers) vs. full-cadence calibrated science data (high volume, tolerant of hours-long delays during bad links).
- Asymmetric, unreliable WAN links: Remote international sites suffer intermittent drops, bandwidth throttling, and solar handoffs (as the Sun sets at one longitude and rises at the next, two or three stations overlap).
- Zero data loss mandate: Station storage is finite, so data custody must be explicitly tracked via checksums and acknowledgments before local buffers are purged.


