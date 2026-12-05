import json, shutil
from pathlib import Path
from collector.sources import is_url

def build(root=Path(".")):
    root=Path(root)
    data=json.loads((root/"data/feed.json").read_text(encoding="utf-8"))
    if data["schemaVersion"]!=1 or not isinstance(data["sources"],list) or not isinstance(data["items"],list): raise ValueError("invalid feed schema")
    ids=set()
    for s in data["sources"]:
        if s["id"] in ids or not is_url(s["homepage"]) or not isinstance(s["name"],str): raise ValueError("invalid source")
        ids.add(s["id"])
    seen=set()
    for i in data["items"]:
        if i["id"] in seen or i["sourceId"] not in ids or not is_url(i["url"]) or not isinstance(i["title"],str): raise ValueError("invalid news item")
        seen.add(i["id"])
    dist=root/"dist"
    if dist.exists(): shutil.rmtree(dist)
    shutil.copytree(root/"web",dist)
    (dist/"data").mkdir()
    shutil.copyfile(root/"data/feed.json",dist/"data/feed.json")
    (dist/".nojekyll").touch()
    print("Built",dist)

if __name__=="__main__": build()
