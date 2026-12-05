# AINews

科技信息聚合站。Altare Sandbox 定时采集，GitHub 仓库同步公开 JSON，GitHub Actions 部署静态页面。无需额外公网服务器端口。

## 目前状态

第一版骨架：Sources、Collector、RSS/Atom、通用 JSON、SQLite、Scheduler、Publisher、静态网页及 Pages 工作流。候选来源全部禁用，需真实验证与授权确认后启用；X 热点候选已按 Tech Twitter 公开接口文档配置通用 JSON 映射，尚未验证实际可用性和公开再发布许可。

## 快速开始（Linux / WSL / Altare）

需要 Python 3.11+ 与 Git，无 Python 第三方依赖。

    python3 -m unittest discover -s tests -v
    python3 -m collector --list
    python3 -m collector --verify openai-news

verify 输出只用于核实来源及时间，不写数据库。确认来源的许可和更新时效后，修改对应 sources/ JSON 中的 verification、publication 和 enabled，再提交配置。不要把任何真实 Cookie、API Key 或 Token 写入仓库。需认证时使用 acquisition.options.credentialRef，实际凭据由运行环境提供。

    python3 -m collector --once
    python3 -m collector --loop

默认状态目录 ~/.ainews，公开快照为 ~/.ainews/feed.json（仅存在已启用来源时生成）。采集失败保留历史；仅按保留期清理。程序启动时读取配置，更新配置后需重启进程。

## 本地查看网站

    python3 -m scripts.build
    python3 -m http.server 8080 --directory dist

访问 http://localhost:8080 。构建读取仓库 data/feed.json，初始为空。要查看本地采集数据，先检查授权和结果，再显式复制快照到本地 data/feed.json（不要提交未经许可的内容）并重新构建。

## Altare 部署

通过 ssh sg-sgp02 登录后执行（按实际权限安装）：

    apt-get update
    apt-get install -y python3 git ca-certificates
    git clone https://github.com/bujidaoa/ainews.git ~/ainews
    cd ~/ainews
    python3 -m collector --list
    python3 -m collector --verify openai-news

发布需另建干净的 Git 工作树，例如独立 clone ~/ainews-publish，并配置专用仓库写入 Deploy Key、核实 GitHub 主机指纹及出站连通性、设置 git user.name 与 user.email。两个 clone 的 sources 配置必须一致。不要把本地 SSH 私钥上传到 GitHub。

    cd ~/ainews
    python3 -m collector --once --publish-repo ~/ainews-publish

确认单次成功后再启动：

    nohup python3 -m collector --loop --publish-repo ~/ainews-publish > ~/ainews.log 2>&1 &

注意：容器正常重启会停止进程，需恢复启动；当前没有 systemd 或自动恢复保证。不要重复启动同一状态目录的实例。配置变更后同步代码和发布仓库，并重启采集进程。发布冲突需人工处理，禁止强推。数据库备份使用 SQLite backup，避免直接复制运行中的数据库。

## GitHub Pages

在仓库 Settings → Pages → Build and deployment → Source 选择 GitHub Actions。随后运行 Deploy Pages 工作流。预期地址 https://bujidaoa.github.io/ainews/ ，以真实部署结果为准。

## 分层设计

- [总体架构](docs/architecture.md)
- [信息源](docs/sources.md)
- [采集器](docs/collector.md)
- [资讯契约](docs/news-item.md)
- [存储](docs/storage.md)
- [调度](docs/scheduler.md)
- [发布](docs/publisher.md)
- [前端](docs/web.md)
- [运维](docs/operations.md)

本项目不自动转载全文、不自动开启未验证来源，不使用付费 API。数据源接入测试、X 热点实际接入、Altare 实际运行及 Pages 上线验收仍需完成。

## 来源连通性检查

`python3 -m scripts.probe` 仅对候选 RSS/Atom 进行一次读取测试，输出状态、条目数和最新发布时间，不写库、不修改配置、不发布正文。也可以通过 Source Probe 工作流运行。X 热点候选须单独检查，默认不纳入批量探测。
