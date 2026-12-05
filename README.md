# AINews

很小的私人资料收集服务，只服务用户个人。分两边，别的什么都不做：

- **线上容器（Altare）**：只做轻量信息收集，跑采集器定期拉取。不提供 web、不上线、不发布。
- **用户本地**：本地 Agent 通过 SSH 连容器，把采集到的数据拉回本地；本地一个 HTML 文件展示。

> 方向变更（2026-12-05，用户决定）：原计划的公开聚合站停掉。`web/` 已删除，`.github/workflows/pages.yml` 已删除，推送不会再触发 Pages 部署。采集只走私人模式：已验证来源照常采集，公开许可结论不变——私人采集不等于获得公开许可，数据绝不对外发布。

## 目前状态

私人采集模式：Sources、Collector、RSS/Atom、通用 JSON、SQLite、Scheduler 已实现并通过测试。私人模式每次采集后把快照写到状态目录（`~/.ainews/feed.json`，每来源最多 50 条、30 天保留期），只供主人用 scp 拉回本地，绝不做 Git 发布；仓库里的 `data/feed.json` 保持为空。查看用 `scripts/export_html.py` 在本地把拉回的快照转成单个自包含 HTML。

已启用的来源（私人采集，`enabled=true`）：OpenAI News、GitHub Blog、Cloudflare Blog、Hugging Face Blog、X 科技热点。它们的公开聚合许可仍是 `unknown`（OpenAI、GitHub）或 `restricted`（Cloudflare、Hugging Face、X），结论与证据见各 `sources/*.json` 和 [信息源验证记录](docs/source-verification.md)；私人自用采集不改变这些结论，数据只存本地，不对外展示。

未启用：Mozilla Hacks（采集未验证、且最新条目是 2026-08-24，已 3 个多月未更新；30 天保留期下即使采了也会被清掉，等于没有内容）。

## 操作清单（给本地 Agent，照着跑）

### A. 容器上：安装并启动定期采集

通过 `ssh sg-sgp02` 登录容器后执行：

    apt-get update
    apt-get install -y python3 git ca-certificates
    git clone https://github.com/bujidaoa/ainews.git ~/ainews
    cd ~/ainews
    python3 -m collector --list
    python3 -m collector --verify openai-news

确认单次私人采集成功、快照已生成：

    python3 -m collector --private --once
    ls -l ~/.ainews/feed.json ~/.ainews/news.sqlite3

再启动长期循环（后台运行，日志写 `~/ainews.log`）：

    nohup python3 -m collector --private --loop > ~/ainews.log 2>&1 &

容器正常重启会停止进程，需重新执行上面这条命令恢复；当前没有 systemd 或自动恢复保证。不要重复启动同一状态目录的实例。配置变更后在容器上 `git pull` 同步代码并重启采集进程。不需要另建发布工作树、不需要仓库写入凭据、不推送任何数据。

### B. 本地：把快照拉回来

在本地机器上执行（`sg-sgp02` 是已配好的 SSH 别名，和上面登录容器用的是同一个）：

    scp sg-sgp02:~/.ainews/feed.json ~/ainews-feed.json

想连数据库一起拉回本地时，再执行：

    scp sg-sgp02:~/.ainews/news.sqlite3 ~/ainews-news.sqlite3

### C. 本地：生成 HTML 并打开看

本地先有一份仓库代码（没有就克隆一份）：

    git clone https://github.com/bujidaoa/ainews.git ~/ainews
    cd ~/ainews

用拉回的快照生成单个 HTML（数据内嵌、不联网，双击就能看）：

    python3 -m scripts.export_html --snapshot ~/ainews-feed.json --out ~/ainews.html

打开它（macOS 用 `open ~/ainews.html`，Linux 桌面用 `xdg-open ~/ainews.html`，或直接双击文件）。页面是按时间倒序的信息流（今天 / 昨天 / 更早），带来源筛选和搜索。只用快照里已有的数据，不会再去联网拉取。

没有快照时也可以直接读拉回的数据库：

    python3 -m scripts.export_html --db ~/ainews-news.sqlite3 --out ~/ainews.html

## 开发与测试

需要 Python 3.11+ 与 Git，无 Python 第三方依赖。

    python3 -m unittest discover -s tests -v
    python3 -m collector --list
    python3 -m collector --verify openai-news

verify 输出只用于核实来源及时间，不写数据库。不要把任何真实 Cookie、API Key 或 Token 写入仓库。需认证时使用 acquisition.options.credentialRef，实际凭据由运行环境提供。

私人采集（只存本地 SQLite + 本地快照，绝不 Git 发布）：

    python3 -m collector --private --once
    python3 -m collector --private --loop

默认状态目录 `~/.ainews`（数据库 `news.sqlite3`、快照 `feed.json`，30 天保留期）。`--private` 与 `--publish-repo` 不能同时用。程序启动时读取配置，更新配置后需重启进程。不要把数据库、快照或验证数据提交进仓库。

公开模式（目前停用，仅保留代码）：不带 `--private` 的 `--once`/`--loop` 仍走原有发布链路，只采集 `publication=allowed` 的来源；当前没有任何来源满足该条件，所以公开模式采不到东西。

## 分层设计

- [总体架构](docs/architecture.md)
- [信息源](docs/sources.md)
- [采集器](docs/collector.md)
- [资讯契约](docs/news-item.md)
- [存储](docs/storage.md)
- [调度](docs/scheduler.md)
- [发布](docs/publisher.md)（公开模式与 Git 发布，现已停用；私人模式只写本地快照）
- [本地查看](docs/web.md)（`scripts/export_html.py` 单文件查看器）
- [信息源地图](docs/source-map.md)（长期建设目标 900 个来源）
- [接入进度](docs/source-coverage.md)（P0 第一批实测结果与下一批清单）
- [运维](docs/operations.md)

本项目不自动转载全文、不使用付费 API。Altare 实际运行仍需完成。

## 来源连通性检查

`python3 -m scripts.probe` 仅对候选 RSS/Atom 进行一次读取测试，输出状态、条目数和最新发布时间，不写库、不修改配置、不发布正文。也可以通过 Source Probe 工作流运行。X 热点候选须单独检查，默认不纳入批量探测。
