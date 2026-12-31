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
related = ["bloodwork"]
repository_url = "https://github.com/ducks/bloodsport"
+++

## Abstract

We gave two tools the same twelve Python functions and compiled their Blood output without repairs. Each completed port ran three public examples and 48 additional calls. All 765 results matched Python. The tools differed in which functions they could finish.

## Could the verifier see the mistake?

We gave three verifiers four correct programs and eight programs with deliberate mistakes. Each verifier caught all four mistakes visible in the public examples. All three missed the other four and accepted every correct program.

We maintain Rewrite in Blood, one of the verifiers. The second study used a local patch to recognize the Nix build of the Blood compiler. Both studies cover a bounded set of inputs and await independent replication.
