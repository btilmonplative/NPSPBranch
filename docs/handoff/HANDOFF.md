# Handoff: Complete the NPSP Documentation Sweep

This file lets another model finish a job that the original model stopped because of token cost. Read it fully before you run any search.

## Goal

Find Salesforce documentation pages about the Nonprofit Success Pack (NPSP) that are not yet in the repo index. The method is a title-based sibling sweep. For every page already indexed, search its title and collect any related page that is not yet indexed.

The sweep was skipped on purpose. One search returns about 8,000 tokens of results for 8 hits, and the full sweep is about 450 searches. That is roughly 2 million tokens in a single context, which is too much for the original model. A cheaper model, run in batches, can do it.

## Current State

- Repository: https://github.com/btilmonplative/NPSPBranch (branch `main`).
- Index files: `docs/npsp_docs_index.tsv` (compact), `docs/npsp_docs_index.json` (full), `docs/npsp_docs_index.md` (tables).
- Index size: 480 entries. 242 NPSP core, 28 cover NPSP within another topic, 210 adjacent products.
- Sources: 472 pages from Salesforce Help (collection `admin/sfdo`, release 264.0.0) and 8 from the Salesforce Developer data model gallery.
- Evidence the core is nearly saturated: a gap check of 16 topic areas added only 3 core pages. Expect the sweep to add a modest number of pages, mostly siblings that only surface with an exact title.
- The index holds links and short summaries only. Do not add Salesforce documentation text. See Rules.

## What You Need

1. Access to the Salesforce docs search tool. It is an MCP server named `salesforce-docs` with two tools:
   - `salesforce_docs_search` with parameters `query`, `collection`, `limit`, `search_mode` (`auto`, `hybrid`, `semantic`), `metadata_filter`.
   - `salesforce_docs_fetch` with parameter `id` (a documentPath from a search result, or a full Salesforce doc URL). Avoid it. It returns whole pages and is expensive.
2. A local clone of the repo and Python 3.
3. Permission to push a new branch to the repo. Do not push to `main`.

If your client has no MCP search tool, stop and report that. Do not invent results.

## Tool Behavior You Must Plan Around

- Search results come back inline. They cannot be piped through `jq` or any filter. Each result is large (about 1,000 tokens), because it includes a text excerpt and metadata.
- Use `limit` 5 to 8. A larger limit fills your context quickly. The original model used 6 to 8.
- Each result has `documentPath`, `url`, `collection`, and `metadata` (title, release, product, description, section_title). Use `documentPath` as the unique key. Copy `url` and `documentPath` exactly. Never construct them yourself.
- Many pages return several results (one per excerpt chunk). Deduplicate by `documentPath` before you count.
- Some pages only surface when the query is the exact title, or when you use `search_mode: "hybrid"`.
- Collection names use a slash: `admin/sfdo`, `developer/diagrams`, `admin/release-notes`. A hyphen form like `admin-sfdo` fails.

## Setup

```bash
git clone https://github.com/btilmonplative/NPSPBranch.git
cd NPSPBranch
git checkout -b docs-index-v3
mkdir -p ../npsp_work/queue ../npsp_work/found
python3 -I docs/handoff/make_queue.py docs/npsp_docs_index.tsv ../npsp_work/queue npsp-core
python3 -I docs/handoff/make_queue.py docs/npsp_docs_index.tsv ../npsp_work/queue adjacent
```

`make_queue.py` writes batches of 25 titles. Pass one creates 10 batches (core). Pass three creates 9 batches (adjacent). The helper scripts are in the `handoff` folder next to this file (`make_queue.py`, `merge_new.py`, `build_index.py`).

## Passes

Run them in this order. Finish and validate one pass before you start the next.

### Pass 1: Core Title Sweep (required)

For every title in the 10 `npsp-core` batches:

1. Run one search with the exact title as the query, `collection: "admin/sfdo"`, `limit: 6`, default mode.
2. Look at every result. A page is new if its `documentPath` is not in `docs/npsp_docs_index.json` and not already in your found files.
3. If a result is new, decide if you keep it (see Keep Rules). Record it.
4. If the page for the title itself is missing from the top results, run one more query: the title plus the word NPSP, in hybrid mode. Note the miss in the progress log. It shows a retrieval quirk worth knowing.

### Pass 2: Hybrid Pass on Distinctive Titles

Pick about 60 core titles that contain a specific term (a feature name, a setting name, an object name). Search each in `search_mode: "hybrid"` with the same collection and limit. This finds pages that semantic search ranks too low.

### Pass 3: Adjacent Title Sweep

Repeat Pass 1 for the 9 `adjacent` batches. Keep any new page about Volunteers for Salesforce, Program Management Module, Data Integrity, Einstein for Nonprofits, Gift Entry Manager, Grants Management, Accounting Subledger, Outbound Funds Module, Case Management, Elevate, or Marketing Cloud for Nonprofits.

### Pass 4: Release Notes Check (small)

The index has no NPSP release notes before Summer '22 or after Winter '24. Try these searches and report what you find:

- Collection `admin/release-notes`: "Nonprofit Success Pack", "NPSP", "Salesforce for Nonprofits".
- Unfiltered: "NPSP release notes Spring '24", "NPSP release notes Summer '24", "NPSP release notes 2025", "NPSP release notes 2021", "Salesforce.org release notes".

Record only pages that are about NPSP or contain an NPSP section. If the docs say nonprofit notes moved into the main Salesforce release notes, record that page as `npsp-mention`.

## Batching Rules (Keep Your Context Small)

- Work one batch of 25 titles at a time. After each batch, write the batch file immediately (see Output) and append a line to `npsp_work/progress.md`.
- If your context is getting large, stop after a batch. Your progress file and found files let a fresh session resume. Start the next session by reading `progress.md` and the existing `found_*.json` files.
- Do not carry raw search results forward. Keep only `documentPath` values and the new pages you decided to record.

## Keep Rules

Keep a new page only if it is one of these:

- `npsp-core`: the page is about NPSP (the managed package, `npsp__` objects, NPSP Settings, NPSP features).
- `npsp-mention`: the page covers another topic but has NPSP-specific content (for example, a migration page that names NPSP).
- `adjacent`: the page belongs to a product that works alongside NPSP (listed in Pass 3).

Exclude these:

- Pure Nonprofit Cloud pages (Fundraising, gift commitments, Volunteer Management in the newer product) unless they discuss NPSP or migration from NPSP.
- Education Data Architecture (EDA) pages, except a compatibility page that names NPSP.
- Generic Sales Cloud, Marketing Cloud, Commerce, or Billing pages with no NPSP content.

## Output

Write one JSON array per batch to `npsp_work/found/found_<batch>.json` (for example `found_pass1_batch03.json`). Each item must have these keys:

```json
{
  "documentPath": "sfdo/264-0-0/example_page.html",
  "title": "Page Title",
  "url": "https://help.salesforce.com/s/articleView?id=sfdo.example_page.htm&release=264.0.0&type=5",
  "collection": "admin/sfdo",
  "release": "264.0.0",
  "product": "Nonprofit",
  "area": "short topic label",
  "relevance": "npsp-core",
  "summary": "One sentence in your own words, 20 words or fewer."
}
```

If a batch finds nothing new, write `[]`. An empty file proves you ran the batch.

Progress log format, one line per batch:

```
pass1_batch03: 25 titles, 31 searches, 4 new pages (3 core, 1 adjacent), 1 title-page miss
```

## Rules

1. Do not copy Salesforce documentation text into any file. Store metadata and your own one-sentence summary. Do not quote the source. Salesforce owns the documentation, and the BSD license on the NPSP code does not cover it.
2. Do not fetch whole pages unless the search metadata cannot tell you what the page covers.
3. Do not build `url` or `documentPath` values. Copy them from search results. For a Help page, the `url` follows the pattern `https://help.salesforce.com/s/articleView?id=sfdo.<name>.htm&release=<release>&type=5`, where `<name>` is the file name in `documentPath`. Use that pattern only to check a value, not to create one.
4. Do not push to `main`. Do not force push. Do not delete branches you did not create.
5. Do not guess. If a search returns nothing useful, say so in the progress log.

## Validate and Merge

After all passes:

```bash
python3 -I - <<'EOF'
import glob, json, re
seen = set()
for f in sorted(glob.glob("../npsp_work/found/found_*.json")):
    d = json.load(open(f, encoding="utf-8"))
    for e in d:
        for k in ("documentPath","title","url","collection","release","relevance","summary"):
            assert e.get(k), (f, k, e.get("title"))
        assert e["relevance"] in ("npsp-core","npsp-mention","adjacent"), (f, e["relevance"])
        assert len(e["summary"].split()) <= 25, (f, e["title"])
        m = re.match(r"^sfdo/(\d+-\d+-\d+)/(.+)\.html$", e["documentPath"])
        if m:
            exp = f"https://help.salesforce.com/s/articleView?id=sfdo.{m.group(2)}.htm&release={m.group(1).replace('-', '.')}&type=5"
            assert e["url"] == exp, (f, e["url"], exp)
        seen.add(e["documentPath"])
print("valid; unique new pages:", len(seen))
EOF

python3 -I docs/handoff/merge_new.py docs ../npsp_work/found ../npsp_work/merge
```

`merge_new.py` adds the new pages to the index, removes duplicates by `documentPath`, assigns categories, and rewrites the three index files in `docs/`. Review the change with `git diff --stat` and a spot check of 10 new rows.

Then update the counts in `docs/README.md` (entries, core, mention, adjacent), commit, and push the branch:

```bash
git add docs
git commit -m "Extend NPSP documentation index with sibling sweep results"
git push -u origin docs-index-v3
```

Open a pull request or ask the repo owner to review before anything merges to `main`.

## Leads From The First Crawl

Use these to focus effort. They are observations from the first crawl, not facts to copy into the index.

- Some pages only appear in search with a literal title or a distinctive phrase from the page body (for example, the Data Importer batch and automation pages).
- No NPSP-specific Pardot (Account Engagement) page was found.
- No Elevate setup, giving page, or payment services guide was found. Only release notes and a mapping page exist.
- Individual Account model results were only the legacy account model pages.
- No standalone NPSP-to-Nonprofit Cloud object mapping page was found. The mapping may live in a PDF linked from the migration guides page.
- Release notes: only Summer '22, Winter '23, Spring '23, and a Winter '24 note were found.
- A search without a collection filter found no NPSP pages outside `admin/sfdo`, apart from the data model diagram on the developer site.

## Final Report Template

When you finish, report:

1. Passes completed and queries run.
2. New pages added, by relevance and by pass.
3. Whether the new-page rate was falling by the end of Pass 1 (a rate near zero means the core is complete).
4. Titles whose own page did not appear in the top results.
5. Anything you could not do, and why.
6. The branch name you pushed.
