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
   delivery UUID (generated if not given), station ID, product type and
   version, instrument, observation/processing times, priority tier
   (P1 fast path or P2 bulk), quality state, provenance reference,
   intended destination (station or data-center endpoint).
2. **Packages the delivery**: computes SHA-256 checksums and byte sizes,
   builds a JSON manifest listing the files with their envelope fields,
   and writes manifest + FITS files to the drop directory — atomically
   (temp dir + rename) so the server never sees a partial delivery. The
   same manifest is the unit the station ring buffer holds during a WAN
   outage (Stage A store-and-forward).
3. **Reports the result**: exit status and a short receipt once the
   server acknowledges custody (i.e., after the gateway commits to
   durable storage); non-zero exit + retained files when acknowledgment
   fails, so the sender (a station pipeline, the ring-buffer agent, or a
   cron job) can retry — retry-safe because the gateway deduplicates by
   UUID (custody transfer semantics per DMS-02/DMS-04).
4. **Stays dumb about science**: it does not validate FITS content or
   product-type-specific keywords beyond what the manifest declares —
   that validation is the server's job against the product registry.

## Design notes

- Single dependency-light Python program, installable where producers run
  (station pipelines, the engineering site, test fixtures); usable from
  cron, scripts, or a pipeline's "delivery" step.
- The drop-directory mode works across sshfs/NFS/local disk and survives
  network partitions — the directory *is* the buffer (DMS-04), and the
  client can keep retrying until acknowledged.
- It is deliberately symmetric with the server's ingestion component:
  whatever the envelope requires, the client must be able to express —
  no hidden fields. When the envelope is versioned, the client advertises
  the contract version it speaks.
- Later: a `theia-client status`/`query` mode hitting the discovery API,
  and a network-send mode that skips the shared filesystem.
