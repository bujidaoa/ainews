# 05 — 存储与更新（Storage）

依赖：[Collector](collector.md)、[NewsItem](news-item.md)。版本 v0.1。

第一版采用 SQLite 单文件，放于运行目录（不进入 Git）。Storage 不请求网络，不调度，不发布。使用事务保证一个来源的结果和运行状态一起提交。

逻辑接口：
- apply(result)：只接受 normal CollectionResult。成功按 id upsert；失败仅更新运行状态。
- getState(sourceId)：最近尝试、最近成功、连续失败、下次允许时间（若有）。
- readItems(sourceId, limit)：返回按 publishedAt 或 observedAt 倒序的有限结果。
- prune(cutoff)：清理保留期之前的资讯；不根据本次榜单缺失删除历史。

存储字段沿用 NewsItem；状态额外记录 lastAttemptAt、lastSuccessAt、failureCount、retryAfterAt。首次发现时间可由 Storage 自行维护。重复采集不会增加行数；成功空列表保留旧数据，失败也保留旧数据。缺失发布时间保留旧值。验证模式永不入库。

保留期暂定 30 天（按原发布时间，缺失时按首次观察时间），公开每来源最多 50 条；均可在运行配置调整。SQLite 文件及 WAL 属于本地状态，备份应使用 SQLite 一致性备份接口。磁盘故障明确失败，不将空数据库误认为成功采集。发布层只读存储接口。
