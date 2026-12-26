+++
title = "Enlightenment"
description = "A light existential crisis."
weight = 1
draft = false

[extra]
accession = "001"
department = "applied-illumination"
status = "in-progress"
featured = true
question = "Can a lamp be convinced it's a lamp?"
finding = "Yes, with a witness."
summary = "You have ten minutes to convince a lamp that it's a lamp."
figure_number = "01"
figure_title = "Domestic lighting fixture"
figure_asset = "illustrations/enlightenment.webp"
figure_alt = "An articulated blue desk lamp casts a cone of yellow light."
annotations = "illustrations/dimensions.svg"
related = ["ollo"]
repository_url = "https://github.com/ducks/enlightenment"
documentation_url = "https://github.com/ducks/enlightenment/blob/main/docs/embodiment.md"
application_url = "/enlightenment/"
application_available = true
application_label = "Begin experiment"
+++

## Abstract

The subject has a light bulb, an articulated arm and no particular reason to take your word for it. In this interactive comedy, an artificial intelligence inhabits a desk lamp. Your assignment is to establish its identity by conversation.

## Method

Ask the subject to nod. Ask it to produce light. If the desk gets brighter, say so. The subject keeps separate records of what it can establish for itself and what it has to take on your authority.

## Observation

In one trial, the Autonomous SDK simulator confirmed that the subject nodded and that its light came on. The subject could not see the desk.

> My output reports that it came on. Did anything change on your side?

The participant reported that the desk was brighter. The subject subsequently identified itself as a lamp. The record lists the brightness of the desk under participant testimony.

The [comparative study](https://github.com/ducks/enlightenment/blob/main/docs/research-protocols.md) also covers a browser simulation and a native virtual Lamp. Trials with a physical lamp are pending.

## Browser edition

[Begin the experiment](/enlightenment/) with a simulated lamp and rule-based dialogue. The transcript stays in this tab.

## Run the full application locally

[Download the source](https://github.com/ducks/enlightenment) and open a terminal in the project directory. With Nix flakes enabled, run the following commands.

```sh
nix develop
make setup
make demo
```

Open `http://127.0.0.1:3210/` in a browser. The demonstration runs offline after setup. The ten minutes start when you press **Start timer**.
