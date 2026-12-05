# 06 — 定时调度（Scheduler）

依赖：[Sources](sources.md)、[Collector](collector.md)、[Storage](storage.md)。版本 v0.1。

单进程内调度；第一版顺序采集，避免共享容器过载。每次扫描从 Sources.listEnabled() 取得配置，以 Storage.getState 判断到期；未运行过立即到期，否则按最近尝试时间加 intervalSeconds 与上游 retryAfterAt 的较晚时间。失败不阻塞其他来源。

接口：runOnce(force=false) 完成一轮；runLoop() 周期扫描，默认 60 秒。force 只忽略普通采集间隔，不忽略上游明确限流。调用 Collector.collect(source, normal)，交 Storage.apply；然后触发独立的发布检查。专项 verify 不经过调度和存储。

私人模式（`--private`，2026-12-05）：从 Sources.listCollectable() 取来源，调用 Collector.collect(source, "private")；每轮结束写本地快照（`export(private=True)` 到状态目录 `feed.json`，供主人 scp 拉回），永不调用 Git 发布；`--private` 与 `--publish-repo` 不能同时用。

不在一次请求中无限重试。暂用下一正常间隔重试，遵守 Retry-After；后续可增加退避。每个来源不并发，同一个工作目录仅允许一个运行实例（文件锁）；进程退出锁自动释放。运行记录不输出凭据。发布检查默认每 30 分钟，独立于采集频率；失败后保留未发布数据并再次尝试。
