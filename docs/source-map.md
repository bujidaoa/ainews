# 科技信息源地图（长期建设）

> 来源：用户 2026-12-05 提供的候选来源地图（`~/workspace/user/files/upload.txt`），原文原样存档，未改原意。
> 性质：这是**候选来源地图**，不是已验证的接入清单。其中部分网址和具体入口仍需复核，尚未逐个验证采集方式。
> 接入原则：按地图 P0 → P1 → P2 的顺序，每完成一个来源的实际获取验证，才加入服务器的定时采集体系；没有 RSS/Atom/公开 API 的来源不从候选清单删除，先记入待研究。
> 使用范围：本项目为私人自用新闻收集，不公开发布、不上线；采集只考虑如何获取，不以公开聚合许可作为筛选条件，但实际接入时仍需区分访问授权和公开转载限制。
> 长期目标：900 个来源。真正有价值的资产是长期积累的信息源数据库及采集适配器库。

---

我认为这次应该把重点放在**科技信息源的覆盖率、时效性和采集稳定性**上，而不是产品功能。

结合你制作科技早报、研究 AI Coding Agent、关注开源项目以及独立开发的需求，我希望这个系统最终能够做到：每天打开本地 HTML，就能看到全球科技领域过去 24 小时的重要动态，尽可能减少手动搜索和新闻漏报。

现在先建立完整的信息源地图。**是否存在 RSS、API、登录要求或付费限制，不作为候选来源的筛选条件。** 先确定值得获取什么，再逐个研究合适的获取方式；个人使用不等于所有访问限制都可以绕过，实际接入时仍需区分访问授权和公开转载限制。

# **一、科技信息源分类体系**

| 一级分类      | 主要收集内容             | 优先级 |
| --------- | ------------------ | --- |
| AI 公司     | 模型发布、产品更新、研究成果     | P0  |
| AI Coding | 编程工具、Agent、Harness | P0  |
| 社交媒体      | X 热点、官方账号、行业人物动态   | P0  |
| 科技资讯聚合    | 全球科技热点发现           | P0  |
| 开源生态      | 热门项目、新版本、新项目       | P0  |
| 互联网科技公司   | 企业公告、技术博客          | P0  |
| 科技新闻媒体    | 行业新闻、独家报道          | P0  |
| 模型服务与评测   | 模型排行、价格、API 变化     | P0  |
| 云计算与基础设施  | 云服务、芯片、基础设施更新      | P1  |
| 编程语言与框架   | 编程生态及重大版本更新        | P1  |
| AI 应用     | 图像、视频、音频、办公工具      | P1  |
| 技术社区      | 开发者讨论、技术趋势         | P1  |
| 学术研究      | 论文、实验室研究成果         | P1  |
| 科技商业      | 融资、收购、上市、商业战略      | P1  |
| 网络与 AI 安全 | 漏洞、安全事件、供应链安全      | P1  |
| 政策与监管     | AI 政策、监管、技术出口限制    | P1  |
| 独立开发      | 新产品、创业机会、产品趋势      | P2  |
| 行业报告      | 开发者调查、技术采用率、市场数据   | P2  |

P0 是优先接入，P1 是重要补充，P2 是长期拓展方向。这只是采集建设优先级，不是新闻重要性评分。

# **二、AI 公司官方信息源**

这类信息应该是整个系统的核心。尤其需要注意：**一家公司的官网新闻、API 更新日志、产品更新日志、技术博客和 GitHub 仓库往往是不同的信息源。**

## **01. 海外 AI 公司**

| 公司                                                                                                       | 建议收集的来源                                                                                                             |
| -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| [image](https://www.google.com/s2/favicons?domain=https://openai.com\&sz=32)<br> OpenAI                  | [News](https://openai.com/news/?utm_source=chatgpt.com)、Research、ChatGPT 更新日志、API Changelog、Codex Releases          |
| [image](https://www.google.com/s2/favicons?domain=https://anthropic.com\&sz=32)<br> Anthropic            | [News](https://www.anthropic.com/news?utm_source=chatgpt.com)、Engineering、Research、Claude 更新日志、Claude Code Releases |
| [image](https://www.google.com/s2/favicons?domain=https://deepmind.google\&sz=32)<br> Google DeepMind    | [Blog](https://deepmind.google/blog/?utm_source=chatgpt.com)、Research、模型公告                                          |
| [image](https://www.google.com/s2/favicons?domain=https://blog.google\&sz=32)<br> Google AI              | [AI Blog](https://blog.google/technology/ai/?utm_source=chatgpt.com)、Gemini 更新日志、Google AI Developers               |
| [image](https://www.google.com/s2/favicons?domain=https://x.ai\&sz=32)<br> xAI                           | [News](https://x.ai/news?utm_source=chatgpt.com)、Grok 更新、API 文档                                                     |
| [image](https://www.google.com/s2/favicons?domain=https://ai.meta.com\&sz=32)<br> Meta AI                | [AI Blog](https://ai.meta.com/blog/?utm_source=chatgpt.com)、Llama、研究公告                                              |
| [image](https://www.google.com/s2/favicons?domain=https://mistral.ai\&sz=32)<br> Mistral AI              | [News](https://mistral.ai/news?utm_source=chatgpt.com)、API 更新、开源模型                                                  |
| [image](https://www.google.com/s2/favicons?domain=https://cohere.com\&sz=32)<br> Cohere                  | [Blog](https://cohere.com/blog?utm_source=chatgpt.com)、模型与企业产品                                                      |
| [image](https://www.google.com/s2/favicons?domain=https://perplexity.ai\&sz=32)<br> Perplexity           | [Blog](https://www.perplexity.ai/hub/blog?utm_source=chatgpt.com)、产品及 API 更新                                        |
| [image](https://www.google.com/s2/favicons?domain=https://huggingface.co\&sz=32)<br> Hugging Face        | [Blog](https://huggingface.co/blog?utm_source=chatgpt.com)、模型、论文                                                    |
| [image](https://www.google.com/s2/favicons?domain=https://allenai.org\&sz=32)<br> Allen Institute for AI | [Blog](https://allenai.org/blog?utm_source=chatgpt.com)、模型与研究                                                       |
| [image](https://www.google.com/s2/favicons?domain=https://microsoft.ai\&sz=32)<br> Microsoft AI          | [官网](https://microsoft.ai/?utm_source=chatgpt.com)、模型及 Copilot 动态                                                   |
| [image](https://www.google.com/s2/favicons?domain=https://www.databricks.com\&sz=32)<br> Databricks      | [Blog](https://www.databricks.com/blog?utm_source=chatgpt.com)、模型与 AI 基础设施                                          |
| [image](https://www.google.com/s2/favicons?domain=https://www.together.ai\&sz=32)<br> Together AI        | [Blog](https://www.together.ai/blog?utm_source=chatgpt.com)、推理服务及模型                                                 |
| [image](https://www.google.com/s2/favicons?domain=https://www.ai21.com\&sz=32)<br> AI21 Labs             | [官网](https://www.ai21.com/?utm_source=chatgpt.com)、模型动态                                                             |
| [image](https://www.google.com/s2/favicons?domain=https://www.reka.ai\&sz=32)<br> Reka AI                | [官网](https://www.reka.ai/?utm_source=chatgpt.com)、多模态模型                                                             |
| [image](https://www.google.com/s2/favicons?domain=https://www.liquid.ai\&sz=32)<br> Liquid AI            | [官网](https://www.liquid.ai/?utm_source=chatgpt.com)、新型模型架构                                                          |
| [image](https://www.google.com/s2/favicons?domain=https://www.sakana.ai\&sz=32)<br> Sakana AI            | [官网](https://sakana.ai/?utm_source=chatgpt.com)、研究和模型                                                               |
| [image](https://www.google.com/s2/favicons?domain=https://www.amazon.science\&sz=32)<br> Amazon AI       | [Amazon Science](https://www.amazon.science/?utm_source=chatgpt.com)、Nova、AWS AI                                    |

这些企业也广泛出现在现有 AI 资讯聚合网站的信息源目录中。

[image](https://www.google.com/s2/favicons?domain=https://ai-news-ed8ddf.gitlab.io\&sz=32)

AI News+2



## **02. 中国 AI 公司**

| 公司                                                                                                        | 建议收集的来源                                                                                   |
| --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| [image](https://www.google.com/s2/favicons?domain=https://deepseek.com\&sz=32)<br> DeepSeek               | [API News](https://api-docs.deepseek.com/news?utm_source=chatgpt.com)、GitHub、Hugging Face |
| [image](https://www.google.com/s2/favicons?domain=https://qwen.ai\&sz=32)<br> 阿里千问                        | [Qwen 官网](https://qwen.ai/?utm_source=chatgpt.com)、GitHub、模型仓库                            |
| [image](https://www.google.com/s2/favicons?domain=https://kimi.com\&sz=32)<br> 月之暗面                       | [Kimi](https://www.kimi.com/?utm_source=chatgpt.com)、Moonshot API、技术博客                    |
| [image](https://www.google.com/s2/favicons?domain=https://z.ai\&sz=32)<br> 智谱                             | [Z.ai Blog](https://z.ai/blog?utm_source=chatgpt.com)、开放平台、GLM 仓库                         |
| [image](https://www.google.com/s2/favicons?domain=https://minimax.io\&sz=32)<br> MiniMax                  | [官网](https://www.minimax.io/?utm_source=chatgpt.com)、开放平台、模型发布                            |
| [image](https://www.google.com/s2/favicons?domain=https://stepfun.com\&sz=32)<br> 阶跃星辰                    | [官网](https://www.stepfun.com/?utm_source=chatgpt.com)、开源模型                                |
| [image](https://www.google.com/s2/favicons?domain=https://modelbest.cn\&sz=32)<br> 面壁智能                   | [官网](https://www.modelbest.cn/?utm_source=chatgpt.com)、MiniCPM                            |
| [image](https://www.google.com/s2/favicons?domain=https://baidu.com\&sz=32)<br> 百度                        | 文心大模型、飞桨、百度智能云                                                                            |
| [image](https://www.google.com/s2/favicons?domain=https://hunyuan.tencent.com\&sz=32)<br> 腾讯              | [混元](https://hunyuan.tencent.com/?utm_source=chatgpt.com)、腾讯 AI Lab                       |
| [image](https://www.google.com/s2/favicons?domain=https://volcengine.com\&sz=32)<br> 字节跳动                 | 豆包、Seed、火山引擎                                                                              |
| [image](https://www.google.com/s2/favicons?domain=https://baichuan-ai.com\&sz=32)<br> 百川智能                | [官网](https://www.baichuan-ai.com/?utm_source=chatgpt.com)、模型发布                            |
| [image](https://www.google.com/s2/favicons?domain=https://internlm.intern-ai.org.cn\&sz=32)<br> 上海 AI 实验室 | 书生·浦语、开源研究                                                                                |
| [image](https://www.google.com/s2/favicons?domain=https://baai.ac.cn\&sz=32)<br> 北京智源研究院                  | [官网](https://www.baai.ac.cn/?utm_source=chatgpt.com)、开源模型、研究成果                            |
| [image](https://www.google.com/s2/favicons?domain=https://huawei.com\&sz=32)<br> 华为                       | 盘古大模型、昇腾、华为云                                                                              |
| [image](https://www.google.com/s2/favicons?domain=https://iflytek.com\&sz=32)<br> 科大讯飞                    | 星火大模型、开放平台                                                                                |
| [image](https://www.google.com/s2/favicons?domain=https://01.ai\&sz=32)<br> 零一万物                          | [官网](https://www.01.ai/?utm_source=chatgpt.com)、企业 AI 产品                                  |
| [image](https://www.google.com/s2/favicons?domain=https://senseauto.com\&sz=32)<br> 商汤科技                  | 日日新大模型、产品公告                                                                               |
| [image](https://www.google.com/s2/favicons?domain=https://siliconflow.cn\&sz=32)<br> 硅基流动                 | [官网](https://siliconflow.cn/?utm_source=chatgpt.com)、推理服务与模型动态                            |

国内公司尤其不能只依赖 RSS。很多重要消息可能首先出现在微信公众号、官方 X 账号、GitHub、Hugging Face 或开放平台更新日志中。

# **三、AI Coding 与 Agent 工具**

这是我建议单独设置的一个一级分类，也是「程序员布吉岛」比较有价值的深度文章选题来源。

| 信息源                                                                                      | 重点采集内容                 |
| ---------------------------------------------------------------------------------------- | ---------------------- |
| [Claude Code](https://github.com/anthropics/claude-code/releases?utm_source=chatgpt.com) | 版本更新、新功能               |
| [OpenAI Codex](https://github.com/openai/codex/releases?utm_source=chatgpt.com)          | CLI、SDK、Agent 能力       |
| [Cursor](https://cursor.com/changelog?utm_source=chatgpt.com)                            | 产品更新日志                 |
| [OpenCode](https://github.com/anomalyco/opencode?utm_source=chatgpt.com)                 | 开源 Coding Agent        |
| [GitHub Copilot](https://github.blog/changelog/?utm_source=chatgpt.com)                  | Copilot 产品变化           |
| [Windsurf](https://windsurf.com/?utm_source=chatgpt.com)                                 | AI IDE 更新              |
| [JetBrains](https://blog.jetbrains.com/?utm_source=chatgpt.com)                          | AI Assistant、Junie、IDE |
| [VS Code](https://code.visualstudio.com/updates?utm_source=chatgpt.com)                  | Agent、编辑器更新            |
| [Cline](https://github.com/cline/cline?utm_source=chatgpt.com)                           | Coding Agent           |
| [Roo Code](https://github.com/RooCodeInc/Roo-Code?utm_source=chatgpt.com)                | Coding Agent           |
| [Aider](https://aider.chat/?utm_source=chatgpt.com)                                      | AI 编程工具                |
| [Factory](https://factory.ai/?utm_source=chatgpt.com)                                    | 企业 Coding Agent        |
| [Augment Code](https://www.augmentcode.com/?utm_source=chatgpt.com)                      | AI 软件开发工具              |
| [Devin / Cognition](https://cognition.ai/?utm_source=chatgpt.com)                        | 自主软件开发 Agent           |
| [Replit](https://blog.replit.com/?utm_source=chatgpt.com)                                | AI 应用开发                |
| [Lovable](https://lovable.dev/?utm_source=chatgpt.com)                                   | Vibe Coding            |
| [Bolt.new](https://bolt.new/?utm_source=chatgpt.com)                                     | AI 应用生成                |
| [v0](https://v0.app/?utm_source=chatgpt.com)                                             | AI 前端开发                |
| [Google Antigravity](https://antigravity.google/?utm_source=chatgpt.com)                 | AI 开发工具                |
| [Trae](https://www.trae.ai/?utm_source=chatgpt.com)                                      | AI IDE                 |
| [Qoder](https://qoder.com/?utm_source=chatgpt.com)                                       | Agentic Coding         |
| [OpenClaw](https://github.com/openclaw/openclaw?utm_source=chatgpt.com)                  | 个人 Agent               |
| [Pi](https://github.com/badlogic/pi-mono?utm_source=chatgpt.com)                         | Agent Harness          |
| [T3 Code](https://github.com/pingdotgg/t3code?utm_source=chatgpt.com)                    | 多 Coding Agent 管理      |

另外还应专门跟踪以下技术生态：

| 技术方向            | 代表项目                                                  |
| --------------- | ----------------------------------------------------- |
| Agent Framework | LangChain、LangGraph、CrewAI、AutoGen、Pydantic AI、Mastra |
| Agent 协议        | MCP、A2A、AGENTS.md                                     |
| AI 编程工作流        | Superpowers、OpenSpec、Spec Kit、Everything Claude Code  |
| Agent 基础设施      | OpenAI Agents SDK、Claude Agent SDK、Vercel AI SDK      |
| Agent 可观测性      | Langfuse、LangSmith、Phoenix、Braintrust                 |
| Agent 浏览器能力     | Browser Use、Stagehand、Playwright                      |
| Agent 沙盒        | E2B、Daytona、Modal、Firecracker                         |

# **四、科技热点聚合网站**

**这类来源甚至比单独监控一家企业更重要。** 因为它们能够帮助我们发现尚未纳入监控范围的新公司、新产品和突发事件。

[image](https://www.google.com/s2/favicons?domain=https://www.techtwitter.com\&sz=32)

**Tech Twitter**\
X 科技圈热门推文、热门话题，重点关注 AI 和开发者生态。

https\://www\.techtwitter.com/

[image](https://www.google.com/s2/favicons?domain=https://www.techmeme.com\&sz=32)

**Techmeme**\
全球科技热点、媒体报道及相关讨论。

https\://www\.techmeme.com/

[image](https://www.google.com/s2/favicons?domain=https://aihot.virxact.com\&sz=32)

**AI HOT**\
中文 AI 热点与多来源资讯聚合。

https\://aihot.virxact.com/

[image](https://www.google.com/s2/favicons?domain=https://news.ycombinator.com\&sz=32)

**Hacker News**\
全球技术社区热门新闻、开源项目和产品发布。

https\://news.ycombinator.com/

[image](https://www.google.com/s2/favicons?domain=https://daily.dev\&sz=32)

**daily.dev**\
开发者技术资讯、工具及工程实践。

https\://daily.dev/

[image](https://www.google.com/s2/favicons?domain=https://newsnow.busiyi.world\&sz=32)

**NewsNow**\
国内外多平台热点榜单。

https\://newsnow\.busiyi.world/

[image](https://www.google.com/s2/favicons?domain=https://opentrends.io\&sz=32)

**OpenTrends**\
技术社区、开源项目及热点聚合。

https\://opentrends.io/

[image](https://www.google.com/s2/favicons?domain=https://news.google.com\&sz=32)

**Google News**\
通过 AI 公司和技术关键词补充发现媒体报道。

https\://news.google.com/

[image](https://www.google.com/s2/favicons?domain=https://www.bing.com\&sz=32)

**Bing News**\
作为另一套新闻发现渠道，补充搜索覆盖。

https\://www\.bing.com/news

其中 Tech Twitter 明确聚焦技术开发者、创业者、投资人和研究人员的 X 讨论；Techmeme、Hacker News 等也是现有科技聚合系统常用的来源。

[image](https://www.google.com/s2/favicons?domain=https://www.techtwitter.com\&sz=32)

We doomscroll, you upskill.+3



# **五、社交媒体与行业人物**

这部分不能只采集热搜榜，还要建立自己的长期关注账号名单。

## **X 平台**

| 方向               | 建议监控对象                                                        |
| ---------------- | ------------------------------------------------------------- |
| AI 企业官方账号        | OpenAI、Anthropic、DeepSeek、Google DeepMind、xAI、Qwen            |
| 企业创始人及高管         | Sam Altman、Dario Amodei、Elon Musk、Demis Hassabis、Jensen Huang |
| AI 研究人员          | Andrej Karpathy、Yann LeCun、Jim Fan、Noam Brown                 |
| AI 产品负责人         | 产品经理、模型开发者、开发者关系负责人                                           |
| Coding Agent 开发者 | Boris Cherny、Peter Steinberger、Mario Zechner                  |
| 技术博主             | Simon Willison、swyx、The Primeagen、Theo                        |
| AI 资讯博主          | AI Explained、The Rundown AI、Ben's Bites                       |
| 科技记者             | 科技媒体记者及长期报道 AI 产业的记者                                          |

X 应该采集三类数据：

- 重点账号的新推文。
- 科技领域高热度推文。
- 特定企业、模型、产品关键词的热门讨论。

此外还要覆盖以下社交渠道。

| 平台       | 收集对象                                                                                 |
| -------- | ------------------------------------------------------------------------------------ |
| Reddit   | r/LocalLLaMA、r/MachineLearning、r/artificial、r/programming、r/ChatGPTCoding、r/ClaudeAI |
| Bluesky  | AI 研究人员、开源开发者、科技记者                                                                   |
| Mastodon | 开源及软件工程社区                                                                            |
| 微信公众号    | 国内科技企业官方账号、AI 媒体                                                                     |
| 微博       | 国内科技企业及行业热点                                                                          |
| 知乎       | AI、软件工程及科技领域热门讨论                                                                     |
| Telegram | 官方公告频道、公开科技资讯频道                                                                      |
| Discord  | 获准访问的官方项目公告频道                                                                        |
| YouTube  | 科技公司发布会、官方技术演讲                                                                       |

这些属于候选发现渠道，并不代表每个平台都已经存在稳定可用的自动采集接口。

# **六、开源生态**

GitHub 不应该只是监控 Trending，还需要覆盖新项目发现、项目增长以及版本发布。

| 来源                                                                              | 收集内容          |
| ------------------------------------------------------------------------------- | ------------- |
| [GitHub Trending](https://github.com/trending?utm_source=chatgpt.com)           | 日榜、周榜、月榜      |
| GitHub Search                                                                   | 新创建的高增长项目     |
| GitHub Releases                                                                 | 重点项目版本发布      |
| [OSS Insight](https://ossinsight.io/?utm_source=chatgpt.com)                    | 开源项目趋势        |
| [GitHub Blog](https://github.blog/?utm_source=chatgpt.com)                      | GitHub 官方动态   |
| [GitHub Changelog](https://github.blog/changelog/?utm_source=chatgpt.com)       | 平台更新          |
| [Hugging Face Models](https://huggingface.co/models?utm_source=chatgpt.com)     | 新模型、热门模型      |
| [Hugging Face Spaces](https://huggingface.co/spaces?utm_source=chatgpt.com)     | 热门 AI 应用      |
| [Hugging Face Datasets](https://huggingface.co/datasets?utm_source=chatgpt.com) | 新数据集          |
| [PyPI](https://pypi.org/?utm_source=chatgpt.com)                                | 重点 Python 包更新 |
| [npm](https://www.npmjs.com/?utm_source=chatgpt.com)                            | 重点 JS/TS 包更新  |
| [Crates.io](https://crates.io/?utm_source=chatgpt.com)                          | Rust 生态更新     |
| [Docker Hub](https://hub.docker.com/?utm_source=chatgpt.com)                    | 热门及重点镜像       |
| [CNCF](https://www.cncf.io/blog/?utm_source=chatgpt.com)                        | 云原生开源生态       |
| [Apache Software Foundation](https://news.apache.org/?utm_source=chatgpt.com)   | Apache 开源项目动态 |
| [Linux Foundation](https://www.linuxfoundation.org/blog?utm_source=chatgpt.com) | 开源产业动态        |

GitHub 项目发现对你尤其有价值。它不仅能够用于早报，还能直接提供开源项目介绍、技术调研和对标文章选题。

# **七、互联网公司与技术博客**

| 方向        | 建议收集的网站                                                                                  |
| --------- | ---------------------------------------------------------------------------------------- |
| 美国互联网巨头   | Google Blog、Microsoft Blog、Apple Newsroom、Meta Newsroom、Amazon News                      |
| 国内互联网巨头   | 腾讯、阿里巴巴、字节跳动、百度、京东、美团、小米、华为                                                              |
| 工程技术博客    | Netflix TechBlog、Meta Engineering、Uber Engineering、Airbnb Engineering、Stripe Engineering |
| 开发者平台     | Google Developers、Apple Developer、Microsoft Developer、GitHub、JetBrains                   |
| 浏览器       | Chrome Developers、Chromium Blog、Mozilla、WebKit                                           |
| 操作系统      | Windows Insider、Android Developers、Ubuntu、Linux Kernel                                   |
| 开放平台      | 抖音开放平台、微信开放平台、支付宝开放平台、飞书开放平台                                                             |
| 支付与商业基础设施 | Stripe、PayPal、Paddle、Lemon Squeezy                                                       |
| 搜索引擎      | Google Search Central、Bing Webmaster Blog                                                |

其中开放平台很容易被传统科技媒体忽略。例如抖音开放平台新增 Agent 发布作品能力，这类新闻对于开发者可能比某个消费电子产品发布更有价值。

# **八、云计算、数据库与基础设施**

| 方向     | 建议收集的网站                                                |
| ------ | ------------------------------------------------------ |
| 云计算    | AWS、Google Cloud、Microsoft Azure、阿里云、腾讯云、华为云           |
| 边缘计算   | Cloudflare、Fastly                                      |
| 应用部署   | Vercel、Railway、Render、Fly.io、Netlify                   |
| 后端服务   | Supabase、Firebase、Appwrite、Convex                      |
| 数据库    | PostgreSQL、MySQL、MongoDB、Redis、SQLite、Neon、TiDB        |
| 容器技术   | Docker、Kubernetes、Podman                               |
| AI 推理  | vLLM、SGLang、Ollama、llama.cpp、TensorRT-LLM              |
| AI 云平台 | Together AI、Fireworks AI、Groq、Cerebras、Modal、Replicate |
| 芯片与硬件  | NVIDIA、AMD、Intel、Arm、Qualcomm、台积电、ASML                 |
| AI 算力  | CoreWeave、Lambda、RunPod、Hugging Face                   |

这里同样不能仅关注官方 Blog，还要关注 Changelog、What's New、Release Notes。

# **九、编程语言与开发框架**

这是科技早报区别于一般 AI 资讯账号的重要方向。

| 分类         | 重点监控项目                                  |
| ---------- | --------------------------------------- |
| Java       | OpenJDK、Spring、Oracle Java、Maven、Gradle |
| JavaScript | ECMAScript、Node.js、Bun、Deno             |
| TypeScript | TypeScript 官方博客与 Releases               |
| Python     | Python 官方博客、PyTorch、FastAPI、Django      |
| Go         | Go Blog、Go Releases                     |
| Rust       | Rust Blog、Cargo                         |
| 前端框架       | React、Vue、Svelte、Angular                |
| 全栈框架       | Next.js、Nuxt、Astro、Remix                |
| CSS 与 UI   | Tailwind CSS、shadcn/ui                  |
| 构建工具       | Vite、Turbopack、esbuild、Rolldown         |
| 数据访问       | Drizzle ORM、Prisma、Hibernate            |
| 开发规范       | W3C、WHATWG、TC39                         |
| 软件工程       | Martin Fowler、InfoQ、The New Stack       |

采集层可以保留所有更新，但你制作科技早报时只选择具有实际影响力的重大版本和功能变化，不必将每个小版本都纳入正文。

# **十、模型评测、价格与使用趋势**

这一类来源非常重要，因为它们本身就可以产生新闻，而不只是报道新闻。

[image](https://www.google.com/s2/favicons?domain=https://artificialanalysis.ai\&sz=32)

**Artificial Analysis**\
模型智能水平、推理性能、Token 价格及模型评测。

[image](https://www.google.com/s2/favicons?domain=https://arena.ai\&sz=32)

**Arena**\
模型竞技场排行与用户偏好评测。

[image](https://www.google.com/s2/favicons?domain=https://openrouter.ai\&sz=32)

**OpenRouter Rankings**\
模型使用量、应用及编程工具使用趋势。

[image](https://www.google.com/s2/favicons?domain=https://openrouter.ai\&sz=32)

**OpenRouter Models**\
新增模型、价格、上下文长度及模型下架。

[image](https://www.google.com/s2/favicons?domain=https://www.swebench.com\&sz=32)

**SWE-bench**\
软件工程任务与代码修复能力评测。

[image](https://www.google.com/s2/favicons?domain=https://www.tbench.ai\&sz=32)

**Terminal-Bench**\
Agent 终端任务能力。

[image](https://www.google.com/s2/favicons?domain=https://arcprize.org\&sz=32)

**ARC Prize**\
推理能力评测及重大研究进展。

[image](https://www.google.com/s2/favicons?domain=https://epoch.ai\&sz=32)

**Epoch AI**\
AI 算力、训练成本及模型发展趋势。

[image](https://www.google.com/s2/favicons?domain=https://metr.org\&sz=32)

**METR**\
AI 自主任务能力及任务时间跨度研究。

[image](https://www.google.com/s2/favicons?domain=https://livebench.ai\&sz=32)

**LiveBench**\
持续更新的模型能力评测。

不同排行榜测量的是不同维度，比如 Artificial Analysis 关注能力、速度和成本，Arena 关注用户偏好，OpenRouter Rankings 反映平台上的实际使用量，不能混为一谈。

[image](https://www.google.com/s2/favicons?domain=https://www.tensorfeed.ai\&sz=32)

TensorFeed.ai+2



这类信息源与普通博客不同，可能没有传统的文章发布时间。因此后续采集时还需要考虑记录排行榜快照、价格变化和模型列表变化。

# **十一、海外科技新闻媒体**

## **综合与科技媒体**

| 媒体                                                                                      | 重点方向          |
| --------------------------------------------------------------------------------------- | ------------- |
| [Reuters](https://www.reuters.com/technology/?utm_source=chatgpt.com)                   | 科技产业、国际政策     |
| [Bloomberg](https://www.bloomberg.com/technology?utm_source=chatgpt.com)                | 企业内幕、资本、AI 产业 |
| [The Information](https://www.theinformation.com/?utm_source=chatgpt.com)               | 科技公司独家消息      |
| [Financial Times](https://www.ft.com/technology?utm_source=chatgpt.com)                 | 科技商业及国际产业     |
| [The Wall Street Journal](https://www.wsj.com/tech?utm_source=chatgpt.com)              | 企业战略、商业动态     |
| [The New York Times](https://www.nytimes.com/section/technology?utm_source=chatgpt.com) | 科技产业及社会影响     |
| [CNBC](https://www.cnbc.com/technology/?utm_source=chatgpt.com)                         | 科技公司、财报       |
| [TechCrunch](https://techcrunch.com/?utm_source=chatgpt.com)                            | 科技创业、融资、新产品   |
| [The Verge](https://www.theverge.com/?utm_source=chatgpt.com)                           | AI 产品、消费科技    |
| [WIRED](https://www.wired.com/?utm_source=chatgpt.com)                                  | AI、科技调查、安全    |
| [Ars Technica](https://arstechnica.com/?utm_source=chatgpt.com)                         | 深度技术新闻        |
| [VentureBeat](https://venturebeat.com/?utm_source=chatgpt.com)                          | AI 与企业应用      |
| [MIT Technology Review](https://www.technologyreview.com/?utm_source=chatgpt.com)       | 前沿技术与研究       |
| [The Register](https://www.theregister.com/?utm_source=chatgpt.com)                     | 企业技术、软件和硬件    |
| [404 Media](https://www.404media.co/?utm_source=chatgpt.com)                            | 科技调查与互联网生态    |
| [IEEE Spectrum](https://spectrum.ieee.org/?utm_source=chatgpt.com)                      | 工程、芯片、机器人     |
| [Semafor](https://www.semafor.com/?utm_source=chatgpt.com)                              | 科技行业动态        |
| [Axios](https://www.axios.com/?utm_source=chatgpt.com)                                  | 科技商业及政策       |

对于 Bloomberg、The Information 等存在订阅限制的媒体，可以先收集公开可获取的标题、导语、发布时间和链接。对于已经订阅的内容，再研究使用自身授权访问的方式。

# **十二、国内科技新闻媒体**

| 媒体                                                              | 重点方向        |
| --------------------------------------------------------------- | ----------- |
| [机器之心](https://www.jiqizhixin.com/?utm_source=chatgpt.com)      | AI 研究、模型与行业 |
| [量子位](https://www.qbitai.com/?utm_source=chatgpt.com)           | AI 产品、模型发布  |
| [新智元](https://www.aiera.com.cn/?utm_source=chatgpt.com)         | AI 前沿资讯     |
| [智东西](https://zhidx.com/?utm_source=chatgpt.com)                | AI、芯片、产业    |
| [AI 科技评论](https://www.leiphone.com/?utm_source=chatgpt.com)     | AI 研究与产业    |
| [InfoQ 中文](https://www.infoq.cn/?utm_source=chatgpt.com)        | 软件工程、架构     |
| [IT之家](https://www.ithome.com/?utm_source=chatgpt.com)          | 综合科技资讯      |
| [36氪](https://36kr.com/?utm_source=chatgpt.com)                 | 创业、融资、商业    |
| [虎嗅](https://www.huxiu.com/?utm_source=chatgpt.com)             | 科技商业        |
| [钛媒体](https://www.tmtpost.com/?utm_source=chatgpt.com)          | 科技产业        |
| [雷峰网](https://www.leiphone.com/?utm_source=chatgpt.com)         | AI、产业技术     |
| [极客公园](https://www.geekpark.net/?utm_source=chatgpt.com)        | 科技产品、创业     |
| [品玩](https://www.pingwest.com/?utm_source=chatgpt.com)          | 互联网科技       |
| [爱范儿](https://www.ifanr.com/?utm_source=chatgpt.com)            | 消费科技、AI 产品  |
| [少数派](https://sspai.com/?utm_source=chatgpt.com)                | 软件、效率工具     |
| [Solidot](https://www.solidot.org/?utm_source=chatgpt.com)      | 科技、开源、安全    |
| [开源中国](https://www.oschina.net/?utm_source=chatgpt.com)         | 开源软件及技术     |
| [CSDN](https://www.csdn.net/?utm_source=chatgpt.com)            | 开发者资讯       |
| [财联社](https://www.cls.cn/?utm_source=chatgpt.com)               | 科技产业及资本市场   |
| [科创板日报](https://www.chinastarmarket.cn/?utm_source=chatgpt.com) | 芯片、AI、科技企业  |

# **十三、学术研究与前沿科技**

| 信息源                                                                               | 收集内容                                |
| --------------------------------------------------------------------------------- | ----------------------------------- |
| [arXiv](https://arxiv.org/?utm_source=chatgpt.com)                                | cs.AI、cs.CL、cs.LG、cs.CV、cs.SE、cs.CR |
| [Hugging Face Daily Papers](https://huggingface.co/papers?utm_source=chatgpt.com) | 热门 AI 论文                            |
| [alphaXiv](https://www.alphaxiv.org/?utm_source=chatgpt.com)                      | AI 论文及研究讨论                          |
| [OpenReview](https://openreview.net/?utm_source=chatgpt.com)                      | 顶级学术会议论文                            |
| [Semantic Scholar](https://www.semanticscholar.org/?utm_source=chatgpt.com)       | 学术论文发现                              |
| [Nature](https://www.nature.com/?utm_source=chatgpt.com)                          | 重要科研突破                              |
| [Science](https://www.science.org/?utm_source=chatgpt.com)                        | 重要科研成果                              |
| [MIT News](https://news.mit.edu/?utm_source=chatgpt.com)                          | MIT 科技研究                            |
| [Stanford HAI](https://hai.stanford.edu/?utm_source=chatgpt.com)                  | AI 研究与行业报告                          |
| Berkeley AI Research                                                              | 前沿 AI 研究                            |
| NeurIPS                                                                           | AI 学术会议                             |
| ICML                                                                              | 机器学习研究                              |
| ICLR                                                                              | 深度学习研究                              |
| ACL                                                                               | 自然语言处理                              |
| CVPR                                                                              | 计算机视觉                               |

arXiv 每天的论文数量非常庞大，建议原始采集时按学科分类，而不是无差别收集所有论文。

# **十四、AI 图像、视频、语音及机器人**

不能只关注大语言模型，还需要覆盖其他 AI 应用方向。

| 方向    | 重点监控对象                                                           |
| ----- | ---------------------------------------------------------------- |
| 图像生成  | Midjourney、Black Forest Labs、Stability AI、Adobe Firefly、Ideogram |
| 视频生成  | Runway、Pika、Luma AI、可灵、海螺 AI、Vidu                                |
| 语音合成  | ElevenLabs、Cartesia、Fish Audio、MiniMax Audio                     |
| 音乐生成  | Suno、Udio                                                        |
| 数字人   | HeyGen、Synthesia                                                 |
| 3D 生成 | Meshy、Tripo                                                      |
| AI 设计 | Figma、Canva、Adobe                                                |
| AI 办公 | Notion、Microsoft 365 Copilot、Google Workspace、飞书                 |
| 具身智能  | Figure AI、Physical Intelligence、Boston Dynamics、宇树科技、智元机器人       |
| 自动驾驶  | Tesla、Waymo、百度 Apollo、小鹏、华为智能汽车解决方案                              |

# **十五、网络安全与 AI 安全**

| 信息源                                                                                                           | 主要内容          |
| ------------------------------------------------------------------------------------------------------------- | ------------- |
| [CISA](https://www.cisa.gov/?utm_source=chatgpt.com)                                                          | 网络安全公告、已知利用漏洞 |
| [NVD](https://nvd.nist.gov/?utm_source=chatgpt.com)                                                           | CVE 漏洞数据库     |
| [GitHub Security Advisories](https://github.com/advisories?utm_source=chatgpt.com)                            | 开源依赖漏洞        |
| [Google Project Zero](https://googleprojectzero.blogspot.com/?utm_source=chatgpt.com)                         | 高价值漏洞研究       |
| [Google Threat Intelligence](https://cloud.google.com/blog/topics/threat-intelligence?utm_source=chatgpt.com) | 威胁情报          |
| [Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/?utm_source=chatgpt.com)              | 安全事件与研究       |
| [The Hacker News](https://thehackernews.com/?utm_source=chatgpt.com)                                          | 网络安全新闻        |
| [BleepingComputer](https://www.bleepingcomputer.com/?utm_source=chatgpt.com)                                  | 安全事件与漏洞       |
| [Krebs on Security](https://krebsonsecurity.com/?utm_source=chatgpt.com)                                      | 安全调查          |
| [Snyk](https://snyk.io/blog/?utm_source=chatgpt.com)                                                          | 软件供应链安全       |
| [Socket](https://socket.dev/blog?utm_source=chatgpt.com)                                                      | 恶意依赖与供应链攻击    |
| [Trail of Bits](https://blog.trailofbits.com/?utm_source=chatgpt.com)                                         | 软件及 AI 安全研究   |
| [Protect AI](https://protectai.com/?utm_source=chatgpt.com)                                                   | AI 系统安全       |
| [OWASP](https://owasp.org/?utm_source=chatgpt.com)                                                            | 应用安全与 LLM 安全  |

# **十六、科技政策与监管**

科技政策往往直接影响模型开源、芯片出口、API 服务和企业发展，不应该忽略。

| 信息源                                                                   | 重点内容          |
| --------------------------------------------------------------------- | ------------- |
| [美国白宫](https://www.whitehouse.gov/?utm_source=chatgpt.com)            | 科技与 AI 政策     |
| [美国商务部 BIS](https://www.bis.gov/?utm_source=chatgpt.com)              | 芯片出口管制        |
| [美国国会](https://www.congress.gov/?utm_source=chatgpt.com)              | 科技相关法案        |
| [FTC](https://www.ftc.gov/?utm_source=chatgpt.com)                    | 科技企业监管与反垄断    |
| [SEC EDGAR](https://www.sec.gov/edgar/search/?utm_source=chatgpt.com) | 科技企业上市、财报及披露  |
| [NIST](https://www.nist.gov/?utm_source=chatgpt.com)                  | AI、安全及技术标准    |
| [NSA](https://www.nsa.gov/?utm_source=chatgpt.com)                    | 网络安全与密码技术指南   |
| [欧盟委员会](https://commission.europa.eu/?utm_source=chatgpt.com)         | AI Act、数字市场监管 |
| [OECD AI](https://oecd.ai/?utm_source=chatgpt.com)                    | 全球 AI 政策      |
| [国家网信办](https://www.cac.gov.cn/?utm_source=chatgpt.com)               | 国内 AI 与互联网监管  |
| [工信部](https://www.miit.gov.cn/?utm_source=chatgpt.com)                | 国内科技产业政策      |
| [国家数据局](https://www.nda.gov.cn/?utm_source=chatgpt.com)               | 数据基础设施及数据政策   |

# **十七、Newsletter、个人博客和深度分析**

这些来源更新频率可能不高，但是内容质量往往非常高。

| 来源                                                                                         | 重点方向           |
| ------------------------------------------------------------------------------------------ | -------------- |
| [Simon Willison](https://simonwillison.net/?utm_source=chatgpt.com)                        | LLM、Agent、工具实测 |
| [The Pragmatic Engineer](https://newsletter.pragmaticengineer.com/?utm_source=chatgpt.com) | 软件工程、开发者行业     |
| [Latent Space](https://www.latent.space/?utm_source=chatgpt.com)                           | AI Engineering |
| [Interconnects](https://www.interconnects.ai/?utm_source=chatgpt.com)                      | 大模型研究与训练       |
| [The Batch](https://www.deeplearning.ai/the-batch/?utm_source=chatgpt.com)                 | AI 技术与研究       |
| [Import AI](https://importai.substack.com/?utm_source=chatgpt.com)                         | AI 研究及政策       |
| [TLDR AI](https://tldr.tech/ai?utm_source=chatgpt.com)                                     | AI 新闻精选        |
| [TLDR](https://tldr.tech/?utm_source=chatgpt.com)                                          | 科技新闻精选         |
| [The Rundown AI](https://www.therundown.ai/?utm_source=chatgpt.com)                        | AI 产品与行业新闻     |
| [Ben's Bites](https://www.bensbites.com/?utm_source=chatgpt.com)                           | AI 产品发现        |
| [Stratechery](https://stratechery.com/?utm_source=chatgpt.com)                             | 科技商业分析         |
| [SemiAnalysis](https://semianalysis.com/?utm_source=chatgpt.com)                           | 芯片、算力及 AI 基础设施 |
| [a16z](https://a16z.com/?utm_source=chatgpt.com)                                           | 科技投资及行业趋势      |
| [Sequoia](https://www.sequoiacap.com/?utm_source=chatgpt.com)                              | 创业和技术趋势        |

# **十八、独立开发与产品发现**

这部分主要服务于你自己寻找创业项目、产品机会和竞争对手。

| 来源                                                                              | 收集内容         |
| ------------------------------------------------------------------------------- | ------------ |
| [Product Hunt](https://www.producthunt.com/?utm_source=chatgpt.com)             | 每日新产品        |
| [Indie Hackers](https://www.indiehackers.com/?utm_source=chatgpt.com)           | 独立开发者经验      |
| [Hacker News Show HN](https://news.ycombinator.com/show?utm_source=chatgpt.com) | 新产品与开发者项目    |
| [BetaList](https://betalist.com/?utm_source=chatgpt.com)                        | 早期创业项目       |
| [AlternativeTo](https://alternativeto.net/?utm_source=chatgpt.com)              | 软件替代品与新产品    |
| [There's An AI For That](https://theresanaiforthat.com/?utm_source=chatgpt.com) | 新 AI 产品      |
| [Futurepedia](https://www.futurepedia.io/?utm_source=chatgpt.com)               | AI 工具        |
| Reddit r/SaaS                                                                   | SaaS 产品与创业经验 |
| Reddit r/SideProject                                                            | 个人开发项目       |
| Reddit r/indiehackers                                                           | 独立开发         |
| App Store 排行榜                                                                   | 热门移动端产品      |
| Chrome Web Store                                                                | 浏览器扩展产品      |

# **十九、行业报告与统计数据**

不要等到媒体报道某份报告才知道它发布了，应该直接监控报告发布机构。

| 来源                                                                                      | 重点报告          |
| --------------------------------------------------------------------------------------- | ------------- |
| [JetBrains Research](https://www.jetbrains.com/lp/devecosystem/?utm_source=chatgpt.com) | 开发者生态报告       |
| [Stack Overflow Survey](https://survey.stackoverflow.co/?utm_source=chatgpt.com)        | 开发者调查         |
| [GitHub Octoverse](https://octoverse.github.com/?utm_source=chatgpt.com)                | 全球开源生态报告      |
| [Stanford AI Index](https://hai.stanford.edu/ai-index?utm_source=chatgpt.com)           | 全球 AI 发展报告    |
| [DORA](https://dora.dev/?utm_source=chatgpt.com)                                        | 软件交付与工程效率     |
| [Cloudflare Radar](https://radar.cloudflare.com/?utm_source=chatgpt.com)                | 全球互联网趋势       |
| [a16z](https://a16z.com/?utm_source=chatgpt.com)                                        | AI 应用消费趋势     |
| [Menlo Ventures](https://menlovc.com/?utm_source=chatgpt.com)                           | 企业 AI 应用报告    |
| [Similarweb](https://www.similarweb.com/blog/?utm_source=chatgpt.com)                   | 网站与 AI 产品流量趋势 |
| [Gartner](https://www.gartner.com/en/newsroom?utm_source=chatgpt.com)                   | 企业技术趋势        |
| [IDC](https://www.idc.com/?utm_source=chatgpt.com)                                      | 科技市场研究        |

# **二十、直接复用现有信息源目录**

为了尽可能全面，我还找到几份可以交给 Agent 批量研究的信息源清单。

| 信息源目录                                                                                                          | 价值                                |
| -------------------------------------------------------------------------------------------------------------- | --------------------------------- |
| [ai-source-map](https://github.com/hjxccc/ai-source-map?utm_source=chatgpt.com)                                | 165 个 AI 信源，包括官方博客、媒体、论文、评测及 X 账号 |
| [AGI Fans Sources](https://agifans.com/sources?utm_source=chatgpt.com)                                         | AI 信息源及 RSS、OPML                  |
| [GenAI Brief Sources](https://www.genaibrief.com/ai-news/sources/?utm_source=chatgpt.com)                      | 94 个 AI 新闻来源                      |
| [The Morning Dev](https://themorning.dev/sources?utm_source=chatgpt.com)                                       | 大量开发者技术订阅源                        |
| [Feedseek](https://rss.bartek.lol/?utm_source=chatgpt.com)                                                     | RSS、Atom 和 JSON 订阅源目录             |
| [RSSHub](https://docs.rsshub.app/?utm_source=chatgpt.com)                                                      | 大量现有网站采集路由                        |
| [NewsNow](https://github.com/newsnext/newsnow?utm_source=chatgpt.com)                                          | 热点聚合适配器                           |
| [OpenTrends Sources](https://opentrends.io/sources?utm_source=chatgpt.com)                                     | 信息源与采集健康状态                        |
| [awesome-ai-eng-blogs](https://github.com/alexisdufresne/aiweekly-awesome-ai-eng-blogs?utm_source=chatgpt.com) | AI 工程与开发者博客                       |

这些目录可以作为来源扩展的基础，而不需要 Agent 从零搜索每一家企业。

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+5



# **二十一、我建议的最终覆盖规模**

建议建设目标，并非已完成的采集数量

AI 公司及产品官方来源

120

AI Coding 与 Agent

80

X 重点关注账号

200

互联网公司技术博客

100

开源项目及生态

100

国内外科技媒体

60

热点聚合与技术社区

40

模型评测与学术研究

40

云计算与开发框架

80

安全、政策、行业报告及其他

80

长期信息源建设目标

# **900 个**

不要求一次接入全部来源，但也不要因为某个来源没有 RSS 就将它从候选清单中删除。

**我建议让你的本地 Agent 将上述清单作为长期的信息源建设任务，而不是一次性的开发任务。** 每完成一个来源的实际获取验证，就加入服务器的定时采集体系。

最终衡量这个系统质量的指标应该是：

- 信息源覆盖率。
- 采集成功率。
- 新闻发现延迟。
- 发布时间准确率。
- 重要新闻漏报率。
- 信息源长期稳定性。

这次提供的是候选来源地图，其中部分网址和具体入口仍需复核，尚未逐个验证采集方式。也没有修改你的仓库或服务器。

我认为这个项目真正有价值的资产，将是你长期积累的这套**全球科技信息源数据库及采集适配器库**，而不是本地那个 HTML 文件。