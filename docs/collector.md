# AINews 采集模块与适配器接口（Collector）

- 版本：v0.1
- 日期：2026-12-05
- 阶段：03 — 采集层
- 依赖设计：[总体架构](./architecture.md)、[信息源配置规范](./sources.md)
- 状态：设计基线；尚未实现

## 1. 职责与边界

Collector 负责完成一次指定信息源的采集：接收 SourceConfig，选择对应适配器，获取外部内容，将其转换为统一资讯对象，并返回明确的采集结果。

Collector 不决定何时采集、采集哪些来源，不执行跨来源任务调度，不直接读写数据库、不执行 Git Push、不生成网站页面，也不读取 sources/ 目录。它不回写信息源配置中的 verification 或 publication。

第一版作为模块化单体中的内部模块运行。各接口均为逻辑契约，不限定实现语言、HTTP 框架或存储技术。

## 2. 内部结构

```mermaid
flowchart LR
    S["Scheduler"] -->|"SourceConfig"| C["Collector"]
    V["专项验证调用方"] -->|"SourceConfig / verify"| C
    C --> R["Adapter Registry"]
    R --> A["RSS / Atom Adapter"]
    R --> B["JSON API Adapter"]
    R --> D["专用网页或平台 Adapter"]
    A --> E["外部信息源"]
    B --> E
    D --> E
    C -->|"CollectionResult"| S
    C -->|"验证结果，不进入发布链路"| V
    S -->|"采集结果交接，待调度与存储层定义"| T["Storage"]
```

图中 Scheduler 负责接收调用结果并交接后续模块，不代表已经确定存储调用签名或调度实现。依赖方向为调用方 → Collector → Adapter → 外部信息源；Collector 不反向依赖 Scheduler、Storage 或 Publisher。

| 组件 | 职责 |
| --- | --- |
| Collector | 校验调用资格、选择适配器、执行一次采集、检查输出并封装结果 |
| Adapter Registry | 按 adapter 标识注册及查找适配器 |
| Adapter | 理解特定来源协议或返回结构，获取数据并映射为统一资讯对象 |
| 公共请求能力 | 供适配器复用 HTTP 请求、超时及凭据解析等基础能力，不承担来源解析逻辑 |

第一版不需要动态插件加载、独立适配器服务或复杂插件生命周期。注册表是应用内部的显式映射。

## 3. 与 Sources 的契约

直接复用 sources.md 中的 SourceConfig，不建立第二套来源描述。

Collector 主要读取：

| 字段 | 用途 |
| --- | --- |
| id | 标识本次采集的来源 |
| enabled、verification.status、publication.status | 判断常规采集资格 |
| acquisition.adapter | 查找适配器 |
| acquisition.endpoint | 确定获取入口 |
| acquisition.options | 传递适配器专用参数 |
| name、homepage、category | 必要的来源上下文 |

intervalSeconds 是 Scheduler 的配置，Collector 不使用它启动定时任务。publication 中记录的公开限制依然有效；采集成功不等于获得公开发布许可。

Sources 负责公共字段的结构校验，Collector 负责适配器是否存在及其专用配置是否合法。两个模块均不应自行修改 SourceConfig。

## 4. Collector 对外接口

```text
collect(source: SourceConfig, mode = normal) -> async CollectionResult
supports(adapterId: string) -> boolean
```

- collect：执行一次指定来源的异步采集。每次调用对应一个来源，不包含跨来源批量调度、失败重试循环或数据落库。
- supports：判断指定适配器是否已注册，不表示该来源可访问或参数合法。
- normal：常规采集模式，仅接受 enabled=true、verification.status=verified、publication.status=allowed 的来源。
- private：私人采集模式，仅接受 enabled=true、verification.status=verified 的来源，不看 publication.status。结果可入库（Storage 接受 normal 与 private 模式的结果）；调度器在私人模式下只写本地快照（`export(private=True)`，供主人 scp 拉回），永不做 Git 发布；私人采集不等于获得公开许可。
- verify：专项验证模式，允许未启用或未验证的候选来源进行独立测试，但不得绕过外部访问权限或服务条款；仅用于人工或验证工具检查，不接入正常存储与发布链路，也不自动修改来源配置。

调用方使用 Sources 提供的只读配置快照。Collector 仍需检查常规采集资格，避免错误调用绕开 Sources.listEnabled() 的约束。

verify 模式的成功结果仅表示本次获取与解析成功。内容时效、可持续访问和公开许可仍需独立确认，不能据此自动标记 verified 或 allowed。private 模式的成功结果同样只表示本次获取与解析成功，不改变来源的 publication 结论。

## 5. Adapter 接口

```text
Adapter:
    id: string
    validateOptions(source: SourceConfig) -> ValidationResult
    fetch(source: SourceConfig, context: FetchContext) -> async AdapterOutput

AdapterOutput:
    items: NewsItem[]
    warnings?: string[]
```

NewsItem 是下一阶段将定义的统一资讯类型；此处仅建立类型引用和列表边界，不提前规定标题、链接、时间、热度等业务字段。

适配器负责将 RSS、Atom、JSON 或 HTML 等外部格式映射为 NewsItem，而不是将原始响应直接交给 Scheduler。NewsItem 的具体字段及逐条校验规则由下一层数据契约统一确定，所有适配器必须遵循该契约。

适配器返回的是本次观察到的资讯集合，不承诺覆盖来源全部历史内容。对于分页、榜单或更新窗口，适配器只负责在自身允许的获取范围内完成一次采集；不要求第一版实现全历史回溯或游标持久化。

Adapter Registry 使用稳定的 adapter ID 查找实现（2026-12-05 第三批后已注册的适配器）：

| 适配器标识 | 适用范围 |
| --- | --- |
| rss | RSS 与 Atom 订阅源；options.excludeTitlePattern 可按标题正则排除条目（如自动化发布的 release-publish/<hash>） |
| json-api | 具备共同响应映射能力的 JSON 接口；options.dateFormat（strptime）+ dateTimezone（固定偏移，如 +08:00）可解析非 ISO 的发布时间字符串；options.method="POST" + options.body（dict 发 JSON）支持公开 POST 列表接口（如腾讯混元博客、华为新闻中心） |
| x-watch | X 指定账号监控（免费路径三级 fallback：FxTwitter 时间线 → 公开主页解析 → Syndication 时间线；只取原创，回复/转发/置顶不发出；每账号已见 ID 存 `<state-dir>/x-seen/`，首次只取 24h 内帖子） |
| html-list | HTML 列表页解析，options.profile 选站内解析器：github-trending、uber-engineering、terminal-bench、artificial-analysis、semafor、pingwest、lmsys、andonlabs、kimi、sensetime、siliconflow-news、siliconflow-notes、huaweicloud、stepfun（两步抓取 SPA bundle）；解析不到任何条目报 PARSE_ERROR，不静默为空 |
| html-embedded-json | HTML 内嵌 `<script id="...">` JSON（options.scriptId / flattenField / mapping / titleTemplate / urlTemplate），如 SWE-bench leaderboard-data |
| npm-package | 跟踪单个 npm 包的 dist-tags.latest（options.package）；prerelease 的 latest 跳过；缩略（corgi）文档无时间时 publishedAt 为空 |
| cls-telegraph | 财联社电报签名接口（options.name，默认 telegraph）；签名算法：参数排序→SHA1→MD5 |
| livebench | LiveBench 发布快照：首页取 JS bundle，从中提取 v1/v2 发布列表，每发布一条快照项 |

通用请求支持 options.userAgent（覆盖默认 UA）与 options.accept（覆盖默认 Accept，如 npm 缩略文档）；响应上限 8 MB。

通用 JSON 适配器只用于能够通过其已支持参数解释的响应。不能兼容的接口使用独立适配器，不把所有平台的特殊逻辑堆进 Collector。

### 5.1 FetchContext

公共请求上下文提供本次请求期限、取消信号（若运行环境支持）、共享 HTTP 客户端及凭据解析能力。它不包含数据库连接、发布模块或 Scheduler 的内部对象。

第一版采用有界的网络请求和响应读取，防止单个来源无限挂起或耗尽容器资源。具体超时、最大响应体积等默认值在实现阶段确定；来源专用参数由对应适配器校验。

如需认证，约定 acquisition.options.credentialRef 为可选的非敏感凭据引用，例如 AINEWS_GITHUB_TOKEN；运行环境提供实际值。适配器决定如何使用凭据，不能把真实值、认证请求头或包含密钥的 URL 放入返回结果、公开配置或日志。未配置必需凭据时返回配置错误。

## 6. 采集结果契约

Collector 统一封装结果。以下为逻辑类型，不是最终语言定义：

```text
CollectionResult =
    Success | Failure

Success:
    sourceId: string
    mode: normal | verify
    status: success
    startedAt: ISO8601
    finishedAt: ISO8601
    items: NewsItem[]
    warnings?: string[]

Failure:
    sourceId: string
    mode: normal | verify
    status: failure
    startedAt: ISO8601
    finishedAt: ISO8601
    error:
        code: ErrorCode
        message: string
        retryable: boolean
        retryAfterSeconds?: integer
```

sourceId 必须来自传入配置，而非未经校验的上游响应。startedAt 和 finishedAt 是本次采集运行时间，使用 UTC ISO 8601 表示，不等同于资讯原始发布时间。

结果语义：

- success：请求、解析与必要的数据校验成功，返回本次观察到的资讯。
- 成功的空列表只表示本次没有可返回的资讯，不表示来源的历史数据应被删除。
- failure：本次无法获得可信的采集结果，不携带 items；不能以空数组伪装成功。
- 对确定属于有效响应但存在少量无效条目的情况，可返回有效条目并附 warnings；如果结构异常、必需分页中断或无法判断结果可信度，则返回 failure。
- HTTP 304（若后续使用条件请求）可表示无更新；本阶段不设计条件请求缓存协议，不能将其作为删除数据的依据。
- 所有结果均为单次观察，不具备全量替换、删除或公开发布授权语义。

调用方必须依据 status 判断成功或失败，不能仅检查 items 长度。verify 结果不得被当作正常采集结果入库或公开发布。

### 6.1 错误契约

| code | 含义 | retryable 默认语义 |
| --- | --- | --- |
| SOURCE_NOT_ELIGIBLE | 来源不具备常规采集资格 | false |
| ADAPTER_NOT_FOUND | 适配器未注册 | false |
| INVALID_CONFIG | 参数不合法或必需凭据缺失 | false |
| NETWORK_ERROR | 网络连接或 DNS 等错误 | 通常 true |
| TIMEOUT | 本次采集超时 | true |
| RATE_LIMITED | 上游限流 | true |
| HTTP_ERROR | HTTP 请求失败 | 按状态码判断，不能统一重试 |
| PARSE_ERROR | 响应结构无法解释 | false |
| INVALID_DATA | 无法获得符合契约的可信数据 | false |
| CANCELLED | 调用方取消 | false |
| INTERNAL_ERROR | 未预期的内部异常 | false，待排查 |

适配器的异常统一转换为失败结果，不向调用方暴露平台特有异常类型或敏感响应内容。错误 message 面向诊断并经过脱敏。

retryable 只是本次错误是否适合自动重试的建议，不要求 Collector 执行重试。若上游提供有效 Retry-After，可将其转换为 retryAfterSeconds，供后续 Scheduler 决策。重试时间、次数及退避算法由调度层设计。

## 7. 一次采集的执行流程

1. 接收调用方传入的 SourceConfig 及采集模式，记录开始时间。
2. 检查模式及来源资格。
3. 根据 acquisition.adapter 查询注册表；找不到实现则返回明确错误。
4. 调用适配器的配置校验，并准备受限的请求上下文。
5. 执行适配器，获取、解析并标准化外部数据。
6. 按统一资讯契约检查结果，保证来源归属正确。
7. 返回 success 或 failure，并记录结束时间。

Collector 不自行启动下一次采集、不保存历史状态、不推断上一次采集是否成功。日志通过统一运行记录能力输出，不以日志文件作为层间通信媒介。

## 8. 水平扩展

新增已有协议的来源：仅新增 Sources 配置并完成验证，无须修改 Collector。

新增特殊获取方式：实现满足 Adapter 契约的适配器，注册稳定 ID，在对应来源配置中引用该 ID。不得修改 Scheduler、Storage、Publisher 或前端的核心处理逻辑来接入单一来源。

适配器可独立使用固定响应样本测试解析与映射；实际网络可用性、权限和更新时效通过专项验证确认。

## 9. 验收条件

- 两个采用同一 RSS 适配器的来源能使用不同 SourceConfig 独立执行。
- 新增专用适配器只需要实现、注册以及来源配置引用，不改变 Collector 的通用调用契约。
- 未知适配器、非法参数、缺失凭据、超时、限流和解析错误返回可区分的失败结果。
- 真实空响应与请求或解析失败可明确区分，不触发隐式历史删除。
- 候选来源可通过 verify 模式测试，但不能进入常规采集和公开发布流程。
- 任一来源失败不应导致 Collector 通用调用接口失效；跨来源继续执行由 Scheduler 保证。
- Collector 不直接操作数据库、GitHub 或前端，不泄露凭据。

## 10. 本阶段不设计的内容

统一资讯对象的具体字段、资讯唯一标识与去重算法、历史数据存储、增量更新和游标持久化、调度并发与重试策略、GitHub 发布和前端展示，均由后续各层定义。

下一阶段：统一资讯数据结构（NewsItem）。该层将补全本文件中引用的 NewsItem 契约，并作为 Collector、Storage 与后续发布模块的共同数据基础。
