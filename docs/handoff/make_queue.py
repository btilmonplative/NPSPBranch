"""Build title-query work batches from the current index.
Usage: python3 make_queue.py <repo>/docs/npsp_docs_index.tsv <out_dir> [relevance]
Default relevance is npsp-core. Use adjacent for the second pass.
"""
import csv, os, sys
tsv, out = sys.argv[1], sys.argv[2]
rel = sys.argv[3] if len(sys.argv) > 3 else "npsp-core"
BATCH = 25
rows = [r for r in csv.DictReader(open(tsv, encoding="utf-8"), delimiter="\t") if r["relevance"] == rel]
os.makedirs(out, exist_ok=True)
for i in range(0, len(rows), BATCH):
    path = os.path.join(out, f"batch_{i // BATCH + 1:02d}_{rel}.txt")
    with open(path, "w", encoding="utf-8") as f:
        for r in rows[i:i + BATCH]:
            f.write(f"{r['id']}\t{r['title']}\n")
print(f"{len(rows)} titles -> {(len(rows) + BATCH - 1) // BATCH} batches in {out}")
