# 08 — 本地查看（单文件 HTML 导出）

> 已替换（2026-12-05，用户最终分工）：线上静态站已取消，`web/` 已删除，Pages 工作流已删除。本层现在是 `scripts/export_html.py`：在用户本地把拉回的快照（或数据库）转成单个自包含 HTML 文件，双击即看。

依赖：[发布契约](publisher.md)（只用其快照格式）、[存储](storage.md)。版本 v0.1。

## 用法

在本地执行（先用 scp 把容器上的 `~/.ainews/feed.json` 拉回本地，见 [运维](operations.md)）：

    python3 -m scripts.export_html --snapshot ~/ainews-feed.json --out ~/ainews.html

打开 `~/ainews.html` 即可（macOS 用 `open`，Linux 桌面用 `xdg-open`，或直接双击）。没有快照时可用 `--db ~/ainews-news.sqlite3` 直接读拉回的数据库。不带 `--snapshot`/`--db` 时，优先读 `~/.ainews/feed.json`，没有再读 `~/.ainews/news.sqlite3`。

## 输出格式

单个 HTML 文件：数据以 JSON 内嵌在 `<script type="application/json">` 里，CSS/JS 全部内联，不联网、不 fetch 外部文件，`file://` 打开就能看。只读本地数据，不采集、不发布。

页面是单列按时间倒序的信息流，按天分组（今天 / 昨天 / 更早），每条只显示标题链接、来源名和相对时间（今天显示“几小时前”、昨天显示“昨天 HH:MM”、更早显示“月日 HH:MM”）。支持来源 chips、分类筛选、标题搜索、原文链接。未提供原发布时间时标明发现时间，不冒充新闻发布时间。显示来源名称及原文链接，不搬运全文，不渲染远程 HTML。

所有外部标题用 textContent；链接仅接受 HTTP(S)，新窗口使用 noopener noreferrer。错误和空状态分别展示。

不依赖 Altare 在线，不支持登录、收藏同步、AI 评分或动态后端。
