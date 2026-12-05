"""One-shot source diagnostics; no storage, no publication, no automatic approval."""
import argparse,json
from collector.sources import Sources
from collector.collector import Collector

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",help="Explicitly test one configured source")
    a=p.parse_args()
    catalog=Sources("sources")
    selected=[catalog.get(a.source)] if a.source else [s for s in catalog.list() if s["acquisition"]["adapter"]=="rss"]
    if any(s is None for s in selected): p.error("unknown source")
    collector=Collector()
    for s in selected:
        r=collector.collect(s,"verify")
        info={"sourceId":s["id"],"status":r["status"],"checkedAt":r["finishedAt"]}
        if r["status"]=="success":
            info["count"]=len(r["items"])
            dates=[i["publishedAt"] for i in r["items"] if i["publishedAt"]]
            info["latestPublishedAt"]=max(dates) if dates else None
        else:
            info["error"]=r["error"]["code"]
        print(json.dumps(info,ensure_ascii=False),flush=True)
    return int(bool(catalog.errors))

if __name__=="__main__": raise SystemExit(main())
