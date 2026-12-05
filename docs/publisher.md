# 07 — 数据发布与 GitHub 同步（Publisher）

> 已停用（2026-12-05，用户决定）：本项目现为私人自用新闻收集，不公开发布。私人模式（`--private`）下调度器只调用本地导出 `export(private=True)`，把快照写到状态目录（`~/.ainews/feed.json`）供主人 scp 拉回，永不调用 Git 发布 `sync`；仓库里的 `data/feed.json` 保持为空。以下内容仅记录公开模式的代码设计，现已停用；Pages 工作流已删除。

依赖：[Storage](storage.md)、[Sources](sources.md)、[总体架构](architecture.md)。版本 v0.1。

Publisher 只读取已获准公开的来源和标准化数据，不采集、不改资讯。第一版生成单个 data/feed.json（schemaVersion=1，sources[]，items[]，generatedAt）。sources 仅含 id、name、category、homepage；items 仅含 id、sourceId、title、url、publishedAt、observedAt（公开字段取本地首次观察时间，以避免重复采集导致无意义发布）。按稳定顺序输出，内容未变化时不更新 generatedAt；仅来源明确停用或许可变化才主动排除该来源，配置加载异常时暂停发布以保护旧数据。

GitHub 仓库中的 data/feed.json 为交付契约。Altare 运行目录独立于 Git 工作树，发布使用专用干净工作树。先 fetch/fast-forward，同步最新代码和配置；生成文件采用原子替换，只暂存 data/feed.json；提交后普通 push，不 force。若配置版本已变化则等待重新加载，不能用旧许可发布。失败时保留数据库及待发布提交；冲突人工处理，禁止自动覆盖远端代码。写权限限定目标仓库，凭据不入库。

GitHub Actions 基于 main 的 data/、web/ 及工作流变更执行检查、复制静态产物并通过官方 Pages action 部署。同一并发组部署，失败不主动清空旧站。Pages 源需在仓库 Settings → Pages 选择 GitHub Actions。Altare 与 Pages 无 HTTP API 连接。（2026-12-05：Pages 工作流已删除，本段描述的部署路径已停用。）

第一版允许本地仅导出、显式开启 Git 发布；没有可发布来源时不覆盖已有非空公开数据，避免初次错误配置导致空站。
