# Noware • Nothing, everywhere.

Intel(R) Core(TM) i7-7700K CPU @ 4.20GHz · Manjaro Linux · tmpfs · 2026-12-27

**Signed delivery added 17.249 ms** versus copying the same 1,433,176 B file (median of 30 paired differences). It moved 606,093–606,095 B. The trusted key was already present.

Measured 7/7 lanes with 0 failures across all blocks. Requested 000, 001, 002, 003, 004, 005, 006.

Against the same gzip bytes, signing changed recipient time by +5.34 ms across 30 pairs. The recipient verified the signature before extraction. Signing itself is producer work.

## What shipped?

`fn main() {}` plus newline (13 B) → 1,433,176 B on x86_64-unknown-linux-gnu. Build 112.474 ms. Static ELF.

SHA-256 5a165ee67437b1c03ddf27e5fd3e72fb19c7d03294b702cd92b2f74cda40c54f

## Apparent bytes

Lane | Prepared B | Installed file B | Allocated B | Other B
--- | --- | --- | --- | ---
direct | — | 1,433,176 | 1,433,600 | —
fresh-copy | 1,433,176 | 1,433,176 | 1,433,600 | —
fresh-gzip | 606,023 | 1,433,176 | 1,433,600 | tar 1,443,840 · gzip 606,023 · signature —
fresh-signed | 606,093–606,095 | 1,433,176 | 1,433,600 | tar 1,443,840 · gzip 606,023 · signature 70–72
empty-store | 494,642 | 1,433,176 | 1,433,600 | NAR closure 1,433,320
preloaded-docker | — | 1,433,176 | — | —
preloaded-compose | — | 1,433,176 | — | —

Shared preloaded image sha256:569c710164e1fae612e0cc395933118523beefd19f5cccf3efdf4ff87df9b828. Import including rootfs preparation 62.115 ms. Rootfs tar 1,443,840 B, engine size 1,433,176 B, docker save 1,454,592 B. No cold import, wire or unique layer estimate.

000 reuses its file. Fresh recipients add one executable plus inbound files for archives. Nix adds one store object plus metadata. Engine layers can be shared. Dashes mean unavailable or inapplicable.

## Recipient TTN (ms)

Condition | n | Failed | Median | Q1 | Q3 | Min | Max
--- | --- | --- | --- | --- | --- | --- | ---
fresh-copy | 30 | 0 | 1.066 | 1.025 | 1.142 | 0.950 | 1.606
fresh-gzip | 30 | 0 | 13.092 | 12.594 | 13.725 | 12.392 | 15.228
fresh-signed | 30 | 0 | 18.300 | 17.969 | 18.817 | 17.469 | 23.968
empty-store | 10 | 0 | 61.270 | 56.965 | 66.832 | 55.584 | 80.925

## Launch only • direct and preloaded (ms)

Condition | n | Failed | Median | Q1 | Q3 | Min | Max
--- | --- | --- | --- | --- | --- | --- | ---
direct | 30 | 0 | 0.580 | 0.534 | 0.599 | 0.481 | 0.640
preloaded-docker | 10 | 0 | 255.819 | 250.525 | 260.477 | 225.891 | 328.119
preloaded-compose | 10 | 0 | 302.843 | 291.441 | 305.884 | 271.778 | 329.564

## Same-block differences (ms)

Pair | n | Median | Q1 | Q3 | Min | Max | Caution
--- | --- | --- | --- | --- | --- | --- | ---
002 − 001 | 30 | 12.044 | 11.552 | 12.510 | 11.280 | 13.622 | —
003 − 001 | 30 | 17.249 | 16.871 | 17.662 | 16.519 | 22.363 | —
003 − 002 | 30 | 5.340 | 4.728 | 5.974 | 3.327 | 8.740 | —
005 − 000 | 10 | 255.223 | 249.930 | 259.861 | 225.383 | 327.556 | —
006 − 005 | 10 | 44.215 | 35.090 | 52.531 | -17.935 | 73.550 | —

## Median phases (ms)

Lane | prepare | sign | transfer | activate | verify | launch | gap | cleanup
--- | --- | --- | --- | --- | --- | --- | --- | ---
000 | — | — | — | — | — | 0.580 | — | 0.076
001 | 0.012 | — | 0.518 | 0.000 | — | 0.551 | 0.006 | 0.191
002 | 62.407 | — | 0.233 | 12.275 | — | 0.584 | 0.013 | 0.284
003 | 69.025 | 5.583 | 0.323 | 17.355 | 5.194 | 0.594 | 0.014 | 0.293
004 | 434.973 | — | 60.661 | 0.049 | — | 0.571 | 0.009 | 2.464
005 | — | — | — | — | — | 255.819 | — | 60.167
006 | — | — | — | — | — | 302.843 | — | 57.194

Sign and verify are nested. Gap is outer TTN less transfer, activation and launch. One smoke and three warm-ups excluded per lane. Quartiles interpolate at (n−1)p. Only successful pairs contribute.

## Changing the bill (median ms)

Lane | Recipient | With preparation | Also charge key setup once
--- | --- | --- | ---
001 | 1.066 | 1.080 | 1.080
002 | 13.092 | 75.804 | 75.804
003 | 18.300 | 87.303 | 96.993
004 | 61.270 | 495.729 | 495.729

Lowest displayed median for recipient alone was 001. With preparation and one key setup where applicable it was 001. Runtime acquisition remains outside both comparisons.

Disposable key generation and public export 9.690 ms. Public PEM 178 B. Authentication assumes independent key delivery. No rollback protection or key distribution measured.

## What the recipe buys

Lane | Purpose | Recipient | Service | Files | Lines
--- | --- | --- | --- | --- | ---
000 | process reference | Linux | none | — | 0
001 | relocation | Python | none | recipes/stream.py | 5
002 | one compressed file | Python + zlib | none | recipes/stream.py, recipes/archive.py | 36
003 | publisher key check | Python + zlib + OpenSSL | none | recipes/stream.py, recipes/archive.py, recipes/sign.py | 76
004 | tracked content + activation link | Nix | none | recipes/store.py | 48
005 | isolated one-shot process | Docker | local Docker engine | recipes/engine.py | 55
006 | declarative one-service lifecycle | Docker + Compose | local Docker engine | recipes/engine.py, recipes/compose.yaml | 64

Shared harness 1154 nonblank lines. Recipe counts include comments and shared modules in full. Zero external Rust crates. Prerequisite inventory partial.

## How do we know?

Successful rows require one invocation, identical installed SHA-256, exit zero, empty streams and verified cleanup. Separate fixture checks follow. These validate the adapter, not a trace of every launch.

000 · exit23, single_marker, missing, cleanup

001 · exit23, single_marker, missing, cleanup, source_removed

002 · exit23, single_marker, missing, cleanup, deterministic

003 · exit23, single_marker, missing, cleanup, modified, missing_signature, wrong_key

004 · exit23, single_marker, missing, cleanup, empty_import

005 · exit23, single_marker, missing, cleanup, state

006 · exit23, single_marker, missing, cleanup, state

## Limits

Fresh directories share caches. Local copies have no durability barrier. No network, monetary, CPU or peak memory estimate. CLI time includes launcher work. Daemon acquisition, key distribution and tool installation remain unknown. Post-exit inspection sits outside timing. Nix uses a file cache and manual link. Docker and Compose include creation, with cleanup separate. Scheduling and command boundaries can dominate this program.

One-minute system load at start/end 3.52 / 4.25 across 8 available CPUs.
