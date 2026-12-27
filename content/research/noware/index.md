+++
title = "Noware"
description = "Nothing, everywhere."
path = "noware"
draft = false
weight = 12

[extra]
accession = "012"
department = "experimental-software-engineering"
status = "in-progress"
featured = false
question = "What does it cost to deliver a program that does nothing?"
finding = "On one Linux machine, a signed archive moved 58% fewer bytes than a file copy and took 17.2 milliseconds longer to deliver."
summary = "We wrote 13 bytes of Rust, built the program once and timed seven ways to get it to quit."
start_date = "2026-12-27"
figure_number = "12"
figure_title = "Time to Nothing"
figure_asset = "illustrations/noware.svg"
figure_alt = "Median local delivery through exit took 1.07 ms for a file copy, 13.09 ms for gzip and 18.30 ms for signed gzip. Each had 30 trials."
caption = "30 trials per method"
width = 900
height = 600
guide_links = [{ label = "See the measurements", target = "delivery" }, { label = "Repeat the experiment", target = "reproduction" }]
related = ["anyware", "bloodwork"]
+++

The application is complete.

```rust
fn main() {}
```

With the final newline, the source occupied 13 bytes. The Rust compiler returned a 1,433,176-byte executable. It included the runtime, kept its symbols and needed no shared libraries. We used the same executable throughout.

## Delivery

We put a producer and a recipient on the same machine. We started the clock when the recipient began copying a prepared file. We stopped it when the program exited successfully. We called the interval **Time to Nothing**.

| Method | Prepared bytes | Median time | Trials |
| --- | ---: | ---: | ---: |
| File copy | 1,433,176 | 1.07 ms | 30 |
| Gzip archive | 606,023 | 13.09 ms | 30 |
| Signed gzip archive | 606,093–606,095 | 18.30 ms | 30 |
| Nix file cache | 494,642 | 61.27 ms | 10 |

The smaller archive did get across faster. Copying it took 0.23 ms at the median, down from 0.52 ms for the executable. Unpacking it took 12.28 ms. We had saved three tenths of a millisecond and spent twelve.

Nix had the smallest package here. It imported one tracked object into an empty local store. We made a link to the installed file and ran it. The byte count includes the compressed object and cache metadata.

### What did the signature buy?

We signed the exact gzip bytes. The recipient already had a trusted copy of the public key. OpenSSL rejected an altered archive, a missing signature and a signature checked with the wrong key. None reached extraction.

The signature occupied **70 to 72 bytes**. Receiving and verifying the signed package added **5.34 ms** over the unsigned one. The middle half of the differences ran from 4.73 to 5.97 ms. Compared with a plain file copy, the signed package added 17.25 ms. We calculated each difference inside a randomized block, then took the median of 30 differences.

The producer also spent time. Preparing a signed archive took 69.03 ms at the median, including 5.58 ms to sign it. A publisher can do that once and send the result to many recipients.

## What if it was already there?

We started a fresh process from an existing executable or a preloaded image. Docker and Compose shared one image, one numeric user and the same entrypoint. Each created one container with networking disabled. We timed through exit and measured cleanup separately.

| Launch | Median time | Trials |
| --- | ---: | ---: |
| Direct | 0.58 ms | 30 |
| Docker | 255.82 ms | 10 |
| Compose | 302.84 ms | 10 |

Compose added a median 44.22 ms across ten pairs. The differences ranged from 17.93 ms faster to 73.55 ms slower. Docker provided process isolation. Compose described the service and waited for its exit. The daemon was running before we arrived.

## Did it run?

A broken launcher can also produce no output. We substituted a program that printed one marker and exited with status 23. Every method returned 23 and one marker. Each also failed with the executable missing. We then put the original program back.

All 150 measured trials returned zero with empty output streams. We checked the installed executable against its SHA-256 digest after execution, including a copy retrieved from each stopped container. The data also retain one smoke trial and three warm-ups per method.

## Limits

We ran on a single Intel Core i7-7700K under Manjaro Linux. Fresh directories shared a memory-backed filesystem and warm machine caches. These are local wall times. We measured neither network traffic nor the cost of acquiring a runtime. Two earlier attempts could not confirm Docker readiness. Their results remain separate from this complete run.

The next question is how slow a connection has to be before the smaller archive arrives far enough ahead to pay for unpacking.

## Reproduction

Download the [source and observations](/downloads/noware/noware.tar.gz) and [SHA-256 checksums](/downloads/noware/SHA256SUMS). On Linux with Python 3.10 or later and Make, check the archive and regenerate the report from the saved rows.

```sh
grep '  noware.tar.gz$' SHA256SUMS | sha256sum -c -
tar -xzf noware.tar.gz
cd noware
make verify DATA=results/example
make report DATA=results/example
```

For a fresh run, see the included README. Start with `make doctor` and `make baseline`. The baseline needs a Rust toolchain and no container daemon.

[Report](/downloads/noware/report.md) · [Summary CSV](/downloads/noware/summary.csv) · [Trials JSONL](/downloads/noware/trials.jsonl) · [Run manifest](/downloads/noware/manifest.json) · [Protocol](/downloads/noware/protocol.md)
