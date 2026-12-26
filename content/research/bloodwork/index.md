+++
title = "Bloodwork"
description = "An investigation into the computational cost of correctness."
draft = false
weight = 9

[extra]
accession = "009"
department = "experimental-software-engineering"
status = "in-progress"
featured = false
question = "How long does it take to check a comment?"
finding = "In one small Blood project, either 14 or 429 milliseconds."
summary = "An investigation into the computational cost of correctness."
figure_number = "09"
figure_title = "Blood Pressure"
figure_asset = "illustrations/bloodwork.svg"
figure_alt = "Median Blood check times in milliseconds for an unchanged project (6.62), an ordinary comment edit (14.08) and a triple-slash comment edit (428.76)."
caption = "Median of three checks per condition"
width = 900
height = 600
related = ["showrunner", "return-on-inference"]
repository_url = "https://github.com/ducks/bloodwork"
+++

## Abstract

Bloodwork studies how programmers and coding agents check their work. The first two studies use Blood and Rust to ask whether two programs agree and how long the tools take to check a change.

## Operation Soft Serve

Two independently written schedulers sent simulated drones to deliver ice cream. We compared the order histories through cancellations, timeouts and retries. The histories matched in all 28 fixed scenarios and 100 generated cases. Other schedules remain untested.

## Blood Pressure

We changed a comment in a four-module project and timed the next check. With Blood 0.0.23, the median was 14.08 ms for an ordinary comment edit and 428.76 ms for a triple-slash edit. Cargo 1.100.1 took 36.48 ms and 37.81 ms respectively.

The [pilot measurements](https://github.com/ducks/bloodwork/blob/da6cb6b78ec846b3775d82f998b27266d9f3879d/studies/BW-002/FINDINGS.md) cover three trials per condition on one Linux machine. The edits differed in wording as well as punctuation. Isolating the cost of the third slash requires another experiment.
