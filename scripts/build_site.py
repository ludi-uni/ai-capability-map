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
:root{color-scheme:light dark;--bg:#f5f7fa;--panel:#fff;--ink:#203047;--muted:#52647a;--line:#d4deea;--accent:#245f9e;--header:#142238}
@media(prefers-color-scheme:dark){:root{--bg:#101925;--panel:#192638;--ink:#e5edf6;--muted:#b1c1d5;--line:#3b4c64;--accent:#9bc9ff;--header:#142238}}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 system-ui,sans-serif;background:var(--bg);color:var(--ink)}
header{background:var(--header);color:#fff;padding:18px max(20px,calc((100% - 1100px)/2))}
header a{color:#c3dfff}nav{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
button,input,select{font:inherit;color:inherit;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 12px}
button{cursor:pointer}button[aria-current="page"]{background:#315a87;color:white;border-color:#a4c9f0}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
main{max-width:1100px;margin:auto;padding:28px 20px}h1,h2,h3,p{margin-top:0}h1{font-size:clamp(1.5rem,4vw,2.3rem);line-height:1.3}
h2{font-size:1.25rem}h3{font-size:1.05rem}small,.muted{color:var(--muted)}a{color:var(--accent)}
.hero,article,.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:20px;margin-bottom:16px}
#query{width:100%;font-size:1.1rem;padding:14px}
.controls,.categories,.quick{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}
.controls label{display:flex;flex-direction:column;max-width:100%}select{max-width:100%}
.categories button{text-align:left;flex:1 1 220px}.categories button[aria-pressed="true"]{border:2px solid var(--accent)}
article p{margin:6px 0}summary{cursor:pointer;color:var(--accent)}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}
#more{display:block;margin:auto}[hidden]{display:none!important}.pair{border-top:1px solid var(--line);padding:12px 0}
</style>
<header><strong>AI Capability Map</strong> · <a href="https://github.com/ludi-uni/ai-capability-map">GitHub</a>
<nav aria-label="メインナビゲーション">
<button data-view="home">ホーム</button><button data-view="capabilities">能力一覧</button><button data-view="tools">実現手段一覧</button><button data-view="guide">評価基準</button>
</nav></header>
<main>
<section class="hero" id="hero"><h1 id="heading">AIに、何をさせたいですか？</h1>
<p id="intro">必要な能力と、それを実現する手段を探す。</p>
<label for="query">キーワード検索</label><input id="query" type="search" placeholder="例：ブラウザ、PDF、Playwright">
<div class="quick" id="quick"><button data-query="ブラウザ">ブラウザ</button><button data-query="PDF">PDF</button><button data-query="検索">検索</button></div>
<p class="muted">カタログは調査中です。記録の有無は、現在の環境での実行可否を保証しません。</p>
</section>
<section id="browse"><h2>能力領域から探す</h2><div class="categories" id="categories"></div></section>
<section id="advanced"><details><summary>詳細な絞り込み</summary><div class="controls">
<label>最低根拠水準<select id="support"><option value="">指定なし</option><option>E0</option><option>E1</option><option>E2</option><option>E3</option><option>E4</option><option>E5</option></select></label>
<label>動作検証結果<select id="outcome"><option value="">指定なし</option><option value="pass">合格</option><option value="fail">不合格</option><option value="partial">部分確認</option><option value="not_tested">未検証</option></select></label>
<label>実現手段<select id="kind"><option value="">指定なし</option><option>executor</option><option>connector</option><option>knowledge</option><option>procedure</option><option>observer</option><option>verifier</option><option>runtime</option><option>controller</option></select></label>
</div></details><button id="reset">検索条件をリセット</button></section>
<section id="guide" class="panel" hidden><h1>評価基準</h1><p>根拠水準は個別の主張に対する証拠の水準です。動作検証結果とは別の情報です。</p><p>未検証・対応評価なしは、実行できないという意味ではありません。記録された版・条件を確認してください。</p><a href="https://github.com/ludi-uni/ai-capability-map/blob/main/docs/capability-assessment.md">評価基準の原文</a></section>
<section id="listing"><h2 id="list-heading">探索結果</h2><p id="count" role="status"></p><div id="results"></div><button id="more" hidden>さらに表示</button></section>
</main>
<script id="catalog" type="application/json">__CATALOG__</script>
<script>
"use strict";
const data=JSON.parse(document.getElementById("catalog").textContent);
const get=id=>document.getElementById(id);
const norm=v=>v.normalize("NFKC").toLowerCase().trim();
const outcomes={pass:"合格",fail:"不合格",partial:"部分確認",not_tested:"未検証"};
let view="home", category="", limit=24;
const roots=data.filter(r=>r.capability.parent_id===null);
const tools=new Map();
for(const row of data) for(const m of row.matches){
 if(!tools.has(m.enabler.id)) tools.set(m.enabler.id,{enabler:m.enabler,links:[]});
 tools.get(m.enabler.id).links.push({c:row.capability,m});
}
function append(parent,tag,text){const n=document.createElement(tag);n.textContent=text;parent.append(n);return n;}
function button(parent,text,fn){const n=append(parent,"button",text);n.type="button";n.addEventListener("click",fn);return n;}
function matchPair(m){
 const l=get("support").value,o=get("outcome").value,k=get("kind").value;
 return (!o||m.assessment.outcome===o)&&(!k||m.enabler.types.includes(k))&&(!l||m.support_levels.some(e=>Number(e.slice(1))>=Number(l.slice(1))));
}
function inCategory(c){return !category||c.id===category||c.id.startsWith(category+".");}
function textFields(c){return [c.id,...Object.values(c.name),c.description||""];}
function showPair(parent,m,label){
 const p=append(parent,"div","");p.className="pair";
 append(p,"strong",label);
 append(p,"p","動作検証： "+(outcomes[m.assessment.outcome]||m.assessment.outcome)+" / 根拠： "+(m.support_levels.join(", ")||"記録なし"));
 append(p,"small","対象版： "+(m.assessment.tool_version||"未記録")+" · 確認日： "+m.assessment.checked_at);
 const d=append(p,"details","");append(d,"summary","評価データを確認");append(d,"pre",JSON.stringify(m,null,2));
}
function render(){
 const query=norm(get("query").value),terms=query?query.split(/\s+/):[];
 const matches=fields=>terms.every(t=>fields.some(f=>norm(f).includes(t)));
 const filtered=Boolean(get("support").value||get("outcome").value||get("kind").value);
 const isTools=view==="tools", isGuide=view==="guide";
 for(const n of document.querySelectorAll("[data-view]")){if(n.dataset.view===view)n.setAttribute("aria-current","page");else n.removeAttribute("aria-current");}
 for(const id of ["hero","advanced","listing"])get(id).hidden=isGuide;
 get("guide").hidden=!isGuide;get("browse").hidden=isGuide||isTools;get("quick").hidden=view!=="home";
 if(isGuide)return;
 get("heading").textContent=view==="home"?"AIに、何をさせたいですか？":isTools?"実現手段から探す":"能力一覧";
 get("intro").textContent=isTools?"登録されたツール・知識・手順と対応能力を確認する。":"必要な能力と、それを実現する手段を探す。";
 get("query").placeholder=isTools?"例：Playwright、Qdrant":"例：ブラウザ、PDF、Playwright";
 const cats=get("categories");cats.replaceChildren();
 for(const r of roots){
  const c=r.capability,n=button(cats,c.name.ja,()=>{category=category===c.id?"":c.id;limit=24;render();});
  n.setAttribute("aria-pressed",String(category===c.id));
 }
 const root=get("results");root.replaceChildren();
 let rows=[];
 if(isTools){
  for(const t of tools.values()){
   if(!matches([t.enabler.id,...Object.values(t.enabler.name)]))continue;
   const links=t.links.filter(l=>matchPair(l.m));
   if(links.length)rows.push({t,links});
  }
  rows.sort((a,b)=>a.t.enabler.id.localeCompare(b.t.enabler.id));
 }else{
  for(const row of data){
   const c=row.capability;if(!inCategory(c))continue;
   const pairs=row.matches.filter(matchPair);
   if(filtered&&!pairs.length)continue;
   const own=matches(textFields(c));
   const found=pairs.filter(m=>matches([m.enabler.id,...Object.values(m.enabler.name)]));
   if(!own&&!found.length)continue;
   if(view==="home"&&!query&&!category&&!filtered&&!pairs.length)continue;
   const id=norm(c.id),names=Object.values(c.name).map(norm);
   const rank=query===id?0:names.includes(query)?1:own?2:3;
   rows.push({c,pairs:own?pairs:found,rank});
  }
  rows.sort((a,b)=>a.rank-b.rank||a.c.id.localeCompare(b.c.id));
 }
 get("list-heading").textContent=isTools?"実現手段":view==="home"&&!query&&!category&&!filtered?"対応手段が記録されている能力":"能力一覧";
 get("count").textContent=rows.length+"件 · "+Math.min(limit,rows.length)+"件表示";
 for(const row of rows.slice(0,limit)){
  const a=append(root,"article","");
  if(isTools){
   append(a,"h3",row.t.enabler.name.ja);append(a,"small",row.t.enabler.id+" · "+row.t.enabler.types.join(", "));
   for(const l of row.links)showPair(a,l.m,l.c.name.ja+" ("+l.c.id+")");
  }else{
   append(a,"h3",row.c.name.ja);append(a,"small",[row.c.id,row.c.name.en].filter(Boolean).join(" · "));
   if(row.c.description)append(a,"p",row.c.description);
   if(!row.pairs.length)append(a,"p","対応手段は未記録です。実現不可能という意味ではありません。");
   for(const m of row.pairs)showPair(a,m,m.enabler.name.ja);
  }
 }
 if(!rows.length)append(root,"p","該当する記録がありません。検索条件を変更してください。");
 get("more").hidden=rows.length<=limit;
}
function reset(){category="";limit=24;for(const id of ["query","support","outcome","kind"])get(id).value="";}
for(const n of document.querySelectorAll("[data-view]"))n.addEventListener("click",()=>{view=n.dataset.view;reset();render();});
for(const n of document.querySelectorAll("[data-query]"))n.addEventListener("click",()=>{get("query").value=n.dataset.query;limit=24;render();});
for(const id of ["query","support","outcome","kind"])get(id).addEventListener("input",()=>{limit=24;render();});
get("reset").addEventListener("click",()=>{reset();render();});
get("more").addEventListener("click",()=>{limit+=24;render();});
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
        rows.append({"capability": {k: c[k] for k in ("id", "name", "status", "description", "parent_id", "level") if k in c}, "matches": pairs})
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
