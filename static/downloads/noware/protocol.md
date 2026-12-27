# Noware 1 • preregistered 2026-12-27 UTC

Estimate the local floor for delivering one frozen release to an already provisioned Linux host. No application work beyond runtime startup and exit. An empty main still executes instructions. Anyware (Moist Research, research/anyware/{protocol,decision}.md and experiments/{README.md,control.txt}, consulted locally today) found its 15,776 B control grew to 20,480 B in plain tar. Its zero-byte copy did no execution. Keep its separation of trust bootstrap, carrier and verified receipt, disposable roots and negative tests. Import no samples.

## Predictions

* H1 gzip USTAR may save bytes vs 001 at the cost of packaging and extraction. Count expansion too, including plain tar padding.
* H2 detached verification takes time. Compare 003 minus 002 within blocks, inspect verification duration and require modified, absent signature and wrong key rejection before extraction.
* H3 005 preloaded create through exit exceeds 000. Pair 006 with 005 to isolate launcher differences. Runtime acquisition excluded and unknown.
* H4 compare median recipient time with median per-trial prepare + recipient and setup charged to one use. Inspect preloaded vs fresh boundaries separately. Rank changes possible, no synthetic acquisition cost.

## Design

Freeze one offline locked Cargo release per run, prefer static CRT on Linux, inspect ELF and SHA-256. Single machine, filesystem and executable per run. No fixups. Unique trial directory, same empty working directory convention and captured streams for host launches. 000 alone reuses producer path. No fsync, cache resets or network delivery. 001 streams bytes, 002 and 003 transfer files over the same boundary. 004 copies an explicit content-addressed root through a private binary cache into an empty local store. 005 and 006 share one local scratch-equivalent image with a numeric user, no network, mounts or restart. Require confirmed private local engine. No privilege changes.

Before sampling require separate exit 23 with one marker, missing executable rejection, and lane-specific controls. Hide copy source before fixture launch. Controls do not prove every individual launch. Each trial requires one invocation, matching installed bytes, exit zero, both streams empty and verified removal. Use independent post-run inspection on trusted inputs outside TTN. Stop affected lane on unsafe control, cleanup or identity failure. Preserve other failures and all slow observations. Interrupt or budget expiry leaves incomplete evidence. Command limit 60 s, sampling budget 15 min. Never retry into the same dataset.

One smoke block, three warm-ups, then 30 measured blocks (first 10 include 004–006). Serial, shuffle within block by recorded seed. Retain smoke and warm-ups flagged and exclude only these and unsuccessful rows from estimates. Report failures and missing pairs. Median, quartiles by linear interpolation at (n−1)p, range and same-block differences. Treat effects inside paired IQR width cautiously. No tail or causal generalizations.

## Clock contract

perf_counter_ns wall intervals. Build from Cargo invocation to release output. Prepare from packaging through ready artifact, nested sign time. Transfer from first local copy/import to receipt. Activate includes native verification then extraction or symlink, nested verify time. Launch from invocation (including container creation) through observed completion and status capture. TTN directly spans transfer through launch. Retain outer minus disjoint phases as gap. 000 and preloaded 005/006 have launch only. Setup separate. Cleanup spans owned removal and absence checks. No overhead subtraction or CPU inference. See accounting.md for scope.

## 2026-12-27 amendment before combined run

The initial 000 and 000–004 development series remain separate in runs. A preliminary renderer pooled launch durations during adapter development. Disregard that display, regenerate by condition only. Observed ext4 via df, although stat -f reports ext2/ext3. Use findmnt for the trial filesystem. Both container controls succeeded on the authorized local development daemon. Use docker image import of one-file rootfs to avoid persistent builder cache. Separate daemon logs and post-exit state inspection from CLI wall time. Nix store add-path preserves the exact single file without derivation evaluation. Count the complete file cache, not read traffic. Record setup, per-trial cleanup and machine load snapshots. No change to sample selection.
