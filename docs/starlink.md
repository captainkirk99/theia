# Starlink as a Station WAN Option

Starlink can serve as the station-to-data-center WAN link for remote
observing sites, though it offers no dedicated "academic" tier with
unlocked speeds. There are four practical ways to get higher uplink
throughput, depending on budget and site constraints.

## 1. Performance (Gen 3) kit + business plan

- **Higher hardware ceiling:** standard consumer dishes top out around
  35 Mbps upload, while the Starlink Performance (Gen 3) kit is rated for
  peak speeds up to 75 Mbps upload (475 Mbps download) and is engineered
  for harsh environments (-30 C to 50 C, IP67 rating).
- **Priority network access:** pairing it with a Business / Priority plan
  gives traffic higher network precedence over residential users in the
  same cell, keeping sustained uploads closer to the 20-44+ Mbps range
  rather than dipping during peak congestion.

## 2. Bonding multiple dishes (immediate high throughput)

If a single dish's 25-50 Mbps uplink is not fast enough, multiple dishes
can be aggregated into a single virtual pipe:

- **Packet-level bonding:** unlike load-balancing routers (which cap any
  single transfer to one dish), packet-level bonding splits one upload
  stream across multiple dishes simultaneously and reassembles it on a
  cloud server.
- **Hardware and software options:** Peplink SpeedFusion (Peplink router
  plus a cloud FusionHub instance) or Speedify (Linux, Windows/Mac, or
  OpenWrt routers such as the GL.iNet Flint 2).
- **Realistic gains:** bonding 2-3 dishes typically yields ~85-95% of
  their combined upload capacity (e.g., 50-100+ Mbps sustained) plus
  seamless failover during brief dish dropouts. Dishes mounted close
  together need clear sky separation so they do not obstruct each
  other's field of view.

## 3. Community Gateway (multi-gigabit institutional scale)

- **Dedicated Ka-band infrastructure:** for major observatories, field
  stations, or campus-scale facilities needing symmetrical multi-gigabit
  speeds, Starlink offers Community Gateways capable of up to 10 Gbps
  upload and download.
- **Cost:** ~$1.25M upfront buildout and ~$75,000/Gbps/month — strictly
  an institutional/grant-level infrastructure option.

## 4. Pipeline and site optimization

- **Compression and store-and-forward:** if the upload bottleneck comes
  from bursty instrument captures, buffering data on an edge node and
  applying lossless compression before transmitting smoothly over 24
  hours often beats paying for higher peak bandwidth. (This is the same
  store-and-forward model as the Stage A transport queue in
  `docs/design.md`.)
- **Radio astronomy caveat:** Starlink satellites emit unintended
  broadband RF radiation in lower VHF/UHF bands (around 150 MHz) that can
  interfere with sensitive RF receivers or radio telescopes. Not an issue
  for optical solar instruments, but relevant for co-located facilities.

## Bonded 4-dish configuration: cost estimate

Bonding 4 Starlink dishes on Business (Local Priority) service typically
costs $2,500-$9,500 upfront for hardware and $250-$2,200+/month
recurring, depending on dish model and monthly priority-data volume.

### Upfront hardware and bonding router (one-time)

Requires 4 Starlink kits (in Bypass Mode) plus a multi-WAN router capable
of packet-level bonding across 4 Ethernet inputs:

- **Option A — Standard kits (budget): ~$2,500-$2,900 total**
  - 4x Standard kits: ~$1,000-$1,400 ($249-$349 each)
  - 4-WAN bonding router: ~$1,500 (Peplink multi-orbit satellite router
    ~$1,499; Peplink Balance 310 ~$1,299). DIY alternative: ~$200-$300
    for a multi-port mini PC running OpenWrt/Linux + Speedify.
- **Option B — Performance (Gen 3) kits (field-station): ~$9,500 total**
  - 4x Performance (Gen 3) kits: ~$8,000 ($1,999 each)
  - 4-WAN bonding router: ~$1,500
- Add ~$200-$600 for mounting poles/hardware for clean sky separation.

### Monthly recurring (service + bonding tunnel)

Starlink Business (Local Priority for US/Canada) is billed per dish by
monthly Priority Data bucket. When a dish exhausts its Priority Data,
upload speed drops to 0.5 Mbps unless top-up blocks are purchased.

| Monthly priority data (4 dishes) | Plan tier per dish | 4x Business cost | Bonding tunnel | Total monthly |
| --- | --- | --- | --- | --- |
| 200 GB (~6.5 GB/day) | Business 50 GB ($55/ea) | $220 | ~$5-$15 | ~$225-$235 |
| 2 TB (~66 GB/day) | Business 500 GB ($155/ea) | $620 | ~$10-$20 | ~$630-$640 |
| 4 TB (~133 GB/day) | Business 1 TB ($280/ea) | $1,120 | ~$15-$30 | ~$1,135-$1,150 |
| 8 TB (~266 GB/day) | Business 2 TB ($530/ea) | $2,120 | ~$30-$67 | ~$2,150-$2,187 |

- **Bonding cloud endpoint:** packet-level bonding requires a cloud
  server to reassemble split packets:
  - Peplink SpeedFusion Connect: ~$40/year for 1 TB, ~$159/2 years for
    5 TB, or ~$800/year for unlimited up to 400 Mbps.
  - Self-hosted FusionHub / Linux VPS: ~$10-$40/month on AWS,
    DigitalOcean, or Vultr depending on egress bandwidth.
- **Priority data top-ups:** $25 per 50 GB or $125 per 500 GB if the
  bucket is exceeded mid-month.

### Practical tips

- Because bonding splits traffic evenly, buy the same data tier on all
  dishes so they hit their priority caps simultaneously.
- If the project already has a data center or cloud VPC with high-speed
  internet, hosting a Peplink FusionHub Solo (free license for 1 peer) or
  a Linux bonding endpoint inside that network eliminates commercial
  bonding data fees.

## Relevance to ngGONG/Theia

The ngGONG baseline is ~309 GB/day raw per site (`docs/instruments.md`),
which needs ~29 Mbps sustained to equal the arrival rate. A single dish
at 20-44 Mbps sustained is marginal (a day's data takes ~34 h at 20 Mbps,
~15.6 h at 44 Mbps); a bonded 2-4 dish setup or store-and-forward with
Priority 2 drain-as-allowed matches the Stage B priority-tiered transport
design in `docs/design.md`. The 8 TB/month priority-data tier (~266
GB/day) is roughly one site's daily volume, so P1 traffic alone could
fit a much smaller tier if P2 bulk rides slower drains or physical
shipment (TS-18).

## Starlink as WAN backup

Starlink fits the backup role well conceptually: it is physically
independent of the terrestrial ISP and telco infrastructure a primary
WAN depends on, deploys anywhere with sky view, and reaches sites (e.g.,
Cerro Tololo, Learmonth, Mauna Loa) where a second diverse terrestrial
link may not exist at any price. Two design points matter:

### What the backup must carry during an outage

The Stage A queue holds 30 days of station data (DMS-04), so a backup
link does not need to drain the full 309 GB/day — it only needs to keep
the P1 space-weather path alive while P2 raw data accumulates for later
drain or physical shipment:

- **P1 (quick-look magnetograms, Dopplergrams, compressed summaries,
  station health/telemetry):** the sources do not size this stream, but
  a few GB/day per site is a reasonable planning envelope — subsampled
  and compressed products are a small fraction of the raw volume. A
  single dish on the 50 GB/month Business tier (~$55/month) covers even
  a generous P1 estimate, with headroom for top-up blocks ($25/50 GB)
  during extended outages.
- **Partial P2 drain as a bonus:** a dish sustaining 20-44 Mbps can also
  drain ~100-270 GB/day once P1 is served, slowing backlog growth even
  if it cannot keep pace with 309 GB/day arrivals.

### Cost per site

| Configuration | Upfront | Monthly (standby/P1 only) | Role |
| --- | --- | --- | --- |
| 1x Standard kit, Business 50 GB | ~$350-$550 (kit + mount + existing router failover port) | ~$55 | P1 survival + partial P2 drain |
| 1x Performance (Gen 3) kit, Business 50 GB | ~$2,200-$2,500 | ~$55 | Same, with 75 Mbps uplink ceiling and hardened hardware |
| 4-dish bonded (Option A), Business 500 GB/dish | ~$2,500-$2,900 | ~$630-$640 | Near-full-rate backup: ~150-200 Mbps bonded uplink can carry the full daily volume |

Network-wide: a single Standard-kit backup at each of the 6 observing
sites is roughly **$2,100-$3,300 upfront plus ~$330/month total** —
trivially cheap insurance against the alternative (site dark to
space-weather consumers during ISP outages). The bonded configuration
scales to ~$15,000-$17,000 upfront and ~$3,800/month if P2 continuity
during WAN outages is also required.

### Caveats

- **Priority Data exhaustion = 0.5 Mbps.** A backup that has been idle
  for months still must have its monthly bucket; extended outages may
  need top-up blocks at $25/50 GB or $125/500 GB. Budget a few hundred
  dollars per site-month of actual failover use.
- **Shared-cell congestion.** Backup performance during a regional event
  (power loss, storms driving users onto satellite) is less predictable
  than the sustained-rate figures suggest; the Gen 3 + Priority plan
  mitigates but does not eliminate this.
- **No SLA.** Starlink is best-effort service; operational space-weather
  delivery guarantees (DMS-16) cannot contractually rest on it. It is a
  resilience layer, not a guaranteed service tier.
- **Same failure domain as weather.** Heavy precipitation degrades both
  Ku-band service and observing; correlated outages are possible.
- **Power.** Each dish draws ~75-150 W; site UPS/generator capacity must
  cover it for the backup to be useful during infrastructure failures.

### Recommendation for study

Include "Starlink single-dish P1 backup per site" as a baseline
assumption in TS-01/TS-18 cost models (~$55/month/site plus ~$500
hardware) — it is cheap enough that the interesting question is whether
any sites should instead get bonded multi-dish backup sized to carry P2
as well. For non-US sites (Learmonth AU, Udaipur/Ladakh IN, Teide ES,
Cerro Tololo CL), confirm Starlink Business availability and
regulatory/licensing status per country, which affects both feasibility
and pricing.
