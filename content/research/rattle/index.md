+++
title = "Rattle Labs"
description = "Proof-first experiments in programming, verification and agent-assisted engineering."
draft = false
weight = 10

[extra]
accession = "010"
department = "experimental-software-engineering"
status = "in-progress"
featured = false
question = "How many answers can we change by editing one number?"
finding = "In a small network, one bias edit repaired 136 answers and preserved 153."
summary = "Rattle Labs compares software behavior with the guarantees checked by a proof assistant."
figure_number = "10"
figure_title = "One bias edit"
figure_asset = "illustrations/rattle.svg"
figure_alt = "A 17 by 17 grid of input pairs. The 136 pairs where v exceeds u were repaired. The other 153 outputs stayed unchanged."
caption = "289 input pairs"
width = 900
height = 600
repository_url = "https://github.com/ducks/rattle-lab"
related = ["ollo", "bloodwork"]
+++

## Abstract

A repair to a neural network can change answers that were already correct. We took a single-unit network from Ollo and specified which answers had to stay fixed before changing a parameter.

## One edit

For each of 289 input pairs we compared the compiled Rattle program with the expected cost. All outputs matched. Separately, AnTT checked the model's one-edit budget, preservation rule and corrected costs. Those claims depend on the particular parameters and input domain.

Rattle Labs is an independent Moist Research project and is not affiliated with Anthropic.
