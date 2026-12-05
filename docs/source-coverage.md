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

## 下一批清单（剩余 P0）

- **开源生态**：GitHub Trending、GitHub Search 新项目发现、重点项目 Releases、OSS Insight、Hugging Face Models/Spaces/Datasets、PyPI、npm、Crates.io、Docker Hub、CNCF、Apache、Linux Foundation
- **互联网公司与技术博客**：Google Blog、Microsoft Blog、Apple Newsroom、Meta Newsroom、Amazon News、Netflix TechBlog、Meta Engineering、Uber Engineering、Airbnb Engineering、Stripe Engineering、Chrome Developers、Chromium Blog、Android Developers、Windows Insider
- **科技新闻媒体（海外）**：TechCrunch、The Verge、WIRED、Ars Technica、VentureBeat、MIT Technology Review、The Register、404 Media、IEEE Spectrum、Semafor、Axios、Reuters、CNBC（Bloomberg、FT、WSJ、NYT、The Information 有付费墙，先收公开标题）
- **科技新闻媒体（国内）**：机器之心、量子位、新智元、智东西、AI 科技评论、InfoQ 中文、IT之家、36氪、虎嗅、钛媒体、雷峰网、极客公园、品玩、爱范儿、少数派、Solidot、开源中国、财联社、科创板日报
- **模型评测**：Artificial Analysis、Arena、OpenRouter Rankings/Models、SWE-bench、Terminal-Bench、ARC Prize、Epoch AI、METR、LiveBench（多为榜单快照，需另设计采集方式）
- **社交媒体 X 重点账号**：地图目标 200 个账号，需先研究账号时间线的获取方式（Tech Twitter 热点已有；单账号时间线需登录/付费 API 或第三方镜像）
- **AI 公司子入口拆分**：Anthropic Research/Engineering、OpenAI Research/API Changelog、DeepMind Research、Google AI Developers 等（每家 1 个主入口已接，子入口按需拆）
- **待复查**：第三方生成源（anthropic、cohere）的可用性；microsoft-ai 的 wp-json 入口；baidu-ai 的 pubTime 时区（publishedAt 目前为 null）；aider、roocode 若长期停更可考虑停用。
