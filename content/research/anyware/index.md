+++
title = "Anyware"
description = "One package, all the places."
path = "anyware"
draft = false
weight = 11

[extra]
accession = "011"
department = "experimental-software-engineering"
status = "completed"
completed = "2026-12-27"
featured = false
question = "Can a release outlive its download server?"
finding = "Yes. A saved copy ran after shutdown. Tributary’s demo ran offline three times. We recommend documenting the workflow and shelving the package manager."
summary = "One package, all the places. We took the download server away and tried to install the software anyway."
figure_number = "11"
figure_title = "One release, two routes"
figure_asset = "illustrations/anyware.svg"
figure_alt = "First, a local HTTP server delivers the release. After shutdown, a copy saved in a directory simulating USB delivers the same files to a fresh recipient."
caption = "USB simulated with a directory"
width = 900
height = 600
guide_links = [{ label = "See the experiments", target = "experiments" }, { label = "Read the delivery recipe", target = "delivery-recipe" }]
related = ["nixify", "bloodwork"]
+++

We had a name for a distributed package manager before we knew whether we needed one. Then we took away the download server. The software arrived. We decided to spend the week improving how we ship Tributary.

[Methods](#what-counts-as-one-package) · [Comparison](#what-already-exists) · [Reproduction](#reproduction) · [Evidence](#evidence) · [Decision](#decision)

## What counts as one package?

A release name tells you what to ask for. A signed list of file hashes tells you which bytes the publisher selected. A working installation also needs everything the program expects to find when it starts.

For example, our copy of Tributary weighed 3,084,272 bytes. The Linux machine we tested it on already had a loader and two libraries. It was very generous about lending them to us.

## Experiments

### 002 · Can we catch a missing library before leaving the lab?

This test settled the question for us. We staged the offline demo of Tributary, a terminal client for River, on one x86-64 Linux host. We took away `libgcc_s.so.1`. The signature on the list still verified. The check of the files against that list failed before installation.

| Staged file | Logical bytes |
| --- | ---: |
| Tributary | 3,084,272 |
| Linux loader | 263,152 |
| libc | 2,215,072 |
| libgcc | 182,512 |
| **Total** | **5,745,008** |

With all four files restored, we checked the list again, copied the files into a fresh directory and removed the transfer copy. At launch the program could see neither the host’s `/usr` nor an external network. **Three runs showed DEMO and Placeville.** We sent `q` each time. All three exited successfully.

The 5.75 MB is the sum of those four file lengths. The kernel, terminal, isolation tools and installer were already available. We tested a prebuilt demo on Manjaro, leaving live messaging and offline compilation outside the test. [Trial data · OBS2](/downloads/anyware/trials.csv)

### 001 · What survived the server?

We built a program once per trial. It prints `v1 resource-A` if it can read an 11-byte file in a separate archive. Without the file it exits with status 7.

We handed the recipient a trusted public key and the expected hash of the signed list separately. We signed the checksums of the archives and, for Zero Install, its selection and identifiers. The first recipient fetched the files over loopback HTTP. While the server was up, we copied the release into another directory to stand in for a USB drive. Then we stopped the server and removed the build, original files and first recipient.

A clean recipient verified the surviving copy and ran it. We repeated the trip with plain tar archives and with Zero Install 2.18. The latter used a saved selection and imported implementations after we removed the local feeds. The wrappers differed. The hashes of the extracted program and resource matched on both routes in all three trials.

Both delivery methods rejected a missing or altered archive on the simulated USB route during the inventory check. Zero Install also rejected a changed resource against its own tree digest. That still leaves somebody responsible for keeping a copy. [Transfer measurements · OBS1](/downloads/anyware/trials.csv)

> **000 · Noware.** We also delivered a program that does nothing. In the first trial, an empty file copy moved zero payload bytes. Our signed tar delivery of the no-op executable moved 20,625 bytes, including the executable. This is the cost of our particular packing job.

### 003 · Would rollback need another trip?

Nix copied two store paths for A, then one for B. The shared resource was already in the receiving store. With A still there, switching back copied zero paths. A synthetic user file survived. We switched a link by hand and supplied the exact paths. With an empty local registry, asking for `program` by name failed. [Store paths copied · OBS3](/downloads/anyware/trials.csv)

### 005 · Which website came back?

In six private Berth labs, we published site A and updated it to B at the same Freenet address. A second reader got B in every lab. In three labs its peer had been offline for both writes. Both writes timed out in each of those three labs, yet another reader confirmed each change.

The returning peer already had an identity. We still need to see a newly joined peer request the exact earlier A using a recorded identifier. Getting B tells us nothing conclusive about the fate of A. [State hashes · OBS5 and OBS6](/downloads/anyware/trials.csv)

## What already exists?

| Task | Start here |
| --- | --- |
| Carry an app | We ran Zero Install with saved selections. Its separate [0export tool](https://docs.0install.net/tools/0export/) packages implementations for offline setup. Review the setup script first. |
| Move a Nix shell | We tested explicit Nix store paths. [Flakegap](https://github.com/a-h/flakegap/tree/c658d6b8fdde8c4672ce373096f36ef9ae9260f0) packages flake inputs for a disconnected handoff. Check that the shell starts with your usual trust policy. |
| Move OCI images | [Carvel imgpkg](https://carvel.dev/imgpkg/docs/v0.40.x/commands/) can carry a bundle through a tar file. Request Cosign signatures explicitly with `--cosign-signatures` and check nested content. |

We read the documentation for 0export, Flakegap and imgpkg. We did not run those three tools. The source records are ZA, FG and I1.

## Delivery recipe

**Document the workflow.** Start with a release you trust and a machine whose prerequisites you can name. Here is the two-archive version of the procedure we tested.

### 1. Write the packing list

Choose a target architecture and a supported Linux base. List the executable, required data, interpreter or loader, libraries and first-run downloads. Decide which are supplied by the base. Rehearse on a matching system with Bash, GNU tar, OpenSSL, `sha256sum` and `cmp`. Keep signing keys with the publisher.

### 2. Sign the selection

On the producer, start in a clean directory with the reviewed executable `run` and resource `value`. The example assumes the publisher’s private signing key is at `../key`. Stop on any error.

```bash
set -e
tar --mtime=@1700000000 \
  --owner=0 --group=0 \
  -cf app.tar run
tar --mtime=@1700000000 \
  --owner=0 --group=0 \
  -cf data.tar value
sha256sum app.tar data.tar \
  > SUMS
openssl dgst -sha256 \
  -sign ../key -out sig SUMS
sha256sum SUMS
```

Send the public key, release name, target and final hash through an authenticated channel. Copy only `app.tar`, `data.tar`, `SUMS` and `sig` to the delivery medium.

### 3. Check before departure and again on arrival

Work on a private copy in a new directory with the trusted public key at `../pub`. Compare the first line of output with the expected hash. **Stop if it differs.**

```bash
sha256sum SUMS
```

```bash
set -e
openssl dgst -sha256 \
  -verify ../pub \
  -signature sig SUMS
sha256sum app.tar data.tar \
  > received
cmp SUMS received
sha256sum -c SUMS
```

Expect a valid signature, a silent comparison and two OK results. Naming both archives keeps an accidentally incomplete list from passing. Try omitting `data.tar` from a spare copy. Verification must stop before extraction, just as it did for the missing library in 002.

### 4. Stage and launch offline

Use the verified copy of these two reviewed, regular-file archives. Keep other writers out of the staging directory. Disconnect the test environment from the network and remove access to producer caches.

```bash
set -e
tar xf app.tar
tar xf data.tar
./run
```

Our fixture must print `v1 resource-A`. For a real release, record a similarly specific success condition and repeat it on arrival. This establishes the selected release. A newer one may exist elsewhere.

## Reproduction

Save [run.py](/downloads/anyware/run.py) in an empty directory and inspect it. The script supplies its own program, data and disposable signing material. From that directory in Bash or Nushell run

```sh
python3 run.py
```

We used Python 3.14, GCC, Bash, GNU coreutils and tar, `cmp`, OpenSSL and bubblewrap on x86-64 Linux. The script assumes `/usr/bin`, `/usr/lib`, executable temporary storage, unprivileged user namespaces and loopback HTTP. It runs 000 and the tar branch of 001 three times, then cleans up. Look for six successful `v1 resource-A` launches and exit status zero from Python. The deliberate omissions and alterations should produce checksum failures.

For the optional Zero Install branch, save [zero.sh](/downloads/anyware/zero.sh) beside the script. Supply a directory containing a trusted `0install` executable and its extra shared libraries as the argument to `python3 run.py`. We used 2.18. The other experiments require separate environments.

## Evidence

On 27 December 2026 we recorded [96 evidence records](/downloads/anyware/sources.csv) and [29 comparison rows](/downloads/anyware/comparison.csv). The records include local observations and several references to the same projects. The comparison includes supporting tools and preserves unknowns. Match its evidence IDs to the source list and the [selected trial measurements](/downloads/anyware/trials.csv). Local source records have no public URL.

## Open questions

- **Physical USB.** Will the filesystem and mount options preserve executable access?
- **004 · Two LANs.** Can an interrupted replica resume while keeping conflicting publisher choices distinct?
- **Bare machines.** Who supplies the operating system and verifier when neither is installed?
- **Historical Freenet recovery.** Can a new participant retrieve A after B takes its place?

## Decision

We supplied two awkward things by hand, a trusted selection and a matching base. Someone with a name and an empty machine still has a problem. That is the strongest reason to revisit Anyware.

If two independent clean targets repeatedly miss required files after a documented export, we’ll first look for a check we can contribute upstream. A prototype earns its week if the same gap recurs across ecosystems and we can measure fewer failed handoffs.

We’ll spend the week checking Tributary’s distribution rights, documenting its runtime requirements and rehearsing the demo on a second Linux base.
