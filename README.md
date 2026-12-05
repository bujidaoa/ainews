# AINews

私人自用科技新闻收集。只在本地/私人服务器上定时采集，数据只存本地 SQLite，不公开发布、不上线、不做前端。

> 方向变更（2026-12-05，用户决定）：原计划的公开聚合站停掉——不做前端、不上线。`web/` 的代码保留在仓库里，但不再开发、不部署；`.github/workflows/pages.yml` 已删除，推送不会再触发 Pages 部署。采集改走私人模式：已验证来源照常采集，公开许可结论不变——私人采集不等于获得公开许可，数据绝不对外发布。

## 目前状态

私人采集模式：Sources、Collector、RSS/Atom、通用 JSON、SQLite、Scheduler 已实现并通过测试。公开模式（Publisher、GitHub Pages 发布）的代码保留，但私人模式下永不调用；仓库里的 `data/feed.json` 保持为空。

已启用的来源（私人采集，`enabled=true`）：OpenAI News、GitHub Blog、Cloudflare Blog、Hugging Face Blog、X 科技热点。它们的公开聚合许可仍是 `unknown`（OpenAI、GitHub）或 `restricted`（Cloudflare、Hugging Face、X），结论与证据见各 `sources/*.json` 和 [信息源验证记录](docs/source-verification.md)；私人自用采集不改变这些结论，数据只存本地，不对外展示。

未启用：Mozilla Hacks（采集未验证、且最新条目是 2026-08-24，已 3 个多月未更新；30 天保留期下即使采了也会被清掉，等于没有内容）。

## 快速开始（Linux / WSL / Altare）

需要 Python 3.11+ 与 Git，无 Python 第三方依赖。

    python3 -m unittest discover -s tests -v
    python3 -m collector --list
    python3 -m collector --verify openai-news

verify 输出只用于核实来源及时间，不写数据库。不要把任何真实 Cookie、API Key 或 Token 写入仓库。需认证时使用 acquisition.options.credentialRef，实际凭据由运行环境提供。

私人采集（只存本地 SQLite，不导出、不发布）：

    python3 -m collector --private --once
    python3 -m collector --private --loop

默认状态目录 `~/.ainews`（数据库 `news.sqlite3`，30 天保留期）。`--private` 与 `--publish-repo` 不能同时用；私人模式下调度器跳过全部发布步骤，状态目录里不会产生 feed.json。程序启动时读取配置，更新配置后需重启进程。不要把数据库或验证数据提交进仓库。

公开模式（目前停用，仅保留代码）：不带 `--private` 的 `--once`/`--loop` 仍走原有发布链路，只采集 `publication=allowed` 的来源；当前没有任何来源满足该条件，所以公开模式采不到东西。

## Altare 部署（私人模式）

通过 ssh sg-sgp02 登录后执行（按实际权限安装）：

    apt-get update
    apt-get install -y python3 git ca-certificates
    git clone https://github.com/bujidaoa/ainews.git ~/ainews
    cd ~/ainews
    python3 -m collector --list
    python3 -m collector --verify openai-news

确认单次私人采集成功后再启动长期循环：

    cd ~/ainews
    python3 -m collector --private --once
    nohup python3 -m collector --private --loop > ~/ainews.log 2>&1 &

注意：容器正常重启会停止进程，需恢复启动；当前没有 systemd 或自动恢复保证。不要重复启动同一状态目录的实例。配置变更后同步代码并重启采集进程。数据库备份使用 SQLite backup，避免直接复制运行中的数据库。不需要另建发布工作树、不需要仓库写入凭据、不推送任何数据。

## 分层设计

- [总体架构](docs/architecture.md)
- [信息源](docs/sources.md)
- [采集器](docs/collector.md)
- [资讯契约](docs/news-item.md)
- [存储](docs/storage.md)
- [调度](docs/scheduler.md)
- [发布](docs/publisher.md)（公开模式，现已停用）
- [前端](docs/web.md)（代码保留，已停用、不部署）
- [运维](docs/operations.md)

本项目不自动转载全文、不使用付费 API。Altare 实际运行仍需完成。

## 来源连通性检查

`python3 -m scripts.probe` 仅对候选 RSS/Atom 进行一次读取测试，输出状态、条目数和最新发布时间，不写库、不修改配置、不发布正文。也可以通过 Source Probe 工作流运行。X 热点候选须单独检查，默认不纳入批量探测。
