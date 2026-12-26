# Catalog and publication desk

## Experiment records

Run make experiment NAME="Example Research". Edit content/research/example-research/index.md. The generator reserves the next accession after the highest one, including drafts, and refuses to replace a directory. Never reuse an accession. Keep retired records in the archive. Ordering comes from weight. Use a distinct integer for each record.

The title and description sit above [extra]. Required extra fields are accession as a quoted number, department, status, featured as a boolean, question, finding and summary. Select a key from data/departments.toml and a status from data/statuses.toml. For new departments add a table with name and description. The directory and filter use it automatically. Keep a draft until the text has been reviewed.

Optional fields include related (a list of published experiment slugs), repository_url, project_url, documentation_url, application_url, application_label, application_available, authors (a list), start_date, updated, completed, revision, source_notes and figure metadata. See docs/illustrations.md. Use complete HTTPS links or /<slug>/ for a bundled application. Verify that the public experiment works before enabling its application button. When unavailable the featured action goes to the record.

Each homepage load selects one published experiment at random. The browser remembers its slug for the tab session to avoid an immediate repeat when another record is available. With storage disabled, draws are independent. Only one published record may set featured = true. This is the fallback for browsers without JavaScript. If none is marked, the first published record by weight serves as the fallback. The full list lives at /research/.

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
