+++
title = "Noware"
description = "Nothing, everywhere."
path = "noware"
draft = false
weight = 12

[extra]
accession = "012"
repository_url = "https://github.com/ducks/noware"
department = "experimental-software-engineering"
status = "in-progress"
featured = false
question = "What does it cost to deliver a program that does nothing?"
finding = "On one Linux machine, a signed archive moved 58% fewer bytes than a file copy and took 17.2 milliseconds longer to deliver."
summary = "We wrote 13 bytes of Rust, built the program once and timed seven ways to get it to quit."
start_date = "2026-12-27"
updated = "2026-12-31"
figure_number = "12"
figure_title = "Time to Nothing"
figure_asset = "illustrations/noware.svg"
figure_alt = "Median local delivery through exit took 1.07 ms for a file copy, 13.09 ms for gzip and 18.30 ms for signed gzip. Each had 30 trials."
caption = "30 trials per method"
width = 900
height = 600
guide_links = [{ label = "See the measurements", target = "delivery" }, { label = "Scale, load and deployment", target = "project-noware" }, { label = "Repeat the experiment", target = "reproduction" }]
related = ["anyware", "bloodwork"]
+++

The application is complete.

```rust
fn main() {}
```

With the final newline, the source occupied 13 bytes. The Rust compiler returned a 1,433,176-byte executable. It included the runtime, kept its symbols and needed no shared libraries. We used the same executable throughout.

[Follow-up · When does compression pay?](#compression) · [How many recipients?](#reuse)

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

## Limits of the first study

We ran on a single Intel Core i7-7700K under Manjaro Linux. Fresh directories shared a memory-backed filesystem and warm machine caches. These are local wall times. We measured neither network traffic nor the cost of acquiring a runtime. Two earlier attempts could not confirm Docker readiness. Their results remain separate from this complete run.

## Compression

How slow must a connection be before the smaller archive arrives far enough ahead to pay for unpacking?

At **100 Mbit/s**, we got two answers. Sending an already prepared gzip archive saved **53.58 ms**. Starting the clock before we made the archive cost us **12.58 ms** more than sending the executable. In all 30 pairs at that speed, gzip won on the first clock and lost on the second.

We put the same executable and its unsigned archive through a local TCP connection. The sender paced 16 KiB chunks at 13 different rates. We shuffled the rates and the order of the two methods, then measured the time through the program’s exit. Each pair gave us two readings from the same deliveries.

| Cap (Mbit/s) | Prepared gzip | Including preparation |
| ---: | ---: | ---: |
| 60 | −89.97 ms | −22.60 ms |
| 80 | −67.75 ms | −4.37 ms |
| 90 | −59.89 ms | +6.76 ms |
| 100 | −53.58 ms | +12.58 ms |
| 500 | −1.11 ms | +59.59 ms |
| 550 | −0.02 ms | +61.23 ms |
| 575 | +0.87 ms | +63.02 ms |
| 1,000 | +5.25 ms | +65.93 ms |

Selected rates, 30 pairs each. Each cell is the median of gzip time minus raw file time. Negative values mean gzip arrived, unpacked and finished sooner.

**With preparation included**, the median changed sides between 80 and 90 Mbit/s. Gzip won 22 pairs at 80 and five at 90.

**With the archive ready**, the change came between 550 and 575 Mbit/s. At 550 the two methods were effectively tied. Gzip won 16 pairs, and the middle half of the differences ranged from 0.38 ms faster to 2.15 ms slower.

All 780 measured launches passed. We checked each installed file against the original executable. The rates are caps on application bytes over loopback. The connection was open before timing began. We added no network delay or packet loss, and unpacking waited for the entire file. The ranges apply to this machine and these bytes.

### Repeat the compression study

Download the [compression study](/downloads/noware/link/noware-link.tar.gz) and its [checksums](/downloads/noware/link/SHA256SUMS) into a separate directory. Python 3.10 or later can check and reproduce the saved results.

```sh
grep '  noware-link.tar.gz$' SHA256SUMS | sha256sum -c -
tar -xzf noware-link.tar.gz
cd noware-link
python3 link/test_link.py
python3 link/report.py link/results
```

For fresh measurements, see `link/README.md` in the archive. Run `python3 link/run.py` and pass the directory it prints to `python3 link/report.py`.

[All 13 rates](/downloads/noware/link/report.md) · [Summary CSV](/downloads/noware/link/summary.csv) · [Trials JSONL](/downloads/noware/link/trials.jsonl) · [Run manifest](/downloads/noware/link/manifest.json) · [Protocol](/downloads/noware/link/protocol.md)

## Reuse

Nothing became cheaper when we shared it.

At **100 Mbit/s**, making an archive and delivering it once took **8.64 ms longer** than sending the executable. By the time the second recipient finished, the archive had saved **41.60 ms** in total. Gzip lost the first delivery in every comparison and won the two-recipient batch in all 30.

We made one gzip tar per batch, then sent it to fresh recipients one at a time. In the matching batch we sent the same executable directly. We started the clock before packaging and read it after each program exited. The two-recipient reading includes the first delivery.

| Cap (Mbit/s) | Recipients | Median difference | Gzip wins |
| ---: | ---: | ---: | ---: |
| 100 | 2 | −41.60 ms | 30/30 |
| 150 | 2 | −1.32 ms | 17/30 |
| 250 | 5 | −8.56 ms | 22/30 |
| 500 | 6 | +56.60 ms | 0/30 |

Each row shows the first count where the median paired difference favored gzip, or the largest count tested if it never did. At 150 Mbit/s, two recipients were a close call. With three, gzip won 28 of 30 pairs. At 500 Mbit/s it never caught up within six deliveries.

All 1,140 measured launches passed. These batches used the same paced loopback setup as the compression study. We opened connections before timing and sent no two files concurrently. Downloads in parallel could give a different answer.

### Repeat the reuse study

Download the [source and batch records](/downloads/noware/reuse/noware-reuse.tar.gz) and [checksums](/downloads/noware/reuse/SHA256SUMS) into a fresh directory. With Python 3.10 or later, run the following commands.

```sh
grep '  noware-reuse.tar.gz$' SHA256SUMS | sha256sum -c -
tar -xzf noware-reuse.tar.gz
cd noware-reuse
python3 reuse/test_reuse.py
python3 reuse/summarize.py reuse/results
```

For a fresh run, see `reuse/README.md` in the archive.

[All recipient counts](/downloads/noware/reuse/report.md) · [Summary CSV](/downloads/noware/reuse/summary.csv) · [Batch JSONL](/downloads/noware/reuse/batches.jsonl) · [Run manifest](/downloads/noware/reuse/manifest.json) · [Protocol](/downloads/noware/reuse/protocol.md)

<div id="project-noware"><p>See the <a href="https://github.com/ducks/noware/tree/main/scale">Scale</a>, <a href="https://github.com/ducks/noware/tree/main/load">Load</a> and <a href="https://github.com/ducks/noware/tree/main/deploy">Deployment</a> studies in the project repository.</p></div>

## Reproduction

For the original seven methods, download the [source and observations](/downloads/noware/noware.tar.gz) and [SHA-256 checksums](/downloads/noware/SHA256SUMS). On Linux with Python 3.10 or later and Make, check the archive and regenerate the report from the saved rows.

```sh
grep '  noware.tar.gz$' SHA256SUMS | sha256sum -c -
tar -xzf noware.tar.gz
cd noware
make verify DATA=results/example
make report DATA=results/example
```

For a fresh run, see the included README. Start with `make doctor` and `make baseline`. The baseline needs a Rust toolchain and no container daemon.

[Report](/downloads/noware/report.md) · [Summary CSV](/downloads/noware/summary.csv) · [Trials JSONL](/downloads/noware/trials.jsonl) · [Run manifest](/downloads/noware/manifest.json) · [Protocol](/downloads/noware/protocol.md)
