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
question = "Can it port twelve Python functions to Blood?"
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
repository_url = "https://github.com/ducks/bloodsport"
+++

## Abstract

We gave two tools the same twelve Python functions and compiled their Blood output without repairs. Each completed port ran three public examples and 48 additional calls. All 765 results matched Python. The tools differed in which functions they could finish.

## Could the verifier see the mistake?

We gave three verifiers four correct programs and eight programs with deliberate mistakes. Each verifier caught all four mistakes visible in the public examples. All three missed the other four and accepted every correct program.

We maintain Rewrite in Blood, one of the verifiers. The second study used a local patch to recognize the Nix build of the Blood compiler. Both studies cover a bounded set of inputs and await independent replication.
