# theia

**Built into the design:** backpressure, dead-letter queues, circuit breakers,
end-to-end idempotency, schema evolution, and explicit event-driven vs. batch
orchestration. See the [architecture](docs/design.md) for the contracts and
recovery behavior. These are design commitments, not claims that the current
skeleton implementation provides them.

Theia is a proposed data management system for ngGONG, supporting multi-station solar data ingestion, calibration workflows, provenance, archival, and near-real-time delivery for research and space-weather applications. Theia is a Python-based, free and open-source system.

Quantitative figures in this repository's documents (cadences, data volumes, capacities) are public-source estimates unless explicitly identified otherwise. The **30-day station transport queue** is a meeting requirement reported by Ed on 2026-12-21, not an estimate; see [DMS-04 and evidence MTG-QUEUE](docs/high-level-reqs.md). The meeting date and formal approval reference have not been supplied.

## Documentation

- [docs/roadmap.md](docs/roadmap.md) — version and sprint roadmap
- [docs/instruments.md](docs/instruments.md) — candidate instruments and estimated data volumes
- [docs/prd.md](docs/prd.md) — product requirements
- [docs/theia_products.md](docs/theia_products.md) — data products Theia will produce
- [docs/theia-server.md](docs/theia-server.md) — the `theia` server software
- [docs/theia-client.md](docs/theia-client.md) — the `theia-client` delivery CLI
- [docs/design.md](docs/design.md) — high-level architecture sketch
- [docs/diagrams.md](docs/diagrams.md) — architecture diagrams: station clients, data-center server, whole system
- [docs/prfaq.md](docs/prfaq.md) — press release and FAQ
- [docs/high-level-reqs.md](docs/high-level-reqs.md) — candidate high-level DMS requirements
- [docs/ngGONG_whitepaper.pdf](docs/ngGONG_whitepaper.pdf) — Astro2020 white paper; instrument specs, data rates, partner agencies

## Reference papers (in docs/)

- `ngGONG_whitepaper.pdf` — Hill et al. 2019, Astro2020 (BAAS 51, 74): the founding ngGONG white paper
- `pevtsov2022_nggong_helio2024.pdf` — Pevtsov et al. 2022, Helio2024 ngGONG white paper (arXiv:2211.06712)
- `gosain2022_synoptic_studies.pdf` — Gosain/Martinez Pillet et al. 2022, Ground-based Synoptic Studies of the Sun (arXiv:2212.03247)
- `bertello2022_multiheight_vector_field.pdf` — Bertello et al. 2022, Multi-height Measurements of the Solar Vector Magnetic Field (arXiv:2209.04453)
- `jain2022_far_hemisphere_seismic.pdf` — Jain et al. 2022, Seismic Monitoring of the Sun's Far Hemisphere (arXiv:2210.01291)
- `petrie2022_polar_fields.pdf` — Petrie et al. 2022, Improving Polar Field Observations from the Ground (workshop abstract; full white paper not freely available)
- `criscuoli2022_spectral_lines.pdf` — Criscuoli et al. 2022, Ground-based Monitoring of Visible Solar Spectral Lines (arXiv:2305.07676)
- `tripathy2022_subsurface_active_regions.pdf` — Tripathy et al. 2022, Subsurface Structure and Dynamics of Solar Active Regions (arXiv:2305.07585)

## Development

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -v
```

The package installs two console scripts (currently no-op skeletons):

```bash
.venv/bin/theia-server        # starts and idles; Ctrl-C or SIGTERM to stop
.venv/bin/theia-server --version
.venv/bin/theia-client send --product-type dopplergram --product-version 1 \
    --station ml --instrument dopplergraph \
    --obs-time 2026-12-03T14:22:00Z --quality good file.fits
```
