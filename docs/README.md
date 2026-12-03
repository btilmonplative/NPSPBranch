# NPSP Documentation Index

This folder indexes the Salesforce documentation for the Nonprofit Success Pack (NPSP). It contains links and short summaries, not the documentation text.

## Files

- `npsp_docs_index.json`: machine-readable index. Each entry has `id`, `area`, `title`, `release`, `url`, `summary`, and `source`. Use this file in scripts, prompts, or other applications.
- `npsp_docs_index.md`: the same entries as a readable table, grouped by area.

## Why an index

Salesforce hosts the documentation and owns its copyright. Storing full text here could breach Salesforce's terms, so each entry links to the source. Fetch a page from its `url` when you need the full text.

## Scope

- Source: Salesforce Help, `admin/sfdo`, release 264.0.0 (NPSP documentation).
- Source: Salesforce Developer, Data Model Gallery (NPSP and related Nonprofit Cloud diagrams).
- Summaries are written for this index. They do not quote the source text.

## Related files in this repo

- Code, metadata, and the BSD 3-Clause license: see the repository root and `LICENSE`.
- `REFERENCE_COPY.md`: describes the upstream source of this copy.

## Limits

- The index reflects the documentation as of the time it was built. Check the live page for current details.
- Object and field definitions are not in these docs. Field-level detail comes from the NPSP source metadata or from `sf sobject describe` in an org.
