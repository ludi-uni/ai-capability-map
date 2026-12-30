"""Build an offline, self-contained catalog browser from local records."""
import argparse
import json
import re
from pathlib import Path

from capability_search import Catalog, load_records
from web_search_terms import aliases_for

CAPABILITY_FIELDS = ("id", "name", "status", "description", "parent_id", "level",
                     "inputs", "outputs", "evidence_requirements", "risks",
                     "related_ids", "requires_ids")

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
button,input,select{font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 12px}
button{cursor:pointer}button[aria-current="page"]{background:#315a87;color:white;border-color:#a4c9f0}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
main{max-width:1100px;margin:auto;padding:28px 20px}h1,h2,h3,p{margin-top:0}h1{font-size:clamp(1.5rem,4vw,2.3rem);line-height:1.3}
h2{font-size:1.25rem}h3{font-size:1.05rem}small,.muted{color:var(--muted)}a{color:var(--accent)}
.hero,article,.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:20px;margin-bottom:16px}
#query{width:100%;font-size:1.1rem;padding:14px}
.controls,.categories,.quick{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}
.controls label{display:flex;flex-direction:column;max-width:100%}select{max-width:100%}
.categories button{text-align:left;flex:1 1 220px}.categories button[aria-pressed="true"]{border:2px solid var(--accent)}
article p{margin:6px 0}summary{cursor:pointer;color:var(--accent)}dl{display:grid;grid-template-columns:minmax(100px,1fr) minmax(0,3fr);gap:8px 16px;margin:12px 0}dt{color:var(--muted)}dd{margin:0;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;margin:12px 0}th,td{text-align:left;vertical-align:top;border-bottom:1px solid var(--line);padding:8px;overflow-wrap:anywhere}details{margin-top:8px} @media(max-width:480px){dl{grid-template-columns:1fr;gap:4px}dd{margin-bottom:8px}}
#more{display:block;margin:auto}[hidden]{display:none!important}.pair{border-top:1px solid var(--line);padding:12px 0}
button,select{min-height:44px}summary{padding:8px 0}article{overflow-wrap:anywhere} .item-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}.item-actions a{display:inline-block;padding:8px 0}.skip{position:absolute;left:12px;top:8px;padding:10px;background:var(--panel);color:var(--ink);transform:translateY(-200%)}.skip:focus{transform:none}.categories button[aria-pressed="true"]{background:var(--accent);color:var(--panel)} @media(max-width:600px){main{padding:16px 12px}header{padding:12px}nav button{flex:1 1 42%}.hero,article,.panel{padding:14px}.categories button{flex:1 1 44%}.controls label{flex:1 1 100%}.controls select{width:100%}#more{width:100%}}
.definition[open]{background:var(--bg);border-radius:8px;padding:4px 14px 14px}
.definition ul{margin:6px 0;padding-inline-start:22px}.definition li+li{margin-top:4px}
.definition h4{margin:12px 0 4px}.definition small{display:block;margin-bottom:6px}
.definition-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,350px),1fr));column-gap:28px}
.definition-grid:empty{display:none}.definition-grid a{display:inline-block;padding:4px 0}
.definition-grid:not(:empty)+.definition-grid:not(:empty){border-top:1px solid var(--line);margin-top:10px}
</style>
<a class="skip" href="#main-content">本文へ移動</a>
<header><strong>AI Capability Map</strong> · <a href="https://github.com/ludi-uni/ai-capability-map">GitHub</a>
<nav aria-label="メインナビゲーション">
<button data-view="home">ホーム</button><button data-view="capabilities">能力一覧</button><button data-view="tools">ツール一覧</button><button data-view="guide">評価基準</button>
</nav></header>
<main id="main-content" tabindex="-1">
<section class="hero" id="hero"><h1 id="heading">AIに、何をさせたいですか？</h1>
<p id="intro">必要な能力と、それを実現する手段を探す。</p>
<label for="query">キーワード検索（やりたいこと・ツール名）</label><input id="query" type="search" placeholder="例：Web操作、PDFを読む、Playwright">
<div class="quick" id="quick"><button data-query="ブラウザ">ブラウザ</button><button data-query="PDF">PDF</button><button data-query="検索">検索</button></div>
<p class="muted">カタログは調査中です。記録の有無は、現在の環境での実行可否を保証しません。</p>
</section>
<section id="browse"><h2>能力領域から探す</h2><div class="categories" id="categories"></div></section>
<section id="advanced"><details><summary>詳細な絞り込み</summary><div class="controls">
<label>最低根拠水準<select id="support"><option value="">指定なし</option><option value="E0">E0 発見</option><option value="E1">E1 資料確認</option><option value="E2">E2 実装確認</option><option value="E3">E3 実行確認</option><option value="E4">E4 条件検証</option><option value="E5">E5 再現確認</option></select></label>
<label>動作検証結果<select id="outcome"><option value="">指定なし</option><option value="pass">合格</option><option value="fail">不合格</option><option value="partial">部分確認</option><option value="not_tested">未検証</option></select></label>
<label>実現手段<select id="kind"><option value="">指定なし</option><option value="executor">実行</option><option value="connector">接続</option><option value="knowledge">知識</option><option value="procedure">手順</option><option value="observer">観測</option><option value="verifier">検証</option><option value="runtime">実行環境</option><option value="controller">制御</option></select></label>
</div></details><button id="reset">検索条件をリセット</button></section>
<section id="guide" class="panel" hidden>
<h1 tabindex="-1">評価基準 — 何を確認しているの？</h1>
<p>このサイトでは、AIが使える手段を探すために「どんな機能があるか」「どこまで確かめたか」「どう使えるか」を分けて記録しています。ツールに総合点を付けたり、安全性を保証したりするものではありません。</p>
<p>「ツール一覧」には「手順」や「知識」として参照するガイドや仕様書も含みます。例えば、作業を分解する手引きは計画の参考になります。自動で作業を割り当てる機能まで確認したわけではありません。</p>
<h2>1. 根拠の水準：どこまで調べたか</h2>
<p>例えば、ブラウザを操作できるツールを見つけた場合、公式説明に書いてあるだけなのか、実際に操作して成功条件を確認したのかでは、根拠が異なります。</p>
<table><thead><tr><th scope="col">水準</th><th scope="col">意味</th></tr></thead><tbody>
<tr><th scope="row">E0 発見</th><td>候補の名前やURLを見つけた段階。機能は未確認。</td></tr>
<tr><th scope="row">E1 資料確認</th><td>公式資料などに対象機能の記載を確認した。</td></tr>
<tr><th scope="row">E2 実装確認</th><td>ソースコードや実装情報から対象機能を確認した。</td></tr>
<tr><th scope="row">E3 実行確認</th><td>特定の環境で実行した証拠がある。</td></tr>
<tr><th scope="row">E4 条件検証</th><td>事前に示した成功条件と実行結果を照合した。</td></tr>
<tr><th scope="row">E5 再現確認</th><td>独立した再試験などで評価結果の再現を確認した。</td></tr>
</tbody></table>
<p>水準は個別の主張に対する根拠であり、ツール全体の品質点ではありません。E3以上に進むために必ずE2が必要というわけでもありません。</p>
<h2>2. 動作検証：試した結果はどうだったか</h2>
<dl><dt>合格</dt><dd>設定した成功条件を満たした。</dd><dt>不合格</dt><dd>設定した成功条件を満たさなかった。</dd><dt>部分確認</dt><dd>条件の一部のみ確認できた。</dd><dt>未検証</dt><dd>動作検証の結果がまだ記録されていない。</dd></dl>
<p>例えばE1・未検証なら、資料で機能は確認したものの実行結果は未記録です。E4・不合格なら、成功条件と照合した結果が不合格だったという意味です。根拠が強いことと成功したことは別です。</p>
<h2>3. AIからの使いやすさ：7つの観点</h2>
<p>能力とツールの組み合わせごとに、次の観点を0〜3で記録します。未確認と対象外は点数とは別に扱います。</p>
<dl><dt>利用しやすさ</dt><dd>人間の介入なしでCLIやAPIなどから使えるか。</dd><dt>操作の自由度</dt><dd>操作の条件や手順をどこまで指定できるか。</dd><dt>結果の観測</dt><dd>実行結果やログを取得できるか。</dd><dt>結果の検証</dt><dd>成功したか客観的・機械的に確認できるか。</dd><dt>自動化</dt><dd>許可された範囲でどこまで人間の介入なしに実行できるか。</dd><dt>連携</dt><dd>他のツールとデータや操作をつなげられるか。</dd><dt>復旧</dt><dd>失敗を検出し再試行・復元できるか。</dd></dl>
<p>0は確認された非対応、1〜3は各観点の対応段階です。未確認は0ではありません。総合点への換算は行いません。</p>
<h2>4. 利用条件：自分の環境で使えるか</h2>
<p>対応OS、必要な権限、費用、ライセンス、外部通信、隔離などを確認します。実際に使う前に、対象バージョンと確認条件を照らし合わせてください。記録がないことは、利用できないという意味ではありません。</p>
<p><a href="https://github.com/ludi-uni/ai-capability-map/blob/main/docs/capability-assessment.md">詳しい評価基準（原文）</a></p>
</section>
<section id="listing"><h2 id="list-heading" tabindex="-1">探索結果</h2><p id="count" role="status"></p><div id="results"></div><button id="more" hidden>さらに表示</button></section>
</main>
<script id="catalog" type="application/json">__CATALOG__</script>
<script id="enabler-catalog" type="application/json">__ENABLERS__</script>
<script id="source-catalog" type="application/json">__SOURCES__</script>
<script id="evidence-source-index" type="application/json">__EVIDENCE_SOURCES__</script>
<script>
"use strict";
const data=JSON.parse(document.getElementById("catalog").textContent);
const get=id=>document.getElementById(id);
const norm=v=>v.normalize("NFKC").toLowerCase().trim();
const outcomes={pass:"合格",fail:"不合格",partial:"部分確認",not_tested:"未検証"};
const levels={E0:"発見",E1:"資料確認",E2:"実装確認",E3:"実行確認",E4:"条件検証",E5:"再現確認"};
const types={executor:"実行",connector:"接続",knowledge:"知識",procedure:"手順",observer:"観測",verifier:"検証",runtime:"実行環境",controller:"制御"};
const statuses={draft:"暫定",active:"有効",deprecated:"非推奨"};
const axes={A01:"利用しやすさ",A02:"操作の自由度",A03:"結果の観測",A04:"結果の検証",A05:"自動化",A06:"連携",A07:"復旧"};
const operational={O01:"利用インターフェース",O02:"実行環境",O03:"配置方法",O04:"費用",O05:"ライセンス",O06:"保守状況",O07:"権限",O08:"副作用",O09:"プライバシー",O10:"隔離"};
const levelText=l=>l+" "+(levels[l]||"");
const typeText=t=>types[t]||t;
const sources=new Map(JSON.parse(get("source-catalog").textContent).map(s=>[s.id,s]));
const evidenceSources=new Map(Object.entries(JSON.parse(get("evidence-source-index").textContent)));
function externalLink(parent,url,label){
 if(!url)return false;
 try{const u=new URL(url);if(!["http:","https:"].includes(u.protocol)||u.username||u.password)return false;
 const a=append(parent,"a",label);a.href=u.href;a.rel="noopener noreferrer";a.target="_blank";return true;}catch{return false;}
}
function sourceLink(parent,id){
 const s=sources.get(id);
 if(s&&externalLink(parent,s.url,s.name.ja)){append(parent,"span","（確認日："+s.checked_at+"）");}
 else recordLink(parent,"sources",id);
}
function shareHref(kind,id){return "#"+new URLSearchParams({view:kind,id}).toString();}
function shareLink(parent,kind,id,label="この項目へのリンク"){
 const a=append(parent,"a",label);a.href=shareHref(kind,id);return a;
}
const recordLink=(parent,kind,id)=>{const a=append(parent,"a",id);a.href="https://github.com/ludi-uni/ai-capability-map/blob/main/data/"+kind+"/"+encodeURIComponent(id)+".json";};
function field(dl,label,value){append(dl,"dt",label);append(dl,"dd",value||"未記録");}
function listLinks(parent,title,kind,ids){append(parent,"h3",title);if(!ids.length){append(parent,"p","未記録");return;}const ul=append(parent,"ul","");for(const id of ids){const li=append(ul,"li","");if(kind==="sources")sourceLink(li,id);else recordLink(li,kind,id);}}
function linkedEvidence(parent,ids,evidence){if(!ids.length){append(parent,"span","根拠未記録");return;}for(const id of ids){const p=append(parent,"p","");const e=evidence.find(x=>x.id===id);if(e)append(p,"span",levelText(e.level)+" — ");recordLink(p,"evidence",id);for(const source of evidenceSources.get(id)||[]){const line=append(parent,"p","出典： ");sourceLink(line,source);}}}

let view="home", category="", limit=24, selectedId="";
const roots=data.filter(r=>r.capability.parent_id===null);
const capabilities=new Map(data.map(({capability:c})=>[c.id,{name:c.name.ja,relatedFrom:[],requiredBy:[]}]));
// Only direct records contribute reverse links. Category membership is not a prerequisite.
for(const {capability:c} of data){
 for(const id of c.related_ids||[])capabilities.get(id)?.relatedFrom.push(c.id);
 for(const id of c.requires_ids||[])capabilities.get(id)?.requiredBy.push(c.id);
}
const tools=new Map(JSON.parse(get("enabler-catalog").textContent).map(e=>[e.id,{enabler:e,links:[]}]));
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
function textFields(c){return [c.id,...Object.values(c.name),c.description||"",...(c.search_aliases||[])];}
function toolFields(e){return [e.id,...Object.values(e.name),e.description||""];}
function exactFields(c){return [c.id,...Object.values(c.name),c.description||""];}
function detailGroup(parent,title){
 const group=append(parent,"div","");
 append(group,"h4",title);
 return group;
}
function textList(parent,title,values,note){
 if(!values?.length)return;
 const group=detailGroup(parent,title);
 const ul=append(group,"ul","");
 for(const value of values)append(ul,"li",value);
 if(note)append(group,"small",note);
}
function capabilityLinks(parent,title,ids){
 if(!ids?.length)return;
 const ul=append(detailGroup(parent,title),"ul","");
 ul.setAttribute("aria-label",title);
 for(const id of ids){
  const li=append(ul,"li",""),target=capabilities.get(id);
  if(target)shareLink(li,"capabilities",id,target.name+" ("+id+")");
  else append(li,"span",id+"（参照先未登録）");
 }
}
function showCapabilityDetails(parent,c){
 const {relatedFrom,requiredBy}=capabilities.get(c.id);
 const lists=[c.inputs,c.outputs,c.evidence_requirements,c.risks,c.related_ids,relatedFrom,requiredBy];
 if(!lists.some(items=>items?.length)&&!("requires_ids" in c))return;
 const d=append(parent,"details","");
 d.className="definition";
 append(d,"summary","能力の詳細");
 const facts=append(d,"div",""),links=append(d,"div","");
 facts.className=links.className="definition-grid";
 textList(facts,"入力",c.inputs);
 textList(facts,"出力",c.outputs);
 textList(facts,"検証条件",c.evidence_requirements,"検証条件は能力を確かめる方法です。実施結果は手段ごとに記録します。");
 textList(facts,"リスク",c.risks);
 capabilityLinks(links,"関連先",c.related_ids);
 capabilityLinks(links,"関連元（逆引き）",relatedFrom);
 capabilityLinks(links,"前提となる能力",c.requires_ids);
 if(c.requires_ids?.length===0){
  append(detailGroup(links,"前提となる能力"),"p","無条件の前提は記録されていません。");
 }
 capabilityLinks(links,"この能力を前提とする項目",requiredBy);
}
function showPair(parent,m,label){
 const p=append(parent,"div","");p.className="pair";
 const a=m.assessment;
 shareLink(p,view==="tools"?"capabilities":"tools",view==="tools"?a.capability_id:m.enabler.id,label);
 const kind=view==="tools"?"":"種類： "+m.enabler.types.map(typeText).join("、")+" / ";
 append(p,"p",kind+"動作検証： "+(outcomes[a.outcome]||a.outcome)+" / 根拠： "+(m.support_levels.map(levelText).join(", ")||"記録なし"));
 append(p,"small","対象版： "+(a.tool_version||"未記録")+" · 確認日： "+a.checked_at);
 const d=append(p,"details","");append(d,"summary","評価の詳細");
 const dl=append(d,"dl","");
 field(dl,"評価の状態",statuses[a.status]||a.status);
 field(dl,"対象バージョン",a.tool_version);
 field(dl,"確認日",a.checked_at);
 field(dl,"適用範囲",a.domain_scope.type==="cross-domain"?"分野横断":a.domain_scope.type==="specific"?a.domain_scope.domain_ids.join("、"):"不明");
 field(dl,"確認条件",(a.conditions||[]).join(" / "));
 if((a.contributors||[]).length)field(dl,"貢献者",a.contributors.map(c=>c.display_name+(c.contribution?"（"+c.contribution+"）":"")).join("、"));
 append(d,"h3","能力に対応する根拠");linkedEvidence(d,a.support_evidence_ids,m.evidence);
 append(d,"h3","動作検証の根拠");linkedEvidence(d,a.outcome_evidence_ids,m.evidence);
 append(d,"h3","AIからの使いやすさ");
 const scores=append(d,"dl","");
 for(const [id,name] of Object.entries(axes)){
   const v=(a.ratings||{})[id];
   append(scores,"dt",name);
   const dd=append(scores,"dd",!v||v.value==="unknown"?"未確認":v.value==="not_applicable"?"対象外":String(v.value)+" / 3");
   if(v&&v.reason)append(dd,"p",v.reason);
   if(v)linkedEvidence(dd,v.evidence_ids,m.evidence);
 }
 append(d,"h3","運用上の条件");
 const ops=append(d,"dl","");
 for(const [id,name] of Object.entries(operational)){
   const v=(a.operational||{})[id];append(ops,"dt",name);const dd=append(ops,"dd",v?v.value:"未記録");
   if(v)linkedEvidence(dd,v.evidence_ids,m.evidence);
 }
 listLinks(d,"出典レコード","sources",m.enabler.source_ids);
 const raw=append(d,"p","元の評価レコード： ");recordLink(raw,"assessments",a.id);
}
function render(start=0){
 const query=norm(get("query").value),terms=query?query.split(/\s+/):[];
 const matches=fields=>terms.every(t=>fields.some(f=>norm(f).includes(t)));
 const filtered=Boolean(get("support").value||get("outcome").value||get("kind").value);
 const isTools=view==="tools", isGuide=view==="guide";
 for(const n of document.querySelectorAll("[data-view]")){if(n.dataset.view===view)n.setAttribute("aria-current","page");else n.removeAttribute("aria-current");}
 for(const id of ["hero","advanced","listing"])get(id).hidden=isGuide;
 get("guide").hidden=!isGuide;get("browse").hidden=isGuide||isTools;get("quick").hidden=view!=="home";
 if(isGuide)return;
 get("heading").textContent=view==="home"?"AIに、何をさせたいですか？":isTools?"ツール一覧":"能力一覧";
 get("intro").textContent=isTools?"登録されたツール・知識・手順と対応能力を確認する。":"必要な能力と、それを実現する手段を探す。";
 get("query").placeholder=isTools?"例：Playwright、Qdrant":"例：ブラウザ、PDF、Playwright";
 const cats=get("categories");cats.replaceChildren();
 for(const r of roots){
  const c=r.capability,n=button(cats,c.name.ja,()=>{clearSelection();category=category===c.id?"":c.id;limit=24;render();const replacement=[...get("categories").querySelectorAll("button")].find(b=>b.dataset.category===c.id);if(replacement)replacement.focus();});
  n.dataset.category=c.id;n.setAttribute("aria-pressed",String(category===c.id));
 }
 const root=get("results");
 if(!start)root.replaceChildren();
 let rows=[];
 if(isTools){
  for(const t of tools.values()){
   if(selectedId&&t.enabler.id!==selectedId)continue;
   const own=matches(toolFields(t.enabler));
   const links=t.links.filter(l=>matchPair(l.m)&&(own||matches([...toolFields(t.enabler),...textFields(l.c)])));
   if(get("kind").value&&!t.enabler.types.includes(get("kind").value))continue;
   if(!links.length&&(!own||get("support").value||get("outcome").value||t.links.length&&filtered))continue;
   rows.push({t,links});
  }
  rows.sort((a,b)=>a.t.enabler.id.localeCompare(b.t.enabler.id));
 }else{
  for(const row of data){
   const c=row.capability;if(selectedId&&c.id!==selectedId)continue;if(!inCategory(c))continue;
   const pairs=row.matches.filter(matchPair);
   if(filtered&&!pairs.length)continue;
   const own=matches(textFields(c));
   const found=pairs.filter(m=>matches([...textFields(c),...toolFields(m.enabler)]));
   if(!own&&!found.length)continue;
   if(view==="home"&&!query&&!category&&!filtered&&!pairs.length)continue;
   const id=norm(c.id),names=Object.values(c.name).map(norm);
   const rank=query===id?0:names.includes(query)?1:matches(exactFields(c))?2:own?3:4;
   rows.push({c,pairs:own?pairs:found,rank});
  }
  rows.sort((a,b)=>a.rank-b.rank||a.c.id.localeCompare(b.c.id));
 }
 get("list-heading").textContent=isTools?"ツール一覧":view==="home"&&!query&&!category&&!filtered?"対応手段が記録されている能力":"能力一覧";
 get("count").textContent=(selectedId?"個別表示 · ":"")+rows.length+"件 · "+Math.min(limit,rows.length)+"件表示";
 if(selectedId)button(root,"一覧に戻る",()=>{selectedId="";history.replaceState(null,"", "#"+new URLSearchParams({view}).toString());render();get("list-heading").focus();});
 for(const row of rows.slice(start,limit)){
  const a=append(root,"article","");
  if(isTools){
   append(a,"h3",row.t.enabler.name.ja);append(a,"small",row.t.enabler.id+" · "+row.t.enabler.types.map(typeText).join("、"));
   const actions=append(a,"div","");actions.className="item-actions";shareLink(actions,"tools",row.t.enabler.id);externalLink(actions,row.t.enabler.homepage,"公式サイト");
   if(row.t.enabler.description)append(a,"p",row.t.enabler.description);
   if(!row.links.length)append(a,"p","対応能力は未記録です。");
   for(const l of row.links)showPair(a,l.m,l.c.name.ja+" ("+l.c.id+")");
  }else{
   append(a,"h3",row.c.name.ja);append(a,"small",[row.c.id,row.c.name.en].filter(Boolean).join(" · "));
   const actions=append(a,"div","");actions.className="item-actions";shareLink(actions,"capabilities",row.c.id);
   if(row.c.description)append(a,"p",row.c.description);
   if(query&&!matches(exactFields(row.c))&&matches(textFields(row.c)))append(a,"small","関連キーワードで一致");
   showCapabilityDetails(a,row.c);
   if(!row.pairs.length)append(a,"p","対応手段は未記録です。実現不可能という意味ではありません。");
   for(const m of row.pairs)showPair(a,m,m.enabler.name.ja);
  }
 }
 if(!rows.length){append(root,"p","該当する記録がありません。短いキーワードに変えるか、絞り込みを解除してください。");button(root,"検索条件をリセット",()=>{clearSelection();reset();render();get("query").focus();});}
 get("more").hidden=rows.length<=limit;
}
function reset(){category="";selectedId="";limit=24;for(const id of ["query","support","outcome","kind"])get(id).value="";}
function readRoute(){
 const p=new URLSearchParams(location.hash.slice(1)),next=p.get("view"),id=p.get("id");
 if(!["home","capabilities","tools","guide"].includes(next))return false;
 reset();view=next;selectedId=(view==="tools"||view==="capabilities")&&id?id:"";render();return true;
}
function clearSelection(){if(selectedId){selectedId="";history.replaceState(null,"","#"+new URLSearchParams({view}).toString());}}
// The URL fragment belongs to the record route, including when skipping navigation.
document.querySelector(".skip").addEventListener("click",event=>{
 event.preventDefault();
 const main=get("main-content");
 main.focus({preventScroll:true});main.scrollIntoView();
});
for(const n of document.querySelectorAll("[data-view]"))n.addEventListener("click",()=>{const next="#"+new URLSearchParams({view:n.dataset.view}).toString();if(location.hash===next){reset();render();}else location.hash=next;});
window.addEventListener("hashchange",()=>{if(readRoute()){if(view!=="guide")get("list-heading").focus();else get("guide").querySelector("h1").focus();}else if(!location.hash){reset();view="home";render();}});
for(const n of document.querySelectorAll("[data-query]"))n.addEventListener("click",()=>{clearSelection();get("query").value=n.dataset.query;limit=24;render();});
for(const id of ["query","support","outcome","kind"])get(id).addEventListener("input",()=>{clearSelection();limit=24;render();});
get("reset").addEventListener("click",()=>{clearSelection();reset();render();});
get("more").addEventListener("click",()=>{
 const start=limit;
 limit+=24;render(start);
 const first=get("results").children[start];
 if(first){first.tabIndex=-1;first.focus();}
});
if(!readRoute())render();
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
                "assessment": {**{k: a[k] for k in ("id", "capability_id", "status", "outcome", "tool_version", "checked_at", "domain_scope", "support_evidence_ids", "outcome_evidence_ids", "conditions", "ratings")}, "operational": a.get("operational", {}), "contributors": a.get("contributors", [])},
                "enabler": {k: e[k] for k in ("id", "name", "types", "status", "source_ids", "description", "homepage") if k in e},
                "support_levels": sorted({v["level"] for v in match["evidence"] if v["id"] in support}),
                "evidence": [{k: v[k] for k in ("id", "level", "subject")} for v in match["evidence"]],
            })
        exported = {field: c[field] for field in CAPABILITY_FIELDS if field in c}
        exported["search_aliases"] = aliases_for(c)
        rows.append({"capability": exported, "matches": pairs})
    enablers = [{k: e[k] for k in ("id", "name", "types", "status", "source_ids", "description", "homepage") if k in e}
                for _, e in sorted(catalog.enablers.items())]
    source_records = load_records(root, "sources")
    sources = [{k: source[k] for k in ("id", "name", "url", "checked_at")}
               for _, source in sorted(source_records.items())]
    evidence_sources = {key: value["source_ids"] for key, value in sorted(catalog.evidence.items())}
    payloads = {"__CATALOG__": rows, "__ENABLERS__": enablers,
                "__SOURCES__": sources, "__EVIDENCE_SOURCES__": evidence_sources}

    def safe_payload(match):
        # Keep text inside its JSON script and never expand placeholders in records.
        value = payloads[match[0]]
        return json.dumps(value, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")

    return re.sub("|".join(payloads), safe_payload, TEMPLATE)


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
