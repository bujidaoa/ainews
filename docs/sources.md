# AINews 信息源配置规范（Sources）

- 版本：v0.1
- 日期：2026-12-05
- 阶段：02 — 信息源层
- 上级设计：[总体架构](./architecture.md)
- 状态：设计基线；尚未实现

## 1. 目标与边界

Sources 是信息源注册与配置模块。它回答三个问题：有哪些来源、如何获取、是否允许进入常规采集。

本层不发起网络请求，不解析新闻，不负责实际定时任务、不保存采集结果，也不感知 GitHub Pages 或前端实现。来源调研可以独立进行，调研结果按本规范登记。

核心原则：已有适配器能够处理的新来源，只需要新增配置文件；遇到新的获取方式时，才需要扩展 Collector 的适配器。

## 2. 配置组织

采用 JSON，每个独立采集入口对应一个配置文件，按稳定 ID 命名。配置作为版本化文件纳入 Git。

```text
sources/
├── openai-news.json
├── github-blog.json
└── x-tech-trending.json
```

目录与文件名仅示意，不代表已经接入或验证这些来源。文件内容是唯一的来源配置事实，暂不维护需要手动同步的总清单，也不引入数据库或管理后台。

信息源的粒度是可独立配置和调度的入口，不是公司。例如同一家公司有 News、Engineering 两个入口，应分别注册；使用同一种 RSS 获取方式的多个入口可以复用同一个适配器。

## 3. 配置契约 v1

下面的字段是与相邻模块共享的逻辑契约；JSON 是配置文件格式，不限制后续实现语言。

| 字段 | 类型 | 必填 | 含义 |
| --- | --- | --- | --- |
| id | string | 是 | 稳定且全局唯一的来源 ID，仅小写字母、数字和连字符 |
| name | string | 是 | 来源显示名称 |
| category | string | 是 | 来源分类，例如 official、social、community；开放枚举 |
| homepage | string | 是 | 用户可访问的来源页面，HTTP(S) URL |
| enabled | boolean | 是 | 是否允许常规采集 |
| intervalSeconds | integer | 是 | 建议采集间隔，单位秒，正整数 |
| acquisition | object | 是 | 获取方式配置，见下文 |
| verification | object | 是 | 来源验证记录 |
| publication | object | 是 | 对外聚合许可记录 |

### 3.1 acquisition：获取方式

| 字段 | 类型 | 必填 | 含义 |
| --- | --- | --- | --- |
| adapter | string | 是 | Collector 的适配器标识，如 rss、json-api、专用适配器 |
| endpoint | string | 是 | 实际获取入口，HTTP(S) URL |
| options | object | 否 | 适配器专用非敏感参数；默认空对象 |

adapter 负责选择处理方式，category 负责描述来源类型，二者没有绑定关系。不同来源可以共享 adapter；同一个类别也可采用不同 adapter。

options 是扩展点，Sources 不解释其业务含义。具体允许的参数及验证规则由后续 Collector 层定义，不在本层提前规定。未实现的适配器不得进入实际采集。

若来源需要认证，仓库只能记录非敏感的凭据引用（具体引用约定由 Collector 层定义），不能保存 Cookie、API Key、Token、密码或含密钥的 URL。

### 3.2 verification：来源验证

| 字段 | 类型 | 必填 | 含义 |
| --- | --- | --- | --- |
| status | string | 是 | unverified（待验证）、verified（已验证）、failed（验证失败） |
| checkedAt | string 或 null | 是 | 最近一次人工或专项验证时间，ISO 8601；未验证为 null |
| note | string | 否 | 简短验证依据或失败说明，不保存敏感信息 |

verified 必须基于实际获取到有效数据并检查内容及更新时效，而非仅 HTTP 200。该记录表示接入验证结论，不表示来源永远可用；日常采集成功/失败属于运行状态，由其他模块负责，不回写配置。

### 3.3 publication：公开聚合许可

| 字段 | 类型 | 必填 | 含义 |
| --- | --- | --- | --- |
| status | string | 是 | unknown（待确认）、allowed（已确认允许按说明聚合）、restricted（不允许或暂不满足公开条件） |
| evidence | string 或 null | 是 | 条款 URL 或可核查的授权依据；待确认为 null |
| note | string | 否 | 授权范围、展示字段限制、署名及频率等约束 |

allowed 仅代表在记录的具体授权范围内可以公开聚合，并非授权转载全文。公开接口可访问、开源适配器存在与数据再发布许可是不同的事情。

### 3.4 示例

以下只是配置格式示例，不是已验证信息源清单；地址及采集间隔均为示意。

```json
{
  "id": "openai-news",
  "name": "OpenAI News",
  "category": "official",
  "homepage": "https://openai.com/news/",
  "enabled": false,
  "intervalSeconds": 1800,
  "acquisition": {
    "adapter": "rss",
    "endpoint": "https://openai.com/news/rss.xml",
    "options": {}
  },
  "verification": {
    "status": "unverified",
    "checkedAt": null
  },
  "publication": {
    "status": "unknown",
    "evidence": null
  }
}
```

## 4. 与相邻层的接口

```mermaid
flowchart LR
    F["sources/*.json"] --> S["Sources：加载与验证"]
    S -->|"来源配置快照"| T["Scheduler"]
    S -->|"来源获取配置"| C["Collector"]
```

Sources 提供只读逻辑接口（伪代码，非语言或框架选型）：

```text
list() -> SourceConfig[]
get(id) -> SourceConfig | NotFound
listEnabled() -> SourceConfig[]
```

- list：返回通过结构验证的全部来源，包括未启用的候选来源。
- get：按唯一 ID 获取通过结构验证的来源配置。
- listEnabled：返回可进入常规采集的来源，即 enabled 为 true、verification.status 为 verified、publication.status 为 allowed 的配置。
- listCollectable：返回可进入私人采集的来源，即 enabled 为 true、verification.status 为 verified，不看 publication.status。私人采集只把数据存本地 SQLite，永不发布；`publication` 的真实结论（unknown/restricted）保持原样，私人采集不等于获得公开许可。

> 私人采集模式（2026-12-05，用户决定）：本项目现为私人自用新闻收集。启用一个来源进入私人采集，只要求采集本身已验证（verification=verified），不要求公开许可；公开模式仍要求 publication=allowed，且当前没有任何来源满足该条件。
- Scheduler 只依赖来源 ID、启用资格及 intervalSeconds 等公共字段，不关心 RSS、JSON 或其他解析细节。
- Collector 接收对应的来源配置，通过 acquisition.adapter 和 acquisition.endpoint 确定获取方式；适配器支持性及专用 options 校验由 Collector 负责。
- Sources 不依赖 Scheduler 或 Collector 的实现；不需要跨进程通信。配置快照对调用方只读。

公开许可及具体限制随来源配置提供，不在本阶段设计发布数据格式或 Publisher 的实现。当前采取保守接入策略：待验证或许可未确认的来源仅登记为候选，不能进入面向公开站点的常规采集。专项验证不属于常规调度。

## 5. 加载与校验规则

- JSON 必须可解析，必填字段及类型正确；id 全局唯一且文件名与 id 一致。
- homepage 和 endpoint 必须为 HTTP(S) URL；名称、类别、适配器标识不能为空；intervalSeconds 必须为正整数。
- verification.status 和 publication.status 必须取规定值；verified 需有有效 checkedAt，allowed 需有非空 evidence。
- 单个文件无效时，应排除该文件并报告文件路径和原因；其余合法来源仍然可用。重复 ID 的冲突配置全部排除，不允许静默覆盖。
- 未知 category 不应阻止加载。适配器 options 保持原样传递，其语义不由 Sources 验证。
- 未经结构校验或不符合常规采集资格的配置不得出现在 listEnabled 结果中。
- 配置目录无法读取等整体加载错误须明确返回错误，不得伪装成空来源列表。

## 6. 水平扩展流程

1. 找到新来源，确定实际获取入口、候选适配器和许可条件。
2. 新建独立 JSON 配置，默认 enabled=false。
3. 专项验证获取能力和更新时效，确认公开聚合许可及限制。
4. 记录验证依据；确认已有适配器支持并满足接入条件后，将 enabled 改为 true。
5. 提交配置，待后台加载新配置后纳入常规采集。进入私人采集只需验证通过（不要求公开许可）；进入公开采集仍要求 publication=allowed。

停用来源时优先设置 enabled=false，保留原 ID；入口变更时更新原配置，避免破坏其他层对该来源的引用。历史资讯如何处理由数据层另行设计。

## 7. 验收条件

- 可通过新增一个合法 JSON 文件注册复用已有适配器的来源，无须改动其他模块代码。
- 相邻模块通过稳定 ID 和只读接口取得来源配置，不自行读取和解析配置文件。
- 未启用、未验证或公开许可未确认的来源不会进入常规采集列表。
- 错误配置与重复 ID 能被明确定位，且不阻断其他合法来源。
- 公开配置不含凭据；获取方式与来源类别独立。

## 8. 本阶段不设计的内容

实际信息源清单及逐个测试结果、适配器实现与签名、认证实现、资讯对象格式、采集结果存储、调度算法和默认频率、发布数据布局、前端展示、配置热更新策略等，均不属于本层。

下一阶段：[Collector 采集模块与适配器接口]（待设计）。该层直接使用本规范中的 SourceConfig，不重新发明一套来源配置。
