# 04 — 统一资讯契约（NewsItem）

依赖：[Sources](sources.md)、[Collector](collector.md)。版本 v0.1。

本层只定义各适配器的统一输出，不依赖数据库或前端。

| 字段 | 类型 | 语义 |
|---|---|---|
| id | string | sha256(sourceId + LF + externalId)，小写十六进制 |
| sourceId | string | 来源稳定 ID，必须与 SourceConfig.id 相同 |
| externalId | string | 上游稳定条目标识；缺失时使用规范化 url |
| title | string | 非空纯文本，保留原语言 |
| url | string | 可访问原文 HTTP(S) 地址 |
| publishedAt | UTC ISO 8601 或 null | 原始发布时间；不明则 null |
| observedAt | UTC ISO 8601 | 本次采集观察时间 |

规范化 URL：解析绝对 HTTP(S) URL，去除片段、主机名小写、默认端口去除；保留查询参数及路径语义，不随意删参数。标识按来源去重，不进行跨来源事件聚类。外部 ID 使用上游稳定标识，不使用标题、排名或采集时间。若上游无稳定 ID，URL 变化可能产生新条目，此为已知限制。

资讯只存标题、来源、链接和必要时间，不存全文、图片、HTML、凭据或原始响应。已知发布时间不得被采集时间替代。标题作为纯文本展示。Collector 验证字段；单条不合法可警告并排除，全部无效且原响应非空则失败。

Storage 按 id 合并；同一 ID 更新标题和链接，缺失发布时间不覆盖已知值。公开数据可不包含 externalId 和 observedAt。具体存储机制由下一层定义。
