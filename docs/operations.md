# 09 — 部署与运维

依赖：[总体架构](architecture.md)及前述各层。版本 v0.1。

> 方向变更（2026-12-05，用户决定）：本项目现为私人自用新闻收集，不公开发布、不上线。只跑私人模式（`--private`），数据只存本地 SQLite；不需要发布工作树、不需要仓库写入凭据、不推送 `data/feed.json`；GitHub Pages 工作流已删除，推送不会触发部署。公开模式与前端代码保留在仓库里，但已停用。

实现选型：Python 3.11+ 标准库（SQLite、urllib、XML），原生静态前端。优先无第三方依赖、低资源开销；此决定不限制以后替换实现。Altare 已知不支持 systemd，故使用普通进程与 tmux/nohup，单实例文件锁。运行数据库、日志和凭据保存在 Git 工作树之外。具体安装及启动命令见 README。

运维流程：Agent 通过 ssh sg-sgp02 登录，安装 python3、git，克隆仓库，测试来源，执行一次私人采集（`python3 -m collector --private --once`）确认入库，再启动长期循环（`nohup python3 -m collector --private --loop > ~/ainews.log 2>&1 &`）。服务器重启后进程需要手动恢复，平台自启动能力未验证；不要承诺永远在线。定期备份 SQLite 状态。

验收分为离线测试、真实来源测试、Altare 连通与后台私人运行三项。前者通过不代表后两项通过。X 接口须单独确认可持续访问；未确认的候选来源保持关闭。禁止未经授权使用账号 Cookie、购买资源或修改 SSH/代理配置。

公开许可结论不变：私人采集不等于获得公开许可。Cloudflare、Hugging Face、X 为 restricted，OpenAI、GitHub、Mozilla 为 unknown，详见各 `sources/*.json` 与[信息源验证记录](source-verification.md)。
