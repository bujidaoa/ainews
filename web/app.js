"use strict";
const $ = id => document.getElementById(id);
let data = null;
const categories = {official:"官方博客",social:"社交热点",community:"技术社区",repository:"开源项目",media:"科技媒体",research:"研究机构"};
function safeURL(value){
  try{const u=new URL(value);return ["http:","https:"].includes(u.protocol)&&!u.username&&!u.password?u.href:null}catch{return null}
}
function text(tag,value){const e=document.createElement(tag);e.textContent=value;return e}
function link(label,url){const a=text("a",label);const safe=safeURL(url);if(safe){a.href=safe;a.target="_blank";a.rel="noopener noreferrer"}return a}
function dateLabel(value){const d=new Date(value);return value&&!Number.isNaN(d.getTime())?d.toLocaleString("zh-CN",{timeZone:"Asia/Shanghai",hour12:false})+" (北京时间)":"未知"}
function option(select,value,label){const o=text("option",label);o.value=value;select.append(o)}
function render(){
  if(!data)return;
  const query=$("search").value.trim().toLocaleLowerCase(), category=$("category").value, source=$("source").value;
  const panel=$("feeds");panel.replaceChildren();
  const matching=data.items.filter(i=>!query||i.title.toLocaleLowerCase().includes(query));
  const sources=data.sources.filter(s=>(!category||s.category===category)&&(!source||s.id===source));
  let count=0;
  for(const s of sources){
    const items=matching.filter(i=>i.sourceId===s.id).sort((a,b)=>(b.publishedAt||b.observedAt).localeCompare(a.publishedAt||a.observedAt));
    if(query&&!items.length)continue;
    count+=items.length;
    const section=document.createElement("section");section.className="feed";
    const title=document.createElement("h3");title.append(link(s.name,s.homepage),text("small",String(items.length)));section.append(title);
    const ul=document.createElement("ul");
    for(const i of items){
      const li=document.createElement("li");
      li.append(link(i.title,i.url));
      const time=text("time",(i.publishedAt?"发布 · ":"发现 · ")+dateLabel(i.publishedAt||i.observedAt));time.dateTime=i.publishedAt||i.observedAt;li.append(time);ul.append(li);
    }
    if(!items.length){const li=text("li","暂无资讯");ul.append(li)}
    section.append(ul);panel.append(section);
  }
  $("matches").textContent=count+" 条匹配";
  $("notice").textContent=!data.sources.length?"尚未发布任何已验证的信息源。":!panel.children.length?"没有符合筛选条件的资讯。":"";
  $("notice").className=$("notice").textContent?"empty":"";
}
async function init(){
  try{
    const r=await fetch("./data/feed.json",{cache:"no-cache"});if(!r.ok)throw Error("HTTP");
    const d=await r.json();
    if(d.schemaVersion!==1||!Array.isArray(d.sources)||!Array.isArray(d.items))throw Error("schema");
    data=d;$("count").textContent=d.items.length;$("sources-count").textContent=d.sources.length;$("updated").textContent=d.generatedAt?"数据发布："+dateLabel(d.generatedAt):"尚未发布数据";
    for(const c of [...new Set(d.sources.map(s=>s.category))].sort())option($("category"),c,categories[c]||c);
    for(const s of d.sources)option($("source"),s.id,s.name);
    render();
  }catch(e){$("notice").textContent="暂时无法读取资讯数据，请稍后刷新。";$("notice").className="empty";$("updated").textContent="数据加载失败"}
}
$("search").addEventListener("input",render);$("category").addEventListener("change",render);$("source").addEventListener("change",render);init();
