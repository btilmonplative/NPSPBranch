# NPSP Documentation Index

This folder indexes the Salesforce documentation for the Nonprofit Success Pack (NPSP). It contains links and short summaries, not the documentation text.

## Files

- `npsp_docs_index.tsv`: compact list (id, relevance, category, title, url). Smallest file. Load this first when you want to limit tokens, then fetch only the pages you need.
- `npsp_docs_index.json`: full machine-readable index. Each entry has `id`, `category`, `relevance`, `title`, `release`, `url`, `documentPath`, `collection`, `summary`, and `source`. Use it in scripts, prompts, or other applications.
- `npsp_docs_index.md`: readable tables grouped by relevance and category.

## Contents

480 entries.

- NPSP core: 242 pages about the managed package (data import, recurring donations, donations, rollups, households and addresses, contacts, gift entry, install and upgrade, administration, and more).
- Covers NPSP within another topic: 28 pages (release notes, migration to Nonprofit Cloud, and similar).
- Adjacent products: 210 pages for products that work alongside NPSP (Volunteers for Salesforce, Program Management Module, Data Integrity, Einstein for Nonprofits, Gift Entry Manager, Grants Management, Accounting Subledger, Outbound Funds Module, Case Management, Elevate, and others).

## Why an index

Salesforce hosts the documentation and owns its copyright. Storing full text here could breach Salesforce's terms, so each entry links to the source. Fetch a page from its `url` when you need the full text.

## Sources and method

- Salesforce Help, `admin/sfdo`, release 264.0.0 (472 pages).
- Salesforce Developer, Data Model Gallery (8 pages).
- Built from many topic searches run against Salesforce's documentation search, then merged and deduplicated by document path. Summaries are written for this index and do not quote the source.

## Limits

- Coverage is high for NPSP core topics but not guaranteed complete. Some pages only appear in search with an exact title.
- Categories are assigned by keyword rules and may be imperfect for a few pages. Relevance labels came from the search review.
- No NPSP release notes were found for releases before Summer '22 or after Winter '24.
- The index reflects the documentation as of the time it was built. Check the live page for current details.
- Object and field definitions are not in these docs. Field-level detail comes from the NPSP source metadata or `sf sobject describe` in an org.

## Related files in this repo

- `handoff/HANDOFF.md`: instructions and scripts for a model to extend this index with a title-based sibling sweep.
- Code, metadata, and the BSD 3-Clause license: see the repository root and `LICENSE`.
- `REFERENCE_COPY.md`: describes the upstream source of this copy.
