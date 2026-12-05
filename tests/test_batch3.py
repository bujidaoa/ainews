import json, unittest
from collector.collector import Collector
from collector.model import now
from collector.htmladapters import ClsTelegraph

def source(adapter, endpoint, options=None):
    return {"id": "test-feed", "name": "Test", "category": "official",
            "homepage": "https://example.com", "enabled": True, "intervalSeconds": 60,
            "acquisition": {"adapter": adapter, "endpoint": endpoint, "options": options or {}},
            "verification": {"status": "verified", "checkedAt": now()},
            "publication": {"status": "allowed", "evidence": "synthetic test fixture"}}

TRENDING = b"""<html><body>
<article class="Box-row">
  <h2 class="h3 lh-condensed"><a href="/mattpocock/skills">mattpocock <span>/</span> skills</a></h2>
  <p class="col-9">Skills for Real Engineers.</p>
  <span class="d-inline-block float-sm-right">694 stars today</span>
</article>
<article class="Box-row">
  <h2 class="h3 lh-condensed"><a href="/cursor/plugins">cursor <span>/</span> plugins</a></h2>
  <p class="col-9">Cursor plugin specification.</p>
  <span class="d-inline-block float-sm-right">276 stars today</span>
</article></body></html>"""

UBER = b"""<html><body>
<a class="blog-card" data-category="backend" data-date="2026-11-11" data-featured href="https://www.uber.com/blog/introducing-shard-manager/" target="_blank">
  <div class="blog-card-body"><h3 class="blog-card-title">Introducing Shard Manager</h3>
  <p class="blog-card-excerpt">Even shard counts did not mean even load.</p></div></a>
<a class="blog-card" data-category="backend" data-date="2026-10-29" href="https://www.uber.com/blog/designing-ads-marketplace/">
  <div class="blog-card-body"><h3 class="blog-card-title">Designing a Generalized Ads Marketplace Platform</h3></div></a>
</body></html>"""

TBENCH = b"""<html><body>
<article class="bg-card"><a class="grid" href="/news/terminal-bench-4-1"><h2 class="x">Terminal-Bench 4.1</h2><time dateTime="2026-11-09T00:00:00.000Z">Mon Nov 09 2026</time><p>Updating task verifiers</p></a></article>
<article class="bg-card"><a class="grid" href="/news/terminal-bench-4-0"><h2 class="x">Terminal-Bench 4.0</h2><time dateTime="2026-08-28T00:00:00.000Z">Fri Aug 28 2026</time><p>New tasks</p></a></article>
</body></html>"""

AA = b"""<html><body>
<a class="group" href="/articles/aa-robotics-sim"><div><img src="x.png"/></div><div><h3 class="font-brand-serif">Can language models drive a humanoid robot?</h3><p class="text-xs text-muted-foreground">November 25, 2026</p></div></a>
<a class="group" href="/articles/safety-index"><div><img src="y.png"/></div><div><h3 class="font-brand-serif">Toward a safer future: the Safety Index</h3><p class="text-xs text-muted-foreground">December 1, 2026</p></div></a>
</body></html>"""

SEMAFOR = b"""<html><body><script>
[{&quot;headline&quot;:[0,&quot;Semafor Technology&quot;],&quot;url&quot;:[0,&quot;https://www.semafor.com/vertical/tech&quot;]},
{&quot;headline&quot;:[0,&quot;Semafor Tech: Cheat code&quot;],&quot;slug&quot;:[0,&quot;/newsletters/tech&quot;]},
{&quot;headline&quot;:[0,&quot;OpenAI revenue concerns drive market selloff&quot;],&quot;id&quot;:[0,&quot;1&quot;],&quot;slug&quot;:[0,&quot;/article/12/04/2026/openai-revenue-concerns-drive-market-selloff&quot;]},
{&quot;headline&quot;:[0,&quot;Amazon debuts free open-weight model&quot;],&quot;id&quot;:[0,&quot;2&quot;],&quot;slug&quot;:[0,&quot;/article/12/02/2026/amazon-debuts-free-open-weight-model&quot;]},
{&quot;headline&quot;:[0,&quot;Amazon debuts free open-weight model&quot;],&quot;id&quot;:[0,&quot;2&quot;],&quot;slug&quot;:[0,&quot;/article/12/02/2026/amazon-debuts-free-open-weight-model&quot;]}]
</script></body></html>"""

PINGWEST = json.dumps({"status": 1, "data": {"list":
    '<section data-id="320269" class="item w clearboth" data-t="1796443484">'
    '<section class="time"><span>12:04</span></section>'
    '<section class="news-info"><p class="title">'
    '<a href="//www.pingwest.com/w/320269" target="_blank">First headline</a></p></section>'
    '<section class="news-img"></section></section>'
    '<section data-id="320266" class="item w clearboth" data-t="1796440000">'
    '<section class="time"><span>11:00</span></section>'
    '<section class="news-info"><p class="title">'
    '<a href="//www.pingwest.com/w/320266" target="_blank">Second headline</a></p></section>'
    '<section class="news-img"></section></section>'}}).encode()

SWE = b"""<html><body>
<script type="application/json" id="leaderboard-data">[{"name": "Verified", "results": [
{"name": "mini-SWE-agent", "model_display": "Gemini 3 Pro", "resolved": 69.6, "date": "2026-02-26", "folder": "20260226_mini_gemini-3-pro", "site": "https://example.com"},
{"name": "Agentless", "model_display": "GPT-5", "resolved": 55.1, "date": "2026-02-20", "folder": "20260220_agentless_gpt-5", "site": "https://example.com"}
]}]</script>
</body></html>"""

NPM_DOC = json.dumps({"dist-tags": {"latest": "7.71.0"},
                      "time": {"7.71.0": "2026-12-05T04:31:40.227Z", "7.70.0": "2026-12-05T01:00:00.000Z",
                               "created": "2023-01-01T00:00:00.000Z", "modified": "2026-12-05T04:31:40.227Z"}}).encode()
NPM_PRE = json.dumps({"dist-tags": {"latest": "2.0.0-dev-123"},
                      "time": {"2.0.0-dev-123": "2026-12-05T04:31:40.227Z", "1.6.10": "2026-12-03T18:52:31Z"}}).encode()

CLS_DOC = json.dumps({"errno": 0, "data": {"roll_data": [
    {"id": 2553909, "title": "", "brief": "Brief text here", "content": "Content text",
     "ctime": 1796471634},
    {"id": 2553901, "title": "Titled item", "brief": "Other brief", "content": "Other",
     "ctime": 1796470000}]}}).encode()

LB_HOME = b"""<!doctype html><html><head><script src="./static/js/main.c4466d1c.js"></script></head></html>"""
LB_JS = b"""var a=["2024-06-24","2025-05-30"];var Yt=["20261014","20261106"];fetch(`./data/${e}/table.csv`)"""

class TestBatch3(unittest.TestCase):
    def collect(self, src, raw):
        return Collector(lambda s: raw).collect(src, "verify")

    def test_trending(self):
        s = source("html-list", "https://github.com/trending?since=daily", {"profile": "github-trending"})
        r = self.collect(s, TRENDING)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 2)
        self.assertEqual(r["items"][0]["title"], "mattpocock/skills (+694 stars today)")
        self.assertEqual(r["items"][0]["url"], "https://github.com/mattpocock/skills")
        self.assertTrue(r["items"][0]["externalId"].startswith("mattpocock/skills@"))
        self.assertIsNone(r["items"][0]["publishedAt"])

    def test_uber(self):
        s = source("html-list", "https://eng.uber.com/", {"profile": "uber-engineering"})
        r = self.collect(s, UBER)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 2)
        self.assertEqual(r["items"][0]["title"], "Introducing Shard Manager")
        self.assertEqual(r["items"][0]["publishedAt"], "2026-11-11T00:00:00Z")
        self.assertEqual(r["items"][0]["externalId"], "https://www.uber.com/blog/introducing-shard-manager/")

    def test_tbench(self):
        s = source("html-list", "https://www.tbench.ai/news", {"profile": "terminal-bench"})
        r = self.collect(s, TBENCH)
        self.assertEqual(r["status"], "success")
        self.assertEqual(r["items"][0]["title"], "Terminal-Bench 4.1")
        self.assertEqual(r["items"][0]["publishedAt"], "2026-11-09T00:00:00Z")
        self.assertEqual(r["items"][0]["url"], "https://www.tbench.ai/news/terminal-bench-4-1")

    def test_aa(self):
        s = source("html-list", "https://artificialanalysis.ai/articles", {"profile": "artificial-analysis"})
        r = self.collect(s, AA)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 2)
        self.assertEqual(r["items"][1]["publishedAt"], "2026-12-01T00:00:00Z")
        self.assertTrue(r["items"][0]["url"].endswith("/articles/aa-robotics-sim"))

    def test_semafor(self):
        s = source("html-list", "https://www.semafor.com/vertical/tech", {"profile": "semafor"})
        r = self.collect(s, SEMAFOR)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 2)
        self.assertEqual(r["items"][0]["title"], "OpenAI revenue concerns drive market selloff")
        self.assertEqual(r["items"][0]["publishedAt"], "2026-12-04T00:00:00Z")
        self.assertEqual(r["items"][0]["url"], "https://www.semafor.com/article/12/04/2026/openai-revenue-concerns-drive-market-selloff")

    def test_pingwest(self):
        s = source("html-list", "https://www.pingwest.com/api/state/list?page=1", {"profile": "pingwest"})
        r = self.collect(s, PINGWEST)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 2)
        self.assertEqual(r["items"][0]["title"], "First headline")
        self.assertEqual(r["items"][0]["url"], "https://www.pingwest.com/w/320269")
        self.assertEqual(r["items"][0]["publishedAt"], "2026-12-05T04:04:44Z")

    def test_html_list_empty_is_failure(self):
        s = source("html-list", "https://example.com/", {"profile": "terminal-bench"})
        r = self.collect(s, b"<html><body>no articles here</body></html>")
        self.assertEqual(r["status"], "failure")
        self.assertEqual(r["error"]["code"], "PARSE_ERROR")

    def test_unknown_profile(self):
        s = source("html-list", "https://example.com/", {"profile": "nope"})
        r = self.collect(s, b"<html/>")
        self.assertEqual(r["status"], "failure")
        self.assertEqual(r["error"]["code"], "INVALID_CONFIG")

    def test_embedded_json(self):
        s = source("html-embedded-json", "https://www.swebench.com/", {
            "scriptId": "leaderboard-data", "flattenField": "results",
            "titleTemplate": "{model_display} - {resolved}% ({name})",
            "urlTemplate": "https://www.swebench.com/",
            "mapping": {"externalId": "folder", "publishedAt": "date"}})
        r = self.collect(s, SWE)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 2)
        self.assertEqual(r["items"][0]["title"], "Gemini 3 Pro - 69.6% (mini-SWE-agent)")
        self.assertEqual(r["items"][0]["publishedAt"], "2026-02-26T00:00:00Z")
        self.assertEqual(r["items"][0]["externalId"], "20260226_mini_gemini-3-pro")

    def test_embedded_json_missing_script(self):
        s = source("html-embedded-json", "https://example.com/", {
            "scriptId": "leaderboard-data",
            "titleTemplate": "{name}", "urlTemplate": "https://example.com/",
            "mapping": {}})
        r = self.collect(s, b"<html><body>none</body></html>")
        self.assertEqual(r["status"], "failure")
        self.assertEqual(r["error"]["code"], "PARSE_ERROR")

    def test_npm_package(self):
        s = source("npm-package", "https://registry.npmjs.org/openai", {"package": "openai"})
        r = self.collect(s, NPM_DOC)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 1)
        self.assertEqual(r["items"][0]["title"], "openai 7.71.0")
        self.assertEqual(r["items"][0]["publishedAt"], "2026-12-05T04:31:40Z")
        self.assertEqual(r["items"][0]["externalId"], "openai@7.71.0")

    def test_npm_prerelease_latest_skipped(self):
        s = source("npm-package", "https://registry.npmjs.org/langchain", {"package": "langchain"})
        r = self.collect(s, NPM_PRE)
        self.assertEqual(r["status"], "success")
        self.assertEqual(r["items"], [])

    def test_cls_signature_matches_verified_value(self):
        # Probe-verified sign for the telegraph params (2026-12-05).
        sign, query = ClsTelegraph.sign("telegraph")
        self.assertEqual(sign, "7cfd9807cc2b089e76c0e866332d0583")
        self.assertEqual(query, "appName=CailianpressWeb&name=telegraph&os=web&sv=8.7.9")

    def test_cls_fetch(self):
        s = source("cls-telegraph", "https://www.cls.cn/api/cache", {"name": "telegraph"})
        r = self.collect(s, CLS_DOC)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 2)
        self.assertEqual(r["items"][0]["title"], "Brief text here")
        self.assertEqual(r["items"][0]["url"], "https://www.cls.cn/detail/2553909")
        self.assertEqual(r["items"][0]["publishedAt"], "2026-12-05T11:53:54Z")

    def test_livebench(self):
        s = source("livebench", "https://livebench.ai/")
        def fetch(src):
            if "static/js" in src["acquisition"]["endpoint"]:
                return LB_JS
            return LB_HOME
        r = Collector(fetch).collect(s, "verify")
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 4)
        by_id = {i["externalId"]: i for i in r["items"]}
        self.assertEqual(by_id["v2-20261106"]["title"], "LiveBench v2 2026-11-06")
        self.assertEqual(by_id["v2-20261106"]["url"], "https://livebench.ai/data/20261106/table.csv")
        self.assertEqual(by_id["v1-2024-06-24"]["publishedAt"], "2024-06-24T00:00:00Z")

    def test_rss_exclude_title(self):
        rss = (b'<rss version="2.0"><channel><title>T</title>'
               b'<item><title>release-publish/abc123</title><link>https://example.com/a</link></item>'
               b'<item><title>v1.2.3</title><link>https://example.com/b</link></item>'
               b'</channel></rss>')
        s = source("rss", "https://example.com/releases.atom", {"excludeTitlePattern": "^release-publish/"})
        r = self.collect(s, rss)
        self.assertEqual(r["status"], "success")
        self.assertEqual([i["title"] for i in r["items"]], ["v1.2.3"])

    def test_json_date_format(self):
        doc = json.dumps({"articles": [
            {"title": "T1", "slug": "2026-12-04-12", "publishedAt": "2026/12/04 23:47"},
            {"title": "T2", "slug": "2026-12-04-11", "publishedAt": "2026/12/04 15:47"}]}).encode()
        s = source("json-api", "https://www.jiqizhixin.com/api/article_library/articles.json", {
            "itemsPath": "articles",
            "mapping": {"title": "title", "externalId": "slug", "publishedAt": "publishedAt"},
            "urlTemplate": "https://www.jiqizhixin.com/articles/{slug}",
            "dateFormat": "%Y/%m/%d %H:%M", "dateTimezone": "+08:00"})
        r = self.collect(s, doc)
        self.assertEqual(r["status"], "success")
        self.assertEqual(r["items"][0]["publishedAt"], "2026-12-04T15:47:00Z")
        self.assertEqual(r["items"][0]["url"], "https://www.jiqizhixin.com/articles/2026-12-04-12")

    def test_npm_no_time_field(self):
        # Abbreviated (corgi) registry docs carry dist-tags but no time.
        doc = json.dumps({"dist-tags": {"latest": "1.6.10"}, "modified": "2026-12-03T18:52:31Z"}).encode()
        s = source("npm-package", "https://registry.npmjs.org/langchain", {"package": "langchain"})
        r = self.collect(s, doc)
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 1)
        self.assertEqual(r["items"][0]["title"], "langchain 1.6.10")
        self.assertIsNone(r["items"][0]["publishedAt"])

    def test_timestamp_digit_string(self):
        # JSON APIs often send unix seconds as a string (huxiu dateline).
        from collector.model import timestamp
        self.assertEqual(timestamp("1796468098"), "2026-12-05T10:54:58Z")
        self.assertEqual(timestamp("1796468098000"), "2026-12-05T10:54:58Z")
        self.assertIsNone(timestamp("20261205"))  # plain date, not epoch

    def test_adapters_registered(self):
        c = Collector()
        for adapter_id in ("html-list", "html-embedded-json", "npm-package", "cls-telegraph", "livebench"):
            self.assertTrue(c.supports(adapter_id), adapter_id)

if __name__ == "__main__":
    unittest.main()
