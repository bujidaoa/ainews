"""Export collected news to a single self-contained HTML file.

Runs on the owner's local machine. Input is the local snapshot
(~/.ainews/feed.json, written by the collector's private mode on the
server and copied home with scp) when it exists; otherwise the local
SQLite database (~/.ainews/news.sqlite3). Pass --snapshot or --db to
choose explicitly. Writes one HTML file with the data embedded as JSON
and CSS/JS inlined. The output makes no network requests: open it
directly with file:// and it just works. It never collects, never
publishes, and never touches the repository data/feed.json.

Usage (locally, after copying the snapshot home):

    python3 -m scripts.export_html --snapshot ~/ainews-feed.json --out ~/ainews.html
    python3 -m scripts.export_html --out ~/ainews.html
    python3 -m scripts.export_html --db /path/news.sqlite3 --out /path/out.html
"""

import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from collector.sources import Sources, is_url  # noqa: E402

CSS = """:root{color-scheme:light dark;--bg:#f7f7f5;--panel:#fff;--ink:#1a1d21;--muted:#6b7280;--line:#e5e4e0;--accent:#1456cb;--chip:#ececea}
@media(prefers-color-scheme:dark){:root{--bg:#121417;--panel:#1a1d21;--ink:#e8eaed;--muted:#9aa0a6;--line:#2e3236;--accent:#8bb6ff;--chip:#26292e}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}
header{border-bottom:1px solid var(--line);background:var(--panel)}
.header-inner,main,footer{max-width:760px;margin:auto;padding:24px}
.header-inner{display:flex;align-items:flex-end;justify-content:space-between;gap:20px}
h1{margin:0;font-size:30px;letter-spacing:-.03em;line-height:1.2}
header p{margin:4px 0 0;color:var(--muted);font-size:14px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.status{display:flex;align-items:baseline;gap:6px;flex-wrap:wrap;margin:0 0 18px;color:var(--muted);font-size:14px}
.status strong{color:var(--ink);font-size:20px}
.status .dot{color:var(--muted)}
.status .updated{margin-left:auto;font-size:13px}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px}
.toolbar label{display:grid;gap:4px;font-size:12px;color:var(--muted)}
.search-label{flex:1;min-width:220px}
.category-label{min-width:140px}
input,select{font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:9px 12px;min-width:0;width:100%}
input:focus,select:focus,button:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px}
.chip{font:inherit;font-size:13px;color:var(--ink);background:var(--chip);border:1px solid var(--line);border-radius:999px;padding:5px 13px;cursor:pointer}
.chip:hover{border-color:var(--muted)}
.chip.active{background:var(--ink);border-color:var(--ink);color:var(--bg);font-weight:600}
.section-head{display:flex;justify-content:space-between;align-items:baseline;margin:20px 0 4px}
h2{font-size:18px;margin:0}
.section-head span{font-size:13px;color:var(--muted)}
#notice{margin:0}
.day h3{font-size:13px;letter-spacing:.08em;color:var(--muted);text-transform:uppercase;margin:22px 0 2px}
.day ul{padding:0;margin:0;list-style:none}
.day li{padding:14px 0;border-bottom:1px solid var(--line)}
.day li a{color:var(--ink);display:block;font-weight:600;font-size:17px;line-height:1.5;overflow-wrap:anywhere}
.day li a:hover{color:var(--accent)}
.meta{margin:5px 0 0;color:var(--muted);font-size:13px}
.empty{padding:28px;border:1px dashed var(--line);border-radius:12px;text-align:center;color:var(--muted);margin-top:16px}
footer{color:var(--muted);font-size:12px;border-top:1px solid var(--line);margin-top:32px}
@media(max-width:650px){.header-inner,main,footer{padding:18px}.header-inner{align-items:flex-start;flex-direction:column;gap:8px}h1{font-size:26px}.status .updated{margin-left:0;width:100%}.toolbar{flex-direction:column}.category-label{min-width:0}}"""

JS = """"use strict";
const $ = id => document.getElementById(id);
let data = null;
let selectedSource = "";
const categories = {official:"官方博客",social:"社交热点",community:"技术社区",repository:"开源项目",media:"科技媒体",research:"研究机构"};
function safeURL(value){
  try{const u=new URL(value);return ["http:","https:"].includes(u.protocol)&&!u.username&&!u.password?u.href:null}catch{return null}
}
function text(tag,value){const e=document.createElement(tag);e.textContent=value;return e}
function link(label,url){const a=text("a",label);const safe=safeURL(url);if(safe){a.href=safe;a.target="_blank";a.rel="noopener noreferrer"}return a}
function dateParts(value){
  const d=new Date(value);
  if(!value||Number.isNaN(d.getTime()))return null;
  const pad=n=>String(n).padStart(2,"0");
  const date=d.getFullYear()+"/"+pad(d.getMonth()+1)+"/"+pad(d.getDate());
  const time=pad(d.getHours())+":"+pad(d.getMinutes());
  return {d,date,time};
}
function dayKey(value){
  const p=dateParts(value);
  if(!p)return "";
  const m=p.date.match(/(\\d+)\\/(\\d+)\\/(\\d+)/);
  return m?m[1]+"-"+m[2]+"-"+m[3]:"";
}
function todayKey(offsetDays){
  const now=new Date(Date.now()+offsetDays*86400000);
  return dayKey(now.toISOString());
}
function groupLabel(key){
  if(key===todayKey(0))return "今天";
  if(key===todayKey(-1))return "昨天";
  return "更早";
}
function timeLabel(value){
  const p=dateParts(value);
  if(!p)return "时间未知";
  const d=new Date(value);
  const diff=Date.now()-d.getTime();
  if(diff>=0&&diff<60000)return "刚刚";
  if(diff>=0&&diff<3600000)return Math.floor(diff/60000)+"分钟前";
  const key=dayKey(value);
  if(key===todayKey(0)&&diff>=0&&diff<86400000)return Math.floor(diff/3600000)+"小时前";
  if(key===todayKey(-1))return "昨天 "+p.time;
  const m=p.date.match(/(\\d+)\\/(\\d+)\\/(\\d+)/);
  return m?Number(m[2])+"月"+Number(m[3])+"日 "+p.time:p.date+" "+p.time;
}
function dateLabel(value){
  const p=dateParts(value);
  return p?p.date+" "+p.time:"未知";
}
function option(select,value,label){const o=text("option",label);o.value=value;select.append(o)}
function renderChips(){
  const chips=$("chips");chips.replaceChildren();
  const make=(value,label)=>{
    const b=text("button",label);b.type="button";b.className="chip"+(selectedSource===value?" active":"");
    b.setAttribute("aria-pressed",selectedSource===value?"true":"false");
    b.addEventListener("click",()=>{selectedSource=value;renderChips();render();});
    chips.append(b);
  };
  make("","全部来源");
  for(const s of data.sources)make(s.id,s.name);
}
function render(){
  if(!data)return;
  const query=$("search").value.trim().toLocaleLowerCase();
  const category=$("category").value;
  const byId=new Map(data.sources.map(s=>[s.id,s]));
  const matching=data.items.filter(i=>{
    const s=byId.get(i.sourceId);
    if(!s)return false;
    if(category&&s.category!==category)return false;
    if(selectedSource&&i.sourceId!==selectedSource)return false;
    if(query&&!i.title.toLocaleLowerCase().includes(query))return false;
    return true;
  }).sort((a,b)=>(b.publishedAt||b.observedAt).localeCompare(a.publishedAt||a.observedAt));
  const feed=$("feed");feed.replaceChildren();
  const groups=new Map();
  for(const i of matching){
    const label=groupLabel(dayKey(i.publishedAt||i.observedAt)||"");
    if(!groups.has(label))groups.set(label,[]);
    groups.get(label).push(i);
  }
  const labelOrder={"今天":0,"昨天":1,"更早":2};
  const ordered=[...groups.entries()].sort((a,b)=>labelOrder[a[0]]-labelOrder[b[0]]);
  for(const [label,items] of ordered){
    const section=document.createElement("section");section.className="day";
    const h=text("h3",label);section.append(h);
    const ul=document.createElement("ul");
    for(const i of items){
      const s=byId.get(i.sourceId);
      const li=document.createElement("li");
      li.append(link(i.title,i.url));
      const meta=text("p",s.name+" · "+(i.publishedAt?"发布 ":"发现 ")+timeLabel(i.publishedAt||i.observedAt));
      meta.className="meta";li.append(meta);ul.append(li);
    }
    section.append(ul);feed.append(section);
  }
  $("matches").textContent=matching.length+" 条匹配";
  const notice=$("notice");
  notice.textContent=!data.sources.length?"本地还没有采集到任何资讯。":!matching.length?"没有符合筛选条件的资讯。":"";
  notice.className=notice.textContent?"empty":"";
}
function init(){
  try{
    data=JSON.parse(document.getElementById("feed-data").textContent);
    if(!Array.isArray(data.sources)||!Array.isArray(data.items))throw Error("schema");
    $("count").textContent=data.items.length;$("sources-count").textContent=data.sources.length;
    $("updated").textContent=data.generatedAt?"数据导出："+dateLabel(data.generatedAt):"尚未导出数据";
    for(const c of [...new Set(data.sources.map(s=>s.category))].filter(Boolean).sort())option($("category"),c,categories[c]||c);
    renderChips();render();
  }catch(e){$("notice").textContent="本地数据读取失败，请重新导出。";$("notice").className="empty";$("updated").textContent="数据加载失败"}
}
$("search").addEventListener("input",render);
$("category").addEventListener("change",render);
init();
"""


def load_sources(sources_dir):
    try:
        catalog = Sources(sources_dir)
    except (OSError, ValueError):
        return []
    return [
        {"id": s["id"], "name": s["name"], "category": s["category"], "homepage": s["homepage"]}
        for s in catalog.list()
    ]


def load_db(db_path, limit):
    db = sqlite3.connect(db_path)
    try:
        db.row_factory = sqlite3.Row
        rows = db.execute(
            """SELECT id, sourceId, title, url, publishedAt, firstSeenAt AS observedAt
               FROM items ORDER BY COALESCE(publishedAt, firstSeenAt) DESC, id LIMIT ?""",
            (limit,),
        ).fetchall()
    finally:
        db.close()
    items = []
    for r in rows:
        d = dict(r)
        if not is_url(d["url"]) or not isinstance(d["title"], str) or not d["title"].strip():
            continue
        items.append(
            {
                "id": d["id"],
                "sourceId": d["sourceId"],
                "title": d["title"],
                "url": d["url"],
                "publishedAt": d["publishedAt"],
                "observedAt": d["observedAt"],
            }
        )
    return items


def load_snapshot(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1 or not isinstance(data.get("sources"), list) \
            or not isinstance(data.get("items"), list):
        raise ValueError("invalid feed snapshot")
    items = []
    for i in data["items"]:
        if not is_url(i.get("url")) or not isinstance(i.get("title"), str) or not i["title"].strip():
            continue
        items.append(
            {
                "id": i["id"],
                "sourceId": i["sourceId"],
                "title": i["title"],
                "url": i["url"],
                "publishedAt": i.get("publishedAt"),
                "observedAt": i.get("observedAt"),
            }
        )
    return data["sources"], items


def render_html(title, sources, items, generated_at):
    known = {s["id"] for s in sources}
    for source_id in sorted({i["sourceId"] for i in items} - known):
        sources.append({"id": source_id, "name": source_id, "category": "", "homepage": ""})
    payload = {"sources": sources, "items": items, "generatedAt": generated_at}
    # Escape "<" so embedded JSON can never close the script element.
    embedded = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
<header><div class="header-inner"><div><h1>AINews</h1><p>本地资讯，按时间顺序阅读。数据已内嵌在文件里，不联网。</p></div></div></header>
<main>
<p class="status"><strong id="count">—</strong><span> 条资讯</span><span class="dot">·</span><strong id="sources-count">—</strong><span> 个来源</span><span class="updated" id="updated">正在加载数据…</span></p>
<div class="toolbar">
<label class="search-label">搜索标题<input type="search" id="search" placeholder="搜索科技动态" autocomplete="off"></label>
<label class="category-label">分类<select id="category"><option value="">全部分类</option></select></label>
</div>
<div class="chips" id="chips" role="group" aria-label="按来源筛选"></div>
<div class="section-head"><h2>最新动态</h2><span id="matches"></span></div>
<p id="notice" role="status"></p>
<div id="feed"></div>
</main>
<footer>AINews · 只聚合标题、来源与链接，阅读完整内容请访问原文。</footer>
<script type="application/json" id="feed-data">{embedded}</script>
<script>{JS}</script>
</body>
</html>
"""


def main(argv=None):
    p = argparse.ArgumentParser(description="Export local news to a single self-contained HTML file.")
    p.add_argument("--db", type=Path, default=None,
                   help="read the SQLite database (used only when no snapshot is found)")
    p.add_argument("--snapshot", type=Path, default=None,
                   help="read a feed.json snapshot (preferred when it exists)")
    p.add_argument("--sources", type=Path, default=Path("sources"))
    p.add_argument("--out", type=Path, default=Path("ainews.html"))
    p.add_argument("--title", default="AINews · 本地资讯")
    p.add_argument("--limit", type=int, default=1000)
    a = p.parse_args(argv)
    # Input priority, exactly one source: explicit --snapshot, explicit
    # --db, then the default snapshot (~/.ainews/feed.json), then the
    # default database (~/.ainews/news.sqlite3).
    state_dir = Path.home() / ".ainews"
    if a.snapshot is not None:
        snapshot = a.snapshot
        if not snapshot.exists():
            p.error(f"snapshot not found: {snapshot}")
        sources, items = load_snapshot(snapshot)
    elif a.db is not None:
        if not a.db.exists():
            p.error(f"database not found: {a.db}")
        sources = load_sources(a.sources)
        items = load_db(a.db, a.limit)
    elif (state_dir / "feed.json").exists():
        sources, items = load_snapshot(state_dir / "feed.json")
    else:
        db = state_dir / "news.sqlite3"
        if not db.exists():
            p.error(f"no snapshot or database found in {state_dir}")
        sources = load_sources(a.sources)
        items = load_db(db, a.limit)
    generated_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(render_html(a.title, sources, items, generated_at), encoding="utf-8")
    print(f"Wrote {a.out} ({len(items)} items, {len(sources)} sources)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
