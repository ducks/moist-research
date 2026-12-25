+++
title = "Zoned"
description = "Municipal government by configuration file."
weight = 2
draft = false

[extra]
accession = "002"
department = "synthetic-urbanism"
status = "in-progress"
featured = false
question = "Can you manage a city with Terraform?"
finding = "Technically."
summary = "A city described in configuration, down to the walk home."
figure_number = "02"
figure_title = "Synthetic urban development"
figure_asset = "illustrations/zoned.webp"
figure_alt = "An isometric city block with a highlighted parcel."
related = ["showrunner"]
repository_url = "https://github.com/ducks/zoned"
+++

## Abstract

Zoned asks how much of a city can be specified in advance. Its Rust library and command-line tools take a description in TOML and generate a street network. Terraform supplies the analogy.

## Research question

Change one street, regenerate the map and compare walking access. If the grocery store is closer but the walk takes longer, which department should receive the complaint?
