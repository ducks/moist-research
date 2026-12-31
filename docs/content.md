# Catalog and publication desk

## Experiment records

Run make experiment NAME="Example Research". Edit content/research/example-research/index.md. The generator reserves the next accession after the highest one, including drafts, and refuses to replace a directory. Never reuse an accession. Keep retired records in the archive. Ordering comes from weight. Use a distinct integer for each record.

The title and description sit above [extra]. Required extra fields are accession as a quoted number, department, status, featured as a boolean, question, finding and summary. Select a key from data/departments.toml and a status from data/statuses.toml. For new departments add a table with name and description. The directory and filter use it automatically. Keep a draft until the text has been reviewed.

Optional fields include related (a list of published experiment slugs), repository_url, project_url, documentation_url, application_url, application_label, application_available, authors (a list), start_date, updated, completed, revision, source_notes and figure metadata. See docs/illustrations.md. Use complete HTTPS links or /<slug>/ for a bundled application. Verify that the public experiment works before enabling its application button. When unavailable the featured action goes to the record.

Each homepage load selects one published experiment at random. The browser remembers its slug for the tab session to avoid an immediate repeat when another record is available. With storage disabled, draws are independent. Only one published record may set featured = true. This is the fallback for browsers without JavaScript. If none is marked, the first published record by weight serves as the fallback. The full list lives at /research/.

For a standalone site that needs a different path from its experiment slug, set
`project_mount` under `[extra]` to the corresponding key in `data/projects.toml`.
The project link appears when the registry entry is enabled.

## Publications

Run make publication NAME="Preliminary Findings". The generated bundle defaults to field notes. Set publication_type and a unique publication_id (for example MR-TR-002 for a technical report), author and a positive integer revision. Set experiment to a research slug for automatic cross-links. The description supplies the abstract. Use external_url to credit an external original. Use history for a list of revision notes.

Write headings starting at level two. Use Markdown footnotes for citations, fenced blocks for code, native MathML for equations and pipe tables for tabular material. Published pages derive their contents list from headings. Use the browser print command for a reading copy.

Add a TOML date such as date = YYYY-MM-DD above [extra], replacing the example with the actual publication day. Clear draft only after approval. The existing interview protocol remains an undated draft.

## Derived outputs

Run make indexes after changing metadata during live preview. The Python standard library reads the TOML that Zola reads. This keeps draft validation and the two machine formats independent of HTML parsing. The Atom generator also handles the empty archive. The initial feed update date marks the archive’s creation. No publication is inferred from that date.

The production /research.json contains institution, motto and weight-ordered experiments. Each experiment exposes id, slug, title, department, status, question, finding, figure metadata and a relative url. Read the built file locally with:

```sh
python3 -m json.tool public/research.json
```

The /atom.xml publication feed provides title, author, update date, abstract and the local record URL. Category terms give the publication ID, type and optional experiment slug. Dates use midnight UTC. Build with make check before release. The fixtures publish only in an isolated temporary directory.

## Anyware

The EXP–011 bundle sets Zola’s path to anyware so the archive, rotating feature and JSON catalog point straight to /anyware/. Keep the route out of data/projects.toml, which is for externally built sites. The optional guide_links array pairs button labels with heading IDs.

Refresh static/downloads/anyware/ only after reviewing each file against the 2026-12-27 study or its successor. Copy comparison.csv, experiments/run.py and experiments/zero.sh individually. Derive sources.csv from evidence.csv with Python’s csv module. Remove local source URLs, revisions and paths for TR and BE. Point OBS records at /downloads/anyware/trials.csv. Keep the IDs intact. Transcribe only the named per-trial measures from raw.txt, demo.txt, nix.txt, recheck.txt and rechecklate.txt. In nix.txt count paths on import. In the lab compare state hashes and count writer timeouts independently. Never include logs, local paths, executables or trust material.

Review cells for spreadsheet formulas. Run make check to verify counts, distinct keys, evidence references and links, then run the built run.py in an empty temporary directory on the supported base. Update the article and assertions together if the 96 records or 29 comparison rows change. The static downloads ship unchanged through make build. A normal checkout needs no study files.

## Noware

EXP–012 uses the native /noware/ route and links to Anyware. Keep it out of the project mount manifest. Review the article, plate and downloads as one snapshot. Static files are public even if the article is a draft. Keep the entire patch outside a deployable checkout until approval.

When refreshing the study, select one strictly verified seven-lane run. Match the source against manifest.json and check the complete source archive in a fresh directory with make test and make verify DATA=results/example. Inspect every archive member for private information and keep binaries, keys, unreviewed runs and machine-local paths out. Check the CSV for spreadsheet formulas. Recalculate paired differences within blocks and update the article, figure, download checksums and assertions together. Preserve the distinction between recipient time and preloaded launch.

The paced TCP follow-up has its own archive and SHA256SUMS under static/downloads/noware/link/. Keep the original six downloads stable. Verify the follow-up in an empty directory with python3 link/test_link.py. Its two clocks share the same 390 measured pairs. Keep the article’s compression anchor stable. Treat the median sign changes as brackets between tested caps.

The reuse study lives under static/downloads/noware/reuse/. Each batch clock is cumulative from before preparation. Preserve the reuse anchor and both earlier studies. Run python3 reuse/test_reuse.py in a fresh extraction before publishing.

## Manpower

EXP–013 lives at /manpower/. Keep the plate and four CSVs with the article. Run make check and verify the 22 envelopes against correspondence.csv when updating it.

The December 29 study is in the separate manpower checkout at 12ed883. The two project totals and six snapshots come from reports/milestone-0/. Join research/feedback/feedback.csv to inspection.csv by reply blob. Join research/review/cases.csv to observations.csv by case to identify the reviewer with the note. Include preparation once per note. Keep raw mail, addresses, agent packets and local caches out of the archive.
