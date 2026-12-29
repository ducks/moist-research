+++
title = "Manpower"
description = "An inquiry into the cost of asking for a second draft."
path = "manpower"
draft = false
weight = 13

[extra]
accession = "013"
department = "experimental-software-engineering"
status = "completed"
completed = "2026-12-29"
featured = false
question = "How much of a maintainer’s job can we automate?"
finding = "We found one typo six times."
summary = "We read two years of maintenance records to see which letters we could spare the maintainer."
figure_number = "13"
figure_title = "The Avoidable Correspondence"
figure_asset = "illustrations/manpower.svg"
figure_alt = "Of 22 replies about line breaks, 19 covered other matters and one reported an edit already made. Two yellow envelopes mark replies about line breaks alone."
caption = "The existing check flagged both highlighted patches."
width = 900
height = 600
guide_links = [{ label = "Read the correspondence", target = "correspondence" }, { label = "Inspect the evidence", target = "evidence" }]
related = ["anyware", "return-on-inference"]
+++

A contributor sent a correction to the Linux manual for `kill(2)`.
The maintainer liked the change. He asked for another copy.

The new sentence was to start on a new line.

Alejandro Colomar explained that he could easily have made the edit
himself. He wanted the contributor to learn the convention.

We had been counting that second letter as an expense.

## The assignment

We wanted to take a recurring task off Colomar’s plate without giving
him another queue of suggestions to review. We started with the public
records of two projects he worked on, Linux man-pages and shadow.

From 29 December 2024 through 28 December 2026, the two projects recorded
2,986 commits in the histories we examined.

| Git records | Linux man-pages | shadow |
| --- | ---: | ---: |
| All commits, including merges | 1,757 | 1,229 |
| Colomar as author and committer | 1,312 | 107 |
| Author only | 0 | 458 |
| Committer only | 445 | 256 |
| Neither | 0 | 408 |

Colomar committed every change in the man-pages column. Other people
wrote 445 of them. We could identify the person who wrote a patch and
the person who put it in the tree. The interval between those events
was considerably harder to account for.

One [shadow review](https://github.com/shadow-maint/shadow/pull/1739#issuecomment-5646130838)
illustrates the difficulty. Colomar suggested sending the first commit
separately so it could go in while discussion continued on the rest.
How much work did that save the contributor?

## The typo

We tried an easier question. Could we find a misspelled reference to
another manual page?

We restricted the search to types and constants with a single plausible
local replacement. We froze the rule, then ran it against six monthly
snapshots of Linux man-pages.

| Month in 2026 | References with no local target | Suggested corrections |
| --- | ---: | ---: |
| July | 706 | 1 |
| August | 707 | 1 |
| September | 707 | 1 |
| October | 712 | 1 |
| November | 708 | 1 |
| December | 706 | 1 |

The [page for IP_MSFILTER](https://git.kernel.org/pub/scm/docs/man-pages/man-pages.git/tree/man/man2const/IP_MSFILTER.2const?id=6d4c5b67b948df3dd60195f719650c8ed9ead1ea)
calls the protocol `IPPROTO_IP` in two places and `IPRROTO_IP` in a third.

We had found it while developing the check. It was still there in July.
We can account for the other five suggestions.

We had agreed to require five distinct new findings beyond existing
checks before proceeding. We recorded zero. No qualifying historical
fix occurred during the six months, so we could not measure how often
the check would catch one.

## The relief shift

We gave two AI reviewers the same six incoming man-pages patches. Both
could search the earlier Git history. For each patch, one reviewer also
received the ID and subject of the last commit to touch a disputed line.
We alternated who got the note within each pair of patches. Neither
reviewer received the maintainer’s later reply.

| Six reviews | Elapsed seconds |
| --- | ---: |
| Without notes | 96.49 |
| With notes, including preparation | 87.79 |

The notes took less than a second to prepare in total. One patch
accounted for 10.65 seconds of improvement. Leave it out and the notes
cost 1.95 seconds extra.

On another patch the last editor had
[escaped a minus sign](https://git.kernel.org/pub/scm/docs/man-pages/man-pages.git/commit/?id=8b902f7cece25cb69aa470e3584611c0d5fc25c0).
The question concerned the meaning of a C array declaration.

Both reviewers gave defensible technical advice on all six patches in
our assessment. Neither mentioned the line breaks in `kill(2)`.

## Correspondence

Starting each sentence on its own line makes it easier to see what
changed when someone edits a paragraph. The project calls this
[semantic newlines](https://git.kernel.org/pub/scm/docs/man-pages/man-pages.git/tree/man/man7/man-pages.7?id=6d4c5b67b948df3dd60195f719650c8ed9ead1ea#n648).

We found 42 replies from Colomar mentioning the convention on incoming
manual patches. Twenty of the submissions predated the project’s
[own check](https://git.kernel.org/pub/scm/docs/man-pages/man-pages.git/commit/?id=bba4af63a0b987901ff42aa9f1afae0fa1bb23f3).
That left the 22 envelopes in Figure 13.

- **19** letters also dealt with other matters, including missing
  sign-offs, ambiguous wording and which changes belonged together.
- **1** reported an amendment the maintainer had already made.
- **2** dealt with line breaks alone.

We applied the contemporary check’s patterns to lines added by each
patch. They matched 15 of the 22 submissions, including both of the
last two. We cannot tell whether either contributor ran the check.

The `kill(2)` letter came before the check existed. It gave us a reason
to ask whether contributors needed the same advice again. Of 36 sender
addresses in the full set, only eight later submitted a patch in a
different discussion touching entirely different pages. One received
another matching comment on such a patch. That leaves very little
evidence about what the others learned.

## Evidence

The [Git counts](/downloads/manpower/activity.csv) cover the pinned
histories. An import can bring years of earlier work into a project.
Public mail is incomplete. We sampled shadow’s GitHub comments and
reviews. Private discussions and the hours spent on any of this remain
unknown.

- [Monthly scans](/downloads/manpower/snapshots.csv) give the six Git
  revisions and counts of distinct target names. A manual can
  legitimately refer to a page supplied by another project.
- [Paired timings](/downloads/manpower/reviews.csv) include the individual
  clocks and the cost of preparing each note. We timed one run per
  condition. The clocks include model and tool latency. No human
  maintainer was timed.
- [Correspondence register](/downloads/manpower/correspondence.csv)
  lists the 42 replies, the rule available at submission and our
  classification of the last 22. The identifiers locate public mail
  blobs in the linux-man archive. We omitted names, addresses and
  message bodies from the register.

## Decision

We shelved Manpower. The strongest case for continuing is a spelling
error that survived a year of editing. We can keep a record of the
correction without sending anyone a monthly reminder.

We also kept the second letter.
