# 信息源验证记录

> P0 第一批（2026-12-05）的完整接入进度见 [docs/source-coverage.md](source-coverage.md)。本文保留最初 6 个来源的验证与许可核查记录。

- 日期：2026-12-05（UTC）
- 执行环境：GitHub Actions ubuntu-latest，不是 Altare
- [Source Probe #47489529657](https://github.com/itkdm/ainews/actions/runs/47489529657)
- 对应代码提交：7bd84f8

| 来源 | RSS 解析 | 条目数 | 最近原始发布时间（UTC） | 私人采集 |
| --- | --- | ---: | --- | --- |
| cloudflare-blog | 成功 | 20 | 2026-12-03T12:13:29Z | 已启用 |
| github-blog | 成功 | 10 | 2026-12-02T18:30:34Z | 已启用 |
| huggingface-blog | 成功 | 928 | 2026-12-04T15:30:06Z | 已启用 |
| mozilla-hacks | 成功 | 20 | 2026-08-24T15:32:15Z | 未启用 |
| openai-news | 成功 | 1446 | 2026-12-04T16:00:00Z | 已启用 |
| x-tech-trending | 成功 | 20 | 2026-12-05T05:57:10Z | 已启用 |

最新提交的 [CI](https://github.com/itkdm/ainews/actions/runs/47489529711) 八项测试通过，包含本地 Git 仓库端到端交付测试。该测试不代表真实 Altare SSH 或 GitHub 写入凭据已验证。

OpenAI、Hugging Face、Cloudflare、GitHub 的采集验证状态更新为 verified；Mozilla Hacks 返回有效数据，但最新条目较旧，保留 unverified 状态待复核。2026-12-05 许可核查结论：OpenAI、GitHub、Mozilla 为 unknown（未找到明确许可），Cloudflare、Hugging Face、X 为 restricted（条款明确限制）；无一来源满足公开聚合启用条件，详见下节。2026-12-05 用户决定改为私人自用后，5 个已验证来源（OpenAI、GitHub、Cloudflare、Hugging Face、X）为私人采集启用（`enabled=true`），公开许可结论不变、不公开发布；Mozilla Hacks 保持不启用。

X 热点配置依据 [Tech Twitter 公开接口文档](https://www.techtwitter.com/llms-full.txt)，使用 tweets 列表、headline、x_url、x_post_id 和 posted_at 映射。2026-12-05 首次实测成功（20 条，最新 2026-12-05T05:57:10Z），采集验证状态改为 verified；但文档明确限制批量导出，公开聚合许可为 restricted，不进行常规采集。

## 公开聚合许可核查（2026-12-05，本地）

说明：上文链接的 Actions 运行记录在 `itkdm/ainews`（同一批提交的原始仓库）；本仓库为 `bujidaoa/ainews`。以下核查在本地执行，每条结论以来源官网条款或公开文档为准，只聚合标题+链接、不转载全文；查不到明确许可的保持 `unknown`、不启用。

- **openai-news**：`--verify` 成功，1446 条，最新 2026-12-04T16:00:00Z；临时 `--once` 入库验证通过（1446 条采集，30 天保留期后留存 84 条，快照每来源上限 50 条）。许可：`unknown`。OpenAI Terms of Use（https://openai.com/policies/terms-of-use/，2026-01-01 生效）未给出公开聚合授权，且禁止“Automatically or programmatically extract data”，无 RSS 转载例外。2026-12-05 私人模式已启用（`enabled=true`），公开许可结论不变，不公开发布。
- **github-blog**：`--verify` 成功，10 条，最新 2026-12-02T18:30:34Z；临时 `--once` 入库验证通过（10 条全部入库并进入快照）。许可：`unknown`。GitHub Terms of Service（https://docs.github.com/en/site-policy/github-terms/github-terms-of-service，2026-04-27 生效）中 D.4–D.8 的许可是用户就自己上传的内容授予 GitHub 及其他用户的，官方博客内容不属于用户内容，未找到第三方公开聚合授权。2026-12-05 私人模式已启用（`enabled=true`），公开许可结论不变，不公开发布。
- **cloudflare-blog**：`--verify` 成功，20 条，最新 2026-12-03T12:13:29Z；临时 `--once` 入库验证通过（20 条采集，30 天保留期后留存 19 条）。许可：`restricted`。Cloudflare Terms of Use（https://www.cloudflare.com/website-terms/，2025-08-01 生效）§6：“Except as expressly authorized by Cloudflare you may not make use of the Materials”，未授予的权利全部保留；未找到公开聚合的明示授权。2026-12-05 私人模式已启用（`enabled=true`），公开许可结论不变，不公开发布。
- **huggingface-blog**：`--verify` 成功，928 条，最新 2026-12-04T15:30:06Z；临时 `--once` 入库验证通过（928 条采集，30 天保留期后留存 32 条）。许可：`restricted`。Hugging Face Terms of Service（https://huggingface.co/terms-of-service，2022-09-15 生效）明确禁止未经书面许可转载其专有内容：“You may not alter, reproduce, republish, license any of our proprietary materials, unless we expressly give you a written permission to do so.”2026-12-05 私人模式已启用（`enabled=true`），公开许可结论不变，不公开发布。
- **mozilla-hacks**：`--verify` 成功，20 条，但最新仍是 2026-08-24T15:32:15Z；临时 `--once` 入库验证：20 条采集成功，但全部超出 30 天保留期、入库后被清理，快照 0 条——该源恢复更新前即使启用也无内容可展示。许可：`unknown`。2026-12-05 核查：https://hacks.mozilla.org/about/ 页面无任何许可声明（此前“以 about 页为授权依据”的说法不成立）；mozilla.org 的 CC BY-SA 3.0 说明针对 mozilla.org 文集，未核实是否覆盖 hacks.mozilla.org。许可未确认且更新过旧，不启用（`enabled=false`，验证状态仍为 `unverified`）；且最新条目已超 30 天保留期，即使采了也会被清理，等于没有内容。
- **x-tech-trending**：2026-12-05 首次实测成功，`--verify` 返回 20 条真实推文，最新 2026-12-05T05:57:10Z；临时 `--once` 入库验证通过（20 条全部入库并进入快照）。采集验证状态改为 `verified`。许可：`restricted`。公开接口文档（https://www.techtwitter.com/llms-full.txt）明确写明“Not for AI training or bulk export”；定时拉取并在公开站点持续展示属于批量导出/再发布，且底层推文原文受 X 条款约束。2026-12-05 私人模式已启用（`enabled=true`），公开许可结论不变，不公开发布。

## 私人模式验收（2026-12-05）

公开聚合与 Pages 上线验收已取消（用户决定：不做前端、不上线）。剩余验收只针对私人采集：

1. 在 Altare 运行 `python3 -m scripts.probe`，复测出站访问及数据时效。
2. 在 Altare 运行 `python3 -m collector --private --once`，确认 5 个已启用来源入库，状态目录生成 `~/.ainews/feed.json`（供本地 scp 拉回），仓库 `data/feed.json` 保持为空。
3. 启动 `python3 -m collector --private --loop` 长期循环，确认后台运行与 30 天保留期清理正常。
4. 确认 `data/feed.json` 保持为空、Pages 未启用（`repos/bujidaoa/ainews/pages` 返回 404）、推送不产生 Deploy Pages 运行。
