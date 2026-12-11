"""Build an offline, self-contained catalog browser from local records."""
import argparse
import json
from pathlib import Path

from capability_search import Catalog

TEMPLATE = r"""<!doctype html>
<html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Capability Map</title>
<style>
body{font:16px/1.6 system-ui,sans-serif;max-width:960px;margin:auto;padding:24px;color:#203047;background:#f7f9fc}
h1{margin-bottom:0} input,select{font:inherit;padding:8px;max-width:100%}
input{width:min(100%,420px);box-sizing:border-box}
.controls{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}
label{display:flex;flex-direction:column}article{background:white;border:1px solid #d3dbe5;border-radius:8px;padding:16px;margin:12px 0}
h2{font-size:1.1rem;margin:0}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}small{color:#465970}
</style>
<h1>AI Capability Map</h1>
<p>能力と実現手段を探索する。ドラフトの記録であり、現在の環境での動作や安全性を保証しません。</p>
<div class="controls">
<label>検索<input id="query" type="search" placeholder="能力ID・名称・説明"></label>
<label>根拠水準<select id="support"><option value="">指定なし</option><option>E0</option><option>E1</option><option>E2</option><option>E3</option><option>E4</option><option>E5</option></select></label>
<label>検証結果<select id="outcome"><option value="">指定なし</option><option>pass</option><option>fail</option><option>partial</option><option>not_tested</option></select></label>
<label>実現手段<select id="kind"><option value="">指定なし</option><option>executor</option><option>connector</option><option>knowledge</option><option>procedure</option><option>observer</option><option>verifier</option><option>runtime</option><option>controller</option></select></label>
</div>
<p id="count" role="status"></p><main id="results"></main>
<script id="catalog" type="application/json">__CATALOG__</script>
<script>
"use strict";
const data = JSON.parse(document.getElementById("catalog").textContent);
const get = id => document.getElementById(id);
const norm = value => value.normalize("NFKC").toLowerCase().trim();
function append(parent, tag, text) {
  const node = document.createElement(tag); node.textContent = text;
  parent.append(node); return node;
}
function render(){
 const query = norm(get("query").value);
 const terms = query ? query.split(/\s+/) : [];
 const level = get("support").value, outcome = get("outcome").value, kind = get("kind").value;
 const filtered = Boolean(level || outcome || kind);
 const rows = [];
 for(const row of data){
   const c = row.capability;
   const id = norm(c.id), names = Object.values(c.name).map(norm);
   const fields = [id,...names,norm(c.description || "")];
   if(!terms.every(t => fields.some(f => f.includes(t)))) continue;
   const pairs = row.matches.filter(m => {
     const a = m.assessment;
     return (!outcome || a.outcome === outcome) &&
       (!kind || m.enabler.types.includes(kind)) &&
       (!level || m.support_levels.some(e => Number(e.slice(1)) >= Number(level.slice(1))));
   });
   if(filtered && !pairs.length) continue;
   const rank = !query ? 3 : query === id ? 0 : names.includes(query) ? 1 : fields.slice(0,-1).some(f => f.includes(query)) ? 2 : 3;
   rows.push({c,pairs,rank});
 }
 rows.sort((a,b)=>a.rank-b.rank || (a.c.id < b.c.id ? -1 : a.c.id > b.c.id ? 1 : 0));
 get("count").textContent = rows.length + " / " + data.length + " 能力";
 const root = get("results"); root.replaceChildren();
 for(const {c,pairs} of rows){
   const article = append(root,"article","");
   append(article,"h2",c.id+" — "+c.name.ja);
   append(article,"small", [c.name.en,c.status].filter(Boolean).join(" / "));
   if(c.description) append(article,"p",c.description);
   if(!pairs.length) append(article,"p","対応評価の記録なし");
   for(const m of pairs){
     const details = append(article,"details","");
     append(details,"summary",m.enabler.name.ja+" | "+m.assessment.outcome+" | "+m.support_levels.join(", "));
     append(details,"pre",JSON.stringify(m,null,2));
   }
 }
}
for(const id of ["query","support","outcome","kind"]) get(id).addEventListener("input",render);
render();
</script></html>
"""


def build(root):
    catalog = Catalog(root)
    rows = []
    for key, c in sorted(catalog.capabilities.items()):
        pairs = []
        for match in catalog.assessments.get(key, []):
            a, e = match["assessment"], match["enabler"]
            support = set(a["support_evidence_ids"])
            # Publish only selected structured metadata, not source documents or evidence prose.
            pairs.append({
                "assessment": {k: a[k] for k in ("id", "status", "outcome", "tool_version", "checked_at", "domain_scope", "support_evidence_ids", "outcome_evidence_ids")},
                "enabler": {k: e[k] for k in ("id", "name", "types", "status", "source_ids")},
                "support_levels": sorted({v["level"] for v in match["evidence"] if v["id"] in support}),
                "evidence": [{k: v[k] for k in ("id", "level", "subject")} for v in match["evidence"]],
            })
        rows.append({"capability": {k: c[k] for k in ("id", "name", "status", "description") if k in c}, "matches": pairs})
    # Prevent catalog text from ending the inert JSON script element.
    payload = json.dumps(rows, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    return TEMPLATE.replace("__CATALOG__", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    page = build(args.root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
