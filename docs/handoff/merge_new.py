"""Merge new pages into the index and rebuild it.
Usage: python3 merge_new.py <repo>/docs <found_dir> <work_dir>
  <repo>/docs  folder holding npsp_docs_index.json (current index)
  <found_dir>  folder of found_*.json files, each a JSON array of NEW pages
  <work_dir>   scratch folder for the merged pages file
Writes <work_dir>/pages_merged.json, then runs build_index.py to rewrite the three index files in <repo>/docs.
"""
import glob, json, os, subprocess, sys
docs, found, work = sys.argv[1], sys.argv[2], sys.argv[3]
cur = json.load(open(os.path.join(docs, "npsp_docs_index.json"), encoding="utf-8"))["entries"]
pages = {}
for e in cur:
    pages[e["documentPath"] or e["url"]] = {"documentPath": e["documentPath"], "title": e["title"], "url": e["url"],
        "collection": e["collection"], "release": e["release"], "product": "Nonprofit", "area": e["category"],
        "relevance": e["relevance"], "summary": e["summary"]}
rank = {"npsp-core": 0, "npsp-mention": 1, "adjacent": 2}
new = 0
for f in sorted(glob.glob(os.path.join(found, "found_*.json"))):
    for e in json.load(open(f, encoding="utf-8")):
        k = e.get("documentPath") or e.get("url")
        if not k:
            continue
        if k in pages:
            if rank.get(e.get("relevance"), 3) < rank.get(pages[k]["relevance"], 3):
                pages[k]["relevance"] = e["relevance"]
            continue
        pages[k] = {x: e.get(x, "") for x in ("documentPath", "title", "url", "collection", "release", "product", "area", "relevance", "summary")}
        new += 1
os.makedirs(work, exist_ok=True)
merged = os.path.join(work, "pages_merged.json")
json.dump(list(pages.values()), open(merged, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"new pages added: {new}; total: {len(pages)}")
subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_index.py"), merged, docs], check=True)
