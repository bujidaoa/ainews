import json, tempfile, unittest
from pathlib import Path
from collector.sources import Sources
from collector.collector import Collector
from collector.model import now
from collector.storage import Storage
from collector.publisher import export
from collector.scheduler import due

RSS=b"""<rss version="2.0"><channel><title>Test</title><item><guid>one</guid><title>Example &amp; title</title><link>https://example.com/news#fragment</link><pubDate>Sat, 05 Dec 2026 01:00:00 GMT</pubDate></item></channel></rss>"""
EMPTY=b"<rss><channel><title>Test</title></channel></rss>"
ATOM=b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>urn:one</id><title>Atom item</title><link href="https://example.com/atom"/><published>2026-12-05T02:00:00Z</published></entry></feed>"""
def source():
    return {"id":"test-feed","name":"Test","category":"official","homepage":"https://example.com","enabled":True,"intervalSeconds":60,"acquisition":{"adapter":"rss","endpoint":"https://example.com/feed","options":{}},"verification":{"status":"verified","checkedAt":now()},"publication":{"status":"allowed","evidence":"synthetic test fixture"}}
class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.s=source()
        self.source_dir=self.root/"sources"
        self.source_dir.mkdir()
        (self.source_dir/"test-feed.json").write_text(json.dumps(self.s))
        self.db=Storage(self.root/"test.sqlite3")
    def tearDown(self):
        self.db.close();self.tmp.cleanup()
    def test_pipeline(self):
        sources=Sources(self.source_dir)
        self.assertEqual(len(sources.list_enabled()),1)
        result=Collector(lambda s:RSS).collect(self.s)
        self.assertEqual(result["status"],"success")
        self.assertEqual(result["items"][0]["url"],"https://example.com/news")
        self.assertEqual(result["items"][0]["title"],"Example & title")
        self.db.apply(result); self.db.apply(result)
        self.assertEqual(len(self.db.read_items(self.s["id"])),1)
        self.assertTrue(export(sources,self.db,self.root/"feed.json"))
        self.assertFalse(export(sources,self.db,self.root/"feed.json"))
        failure=Collector(lambda s:b"<html/>").collect(self.s)
        self.assertEqual(failure["status"],"failure")
        self.db.apply(failure)
        self.db.apply(Collector(lambda s:EMPTY).collect(self.s))
        self.assertEqual(len(self.db.read_items(self.s["id"])),1)
    def test_verify_and_disabled(self):
        self.s["enabled"]=False
        c=Collector(lambda s:RSS)
        self.assertEqual(c.collect(self.s)["error"]["code"],"SOURCE_NOT_ELIGIBLE")
        result=c.collect(self.s,"verify")
        self.assertEqual(result["status"],"success")
        with self.assertRaises(ValueError):self.db.apply(result)
    def test_atom_and_json(self):
        self.assertEqual(Collector(lambda s:ATOM).collect(self.s)["items"][0]["externalId"],"urn:one")
        self.s["acquisition"].update(adapter="json-api",options={"itemsPath":"data","mapping":{"title":"title","url":"link"}})
        r=Collector(lambda s:b'{"data":[{"title":"JSON","link":"https://example.com/json"}]}').collect(self.s)
        self.assertEqual(r["status"],"success")
        self.assertIsNone(r["items"][0]["publishedAt"])
    def test_atom_updated_and_gzip(self):
        # Atom entries often carry only <updated>; it must count as the
        # published date (GitHub Releases and VS Code feeds have no
        # <published> at all).
        atom_updated = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>urn:two</id><title>Updated only</title><link href="https://example.com/updated"/><updated>2026-12-05T03:00:00Z</updated></entry></feed>"""
        items = Collector(lambda s: atom_updated).collect(self.s)["items"]
        self.assertEqual(items[0]["publishedAt"], "2026-12-05T03:00:00Z")
        # Servers may answer gzip even when asked for identity (DeepMind did
        # intermittently) or require gzip acceptance (AI HOT answered 406
        # without it); request() must decompress transparently.
        import gzip, threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        from collector.adapters import request as http_request
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                body = gzip.compress(RSS)
                self.send_response(200)
                self.send_header("Content-Type", "application/rss+xml")
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *a): pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        try:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            src = dict(self.s)
            src["acquisition"] = {"adapter": "rss", "endpoint": f"http://127.0.0.1:{server.server_address[1]}/feed.xml", "options": {}}
            self.assertEqual(http_request(src), RSS)
        finally:
            server.shutdown()
            server.server_close()
    def test_json_url_template_and_unix_time(self):
        from collector.adapters import JSONAPI, CollectionError
        self.s["acquisition"].update(adapter="json-api",options={"itemsPath":"","mapping":{"title":"modelId","externalId":"id","publishedAt":"created"},"urlTemplate":"https://example.com/models/{id}"})
        r=Collector(lambda s:b'[{"modelId":"Qwen/Qwen4","id":"qwen/qwen4","created":1796428800}]').collect(self.s)
        self.assertEqual(r["status"],"success")
        self.assertEqual(r["items"][0]["url"],"https://example.com/models/qwen/qwen4")
        self.assertEqual(r["items"][0]["publishedAt"],"2026-12-05T00:00:00Z")
        # A row whose template field is missing is skipped with a warning.
        r=Collector(lambda s:b'[{"modelId":"Qwen/Qwen4","id":"qwen/qwen4","created":1796428800},{"modelId":"NoId","created":1796428800}]').collect(self.s)
        self.assertEqual(r["status"],"success")
        self.assertEqual(len(r["items"]),1)
        self.assertTrue(r["warnings"])
        self.s["acquisition"]["options"]["urlTemplate"]="ftp://example.com/{id}"
        with self.assertRaises(CollectionError):
            JSONAPI().validate_options(self.s)
        self.s["acquisition"]["options"].pop("urlTemplate")
        self.s["acquisition"]["options"]["mapping"].pop("url",None)
        with self.assertRaises(CollectionError):
            JSONAPI().validate_options(self.s)
    def test_rss_lossy_utf8(self):
        # A feed with a corrupt UTF-8 byte still parses; the bad byte is replaced.
        broken = b"""<rss version="2.0"><channel><title>Test</title><item><guid>one</guid><title>Example</title><link>https://example.com/news</link><description>ok\xe6\xe2\x80\xa6tail</description><pubDate>Sat, 05 Dec 2026 01:00:00 GMT</pubDate></item></channel></rss>"""
        r = Collector(lambda s: broken).collect(self.s)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 1)
        self.assertEqual(r["items"][0]["title"], "Example")
    def test_invalid_and_due(self):
        (self.source_dir/"bad.json").write_text("{")
        sources=Sources(self.source_dir)
        self.assertTrue(sources.errors)
        self.assertEqual(len(sources.list_enabled()),1)
        with self.assertRaises(ValueError):export(sources,self.db,self.root/"feed.json")
        self.assertTrue(due(self.s,{}))
        self.assertFalse(due(self.s,{"lastAttemptAt":now()}))
        self.assertFalse(due(self.s,{"retryAfterAt":"2099-01-01T00:00:00Z"},True))
    def test_unknown_adapter(self):
        self.s["acquisition"]["adapter"]="missing"
        self.assertEqual(Collector().collect(self.s)["error"]["code"],"ADAPTER_NOT_FOUND")
    def test_export_html(self):
        import re, shutil, subprocess
        from datetime import datetime, timedelta, timezone
        from email.utils import formatdate
        from scripts.export_html import main as export_main
        # Two sources, one item today, one yesterday, one five days ago.
        now_utc = datetime.now(timezone.utc)
        def rss(items):
            body = "".join(
                f'<item><guid>{gid}</guid><title>{title}</title>'
                f'<link>https://example.com/{gid}</link>'
                f'<pubDate>{formatdate(dt.timestamp(), usegmt=True)}</pubDate></item>'
                for gid, title, dt in items
            )
            return f"<rss version=\"2.0\"><channel><title>Test</title>{body}</channel></rss>".encode()
        s2 = dict(self.s)
        s2.update(id="test-social", name="Social", category="social",
                  homepage="https://social.example.com",
                  acquisition={"adapter": "rss", "endpoint": "https://social.example.com/feed", "options": {}})
        s2["publication"] = {"status": "restricted", "evidence": "synthetic test fixture"}
        (self.source_dir / "test-social.json").write_text(json.dumps(s2))
        feeds = {
            self.s["id"]: rss([("one", "Today news", now_utc - timedelta(hours=2)),
                               ("two", "Old news", now_utc - timedelta(days=5))]),
            "test-social": rss([("three", "Yesterday news", now_utc - timedelta(days=1))]),
        }
        for sid, payload in feeds.items():
            cfg = self.s if sid == self.s["id"] else s2
            result = Collector(lambda s, p=payload: p).collect(cfg, "private")
            self.assertEqual(result["status"], "success")
            self.db.apply(result)
        self.assertEqual(len(self.db.read_items(self.s["id"])), 2)
        out = self.root / "ainews.html"
        self.assertEqual(export_main(["--db", str(self.root / "test.sqlite3"),
                                      "--sources", str(self.source_dir), "--out", str(out)]), 0)
        html_text = out.read_text(encoding="utf-8")
        # Self-contained: no network fetch, no external resources.
        self.assertNotIn("fetch(", html_text)
        self.assertNotIn("<link", html_text)
        self.assertNotIn(" src=", html_text)
        self.assertIn("Today news", html_text)
        self.assertIn("application/json", html_text)
        with self.assertRaises(SystemExit):
            export_main(["--db", str(self.root / "missing.sqlite3"), "--out", str(out)])
        if not shutil.which("node"):
            self.skipTest("node not available for render check")
        harness = self.root / "harness.js"
        harness.write_text("""
const fs=require("fs");
const html=fs.readFileSync(process.argv[2],"utf8");
const json=html.match(/<script type="application\\/json" id="feed-data">([\\s\\S]*?)<\\/script>/)[1];
const js=html.match(/<script>([\\s\\S]*?)<\\/script>/)[1];
function el(tag){return {tag:tag,children:[],textContent:"",className:"",value:"",type:"",
  append:function(){for(const c of arguments)this.children.push(c)},
  replaceChildren:function(){this.children=[]},
  addEventListener:function(n,f){this._l=this._l||{};this._l[n]=f},
  setAttribute:function(){}};}
const ids={};
global.document={getElementById:function(id){return ids[id]||(ids[id]=el("div"))},
  createElement:function(tag){return el(tag)}};
ids["feed-data"]=el("div");
ids["feed-data"].textContent=json;
eval(js);
function sections(){return ids["feed"].children.map(function(s){
  return {label:s.children[0].textContent,count:s.children[1].children.length}});}
console.log(JSON.stringify({initial:sections(),matches:ids["matches"].textContent}));
ids["search"].value="yesterday";
ids["search"]._l["input"]();
console.log(JSON.stringify({search:sections(),matches:ids["matches"].textContent}));
ids["search"].value="";
ids["search"]._l["input"]();
const chips=ids["chips"].children;
chips[1]._l["click"]();
console.log(JSON.stringify({chip:sections(),matches:ids["matches"].textContent}));
""")
        r = subprocess.run(["node", str(harness), str(out)], check=True,
                           capture_output=True, text=True)
        lines = [json.loads(x) for x in r.stdout.strip().splitlines()]
        self.assertEqual(lines[0]["initial"],
                         [{"label": "今天", "count": 1},
                          {"label": "昨天", "count": 1},
                          {"label": "更早", "count": 1}])
        self.assertEqual(lines[1]["search"], [{"label": "昨天", "count": 1}])
        self.assertEqual(lines[2]["chip"], [{"label": "今天", "count": 1},
                                            {"label": "更早", "count": 1}])

    def test_stale_source_snapshot(self):
        sources=Sources(self.source_dir)
        self.s["publication"]["status"]="restricted"
        (self.source_dir/"test-feed.json").write_text(json.dumps(self.s))
        with self.assertRaises(ValueError):
            export(sources,self.db,self.root/"feed.json")

    def test_private_mode(self):
        from collector.scheduler import Scheduler
        # Restricted publication: never publicly eligible, but collectable privately.
        self.s["publication"]={"status":"restricted","evidence":"synthetic test fixture"}
        (self.source_dir/"test-feed.json").write_text(json.dumps(self.s))
        sources=Sources(self.source_dir)
        self.assertEqual(sources.list_enabled(),[])
        self.assertEqual(len(sources.list_collectable()),1)
        c=Collector(lambda s:RSS)
        self.assertEqual(c.collect(self.s)["error"]["code"],"SOURCE_NOT_ELIGIBLE")
        result=c.collect(self.s,"private")
        self.assertEqual(result["status"],"success")
        self.db.apply(result)
        self.assertEqual(len(self.db.read_items(self.s["id"])),1)
        # Private scheduler stores locally, writes the local snapshot for
        # the owner to copy home, and never performs a git publication,
        # even when a publish repo is configured.
        snapshot=self.root/"private-feed.json"
        publish_repo=self.root/"publish-repo"
        publish_repo.mkdir()
        db2=Storage(self.root/"private.sqlite3")
        try:
            Scheduler(sources,Collector(lambda s:RSS),db2,snapshot,publish_repo,private=True).run_once()
            self.assertEqual(len(db2.read_items(self.s["id"])),1)
        finally:
            db2.close()
        self.assertTrue(snapshot.exists())
        snap=json.loads(snapshot.read_text())
        self.assertEqual(len(snap["items"]),1)
        self.assertEqual(snap["items"][0]["title"],"Example & title")
        self.assertEqual(list(publish_repo.iterdir()),[])
        # The private snapshot is a valid input for the HTML exporter.
        from scripts.export_html import main as export_main
        out=self.root/"private.html"
        self.assertEqual(export_main(["--snapshot",str(snapshot),
                                      "--sources",str(self.source_dir),
                                      "--out",str(out)]),0)
        self.assertIn("Example & title",out.read_text(encoding="utf-8"))
        # Public scheduler with the same restricted source collects nothing
        # and publishes nothing; behaviour is unchanged.
        snapshot2=self.root/"public-feed.json"
        Scheduler(sources,Collector(lambda s:RSS),self.db,snapshot2,private=False).run_once()
        self.assertFalse(snapshot2.exists())
        self.assertEqual(len(self.db.read_items(self.s["id"])),1)
        # Public scheduler with an allowed source still exports a snapshot.
        self.s["publication"]={"status":"allowed","evidence":"synthetic test fixture"}
        (self.source_dir/"test-feed.json").write_text(json.dumps(self.s))
        sources2=Sources(self.source_dir)
        Scheduler(sources2,Collector(lambda s:RSS),self.db,snapshot2,private=False).run_once(force=True)
        self.assertTrue(snapshot2.exists())

    def test_git_delivery(self):
        import subprocess
        from collector.publisher import sync
        def git(*args):
            subprocess.run(["git",*map(str,args)],check=True,capture_output=True,text=True)
        remote=self.root/"remote.git"
        origin=self.root/"origin"
        checkout=self.root/"publisher"
        git("init","--bare","--initial-branch=main",remote)
        git("init","--initial-branch=main",origin)
        git("-C",origin,"config","user.name","Test")
        git("-C",origin,"config","user.email","test@example.com")
        (origin/"sources").mkdir()
        (origin/"sources/test-feed.json").write_text(json.dumps(self.s))
        git("-C",origin,"add",".")
        git("-C",origin,"commit","-m","initial")
        git("-C",origin,"remote","add","origin",remote)
        git("-C",origin,"push","origin","main")
        git("clone",remote,checkout)
        git("-C",checkout,"config","user.name","Test")
        git("-C",checkout,"config","user.email","test@example.com")
        sources=Sources(self.source_dir)
        self.db.apply(Collector(lambda s:RSS).collect(self.s))
        snapshot=self.root/"public.json"
        export(sources,self.db,snapshot)
        sync(checkout,sources,snapshot)
        first=subprocess.check_output(["git","--git-dir="+str(remote),"rev-parse","main"],text=True)
        sync(checkout,sources,snapshot)
        second=subprocess.check_output(["git","--git-dir="+str(remote),"rev-parse","main"],text=True)
        self.assertEqual(first,second)
        self.assertEqual(len(json.loads((checkout/"data/feed.json").read_text())["items"]),1)
