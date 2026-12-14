# 信息源接入进度（P0 第一批）

- 日期：2026-12-05（UTC）
- 地图：[docs/source-map.md](source-map.md)，长期目标 900 个来源
- 范围：本批只做 P0 第一批——AI 公司官方来源（每家 1 个主要新闻/博客入口）、AI Coding 与 Agent 工具（Releases/changelog 为主）、科技热点聚合
- 采集方式：私人自用（`--private`），只要求 `enabled=true` 且 `verification=verified`；`publication` 结论如实记录、不作为启用条件

## 质量指标（2026-12-05 实测）

| 指标 | 数值 |
| --- | --- |
| 本批尝试候选 | 48 个 |
| 本批已启用 | 25 个（52%） |
| 注册来源总数 | 54 个（含此前 6 个） |
| 已启用总数 | 30 个（56%） |
| 全量私人实采成功率 | 30/30（100%，2026-12-05 07:29–07:30 UTC，临时状态目录） |
| 快照条目数 | 409 条 / 30 个来源（每来源上限 50 条，30 天保留期） |
| 测试 | 10 项全过 |

分批启用率：海外 AI 公司 10/17（59%）、中国 AI 公司 2/18（11%）、AI Coding 10/10（100%）、热点聚合 3/3（100%）。

说明：地图 P0 的长期目标数按子入口计（例如一家公司拆新闻、研究、API 日志、产品日志、GitHub 仓库多个入口，AI 公司目标 120 个）；本批每家公司只接了 1 个主要入口，所以“25/48”是本批候选口径，不是地图 P0 总口径。

## 海外 AI 公司（10/17 启用）

| 来源 | 入口 | 适配器 | 实测条目数 | 最新原始发布时间（UTC） | 状态 |
| --- | --- | --- | ---: | --- | --- |
| anthropic | raw.githubusercontent.com/tedzards509/ai-blogs-rss（第三方生成源） | rss | 278 | 2026-12-02 | 已启用 |
| google-deepmind | deepmind.google/blog/rss.xml（官方） | rss | 100 | 2026-12-01 | 已启用 |
| google-ai | blog.google/technology/ai/rss/（官方） | rss | 20 | 2026-12-03 | 已启用 |
| mistral | mistral.ai/news/rss（官方） | rss | 100 | 2026-12-03 | 已启用 |
| cohere | raw.githubusercontent.com/tedzards509/ai-blogs-rss（第三方生成源） | rss | 317 | 2026-12-04 | 已启用 |
| allen-ai | allenai.org/rss.xml（官方） | rss | 25 | 2026-12-03 | 已启用 |
| databricks | databricks.com/feed（官方） | rss | 10 | 2026-12-04 | 已启用 |
| together-ai | together.ai/blog/rss.xml（官方，6 条字段缺失被跳过） | rss | 94 有效 | 2026-11-26 | 已启用 |
| sakana-ai | sakana.ai/feed.xml（官方 Atom） | rss | 10 | 2026-12-02 | 已启用 |
| amazon-science | amazon.science/index.rss（官方） | rss | 25 | 2026-12-04 | 已启用 |
| xai | 第三方生成源最新 2026-09-28（约 10 周前） | rss | — | — | 未启用：时效不足 |
| meta-ai | 第三方生成源最新 2026-07-27，仅 5 条 | rss | — | — | 未启用：时效不足 |
| perplexity | 试过多个 RSS 路径均 404 | rss | — | — | 未启用：无入口 |
| microsoft-ai | microsoft.ai/feed 结构正常但 0 条目 | rss | 0 | — | 未启用：空 feed |
| ai21 | 返回 HTML，PARSE_ERROR | rss | — | — | 未启用：无 RSS |
| reka | RSS 路径 404 | rss | — | — | 未启用：无入口 |
| liquid-ai | RSS 路径 404 | rss | — | — | 未启用：无入口 |

注意：Anthropic、Cohere 的官网确实无 RSS，启用的是第三方抓取生成的公开 RSS（链接均指向官网原文）；第三方源可能停更，需定期复查。xai、meta-ai 的 `--verify` 技术上能拉通，但生成源已停更数周，按“验证须含更新时效”记为 unverified、不启用。

## 中国 AI 公司（2/18 启用）

| 来源 | 入口 | 适配器 | 实测条目数 | 最新原始发布时间 | 状态 |
| --- | --- | --- | ---: | --- | --- |
| qwen | qwen.ai/research/rss（官方 RSS，首页 HTML 标注） | rss | 30 | 2026-11-16 | 已启用 |
| baidu-ai | ai.baidu.com/platform/news/getNewsRecommend（新闻列表页 JS 调用的公开 JSON 接口） | json-api | 10 | 2026-11-20（pubTime 无时区，publishedAt 记 null） | 已启用 |
| deepseek | api-docs.deepseek.com/news 等均 404 | rss | — | — | 未启用：无入口 |
| kimi | kimi.com/blog/rss.xml 返回 Next.js 错误页 | rss | — | — | 未启用 |
| zhipu | z.ai/blog/rss.xml 404（博客首页亦 404） | rss | — | — | 未启用 |
| minimax | 307 跳回首页 | rss | — | — | 未启用 |
| stepfun | 404，全站 SPA 空壳 | rss | — | — | 未启用 |
| modelbest | 404（首页内嵌新闻数据，未发现公开列表接口） | rss | — | — | 未启用 |
| tencent-hunyuan | SPA 空壳 | rss | — | — | 未启用 |
| bytedance-ai | 返回首页 HTML（/news 发布中心真实存在但无 RSS） | rss | — | — | 未启用 |
| baichuan | 404 | rss | — | — | 未启用 |
| shanghai-ai-lab | SPA 空壳（InternLM Releases 全是 2023–2024 旧版） | rss | — | — | 未启用 |
| baai | 1565 字节 JS 空壳 | rss | — | — | 未启用 |
| huawei-ai | 404（/cn/news 新闻中心真实存在但无 RSS） | rss | — | — | 未启用 |
| iflytek | 404（英文新闻静态分页页存在但无 RSS） | rss | — | — | 未启用 |
| 01-ai | 返回首页 HTML（newsroom.html 存在但无 RSS） | rss | — | — | 未启用 |
| sensetime | 服务端直接断开连接 | rss | — | — | 未启用 |
| siliconflow | 307 跳到 Next.js 错误页 | rss | — | — | 未启用 |

国内公司下一步研究方向（按地图提示）：微信公众号、官方 X 账号、GitHub Releases、开放平台更新日志；不要只等 RSS。

## AI Coding 与 Agent 工具（10/10 启用）

| 来源 | 入口 | 实测条目数 | 最新原始发布时间（UTC） | 状态 |
| --- | --- | ---: | --- | --- |
| claude-code-releases | github.com/anthropics/claude-code/releases.atom | 10 | 2026-12-04T19:25:32Z | 已启用 |
| codex-releases | github.com/openai/codex/releases.atom | 10 | 2026-12-05T06:12:38Z | 已启用 |
| cursor-changelog | cursor.com/changelog/rss.xml | 50 | 2026-11-06 | 已启用 |
| opencode-releases | github.com/anomalyco/opencode/releases.atom | 10 | 2026-12-05T00:05:19Z | 已启用 |
| github-copilot-changelog | blog.github.com/changelog/feed/（GitHub Changelog 全站 feed，非 Copilot 专属） | 10 | 2026-12-04T23:13:59Z | 已启用 |
| vscode-updates | code.visualstudio.com/feed.xml | 50 | `<updated>` 2026-12-09（feed 原始数据晚于验证日） | 已启用 |
| cline-releases | github.com/cline/cline/releases.atom | 10 | 2026-11-26T09:57:51Z | 已启用 |
| roocode-releases | github.com/RooCodeInc/Roo-Code/releases.atom | 10 | 2026-05-15（约 6.5 个月前） | 已启用，但 30 天窗口内无内容 |
| aider | aider.chat/feed.xml | 10 | 2025-05-08（疑似停更） | 已启用，但 30 天窗口内无内容 |
| jetbrains-blog | blog.jetbrains.com/feed/ | 12 | 2026-12-04T17:53:59Z | 已启用 |

## 科技热点聚合（3/3 启用）

| 来源 | 入口 | 实测条目数 | 最新原始发布时间（UTC） | 状态 |
| --- | --- | --- | ---: | --- |
| techmeme | techmeme.com/feed.xml | 15 | 2026-12-05T07:05:01Z | 已启用 |
| hacker-news | news.ycombinator.com/rss（直接可用，未用 Firebase API） | 30 | 2026-12-05T05:43:42Z | 已启用 |
| aihot | aihot.news/feed.xml | 50 | 2026-12-05T01:29:08Z | 已启用（采集器支持 gzip 后才接通，见下） |

此前已启用的 5 个来源（openai-news、github-blog、cloudflare-blog、huggingface-blog、x-tech-trending）及未启用的 mozilla-hacks（过旧）见 [docs/source-verification.md](source-verification.md)。

## 本批修的两个适配器缺口

1. **gzip 响应**：AI HOT 要求 `Accept-Encoding: gzip/br`（否则 HTTP 406），DeepMind 也偶发返回 gzip 体导致解析失败。`collector/adapters.py` 的 `request()` 现发送 `Accept-Encoding: gzip` 并按 `Content-Encoding` 解压（有测试覆盖）。aihot 因此得以启用。
2. **Atom `<updated>` 日期**：6 个 Atom 源（5 个 GitHub Releases + VS Code）条目只有 `<updated>`、没有 `<published>`，此前 `publishedAt` 全为空。RSS 适配器现按 `pubDate → published → updated → date` 取值（有测试覆盖）。

## 全量实采快照（2026-12-05 07:29–07:30 UTC，临时状态目录）

30 个已启用来源全部成功。快照 409 条，按来源：aihot 50、openai-news 50、huggingface-blog 32、hacker-news 30、google-ai 20、x-tech-trending 20、cloudflare-blog 19、techmeme 15、google-deepmind 14、jetbrains-blog 12、allen-ai 11、together-ai 11、baidu-ai 10、claude-code-releases 10、cline-releases 10、codex-releases 10、databricks 10、github-blog 10、github-copilot-changelog 10、opencode-releases 10、sakana-ai 9、amazon-science 8、cohere 8、mistral 7、vscode-updates 7、anthropic 4、cursor-changelog 1、qwen 1、aider 0、roocode-releases 0。

说明：30 天保留期 + 每来源 50 条上限会把长历史 feed 的旧条目清掉（例如 anthropic 278 条实测只留 4 条、cohere 317 条只留 8 条），这是保留期策略的正常结果，不是采集失败。

## P0 第二批（2026-12-05）

- 日期：2026-12-05（UTC）
- 范围：开源生态、互联网公司博客、国内外科技媒体、模型评测、X 重点账号研究、AI 公司子入口拆分
- 采集方式：私人自用（`--private`），只要求 `enabled=true` 且 `verification=verified`；`publication` 结论如实记录、不作为启用条件

### 质量指标（2026-12-05 实测）

| 指标 | 数值 |
| --- | --- |
| 本批尝试候选 | 72 个配置（49 启用 + 23 未启用） |
| 本批已启用 | 49 个（68%） |
| 注册来源总数 | 126 个 |
| 已启用总数 | 79 个（63%） |
| 全量私人实采 | 79 个来源中 78 成功，仅 baidu-ai 一次 NETWORK_ERROR（百度侧偶发，下轮重试）；快照 1296 条（2026-12-05 08:17 UTC，临时状态目录） |
| 测试 | 12 项全过（含新增 urlTemplate + Unix 时间戳 + 容错 UTF-8 测试） |

分批启用率：开源生态 11/14、互联网公司博客 11/14、科技媒体海外 10/13、科技媒体国内 12/18、模型评测 4/10、AI 公司子入口 3/3（google-ai-developers、minimax-updates、deepseek-updates）。

说明：地图 P0 长期目标按子入口计约 740 个；本批后已启用 79 个，相对地图 P0 目标的覆盖率约 79/740 ≈ 11%（第一批结束时约 4%）。

### 开源生态（11/14 启用）

| 来源 | 入口 | 实测条目数 | 最新原始发布时间（UTC） | 状态 |
| --- | --- | ---: | --- | --- |
| pypi-updates | pypi.org/rss/updates.xml（官方 RSS） | 100 | 2026-12-05 | 已启用 |
| cncf-blog | cncf.io/blog/feed/（官方 RSS） | 10 | 2026-12-04 | 已启用 |
| linux-foundation-blog | linuxfoundation.org/blog/rss.xml（官方 RSS） | 10 | 2026-12-03 | 已启用 |
| docker-blog | docker.com/feed/（官方 RSS） | 10 | 2026-12-04 | 已启用 |
| hf-models-trending | huggingface.co/api/models（trendingScore 排序，公开 API） | 20 | 2026-12-04 | 已启用 |
| hf-spaces | huggingface.co/api/spaces（公开 API） | 20 | 2026-12-05 | 已启用 |
| hf-datasets | huggingface.co/api/datasets（公开 API） | 20 | 2026-12-05 | 已启用 |
| crates-new | crates.io/api/v1/summary（new_crates） | 10 | 2026-12-05 | 已启用 |
| crates-updated | crates.io/api/v1/summary（just_updated） | 10 | 2026-12-05 | 已启用 |
| apache-news | news.apache.org/feed（官方 RSS） | 10 | — | 未启用：沙箱问题，见下 |
| github-search-new-repos | api.github.com/search/repositories（公开 API） | 10 | — | 未启用：沙箱问题，见下 |
| github-trending | github.com/trending（无官方 RSS/JSON） | — | — | 未启用：需 HTML 抓取适配器 |
| oss-insight | 已关停 | — | — | 未启用：API 2026-12-04 关停（410），建议移出候选 |
| npm-updates | 无可用更新流 | — | — | 未启用：需两步方案或只注册重点单包 |

HF 三个 API 响应无 URL 字段，采集器新增 `urlTemplate` 选项拼链接；HF 按创建时间排序的首条多为 0 关注测试模型，Models 改用 trendingScore 排序，Spaces/Datasets 噪音待观察。Crates.io `/api/v1/crates` 的 sort 参数实测无效，改用 `/api/v1/summary`。

### 互联网公司博客（11/14 启用）

| 来源 | 入口 | 实测条目数 | 最新原始发布时间（UTC） | 状态 |
| --- | --- | ---: | --- | --- |
| google-blog | blog.google/rss/（官方，全站） | 20 | 2026-12-03 | 已启用，与 google-ai（AI 子 feed）不重复 |
| microsoft-blog | blogs.microsoft.com/feed/（官方） | 10 | 2026-11-17 | 已启用 |
| apple-newsroom | apple.com/newsroom/rss-feed.rss（官方） | 20 | 2026-12-03 | 已启用 |
| meta-newsroom | about.fb.com/news/feed/（官方） | 10 | 2026-12-04 | 已启用 |
| amazon-news | aboutamazon.com/rss/feed.rss（官方） | 10 | 2026-12-04 | 已启用 |
| netflix-techblog | netflixtechblog.com/feed（Medium 官方号） | 10 | 2026-11-30 | 已启用 |
| meta-engineering | engineering.fb.com/feed/（官方） | 9 | 2026-12-04 | 已启用 |
| airbnb-engineering | medium.com/feed/airbnb-engineering（Medium 官方号） | 10 | 2026-11-17 | 已启用 |
| stripe-blog | stripe.com/blog/feed.rss（官方，全站） | 10 | 2026-12-03 | 已启用，无工程专属 feed |
| android-developers | developer.android.com/static/blog/atom.xml（官方） | 20 | 2026-12-04 | 已启用 |
| windows-insider | blogs.windows.com/windows-insider/feed/（官方） | 300 | 2026-12-04 | 已启用，一次返回 300 条、每来源 50 条上限截断 |
| uber-engineering | 无可用 RSS（多路径 404/406） | — | — | 未启用：下一步解析 eng.uber.com 首页 HTML 或 RSSHub 路由 |
| chromium-blog | blog.chromium.org/feeds/posts/default（官方 Atom） | 25 | 2026-03-31 | 未启用：约 8 个月无更新，疑似停更/迁移 |
| chrome-developers | developer.chrome.com/feed.xml（官方） | 10 | 2026-10-07 | 未启用：feed 滞后约 2 个月，需研究替代入口 |

### 科技新闻媒体（海外 10/13、国内 12/18 启用）

海外已启用：TechCrunch（20，2026-12-05）、The Verge（10，2026-12-05）、WIRED（50，2026-12-05）、Ars Technica（20，2026-12-04）、MIT Technology Review（10，2026-12-04）、The Register（50，2026-12-04）、404 Media（15，2026-12-04）、IEEE Spectrum（30，2026-12-04）、Axios（100，2026-12-05，全站 feed 非科技专属）、CNBC Tech（30，2026-12-05）。
海外未启用：VentureBeat（主 feed 429，分类 feed 停在 2026-08-27，存疑）、Semafor（多路径 404，无 RSS 声明）、Reuters Tech（401，DataDome 拦截）。

国内已启用：量子位（10，2026-12-04）、新智元（15，2026-12-05）、智东西（20，2026-12-05）、雷锋网（20，2026-12-05，与 AI 科技评论同一入口）、InfoQ 中文（20，2026-12-05，pubDate 时区标注疑似有误）、IT之家（60，2026-12-05）、钛媒体（18，2026-12-05）、极客公园（30，2026-12-05）、爱范儿（20，2026-12-05）、少数派（10，2026-12-04）、Solidot（20，2026-12-05）、开源中国（50，2026-12-04）。
国内未启用：机器之心（RSS 返回 HTML/占位 JSON）、36氪（JS 反爬验证页）、虎嗅（404/403）、品玩（接口需签名）、财联社（接口 404）、科创板日报（接口 404）；下一步分析首页 JS 的真实列表接口或 RSSHub 路由。

### 模型评测（4/10 启用）

| 来源 | 入口 | 实测条目数 | 最新原始发布时间（UTC） | 状态 |
| --- | --- | ---: | --- | --- |
| arc-prize | arcprize.org/feed.xml（官方 Atom） | 39 | 2026-12-04 | 已启用（博客/公告 feed，排行榜本身需快照监测） |
| epoch-ai | epoch.ai/atom.xml（官方 Atom） | 50 | 2026-12-03 | 已启用 |
| metr | metr.org/feed.xml（官方 RSS） | 107 | 2026-12-01 | 已启用（feed 约 4.8MB，采集器响应上限已调到 8MB） |
| openrouter-models | openrouter.ai/api/v1/models（公开 API，无 key） | 472 | 2026-12-04 | 已启用（`created` 为 unix 秒，详情页链接格式已核实为 openrouter.ai/&lt;id&gt;） |
| artificial-analysis | 无 RSS；API 需注册 key | — | — | 未启用：现行 API /api/v2/language/models/free 需 key；文章列表需 HTML 适配器 |
| terminal-bench | /news 列表页 21 篇 | — | — | 未启用：需 HTML 列表适配器；榜单只能快照监测 |
| swe-bench | 首页内嵌 leaderboard-data JSON | — | — | 未启用：需“HTML 内嵌 JSON”适配器 |
| openrouter-rankings | Data API 需 key | — | — | 未启用：任意有效 OpenRouter key 即可；接通后也是按日快照型 |
| lmarena | 官网无 API/RSS；官方数据只有 parquet | — | — | 未启用：只能快照监测（需解决 parquet 解析） |
| livebench | 数据文件路径未定位 | — | — | 未启用：需从 JS 提取 releases 数组定位 ./data/&lt;release&gt;/ 路径 |

### X 重点账号（本批 0 启用，研究结论，已被 2026-12-05 的免费监控实现取代）

当时结论：不依赖用户个人凭据、不付费，没有可用的单账号时间线方式（TechTwitter 无单账号端点、RSSHub 公开实例不可用、官方 API 按量付费、Nitter 已死、xcancel 451）。2026-12-05 用户明确需求为持续监控指定账号、1–5 分钟发现新帖后，重新核实了 Peeper（FxTwitter 时间线 + Syndication 备用）与 FreshRSS X Profiles（解析公开主页）两条免费路径并实测通过，随即实现并启用 11 个账号，见下文“X 账号监控”一节。

### AI 公司子入口拆分（3/3 启用）

- google-ai-developers：blog.google/technology/developers/rss/（官方，20 条，最新 2026-12-03，含 Gemini API 内容）。
- minimax-updates：第三方生成源（与 anthropic/cohere 同一生成库），19 条，最新 2026-12-04（MiniMax M4），新鲜。
- deepseek-updates：第三方生成源，25 条，最新 2026-11-13（约 3 周前）。
- 未拆：OpenAI API Changelog（feed 存在但停更 7 个月）、OpenAI Research（404）、Anthropic Engineering/Research（官方无 RSS）、DeepMind Research（404）、Mistral（无可拆子入口）、Meta AI Blog（官方 404、第三方停更 4 个月）。
- 中国公司 GitHub Releases 基本无效（DeepSeek/智谱/阶跃/MiniMax/月之暗面/百川等 releases.atom 多为 0 条或 2025 年旧版），不走这条路。

### 本批修的适配器缺口

1. **JSON `urlTemplate`**：HF Models/Spaces/Datasets、Crates.io 摘要、OpenRouter Models 的响应里没有可直接用的文章 URL，只有 id/name；`json-api` 适配器新增 `options.urlTemplate`（如 `https://huggingface.co/{id}`），按条目字段拼链接，缺字段的行跳过并记警告（有测试覆盖）。
2. **Unix 时间戳**：OpenRouter Models 的 `created` 是 unix 秒；`model.timestamp` 现接受 int/float 秒数（有测试覆盖）。
3. **响应上限 4MB → 8MB**：METR feed 约 4.8MB，原上限会直接拒掉；仍为有界读取（有测试覆盖的仍是原有解析逻辑）。
4. **网络错误归类与重试**：`request()` 现将 `http.client.HTTPException`（IncompleteRead、RemoteDisconnected 等）归为可重试的 NETWORK_ERROR，并对网络/超时错误做最多 3 次重试（退避 1s/2s）。
5. **容错 UTF-8 解析**：新智元 feed 含损坏的 UTF-8 字节序列导致 XML 解析失败；RSS 适配器解析失败后改用 errors="replace" 解码重试一次，坏字节替换为 U+FFFD（有测试覆盖）。

### 沙箱网络问题（apache-news、github-search-new-repos 未启用原因）

本沙箱出口走认证代理，urllib 请求 news.apache.org 时被截断（IncompleteRead，约 455 字节后断开），curl 同一地址 200/107KB 正常；api.github.com 同样 urllib 连接被重置，加 token 也无效。属沙箱网络环境问题（直接出口被禁，只能走代理），不是端点问题：两个端点经 curl 验证均为有效。两源保持关闭，待在 Altare（直接出口）上复核后再启用。采集器已加的 3 次重试在该环境下未能绕过此截断。

### 全量实采快照（2026-12-05 08:17 UTC，临时状态目录）

79 个已启用来源中 78 成功，仅 baidu-ai 一次 NETWORK_ERROR（百度侧偶发，下轮重试）。快照 1296 条；新来源快照数示例：axios 50、ithome 50、oschina 50、pypi-updates 50、the-register 50、wired 50、openrouter-models 50、cnbc-tech 30、geekpark 30、google-blog 20、hf-datasets 20、hf-spaces 20、techcrunch 20、google-ai-developers 16、xinzhiyuan 15、apple-newsroom 14、android-developers 12、arc-prize 1（30 天窗口内仅 1 条）、deepseek-updates 1、aider 0、roocode-releases 0（两源长期停更，快照为 0 属正常）。

## X 账号监控（2026-12-05，免费路径，11/13 启用）

用户需求：持续监控指定 X 账号，新帖发布后 1–5 分钟内发现，交给 ainews 私人采集。实现：`collector/xwatch.py`，新适配器 `x-watch`（Python 标准库），来源配置 `sources/x-*.json`，轮询间隔 300 秒。

### 三级 fallback（按顺序，任一成功即停）

1. **FxTwitter 时间线**：`https://api.fxtwitter.com/2/profile/{handle}/statuses?count=20`，返回 14–21 条，含全文（长推文 `text` 即全文）、`created_timestamp`、媒体、回复/转发标记。
2. **公开主页解析**：`https://x.com/{handle}`，取页面嵌入的时间线数据（FreshRSS X Profiles 的做法）：约 5 条最新原创 + 置顶帖；时间用 `created_at_ms`，长推文取 `note_tweet` 全文；置顶帖单独识别，永不作为新帖发出。
3. **Syndication 时间线**：`https://syndication.twitter.com/srv/timeline-profile/screen-name/{handle}`，现返回 Next.js 页面，推文在 `__NEXT_DATA__` 的 `timeline.entries` 里（20 条）。

只取原创：回复、转发一律过滤（FxTwitter 按 `replying_to`/`reposted_by`/作者判断，Syndication 按 `in_reply_to_status_id_str`/`retweeted`/`retweeted_status`/作者判断；公开主页嵌入数据本身只含原创）。标题去掉 t.co 短链；纯媒体帖标题记 `[图片]`/`[视频]`。

### 去重与时间窗

每账号已见推文 ID 持久化在 `<state-dir>/x-seen/<source-id>.json`（最新在前，上限 1000 个；verify 模式不写状态）。首次运行只输出 24 小时内的帖子（旧帖只记 ID 不输出），之后只输出未见过的新帖。连续失败靠 `states` 表的 failureCount 和调度日志看出来；任一级别返回 200 但解析出 0 条可用推文都算失败、继续走下一级，三级全失败则本次采集失败，绝不静默变空。

### 首批账号与状态（2026-12-05 实测，`collector --verify` 全部通过）

| 账号 | 实际生效的级别 | 最新帖（UTC） | 首次采集 24h 内 |
| --- | --- | --- | --- |
| OpenAI | FxTwitter（当日早些时候多次 404，时通时断）/ 公开主页 | 2026-12-03 20:00 | 0 条（正常，最新帖已超 24h） |
| OpenAIDevs | 公开主页（FxTwitter 404） | 2026-12-04 23:36 | 1 条 |
| OpenAINewsroom | 公开主页（FxTwitter 404） | 2026-11-16 | 0 条（发帖稀疏，正常） |
| ChatGPT | FxTwitter / 公开主页 | 2026-12-04 18:30 | 1 条 |
| AnthropicAI | FxTwitter / 公开主页 | 2026-12-04 19:21 | 1 条 |
| deepseek_ai | FxTwitter / 公开主页 | 2026-11-13 | 0 条（近三周未发帖，正常） |
| GoogleDeepMind | FxTwitter / 公开主页 | 2026-12-04 20:27 | 1 条 |
| xAI | 公开主页（FxTwitter 500） | 2026-12-04 18:06 | 1 条 |
| MistralAI | FxTwitter / 公开主页 | 2026-12-04 16:00 | 1 条 |
| perplexity_ai | FxTwitter / 公开主页 | 2026-12-04 18:40 | 0 条（24h 内新帖均为转发，已按规则过滤，正常） |
| Cohere | FxTwitter / 公开主页 | 2026-12-04 23:04 | 1 条 |

未启用：

- **ChatGPTapp**：FxTwitter 404、公开主页 HTTP 404（User Profile Not Found）、Syndication 429；账号已不存在（独立来源证实 @ChatGPTapp returns "user not found"），ChatGPT 官方账号现为 @ChatGPT（已启用 x-chatgpt）。
- **DeepSeek**：该 handle 不存在；实测有效 handle 为 deepseek_ai（已启用 x-deepseek）。
- **MetaAI（@metaai）**：账号存在（AI at Meta），但三级均无可用时间线数据（FxTwitter 200 但结果为空，公开主页 0 条目，Syndication 429）；两次复测一致，待 Altare 复核。

### 已知限制

- **公开主页每刷约 5 条**：高频账号突发连发会漏；轮询间隔 300 秒、窗口 5 条，日均 1–3 条的账号基本安全。
- **FxTwitter 对部分账号 404/500，且同一账号时通时断**（OpenAI 当日多次 404 后又通，perplexity_ai 也出现过一次 404）：靠主备切换兜底，失败即切公开主页；需逐账号监控成功率。
- **限流风险**：Syndication 在本沙箱出口 IP 上持续 429（限额 30 次/窗口）；50–200 账号规模下必须错峰、退避；当前 11 个账号、300 秒间隔、顺序调度自然错峰。
- **格式漂移**：X 约 6 周内改过两次公开主页嵌入格式；解析失败会报 PARSE_ERROR 而不是静默变空，但格式一变就需要跟进修解析器。
- **Peeper 无开源协议**：只参考了它的接口形态与去重语义，未搬运代码；适配器为 Python 标准库重写。
- **官方 API 未接**：xwatch（MIT，Bearer Token + since_id）已核实可用，Activity API `post.create` 也已核实可用；当前免费路径够用，官方 API 只作为以后重要账号补偿或免费路径挂掉时的兜底，需要用户提供可用 X 账号 + 开发者 App Bearer Token + 绑卡（@musex 仍卡注册 403）。

## 下一批清单（剩余 P0）

- **开源生态收尾**：GitHub Trending、npm 重点单包（openai、@anthropic-ai/sdk、langchain、ai、@modelcontextprotocol/sdk）、OpenClaw Releases 已于 Batch 3 接通；Docker Hub 单镜像标签（需逐镜像注册）仍待做
- **互联网公司博客收尾**：Uber Engineering 已于 Batch 3 接通；Chrome Developers、Chromium Blog 仍无更好入口（见 Batch 3 未启用表）
- **科技新闻媒体收尾**：Semafor、机器之心、虎嗅、品玩、财联社已于 Batch 3 接通；VentureBeat、36氪、Reuters、科创板日报仍未通（见 Batch 3 未启用表）
- **模型评测收尾**：Terminal-Bench、Artificial Analysis、LiveBench 已于 Batch 3 接通，LMSYS 博客、Andon Labs 评测页已于 Batch 4 接通；SWE-bench 适配器已通但榜单停更、保持关闭；LMArena 快照适配器待建（Rows API 已核实）；Artificial Analysis 与 OpenRouter Rankings 的 key（需用户提供）
- **社交媒体 X 重点账号**：免费监控已实现，Batch 4 后共 15 个账号（11 个公司官号 + Varun Mohan、Ryan Lee、MiniMax 官方、Andon Labs）；后续按地图继续加账号（每加一个都要实测验证）；MetaAI 待 Altare 复核；官方 API（xwatch / Activity API）作为以后重要账号补偿，待 @musex 账号与 Bearer Token 就绪
- **AI 公司子入口继续拆**：OpenAI Research、Anthropic 子入口等暂无 feed 的，定期复查官方是否新增 RSS；中国公司继续按地图研究微信公众号、官方 X、开放平台；Microsoft Research 已于 Batch 3 接通
- **待复查**：第三方生成源（anthropic、cohere、minimax、deepseek）已于 Batch 3 复查通过、均存活；microsoft-ai 的 feed 仍为空、已由 microsoft-research 替代；baidu-ai 的 pubTime 时区（publishedAt 目前为 null）；aider、roocode 若长期停更可考虑停用；apache-news、github-search-new-repos 在 Altare 上复核
- **P1 方向**：云计算与基础设施、编程语言与框架、AI 应用、技术社区、学术研究、科技商业、网络与 AI 安全、政策与监管（见地图）

## 第三批接入（Batch 3，2026-12-05）

质量指标：注册 146 个来源（139 + 7 新建），启用 107 个（90 + 17），未启用 39 个。本批实测验证 18 个来源全部成功（17 个启用，SWE-bench 验证通过但因停更保持关闭）；测试 42 项全过（含 19 项新增）。

### 本批启用（17 个）

| 来源 | 适配器 | 实测条数 | 最新时间（UTC） | 备注 |
| --- | --- | --- | --- | --- |
| GitHub Trending | html-list | 14 | —（无发布时间） | 标题含当日新增星数；externalId=仓库@UTC日期 |
| Uber Engineering | html-list | 30 | 2026-11-11 | 首页 30 张 blog-card，data-date 仅到日；精选快照、非完整归档 |
| Terminal-Bench | html-list | 20 | 2026-11-09 | /news 列表页 |
| Artificial Analysis | html-list | 12 | 2026-12-02 | 仅首页前 12 篇 |
| Semafor | html-list | 18 | 2026-12-04 | 标题按最近前置 headline 配对（页内另有 2 个非文章标题） |
| 机器之心 | json-api | 20 | 2026-12-04 15:47 | 真实列表接口；page=2 与 page=1 相同，分页损坏只取第一页；北京时间走 dateFormat+dateTimezone |
| 虎嗅 | json-api | 24 | 2026-12-05 10:54 | 仅 GET 可通（POST 挂起）；dateline 为 unix 秒字符串 |
| 品玩 | html-list | 31 | 2026-12-05 04:04 | data.list 内 HTML 片段 |
| 财联社 | cls-telegraph | 20 | 2026-12-05 11:53 | 签名算法已按 RSSHub 源码核实（排序→SHA1→MD5）；brief 作标题 |
| Microsoft Research | rss | 10 | 2026-11-30 | 新入口，/research/rss 301 到 /research/feed/；博客 6 + 播客 4 |
| OpenClaw Releases | rss | 4 | 2026-12-05 11:13 | Atom 10 条，release-publish/<hash> 自动化标题已过滤 |
| npm: openai | npm-package | 1 | 2026-12-05 04:31 | 7.71.0 |
| npm: @anthropic-ai/sdk | npm-package | 1 | 2026-12-03 18:40 | 1.17.0 |
| npm: langchain | npm-package | 1 | —（corgi 文档无时间） | 1.6.10；完整文档 13.2 MB 超 8 MB 上限，走缩略（corgi）文档 |
| npm: ai | npm-package | 1 | 2026-12-04 22:06 | 7.1.1 |
| npm: @modelcontextprotocol/sdk | npm-package | 1 | 2026-10-23 18:11 | 1.32.2 |
| LiveBench | livebench | 14 | 2026-11-06 | v1 11 个发布 + v2 3 个发布，每发布一条快照项 |

### 本批未启用

| 来源 | 原因 |
| --- | --- |
| SWE-bench | 适配器已验证通过（323 行），但榜单最新行 2026-02-26（约 9 个月未更新），无单行链接；保持关闭 |
| Chrome Developers | 复查 2026-12-05：feed 仍最新 2026-10-07；llms.txt 无日期、单篇 .md.txt 需约 1,400 次抓取、sitemap 全 500；无更好入口 |
| Chromium Blog | 复查 2026-12-05：Atom 仍最新 2026-03-31（约 8 个月停更） |
| VentureBeat | 换延时重测仍 429（Vercel Security Checkpoint，无 Retry-After）；FeedBurner 404 |
| 36氪 | 全站同一张 25,361 字节验证页；RSSHub 路由同样要过 WAF 挑战 |
| Reuters | 直接 feed 仍 401 DataDome；Google News RSS 替代入口可用（100 条、最新 2026-12-01）但未启用：滞后 4 天且为 Google 跳转链接、非路透原文 |
| 科创板日报 | kcb.com 已死（307 跳 GoDaddy 停放页）；现站 chinastarmarket.cn 的同款签名接口返回与财联社同一条电报流（首条 id 2553903 相同），不重复启用 |
| apache-news | 本沙箱 4/4 通过（200、10 条、最新 2026-12-03），早先 IncompleteRead 未复现、疑似代理抖动；仍待 Altare 复核后启用 |
| github-search-new-repos | 本沙箱 4/4 失败（curl 空回复、urllib RemoteDisconnected；api.github.com 根正常，仅 /search/repositories 被截断）；待 Altare 复核；查询还有过期固定日期 created:>2026-12-01 |
| OpenAI Research / Anthropic 子入口 / DeepMind Research | 复查 2026-12-05：仍无 feed（/research/rss.xml 等全 404，页面无 RSS 声明） |
| Artificial Analysis 模型 API、OpenRouter Rankings | 需用户提供 API key，未接通 |

### 本批复查通过

- 第三方生成源 anthropic（278 条，最新 2026-12-02）、cohere（317 条，2026-12-04）、minimax（19 条，2026-12-04）、deepseek（25 条，2026-11-13）均存活，feed 于 2026-12-05 08:13–08:14 UTC 重生成；deepseek 偏旧是上游 22 天未发文，不是生成器坏了。
- microsoft-ai 的 feed 仍 200 但 0 条，已由新建的 microsoft-research 替代。

### 新增适配器与缺口

- 新增 `html-list`（6 个 profile：github-trending、uber-engineering、terminal-bench、artificial-analysis、semafor、pingwest）、`html-embedded-json`（SWE-bench）、`npm-package`、`cls-telegraph`、`livebench`；RSS 加 `excludeTitlePattern`，JSONAPI 加 `dateFormat`/`dateTimezone`，`request()` 加 `accept` 选项，`model.timestamp` 接受 unix 秒数字字符串。
- 缺口：LMArena 快照适配器未建——Rows API 已核实（数据集 `lmarena-ai/leaderboard-dataset`，config=text，split=latest，11,320 行，发布日期 2026-11-22），直接读 parquet 需 pyarrow（标准库做不了）；Artificial Analysis 与 OpenRouter Rankings 等用户给 key 后再接。

## 第四批接入（Batch 4，2026-12-06）

起因：2026-12-06 早报覆盖审计——已发 10 条里 7 条在快照内，MMM-Bench 在快照内（HN 链接）但筛选时没认出来，真正没采到的 3 条是 Antigravity 500 万（首发 Varun Mohan @_mohansolo 的 X 帖 12-06 06:05）、MiniMax M4.1（Ryan Lee 在 X 上披露）、SGLang 1.0.0（LMSYS 博客 + GitHub Release）。本批补的就是这三个缺口 + MMM-Bench 首发方 Andon Labs。

质量指标：注册 154 个来源（146 + 8 新建），启用 115 个（107 + 8），未启用 39 个。本批 8 个候选全部验证通过、全部启用；测试 46 项全过（含 4 项新增）。

### 本批启用（8 个）

| 来源 | 适配器 | 实测条数 | 最新时间（UTC） | 备注 |
| --- | --- | --- | --- | --- |
| x-mohansolo | x-watch | 20 拉取，24h 内 1 条 | 2026-12-05 22:05 | 正是 Antigravity 500 万周活帖子（id 2129336314948681895） |
| x-minimax | x-watch | 19 拉取，24h 内 0 条 | — | MiniMax 官方账号，真实 handle 是 MiniMax_AI（带下划线）；MiniMaxAI 404。24h 内无原创帖正常；FxTwitter 曾短暂 404，已知间歇性问题 |
| x-minimax-ryanlee | x-watch | 17 拉取，24h 内 1 条 | 2026-12-05 12:14 | M4 发布感想帖；M4.1 在研由该账号在 X 上披露（12-05 搜索交叉核实）。一次 verify 曾因 FxTwitter 瞬时失败返回空，重试即成功 |
| x-andonlabs | x-watch | 12 拉取，24h 内 0 条 | — | 时间线里含 MMM-Bench 发布帖（12 月 4 日，已超 24h） |
| sglang-releases | rss | 10 | 2026-12-04 23:33 | v1.0.0 |
| vllm-releases | rss | 10 | 2026-12-04 17:25 | v0.35.0rc1 |
| lmsys-blog | html-list | 156 | 2026-12-04 | 无 RSS（/feed.xml 等全 404）；博客首页为 SvelteKit 内嵌 posts JSON，新增 profile lmsys；首采 156 条含完整归档，快照每来源 50 条上限 + 30 天保留期会截断 |
| andonlabs-evals | html-list | 7 | —（无日期） | /evals 本身 404，首页 Evals 栏目即列表；新增 profile andonlabs；7 个评测均无日期（同 github-trending，新评测以新链接形式出现） |

### 本批未启用

无。8 个候选全部启用。

### 新增适配器与缺口

- html-list 新增 2 个 profile：lmsys（SvelteKit 内嵌 posts JSON）、andonlabs（首页 eval 卡片 + 导航菜单）。
- 修掉的 2 个问题：① lmsys 首页 payload 是双重转义的 JSON（\\"slug\\"），解析前先把双反斜杠 collapse 再解转义引号；② andonlabs 的旧解析用未锚定的 `.*?` 配对链接与标题，把导航链接和页面后方的无关 `<h4>`（"Andon Market"）配到了一起，改为只在同一个 `<a>...</a>` 内找标题。
- 缺口不变：LMArena 快照适配器未建（需 pyarrow）；Artificial Analysis 与 OpenRouter Rankings 等用户给 key 后再接。

### 筛选教训（2026-12-06 早报审计）

- **HN、Techmeme 这类标题信息量低的源，筛新闻时要点开看，不能只凭标题定级。**今早两例：MMM-Bench 的 HN 标题 "Make Me a Million-Bench: a benchmark where AIs build companies in the..." 看不出“15 家全亏”这个结果，筛选员没认出来；黄仁勋笔录 Techmeme 连发 8 条 transcript，筛选员只取了“不记得 138 次”那条，漏了 50%→25% 的许可费谈判细节（后由中文信源调研从原文里抠出来）。以后遇到 HN、Techmeme、X 科技热点这类聚合/转载标题，先点开原文再定级。
- **X 监控只盯公司官号会漏产品负责人个人账号的首发。**Antigravity 500 万周活首发在负责人 Varun Mohan 的个人 X 帖，MiniMax M4.1 首发在 DevRel 负责人 Ryan Lee 的个人 X 帖，公司官号都没发。本批补了 4 个账号（负责人个人账号 + 评测机构官号）；以后加公司时，负责人/DevRel 的个人账号和公司官号一起评估。

## 第五批接入（Batch 5，2026-12-14）：国内 AI 公司官方一手源

起因：2026-12-14 早报复盘——国内新闻只能靠媒体转载、经常晚一天被 36 小时窗口挡掉。第一批中国 AI 公司只试了 RSS、18 家只启用 2 家（qwen、baidu-ai）；本批逐家深挖官网 JSON 接口、官方 X、Hugging Face 组织、更新日志。微信公众号 12 家均无公开可采集渠道，如实记录、不绕过。

质量指标：注册 170 个来源（154 + 16 新建），启用 139 个（115 + 24），未启用 31 个。本批 12 家公司全部接上至少一个一手渠道，共启用 24 个源（8 个已有 id 改走官方主渠道 + 16 个新建子入口）；测试 55 项全过（含 9 项新增）。

### 本批启用（24 个）

| 来源 | 适配器 | 实测条数 | 最新时间（UTC） | 备注 |
| --- | --- | ---: | --- | --- |
| kimi | html-list（新 profile kimi） | 20 | 2026-10-24 | 官网研究博客 SSR 卡片；更新慢，靠 X/HF 补时效 |
| x-kimi | x-watch | 首跑 24h 内 0 | 2026-11-27（最新帖） | @Kimi_Moonshot 官方号 |
| hf-moonshotai | json-api | 20 | 2026-11-02 | Kimi-K3.1-Pro |
| zhipu | json-api | 20 | 2026-11-22 | 智谱官网 Payload CMS 公开接口，只取 blog 类；最新 GLM-5.4 |
| x-zai | x-watch | 首跑 24h 内 0 | 2026-12-02（最新帖） | @Zai_org，发帖稀疏 |
| bytedance-ai | json-api | 13 | 2026-11-29 | ByteDance Seed 博客接口；PublishDate 为 int 毫秒 epoch |
| x-bytedance-seed | x-watch | 首跑 24h 内 0 | 2026-11-30（最新帖） | @ByteDanceSeed_，发帖极稀疏 |
| tencent-hunyuan | json-api（POST） | 14 | 2026-12-02 | 混元博客公开 POST 接口，只有英文；沙箱代理对该站 chunked 响应频繁截断，待 Altare 复核成功率 |
| x-tencent-hunyuan | x-watch | 首跑 24h 内 0 | 2026-12-12（最新帖） | @TencentHunyuan，更新活跃 |
| stepfun | html-list（新 profile stepfun） | 19 | 2026-12-01 | 新闻硬编码在 SPA bundle，两步抓取；最新 Step 5 |
| x-stepfun | x-watch | 首跑 24h 内 0 | — | @StepFun_ai |
| x-01ai | x-watch | 首跑 24h 内 0 | — | @01AI_Yi；官网新闻页无日期、正文跳微信公众号，保持关闭 |
| x-baichuan | x-watch | 首跑 24h 内 0 | 2026-02-09（最新帖） | @BaichuanAI，账号约 10 个月未发帖；官网无新闻栏目 |
| sensetime | html-list（新 profile sensetime） | 15 | 2026-12-11 | 商汤新闻中心 SSR，更新频繁 |
| x-sensetime | x-watch | 首跑 24h 内 0 | — | @SenseTime_AI |
| hf-sensenova | json-api | 20 | 2026-12-11 | 商汤新模型在 sensenova 组织（SenseTime 组织已弃用） |
| hf-xhtoken | json-api | 20 | 2026-12-04 | 讯飞星火 HF 组织 XHToken/SparkLLM，身份为强推断（组织页未明示 iFLYTEK）；官网英文新闻停在 2026-03-10 |
| huawei-ai | json-api（POST） | 12 | 2026-12-08 | 华为新闻中心公开 POST 接口，全公司新闻 |
| huaweicloud-news | html-list（新 profile huaweicloud） | 9 | 2026-11-24 | 华为云新闻中心，AI 相关性高于总站 |
| x-openbmb | x-watch | 首跑 24h 内 0 | 2026-12-11（最新帖） | 面壁智能开源社区官方号，面壁本体无独立 X 号 |
| hf-openbmb | json-api | 20 | 2026-11-26 | MiniCPM 系列，GGUF 变体噪音较多 |
| siliconflow | html-list（新 profile siliconflow-news） | 10 | 2026-12-10 | 官网 /news 栏目（此前误判无新闻链接） |
| siliconflow-notes | html-list（新 profile siliconflow-notes） | 57 | 2026-12-11 | 文档站更新公告，模型上下线/价格公告密度高；条目无独立 URL |
| x-siliconflow | x-watch | 首跑 24h 内 0 | 2026-12-09（最新帖） | @SiliconFlowAI |

### 本批未启用 / 保持关闭

| 来源 | 原因 |
| --- | --- |
| 01-ai（官网新闻页） | 79 条卡片无任何日期、正文全跳微信公众号；HF 停在 2024-11。改走 x-01ai |
| baichuan（官网） | 无新闻栏目；HF baichuan-inc 停在 2026-02。改走 x-baichuan |
| iflytek（官网新闻） | 英文新闻最新 2026-03-10、超 9 个月；@iflytek 非官方号。改走 hf-xhtoken |
| modelbest（官网） | 首页内嵌新闻最新 2026-10-20、devalue 格式难解析、链接跳微信公众号。改走 x-openbmb + hf-openbmb |
| 火山引擎发布中心 | 接口找到了但 Total 仅 9 条、停在 2025-10，栏目已停更 |
| 各家 GitHub 模型仓 Releases | 12 家复测仍基本 0 条或旧版（kimi-code 每日 canary、OpenBMB/PilotDeck 单产品除外），不走这条路 |

### 新增适配器能力

- `json-api` 支持 `options.method="POST"` + `options.body`（dict 发 JSON）：腾讯混元博客、华为新闻中心两个公开 POST 接口靠它接通；`request()` 同步支持。
- `model.timestamp` 支持 int 毫秒 epoch（>2100 年秒数按毫秒读）：ByteDance Seed 的 PublishDate。
- `html-list` 新增 6 个 profile：kimi、sensetime、siliconflow-news、siliconflow-notes、huaweicloud、stepfun（两步抓取 SPA bundle）。
- 缺口/待复核：tencent-hunyuan 在沙箱代理下成功率约 1/3（chunked 响应截断），待 Altare 直连复核；hf-xhtoken 组织身份为强推断，建议后续找官网明示链接确认；X 新增 10 个账号后共 25 个账号 300 秒轮询，FxTwitter 当日对全部账号 500、靠 x.com fallback，限流风险需观察。

全量私人实采（2026-12-14 03:20–03:25 UTC，临时状态目录，未动正式快照）：139 个已启用来源 138 成功，仅 geekpark 一次 TIMEOUT（既有源偶发）；快照 1,532 条。新源快照内条数（30 天窗口）：sensetime 15、hf-sensenova 14、huawei-ai 12、hf-openbmb 12、siliconflow-notes 7、siliconflow 6、huaweicloud-news 3、tencent-hunyuan 3、bytedance-ai 2、zhipu 1、stepfun 1、hf-xhtoken 1；kimi、hf-moonshotai 最新条目超 30 天窗口快照为 0（源本身 verify 成功）；10 个新 X 账号首跑 24h 内均无新帖、快照 0，属正常。
