# The Theia Client

Author: Edward Hartnett, Intelligent Data Design, Inc.

A high-level discussion of the `theia-client` command-line program — the
producer-side counterpart to the `theia` server (see
`docs/theia-server.md`).

## Role

`theia-client` is a simple CLI that delivers one or more product files to a
Theia server. It takes the metadata needed for the stable envelope (see
"Station interface model" in `docs/design.md`) plus the product file(s),
packages them, and hands them to the server — initially by writing into a
designated drop directory the server watches, later optionally over a
network API.

## Usage sketch

```
theia-client send \
    --product-type dopplergram --product-version 1 \
    --site ml --instrument dopplergraph \
    --obs-time 2026-12-03T14:22:00Z \
    --quality good \
    mldop261203t1422.fits.gz

# or describe a batch in a manifest
theia-client send --manifest delivery-2026-12-03.json --dir /outgoing/products/
```

## What it does

1. **Collects envelope metadata** from flags and/or a manifest file:
   product type and version, site/instrument, observation/processing
   times, quality state, provenance reference, intended destination
   (station or data-center endpoint).
2. **Packages the delivery**: computes checksums and byte sizes, builds a
   JSON manifest listing the files with their envelope fields, and writes
   manifest + FITS files to the drop directory — atomically (temp dir +
   rename) so the server never sees a partial delivery.
3. **Reports the result**: exit status and a short receipt once the server
   acknowledges custody; non-zero exit + retained files when
   acknowledgment fails, so the sender (a station pipeline or a cron job)
   can retry — custody transfer semantics per DMS-02/DMS-04.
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
