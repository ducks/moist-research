+++
title = "Bloodsport"
description = "Two pilot studies of automatic Python ports and the tools that check them."
draft = false
weight = 14

[extra]
accession = "014"
department = "experimental-software-engineering"
status = "completed"
featured = false
question = "Can two tools port the same twelve Python functions to Blood without help?"
finding = "One tool ported eight. The other ported seven. Every completed port passed all 51 calls."
summary = "Two pilot studies of automatic Python ports and the tools that check them."
figure_number = "14"
figure_title = "Twelve Python functions"
figure_asset = "illustrations/bloodsport.svg"
figure_alt = "Both tools passed tasks 01, 02 and 05 through 08. Only vincentkoc passed 03 and 04. Only lw-xiong passed 09. Neither passed 10 through 12."
caption = "Each filled square marks a port that matched Python on all 51 calls."
width = 900
height = 600
related = ["bloodwork"]
project_url = "https://bloodsport.getmoist.dev/"
documentation_url = "https://bloodsport.getmoist.dev/methodology/"
repository_url = "https://github.com/ducks/bloodsport"
+++

## Abstract

All 765 calls to completed ports matched Python. The two tools finished different subsets of the twelve functions. Both passed six tasks. Only vincentkoc completed the two division tasks. Only lw-xiong completed stable deduplication.

We gave each tool the same functions, contracts and three public examples. We compiled the emitted Blood programs without repairs and tested 48 additional calls per function. An independently written oracle checked the expected answers against Python. A stub or a declined task still counted toward the twelve assignments.

The [paired results and individual cases](https://bloodsport.getmoist.dev/runs/bs01-20261231/) show where each tool stopped. These examples cover a small input domain. Agreement on the sampled calls cannot establish equivalence.

## Could the verifier see the mistake?

In a [separate verification study](https://bloodsport.getmoist.dev/runs/bs02-20261231/), three verifiers checked four correct programs and eight programs with deliberate mistakes. Each caught all four errors visible on the public calls. All three missed the remaining four and accepted every correct program.

We maintain Rewrite in Blood, one of the verifiers. The study used a local patch to recognize the Nix build of the Blood compiler. Both studies await independent replication.
