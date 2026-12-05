"use strict";
const $ = id => document.getElementById(id);
const TIME_ZONE = "Asia/Shanghai";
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
  const date=d.toLocaleDateString("zh-CN",{timeZone:TIME_ZONE,year:"numeric",month:"2-digit",day:"2-digit"});
  const time=d.toLocaleTimeString("zh-CN",{timeZone:TIME_ZONE,hour:"2-digit",minute:"2-digit",hour12:false});
  return {d,date,time};
}
/* Calendar day in Shanghai time, as YYYY-MM-DD, for grouping. */
function dayKey(value){
  const p=dateParts(value);
  if(!p)return "";
  const m=p.date.match(/(\d+)\/(\d+)\/(\d+)/);
  return m?m[1]+"-"+m[2].padStart(2,"0")+"-"+m[3].padStart(2,"0"):"";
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
function groupOrder(key){
  if(key===todayKey(0))return 0;
  if(key===todayKey(-1))return 1;
  return 2;
}
/* Relative time, Shanghai clock: minutes/hours ago today, clock time yesterday, date earlier. */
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
  const m=p.date.match(/(\d+)\/(\d+)\/(\d+)/);
  return m?Number(m[2])+"月"+Number(m[3])+"日 "+p.time:p.date+" "+p.time;
}
function dateLabel(value){
  const p=dateParts(value);
  return p?p.date+" "+p.time+" (北京时间)":"未知";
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
  /* One section per label: all days older than yesterday merge into a single 更早 section. */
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
  notice.textContent=!data.sources.length?"尚未发布任何已验证的信息源。":!matching.length?"没有符合筛选条件的资讯。":"";
  notice.className=notice.textContent?"empty":"";
}

async function init(){
  try{
    const r=await fetch("./data/feed.json",{cache:"no-cache"});if(!r.ok)throw Error("HTTP");
    const d=await r.json();
    if(d.schemaVersion!==1||!Array.isArray(d.sources)||!Array.isArray(d.items))throw Error("schema");
    data=d;$("count").textContent=d.items.length;$("sources-count").textContent=d.sources.length;
    $("updated").textContent=d.generatedAt?"数据发布："+dateLabel(d.generatedAt):"尚未发布数据";
    for(const c of [...new Set(d.sources.map(s=>s.category))].sort())option($("category"),c,categories[c]||c);
    renderChips();render();
  }catch(e){$("notice").textContent="暂时无法读取资讯数据，请稍后刷新。";$("notice").className="empty";$("updated").textContent="数据加载失败"}
}
$("search").addEventListener("input",render);
$("category").addEventListener("change",render);
init();
