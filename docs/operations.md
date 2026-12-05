# 09 — 部署与运维

依赖：[总体架构](architecture.md)及前述各层。版本 v0.1。

> 方向变更（2026-12-05，用户最终分工）：架构就这么简单，分两边。线上容器（Altare）只做轻量信息收集，跑采集器定期拉取，不提供 web、不上线、不发布；用户本地由本地 Agent 通过 SSH 连容器把数据拉回，本地一个 HTML 文件展示。只跑私人模式（`--private`），数据只存容器本地 SQLite，另写一份本地快照（`~/.ainews/feed.json`）供 scp 拉回；不需要发布工作树、不需要仓库写入凭据、不推送 `data/feed.json`；GitHub Pages 工作流已删除，推送不会触发部署。公开模式与线上前端已停用（`web/` 已删除）。

实现选型：Python 3.11+ 标准库（SQLite、urllib、XML），原生静态前端。优先无第三方依赖、低资源开销；此决定不限制以后替换实现。Altare 已知不支持 systemd，故使用普通进程与 tmux/nohup，单实例文件锁。运行数据库、日志和凭据保存在 Git 工作树之外。具体安装及启动命令见 README。

## 操作清单

### A. 容器上：安装并启动定期采集

`ssh sg-sgp02` 登录容器后执行：

    apt-get update
    apt-get install -y python3 git ca-certificates
    git clone https://github.com/bujidaoa/ainews.git ~/ainews
    cd ~/ainews
    python3 -m collector --list
    python3 -m collector --verify openai-news
    python3 -m collector --private --once
    ls -l ~/.ainews/feed.json ~/.ainews/news.sqlite3
    nohup python3 -m collector --private --loop > ~/ainews.log 2>&1 &

服务器重启后进程需要手动恢复（重新执行最后一条 `nohup` 命令），平台自启动能力未验证；不要承诺永远在线。定期备份 SQLite 状态：备份使用 SQLite backup，避免直接复制运行中的数据库。

### B. 本地：拉取快照

在本地机器上执行（`sg-sgp02` 是已配好的 SSH 别名，和登录容器用的是同一个）：

    scp sg-sgp02:~/.ainews/feed.json ~/ainews-feed.json

如需连数据库一起拉回：`scp sg-sgp02:~/.ainews/news.sqlite3 ~/ainews-news.sqlite3`。

### C. 本地：生成 HTML 并打开

本地先有一份仓库代码（没有就 `git clone https://github.com/bujidaoa/ainews.git ~/ainews`，然后 `cd ~/ainews`），再执行：

    python3 -m scripts.export_html --snapshot ~/ainews-feed.json --out ~/ainews.html

打开它：macOS 用 `open ~/ainews.html`，Linux 桌面用 `xdg-open ~/ainews.html`，或直接双击文件。没有快照时可用 `--db ~/ainews-news.sqlite3` 直接读拉回的数据库。

## 验收

验收分为离线测试、真实来源测试、Altare 连通与后台私人运行、本地拉取与 HTML 查看四项。前者通过不代表后几项通过。X 接口须单独确认可持续访问；未确认的候选来源保持关闭。禁止未经授权使用账号 Cookie、购买资源或修改 SSH/代理配置。

公开许可结论不变：私人采集不等于获得公开许可。Cloudflare、Hugging Face、X 为 restricted，OpenAI、GitHub、Mozilla 为 unknown，详见各 `sources/*.json` 与[信息源验证记录](source-verification.md)。
