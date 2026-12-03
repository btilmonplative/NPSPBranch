import json, re, csv, os, sys
from collections import Counter, defaultdict
SRC, OUT = sys.argv[1], sys.argv[2]
pages = json.load(open(SRC, encoding="utf-8"))
PREFIX = {"v4s":"Volunteers for Salesforce","volunteers":"Volunteers for Salesforce","pmm":"Program Management Module","program":"Program Management Module",
 "efn":"Einstein for Nonprofits","einstein":"Einstein for Nonprofits","ip":"Data Integrity","insights":"Data Integrity","gem":"Gift Entry Manager","gift":"Gift Entry Manager",
 "gm":"Grants Management","grants":"Grants Management","asl":"Accounting Subledger","accounting":"Accounting Subledger","ofm":"Outbound Funds Module","outbound":"Outbound Funds Module",
 "cm":"Case Management","case":"Case Management","elevate":"Elevate","el":"Elevate","mcngo":"Marketing Cloud for Nonprofits","marketing":"Marketing Cloud for Nonprofits",
 "eda":"Education Data Architecture (compatibility)","npc":"Migration to Nonprofit Cloud","tdtm":"Configuration and Administration","np":"Legacy"}
RULES = [("Release Notes", r"release notes"), ("Install and Upgrade", r"\b(install|upgrade|uninstall|installation date|which version)\b"),
 ("Recurring Donations", r"recurring donation|\brd2?\b|installment"), ("Rollups", r"rollup|roll up"), ("Gift Entry", r"gift entry"),
 ("Data Import", r"data import|importer|advanced mapping|data loader|dry run|import|help text"), ("Payments and Refunds", r"payment|refund"),
 ("Soft Credits", r"soft credit"), ("Allocations and GAUs", r"allocation|\bgau\b|general accounting"),
 ("Households and Addresses", r"household|address"), ("Relationships and Affiliations", r"relationship|affiliation"),
 ("Engagement Plans and Levels", r"engagement plan|\blevel"), ("Campaigns", r"campaign"), ("Reports and Dashboards", r"report|dashboard|tableau|analytics"),
 ("Troubleshooting and FAQ", r"troubleshoot|\berror|faq|known issue|health check"), ("Data Model", r"data model|objects and relationships|data dictionary"),
 ("Legacy", r"legacy|archive|starter pack"), ("Migration to Nonprofit Cloud", r"migrat|nonprofit cloud"),
 ("Donations", r"donation|opportunit|pledge|membership|tribute|matching|in-kind|acknowledg|major gift|grant"),
 ("Contacts and Accounts", r"contact|account|lead|merge|duplicate"),
 ("Configuration and Administration", r"configur|setting|setup|set up|trigger|tdtm|scheduled|batch|label|translat|permission|security|encrypt|lightning|admin|customiz|feature")]
def category(p):
    b = p["documentPath"].split("/")[-1].replace(".html","") if p["documentPath"] else ""
    pre = re.match(r"^[a-z0-9]+", b).group(0) if b else ""
    if p["collection"] == "developer/diagrams": return "Data Model"
    if pre in PREFIX: return PREFIX[pre]
    if pre == "rn" or pre == "release": return "Release Notes"
    t = (p["title"] + " " + p.get("area","")).lower()
    for name, rx in RULES:
        if re.search(rx, t): return name
    return "General"
rank = {"npsp-core":0,"npsp-mention":1,"adjacent":2}
for p in pages: p["category"] = category(p)
pages.sort(key=lambda p: (rank.get(p["relevance"],3), p["category"], p["title"].lower()))
entries = []
for i, p in enumerate(pages, 1):
    entries.append({"id": f"npsp-{i:03d}", "category": p["category"], "relevance": p["relevance"], "title": p["title"],
        "release": p.get("release") or "current", "url": p["url"], "documentPath": p["documentPath"], "collection": p["collection"],
        "summary": p["summary"], "source": "Salesforce Developer (data-models)" if p["collection"].startswith("developer") else "Salesforce Help (admin/sfdo)"})
os.makedirs(OUT, exist_ok=True)
json.dump({"name": "NPSP documentation index", "version": "2", "note": "Index only. Full text is hosted by Salesforce; fetch from the url.",
           "count": len(entries), "entries": entries}, open(os.path.join(OUT,"npsp_docs_index.json"),"w",encoding="utf-8"), indent=1, ensure_ascii=False)
with open(os.path.join(OUT,"npsp_docs_index.tsv"),"w",encoding="utf-8",newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(["id","relevance","category","title","url"])
    for e in entries: w.writerow([e["id"],e["relevance"],e["category"],e["title"],e["url"]])
labels = {"npsp-core":"NPSP Core","npsp-mention":"Pages That Cover NPSP Within Another Topic","adjacent":"Adjacent Products"}
L = ["# NPSP Documentation Index","",f"{len(entries)} entries. Full text is hosted by Salesforce. Each row links to the source.","",
     "Relevance groups: NPSP core pages, pages that cover NPSP within another topic, and products that work alongside NPSP.",""]
cur_rel = cur_cat = None
for e in entries:
    if e["relevance"] != cur_rel:
        cur_rel = e["relevance"]; cur_cat = None; L += ["", f"## {labels.get(cur_rel,cur_rel)}", ""]
    if e["category"] != cur_cat:
        cur_cat = e["category"]; L += ["", f"### {cur_cat}", "", "| Title | Summary | Link |", "| --- | --- | --- |"]
    L.append(f"| {e['title'].replace('|','/')} | {e['summary'].replace('|','/')} | [Open]({e['url']}) |")
open(os.path.join(OUT,"npsp_docs_index.md"),"w",encoding="utf-8").write("\n".join(L)+"\n")
print(len(entries), "entries")
print(Counter(e["relevance"] for e in entries))
for rel in ("npsp-core","npsp-mention","adjacent"):
    print(rel, Counter(e["category"] for e in entries if e["relevance"]==rel).most_common())
print("General examples:", [e["title"] for e in entries if e["category"]=="General"][:15])
