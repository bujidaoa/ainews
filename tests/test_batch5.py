import json, unittest
from collector.model import now, timestamp
from collector.adapters import JSONAPI
from collector.htmladapters import HtmlList

def source(adapter, endpoint, options=None):
    return {"id": "test-feed", "name": "Test", "category": "ai-company",
            "homepage": "https://example.com", "enabled": True, "intervalSeconds": 60,
            "acquisition": {"adapter": adapter, "endpoint": endpoint, "options": options or {}},
            "verification": {"status": "verified", "checkedAt": now()},
            "publication": {"status": "unknown", "evidence": None}}

def fetch_fixture(raw):
    def fetch(source):
        return raw
    return fetch

KIMI = b"""<html><body>
<div class="menu-card menu-card-hero"><a href="/en/blog/kimi-k3-1-pro" aria-label="Kimi K3.1 Pro" class="absolute inset-0 z-[1] rounded-xl"></a><p class="card-date">2026-10-24</p></div>
<div class="menu-card"><a href="/en/blog/kimi-k3-1-pro" aria-label="Kimi K3.1 Pro" class="absolute inset-0 z-[1] rounded-xl"></a><p class="card-date">2026-10-24</p></div>
<div class="menu-card"><a href="https://huggingface.co/moonshotai/Kimi-K3" aria-label="Kimi K3" class="absolute inset-0 z-[1] rounded-xl"></a><p class="card-date">2026-07-16</p></div>
</body></html>"""

SENSETIME = """<html><body>
<div><time>2026-11-18</time><h1 class="NewsCenter_heroTitle__abc">商汤前三季度业务进展</h1><a class="NewsCenter_heroLink__abc" href="/cn/news/sensetime-flash-20261118-1821">阅读</a></div>
<a class="NewsCenter_card__EEiaf" href="/cn/news/daxiao-20261211-1402"><span class="NewsCenter_cardImage__x"><img src="x.png"></span><strong class="NewsCenter_cardTitle__y">大晓开悟世界模型3.2开源</strong><small class="NewsCenter_cardDate__z">2026/12/11</small></a>
</body></html>""".encode()

SILICONFLOW_NEWS = """<html><body>
<article class="w-full relative"><a href="/news/772a5d82-7bc5-412e-9cc2-03c9e5e36a0d" aria-label="硅基流动获选双榜" class="absolute left-0 top-0 w-full h-full z-10"></a><section><h3 class="text-slate-800">硅基流动获选双榜</h3><time dateTime="2026-12-10T09:03:00.000Z">2026-12-10</time></section></article>
<article class="w-full relative"><h3 class="x"><a href="/news/l79jsom7hup3ovmj80tzblmx">硅基流动上线 MiniMax H3</a></h3><time dateTime="2026-11-11T12:00:00.000Z">2026-11-11</time></article>
</body></html>""".encode()

SILICONFLOW_NOTES = """<html><body>
<div class="flex gap-4"><div class="pt-10 text-sm"><div class="border rounded-md px-2 py-1">2026.12.11</div></div><div><h3 class="flex" id="模型服务调整xingchengsr-v10-模型将下线"><a href="#x" class="peer">【模型服务调整】XingChenGSR-V1.0 模型将下线</a></h3></div></div>
<div class="flex gap-4"><div class="pt-10 text-sm"><div class="border rounded-md px-2 py-1">2026.12.10</div></div><div><h3 class="flex" id="api-key-安全公告"><a href="#y" class="peer">【安全公告】API Key 治理</a></h3></div></div>
</body></html>""".encode()

HUAWEICLOUD = """<html><body>
<a class="por-col-24 card-wrapper" href="https://www.huaweicloud.com/news/2026/20261124120000123.html" target="_blank"><div class="por-card"><div class="por-card-content"><h3 class="por-text-title-t8">华为云发布智能体伙伴开放计划</h3></div></div></a>
<a class="por-col-24 card-wrapper" href="https://www.huaweicloud.com/news/2026/20261124120000123.html" target="_blank"><div class="por-card"><div class="por-card-content"><h3 class="por-text-title-t8">华为云发布智能体伙伴开放计划</h3></div></div></a>
</body></html>""".encode()

STEPFUN_HOME = b'<html><head><script type="module" src="https://www.stepfun.com/assets/index-AbC123.js"></script></head></html>'
STEPFUN_BUNDLE = 'x={slug:"step-5",date:"2026-12-01",dateLabel:"2026年12月1日",title:"阶跃旗舰模型 Step 5 正式发布！"};y={slug:"stepaudio-3",date:"2026-09-15",dateLabel:"2026年9月15日",title:"阶跃发布语音大模型StepAudio 3"};'.encode()

class TestBatch5Profiles(unittest.TestCase):
    def test_kimi_cards_deduped(self):
        items, _ = HtmlList().fetch(
            source("html-list", "https://www.kimi.com/blog/", {"profile": "kimi"}),
            fetch_fixture(KIMI))
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["title"], "Kimi K3.1 Pro")
        self.assertEqual(items[0]["url"], "https://www.kimi.com/en/blog/kimi-k3-1-pro")
        self.assertEqual(items[0]["publishedAt"], "2026-10-24T00:00:00Z")
        self.assertEqual(items[1]["url"], "https://huggingface.co/moonshotai/Kimi-K3")

    def test_sensetime_cards_and_hero(self):
        items, _ = HtmlList().fetch(
            source("html-list", "https://www.sensetime.com/cn/news", {"profile": "sensetime"}),
            fetch_fixture(SENSETIME))
        self.assertEqual(len(items), 2)
        by_title = {i["title"]: i for i in items}
        self.assertEqual(by_title["大晓开悟世界模型3.2开源"]["publishedAt"], "2026-12-11T06:02:00Z")
        self.assertEqual(by_title["商汤前三季度业务进展"]["publishedAt"], "2026-11-18T10:21:00Z")

    def test_siliconflow_news_articles(self):
        items, _ = HtmlList().fetch(
            source("html-list", "https://www.siliconflow.cn/news", {"profile": "siliconflow-news"}),
            fetch_fixture(SILICONFLOW_NEWS))
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["url"],
                         "https://www.siliconflow.cn/news/772a5d82-7bc5-412e-9cc2-03c9e5e36a0d")
        self.assertEqual(items[0]["publishedAt"], "2026-12-10T09:03:00Z")

    def test_siliconflow_release_notes(self):
        items, _ = HtmlList().fetch(
            source("html-list", "https://docs.siliconflow.cn/docs/release-notes/overview",
                   {"profile": "siliconflow-notes"}),
            fetch_fixture(SILICONFLOW_NOTES))
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["publishedAt"], "2026-12-11T00:00:00Z")
        self.assertNotEqual(items[0]["externalId"], items[1]["externalId"])

    def test_huaweicloud_cards_deduped(self):
        items, _ = HtmlList().fetch(
            source("html-list", "https://www.huaweicloud.com/news", {"profile": "huaweicloud"}),
            fetch_fixture(HUAWEICLOUD))
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["publishedAt"], "2026-11-24T04:00:00Z")

    def test_stepfun_two_step_bundle(self):
        def fetch(src):
            if src["acquisition"]["endpoint"].endswith(".js"):
                return STEPFUN_BUNDLE
            return STEPFUN_HOME
        items, _ = HtmlList().fetch(
            source("html-list", "https://www.stepfun.com/", {"profile": "stepfun"}), fetch)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["url"], "https://www.stepfun.com/news/step-5")
        self.assertEqual(items[0]["publishedAt"], "2026-12-01T00:00:00Z")

class TestBatch5Adapters(unittest.TestCase):
    def test_int_millisecond_epoch(self):
        # ByteDance Seed PublishDate is int milliseconds; seconds stay seconds.
        self.assertEqual(timestamp(1796468098000), timestamp(1796468098))
        self.assertEqual(timestamp(1796468098), "2026-12-05T10:54:58Z")

    def test_json_api_post_options_validated(self):
        ok = source("json-api", "https://api.example.com/list",
                    {"method": "POST", "body": {"pageSize": 20},
                     "itemsPath": "data.list",
                     "mapping": {"title": "title", "publishedAt": "displayPublishTime"},
                     "urlTemplate": "https://example.com/blog/{id}"})
        JSONAPI().validate_options(ok)
        bad = source("json-api", "https://api.example.com/list",
                     {"method": "DELETE", "mapping": {"title": "t", "url": "u"}})
        with self.assertRaises(Exception):
            JSONAPI().validate_options(bad)

    def test_json_api_nested_mapping_and_ms_date(self):
        payload = json.dumps({"sub_article_list": [
            {"ArticleMeta": {"ArticleID": 42, "PublishDate": 1796468098000},
             "ArticleSubContentZh": {"Title": "Seed Audio 1.5 正式发布", "TitleKey": "seed-audio-1-5"}}]}).encode()
        items, _ = JSONAPI().fetch(
            source("json-api", "https://seed.bytedance.com/api/get_article_list_v2",
                   {"itemsPath": "sub_article_list",
                    "mapping": {"title": "ArticleSubContentZh.Title",
                                "externalId": "ArticleMeta.ArticleID",
                                "publishedAt": "ArticleMeta.PublishDate"},
                    "urlTemplate": "https://seed.bytedance.com/zh/blog/{ArticleSubContentZh.TitleKey}"}),
            fetch_fixture(payload))
        self.assertEqual(items[0]["url"], "https://seed.bytedance.com/zh/blog/seed-audio-1-5")
        self.assertEqual(items[0]["publishedAt"], "2026-12-05T10:54:58Z")

if __name__ == "__main__":
    unittest.main()
