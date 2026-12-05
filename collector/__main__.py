import argparse,fcntl,json,logging
from pathlib import Path
from .sources import Sources
from .collector import Collector
from .storage import Storage
from .scheduler import Scheduler

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--sources",type=Path,default=Path("sources"))
    p.add_argument("--state",type=Path,default=Path.home()/".ainews")
    p.add_argument("--publish-repo",type=Path)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--once",action="store_true")
    modes.add_argument("--loop",action="store_true")
    modes.add_argument("--verify")
    modes.add_argument("--list",action="store_true")
    p.add_argument("--force",action="store_true")
    p.add_argument("--private",action="store_true",help="private collection only: collect verified sources into local SQLite and write a local snapshot, never git-publish")
    a=p.parse_args()
    if a.private and a.publish_repo: p.error("--private cannot be used with --publish-repo")
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
    sources=Sources(a.sources)
    for e in sources.errors: logging.error("%s",e)
    collector=Collector(state_dir=a.state)
    if a.list:
        for s in sources.list(): print(s["id"],s["enabled"],s["verification"]["status"],s["publication"]["status"])
        return int(bool(sources.errors))
    if a.verify:
        s=sources.get(a.verify)
        if not s: p.error("unknown source")
        r=collector.collect(s,"verify")
        print(json.dumps(r,ensure_ascii=False,indent=2))
        return 0 if r["status"]=="success" else 1
    a.state.mkdir(parents=True,exist_ok=True)
    with (a.state/"run.lock").open("a") as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: p.error("another collector instance holds this state directory")
        db=Storage(a.state/"news.sqlite3")
        try:
            scheduler=Scheduler(sources,collector,db,a.state/"feed.json",a.publish_repo,private=a.private)
            if a.loop: scheduler.run_loop()
            else: scheduler.run_once(a.force)
        finally: db.close()
    return 0

if __name__=="__main__": raise SystemExit(main())
