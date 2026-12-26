# The Theia Client

Author: Edward Hartnett, Intelligent Data Design, Inc.

A high-level discussion of the `theia-client` command-line program — the
producer-side counterpart to the `theia` server (see
`docs/theia-server.md`).

## Role

`theia-client` is a simple CLI that delivers one or more product files to
a Theia server — the producer-side edge of the Stage A/B contract in
`docs/design.md`. It takes the metadata needed for the stable envelope
(see "Station interface model") plus the product file(s), packages them,
and hands them to the server — initially by writing into a designated
drop directory the server watches, later over the priority-tiered WAN
transport.

## Usage sketch

```
theia-client send \
    --uuid 3f6c2a1e-... --station ml \
    --product-type dopplergram --product-version 1 \
    --instrument dopplergraph --priority p1 \
    --obs-time 2026-12-03T14:22:00Z \
    --quality good \
    mldop261203t1422.fits.gz

# or describe a batch in a manifest
theia-client send --manifest delivery-2026-12-03.json --dir /outgoing/products/
```

## What it does

1. **Collects envelope metadata** from flags and/or a manifest file:
   delivery UUID (generated and persisted if not given), envelope schema
   identifier/version, station ID, product type and
   version, instrument, observation/processing times, priority tier
   (P1 fast path or P2 bulk), quality state, provenance reference,
   intended destination (station or data-center endpoint).
2. **Packages the delivery**: computes SHA-256 checksums and byte sizes,
   builds a JSON manifest listing the files with their envelope fields,
   and writes manifest + registered-format product files to the drop
   directory atomically (temp dir + rename), so the server never sees a
   partial delivery. The
   same manifest is the unit the station ring buffer holds during a WAN
   outage (Stage A store-and-forward).
3. **Reports the result**: exit status and a short receipt once the
   server acknowledges custody (i.e., after the gateway commits to
   durable storage); non-zero exit + retained files when acknowledgment
   fails, so the sender (a station pipeline, the ring-buffer agent, or a
   cron job) can retry — retry-safe because the gateway deduplicates by
   station + delivery UUID with stable per-file identities (custody transfer
   semantics per DMS-02/DMS-04). Reuse the persisted manifest on retries,
   including a new invocation after restart or lost receipt; generating a
   fresh UUID for each attempt would defeat idempotency. An identical retry
   returns the original outcome; conflicting content under the same identity
   is a permanent error, not an overwrite.
4. **Stays dumb about science**: it does not validate scientific content
   or format/product-specific metadata beyond what the manifest declares —
   that validation is the server's job against the product registry. The
   FITS filename above is an example, not an internal format mandate;
   supported ingress encodings are defined by the ICD/registry (TS-03).

## Failure handling and compatibility contract

These are proposed behaviors, not features of the current no-op CLI; the
shared contracts are defined in `docs/design.md` (DMS-25, DMS-28 through
DMS-32).

- **Backpressure:** the client/edge agent bounds queued bytes and concurrent
  sends, honors server overload/retry guidance, and pauses Priority 2 drains
  before consuming reserved live capacity. High/low disk watermarks drive
  pause/resume and operator alerts. Never evict unacknowledged deliveries;
  invoke the agreed exhaustion/fallback policy when local capacity runs out.
- **Retries and dead-letter queues:** transient failures use bounded
  exponential backoff with jitter. The retry owner (client or supervising
  edge agent, not both independently) tracks a durable attempt budget.
  Permanent rejection or exhaustion yields an actionable non-zero result
  and retained manifest/files; the supervising agent records them in a
  durable local DLQ/quarantine for operator review. Audit replay using the
  original identity; corrected bytes require a new identity/revision link.
- **Circuit breakers:** the supervising edge agent maintains a per-destination
  breaker across CLI invocations, defers sends while open, and makes limited
  half-open probes after cooldown. A one-shot CLI reports retry guidance;
  it must not spin indefinitely or claim custody while the endpoint is down.
- **Schema evolution:** advertise the envelope version separately from the
  product version, preserve unknown optional fields on replay, and report
  unsupported versions without repeated blind retries. Roll compatible
  readers out before writers and stage breaking contract versions at Boulder.
- A drop-directory rename means locally staged, not centrally accepted.
  Only the durable custody receipt permits sender eviction. Batch delivery
  manifests package files; they do not themselves choose batch processing
  instead of event-driven orchestration on the server.

## Design notes

- Single dependency-light Python program, installable where producers run
  (station pipelines, the engineering site, test fixtures); usable from
  cron, scripts, or a pipeline's "delivery" step.
- The drop-directory mode may use sshfs/NFS/local disk only where the
  required atomic rename and durability semantics have been verified.
  Network-partition recovery requires a persistent producer-side transport
  queue sized for 30 days of station data (DMS-04; meeting-reported
  [MTG-QUEUE] in `docs/high-level-reqs.md`), stable identities, and bounded
  retries; a remote mount alone is not an outage buffer. This queue is
  distinct from the white paper's ≥6-month station raw-retention model.
- It is deliberately symmetric with the server's ingestion component:
  whatever the envelope requires, the client must be able to express —
  no hidden fields. When the envelope is versioned, the client advertises
  the contract version it speaks.
- Later: a `theia-client status`/`query` mode hitting the discovery API,
  and a network-send mode that skips the shared filesystem.
