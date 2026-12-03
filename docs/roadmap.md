#Theia 

Theia is a proposed data management system for ngGONG, supporting multi-station solar data ingestion, calibration workflows, provenance, archival, and near-real-time delivery for research and space-weather applications. Theia is free and open-source software.

## Version 1.0

## Version 0.5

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
- Create a no-op python server called "theia" which will manage the data system.
- Add a .venv and toml file.
- Add a CI workflow to excersize the server.

