# 南沙产业 Wiki

> 面向南沙“8+2+3”现代化产业体系的 Obsidian 知识库、产业知识图谱与 Codex 辅助编译工作台。

这个项目不是传统网站，也不是重后台系统，而是一个以 Markdown Vault 为核心的轻量产业知识操作台：用 Obsidian 承载知识浏览、双链和图谱展示，用 Codex 辅助资料编译、结构化补全、日报生成和持续维护，用 Python 脚本完成可验证的入库、搜索、记忆索引和报告输出。

适合用于比赛演示、政府产业监测原型、招商研判资料库、产业研究沉淀，以及把公开资料快速转成可追溯知识资产的内部工作流。

---

## 一句话定位

南沙产业 Wiki 将南沙官方“8+2+3”产业体系编译为可浏览、可检索、可增量更新、可生成日报的知识图谱：

```mermaid
flowchart LR
    A["公开产业信息"] --> B["Codex 辅助结构化编译"]
    B --> C["Obsidian Markdown Wiki"]
    B --> D["产业知识图谱"]
    E["新增产业动态 JSON"] --> F["事件入库脚本"]
    F --> C
    F --> D
    C --> G["每日产业动态日报"]
    D --> G
```

核心价值是把“散落的产业资料”变成“可运营的产业认知资产”。

---

## 快速开始

### 1. 打开 Wiki

1. 安装并打开 [Obsidian](https://obsidian.md/)。
2. 选择 `Open folder as vault`。
3. 打开本目录：

```powershell
D:\Trae_rela_pro\NanSha_wiki
```

4. 从入口页开始阅读：

```text
00_总览/南沙8+2+3现代化产业体系.md
```

5. 在 Obsidian 中打开 Graph View，可以看到产业、企业、园区、政策、技术、事件之间的双链关系。

### 2. 运行脚本

在项目根目录执行：

```powershell
cd "D:\Trae_rela_pro\NanSha_wiki"
python .\scripts\validate_phase1.py
python .\scripts\build_memory_index.py
python .\scripts\search_wiki.py 智能网联
```

如果要演示事件入库和日报生成：

```powershell
python .\scripts\ingest_event.py --dry-run .\scripts\sample_events.json
python .\scripts\generate_daily_report.py --date 2026-05-17 --dry-run
```

确认无误后去掉 `--dry-run`：

```powershell
python .\scripts\ingest_event.py .\scripts\sample_events.json
python .\scripts\generate_daily_report.py --date 2026-05-17
```

### 3. 搜索知识库

```powershell
python .\scripts\search_wiki.py 智能网联
python .\scripts\search_wiki.py 庆盛
python .\scripts\search_wiki.py 供应链金融
```

搜索脚本会综合标题、路径、标签、摘要、双链、页面权重和入链数量，优先返回更像“主节点”的页面。

---

## 目录结构

```text
NanSha_wiki/
  .obsidian/                 Obsidian Vault 配置
  00_总览/                   总入口、使用说明、图谱导航
  01_产业体系/               8+2+3 产业主节点
  02_企业/                   重点企业节点
  03_政策/                   政策节点
  04_园区与平台/             园区、平台、载体节点
  05_技术/                   关键技术节点
  06_事件动态/               产业动态事件节点
  07_报告/                   自动生成或人工维护的报告
  08_来源/                   来源清单、来源分级、核验规则
  09_记忆/                   Codex/脚本维护的索引、日志、交接记录
  scripts/                   自动化脚本
  spec/                      项目规格说明
  templates/                 各类页面模板
```

---

## 功能模块

### 1. 总览模块：`00_总览`

核心入口是 `00_总览/南沙8+2+3现代化产业体系.md`。

它承担三件事：

- 把南沙“8个战略性新兴产业、2个现代服务业、3个未来产业”集中展示。
- 提供产业、企业、园区、政策、技术、来源等导航入口。
- 作为 Obsidian Graph View 的中心节点，方便演示整体知识图谱。

推荐演示路径：

```text
南沙8+2+3现代化产业体系
 -> 智能网联与新能源汽车
 -> 小马智行 / 文远知行 / 广汽丰田
 -> 自动驾驶 / 车路协同
 -> 智能网联汽车示范政策
```

### 2. 产业体系模块：`01_产业体系`

产业体系模块是整个知识库的主干，已经按官方口径拆成三类：

- `8个战略性新兴产业`
- `2个现代服务业`
- `3个未来产业`

每个产业页使用统一结构，通常包括：

- 一句话定义
- 在南沙 8+2+3 体系中的位置
- 南沙关联
- 关键企业
- 核心技术
- 重点园区与平台
- 相关政策
- 最新动态
- 来源与待补充问题

这些页面是“图谱主节点”，新增企业、政策、技术和事件时应优先链接回对应产业页。

### 3. 企业模块：`02_企业`

企业页用于记录南沙产业生态中的链主企业、代表企业、平台型企业或重点项目主体。

典型用途：

- 招商人员快速查看企业与产业、园区、技术的关系。
- 产业研究人员沉淀企业定位、业务方向和最新动态。
- 事件入库脚本将新增动态自动链接到企业节点。

页面模板位于：

```text
templates/company.md
```

### 4. 政策模块：`03_政策`

政策页用于记录产业扶持、场景示范、跨境金融、物流便利化、生物医药创新等政策信息。

它的价值不是简单归档政策全文，而是把政策与产业、企业、园区、事件建立关系：

- 哪些产业适用这条政策？
- 哪些企业或项目可能受益？
- 哪些园区或平台承接政策落地？
- 日报中是否出现了新的政策信号？

页面模板位于：

```text
templates/policy.md
```

### 5. 园区与平台模块：`04_园区与平台`

园区与平台页记录产业空间载体和创新平台，例如南沙科学城、庆盛枢纽区块、南沙港区、南沙国际金融岛、广东医谷等。

它解决的是“产业在哪里发生”的问题：

- 产业方向对应哪些空间载体？
- 企业落在哪些园区？
- 政策和应用场景由哪些平台承接？
- 事件动态是否体现某个园区正在形成集聚？

页面模板位于：

```text
templates/park.md
```

### 6. 技术模块：`05_技术`

技术页记录自动驾驶、车路协同、第三代半导体、新型储能、智慧港口、细胞治疗、深海机器人等关键技术。

它解决的是“产业靠什么技术驱动”的问题：

- 技术关联哪些产业？
- 哪些企业具备相关能力？
- 哪些事件说明技术正在进入应用场景？
- 哪些政策正在推动技术落地？

页面模板位于：

```text
templates/technology.md
```

### 7. 事件动态模块：`06_事件动态`

事件动态页是增量更新入口。每条事件都应该链接到产业、企业、园区、政策和技术节点。

事件入库脚本：

```powershell
python .\scripts\ingest_event.py .\scripts\sample_events.json
```

支持能力：

- 校验输入 JSON 的必填字段。
- 根据 `dedupe_key` 做去重。
- 自动生成 Markdown 事件页。
- 自动写入 Obsidian 双链。
- 自动创建缺失节点的最小占位页。
- 更新 `09_记忆/source_state.json`、`09_记忆/log.md`、当日 inbox 和 handoff。

事件 JSON 必填字段：

```json
{
  "title": "事件标题",
  "event_date": "2026-05-17",
  "industries": ["智能网联与新能源汽车"],
  "companies": ["小马智行"],
  "parks": ["南沙汽车产业基地"],
  "policies": ["智能网联汽车示范政策"],
  "technologies": ["自动驾驶", "车路协同"],
  "source_name": "来源名称",
  "source_url": "https://example.com/source",
  "confidence": "medium",
  "verification_status": "pending_manual_verification",
  "dedupe_key": "2026-05-17-example-event"
}
```

正式使用时应把样例中的 `demo-manual` 和 `example.com` 替换为真实来源。

### 8. 报告模块：`07_报告`

日报脚本会读取指定日期的事件页，生成一份 Markdown 报告：

```powershell
python .\scripts\generate_daily_report.py --date 2026-05-17
```

报告通常包含：

- 今日概览
- 重点动态
- 涉及产业分布
- 企业与园区动向
- 政策与平台信号
- 初步研判
- 待核验事项
- 来源列表
- 关联检索入口

这让知识库不只是“能看”，还可以持续输出面向领导、招商、产业研究和运营人员的结构化简报。

### 9. 来源与核验模块：`08_来源`

来源模块用于管理可信来源和核验规则。

建议的来源分级：

- A 级：政府门户、正式政策文件、官方公告、企业官方发布。
- B 级：权威媒体、园区公开材料、行业协会材料。
- C 级：二次转载、非正式渠道、待核验材料。

所有事实性内容都建议记录来源，尤其是政策、企业项目、投资金额、时间节点和合作关系。

### 10. 记忆模块：`09_记忆`

记忆模块是给 Codex 和自动化脚本使用的“工作台记忆区”。

主要文件：

- `index.md`：页面索引表。
- `summaries.md`：页面摘要。
- `page_scores.json`：搜索权重和页面评分。
- `source_state.json`：来源处理状态。
- `log.md`：脚本运行日志。
- `inbox/`：当日输入、待处理或待核验信息。
- `handoff/`：阶段交接记录。

生成或刷新索引：

```powershell
python .\scripts\build_memory_index.py
```

### 11. 模板模块：`templates`

模板定义了各类页面的结构和 frontmatter 字段。

当前模板包括：

- `industry.md`
- `company.md`
- `park.md`
- `policy.md`
- `source.md`
- `technology.md`

新增页面时应优先套用模板，保持字段、标题层级和双链规则一致。这样 Obsidian、搜索脚本、日报脚本和 Codex 都能更稳定地理解页面。

### 12. 脚本模块：`scripts`

常用脚本如下：

| 脚本 | 作用 |
| --- | --- |
| `validate_phase1.py` | 验证基础 Wiki、产业页、模板和核心目录是否完整 |
| `ingest_event.py` | 将结构化事件 JSON 入库为 Markdown 事件页 |
| `validate_phase2_ingest.py` | 验证事件入库结果 |
| `build_memory_index.py` | 生成记忆索引、摘要和页面评分 |
| `search_wiki.py` | 在本地 Wiki 中搜索相关页面 |
| `validate_phase2_search.py` | 验证搜索索引和关键查询 |
| `generate_daily_report.py` | 根据事件页生成每日产业动态日报 |
| `validate_phase3_report.py` | 验证日报输出 |

---

## 商业价值

### 1. 对政府产业治理

- 把公开产业动态沉淀为可追溯知识库，减少“信息散在群聊、网页、PPT、表格里”的损耗。
- 用产业、企业、园区、政策、技术、事件的关系图谱支撑产业监测。
- 每日自动生成产业动态简报，降低人工汇总成本。
- 通过来源分级和待核验事项，保留政府场景需要的审慎性。

### 2. 对招商与产业服务

- 快速回答“某产业有哪些重点企业、技术、园区和政策支撑”。
- 形成招商前的产业画像、企业画像和载体画像。
- 通过事件动态跟踪产业热度、项目动向和政策信号。
- 支撑招商材料、拜访准备、项目研判和领导汇报。

### 3. 对产业研究和咨询

- 把一次性研究报告转成可长期维护的知识资产。
- 通过双链减少重复整理，提升资料复用率。
- 通过日报、索引和搜索形成持续更新机制。
- 可迁移到其他城市、园区、产业集群或企业战略研究场景。

### 4. 对产品化和服务化

这个项目可以演进为几类商业形态：

- 产业知识库搭建服务：为地方政府、园区、招商局建立专属产业 Wiki。
- 产业监测月费服务：定期更新动态、生成周报/月报、维护来源可信度。
- 招商研判工作台：围绕目标产业和目标企业输出关系图谱与机会清单。
- 企业内部竞争情报库：沉淀政策、客户、技术、竞品和市场事件。
- AI 知识编译流程咨询：帮助组织把 Codex/LLM 接入本地知识生产流程。

---

## 依赖与运行环境

### 必需依赖

- Obsidian：用于打开 Vault、浏览 Markdown、查看双链和 Graph View。
- Python 3.10+：用于运行本地脚本。
- Codex：用于辅助编译、补全、审校、搜索、维护和生成 prompt。
- 本地文件系统：所有核心数据均以 Markdown、JSON 和 Python 脚本存在本地。

### Python 依赖

当前脚本只使用 Python 标准库，不需要安装第三方包。

可以直接运行：

```powershell
python .\scripts\validate_phase1.py
```

### 推荐环境

- Windows 10/11
- PowerShell
- UTF-8 编码
- Obsidian 最新稳定版
- Codex Desktop 或 Codex CLI

### 可选依赖

- Git：用于版本管理和多人协作。
- Windows 任务计划程序：用于定时执行入库、索引或日报脚本。
- 外部采集脚本、RSS、API 或爬虫：用于后续接入真实来源。
- OpenAI API 或其他 LLM API：用于更深的自动摘要、分类、实体识别和报告润色。

当前版本不要求外部云服务才能演示。

---

## Codex 在本项目中的角色

Codex 不是简单“帮写几段 Markdown”，而是本地产业知识编译助理。

它适合承担：

- 从公开资料中抽取产业、企业、园区、政策、技术、事件。
- 按模板补全 Markdown 页面。
- 检查双链是否完整。
- 根据来源可信度标记待核验事项。
- 生成事件 JSON。
- 运行本地脚本并读取验证结果。
- 根据 `09_记忆` 续接上次工作。
- 为新用户生成本地适配 prompt 和维护规范。

它不应该直接替代事实核验。正式交付给政府、企业或客户前，涉及事实判断、政策有效性、投资金额、项目状态和企业关系的内容都需要人工确认来源。

---

## 新用户如何适配自己的本地 Codex

其他用户拿到这个项目后，建议先让 Codex 读取本地目录，再使用下面的 prompt 建立工作约定。

### 1. 推荐放置方式

把项目放在一个固定路径，例如：

```powershell
D:\Work\NanSha_wiki
```

然后在 Codex 中打开这个目录作为工作区。

### 2. 给 Codex 的初始化 prompt

可以直接复制下面这段给 Codex：

```text
你现在维护的是一个基于 Obsidian + Markdown + Python 脚本的产业知识库项目。

项目目标：
- 把南沙“8+2+3”现代化产业体系维护成可浏览、可检索、可增量更新、可生成日报的产业 Wiki。
- Obsidian 负责知识浏览、双链和 Graph View。
- Codex 负责辅助资料编译、结构化补全、脚本运行、验证和交接记录。
- Python 脚本负责事件入库、搜索索引、日报生成和阶段验证。

工作规则：
- 面向用户默认使用中文。
- 代码、命令、路径、文件名、标识符保持原文。
- 先读现有 README、00_总览、templates、scripts、09_记忆，再修改内容。
- 所有新增页面优先使用 templates 中的结构。
- 新增事实性内容必须记录来源；不确定内容写入“待核验事项”。
- 新增事件必须能链接到产业、企业、园区、政策、技术节点。
- 完成修改后至少运行相关验证脚本，并汇报验证结果。
- 不要把 Obsidian 双链改成普通网页链接。
- 不要随意重命名已有中文页面，除非同步修复所有双链。

常用命令：
- python .\scripts\validate_phase1.py
- python .\scripts\build_memory_index.py
- python .\scripts\search_wiki.py 智能网联
- python .\scripts\ingest_event.py --dry-run .\scripts\sample_events.json
- python .\scripts\generate_daily_report.py --date 2026-05-17 --dry-run

当前任务开始前，请先概括你读到的项目结构、可用脚本和需要注意的风险，再执行我的具体需求。
```

### 3. 可选：创建本地 `AGENTS.md`

如果你的 Codex 支持项目级工作约定，可以在项目根目录创建 `AGENTS.md`，放入类似内容：

```markdown
# 项目工作约定

- 默认使用中文汇报；代码、命令、路径保持原文。
- 本项目是 Obsidian Vault，不是 Web 应用。
- Markdown 页面必须保留 Obsidian 双链 `[[页面名]]`。
- 新增页面优先使用 `templates/` 中的模板。
- 新增事实必须写来源；不确定事实写入待核验事项。
- 新增事件应使用 `scripts/ingest_event.py` 或遵循同等字段结构。
- 修改完成后运行相关验证脚本：
  - `python .\scripts\validate_phase1.py`
  - `python .\scripts\build_memory_index.py`
  - `python .\scripts\validate_phase2_search.py`
- 不要在未同步链接的情况下重命名页面。
- 不要把 `09_记忆` 当作正式知识页面展示给业务用户，它主要服务脚本和 Codex 续接。
```

### 4. 迁移到其他城市或产业的方法

如果要把本项目改造成其他地区或其他产业的知识库，建议按这个顺序做：

1. 复制整个 Vault 到新目录。
2. 修改 `00_总览` 的总入口和产业体系。
3. 替换 `01_产业体系` 中的产业分类。
4. 按新地区补充 `02_企业`、`03_政策`、`04_园区与平台`、`05_技术`。
5. 更新 `08_来源` 的权威来源清单和核验规则。
6. 修改 `scripts/sample_events.json` 为新地区样例事件。
7. 如目录名变更，检查脚本中的目录常量是否需要同步调整。
8. 运行验证脚本，确认 Wiki、搜索和日报仍能工作。

---

## 日常维护工作流

### 新增一个产业页面

1. 复制 `templates/industry.md` 的结构。
2. 在 `01_产业体系` 中放到对应分类目录。
3. 补充定义、南沙关联、企业、技术、园区、政策、来源。
4. 在 `00_总览/南沙8+2+3现代化产业体系.md` 中补充入口。
5. 运行：

```powershell
python .\scripts\validate_phase1.py
python .\scripts\build_memory_index.py
```

### 新增一个企业、政策、园区或技术页面

1. 复制对应模板。
2. 填写 frontmatter 和正文。
3. 链接到相关产业页。
4. 从相关产业页反向链接回来。
5. 运行索引脚本：

```powershell
python .\scripts\build_memory_index.py
```

### 新增一批事件动态

1. 按 `scripts/sample_events.json` 准备 JSON。
2. 先 dry-run：

```powershell
python .\scripts\ingest_event.py --dry-run .\scripts\sample_events.json
```

3. 确认字段和去重结果。
4. 正式入库：

```powershell
python .\scripts\ingest_event.py .\scripts\sample_events.json
```

5. 验证：

```powershell
python .\scripts\validate_phase2_ingest.py
python .\scripts\build_memory_index.py
python .\scripts\validate_phase2_search.py
```

### 生成日报

```powershell
python .\scripts\generate_daily_report.py --date 2026-05-17
python .\scripts\validate_phase3_report.py
```

---

## 验证命令

推荐完整验证顺序：

```powershell
python .\scripts\validate_phase1.py
python .\scripts\build_memory_index.py
python .\scripts\validate_phase2_search.py
python .\scripts\validate_phase2_ingest.py
python .\scripts\generate_daily_report.py --date 2026-05-17 --dry-run
python .\scripts\validate_phase3_report.py
```

说明：

- `validate_phase1.py` 检查基础 Wiki 是否完整。
- `build_memory_index.py` 刷新记忆索引和页面评分。
- `validate_phase2_search.py` 检查搜索能力。
- `validate_phase2_ingest.py` 检查事件入库结果。
- `generate_daily_report.py --dry-run` 检查指定日期是否有可生成报告的事件。
- `validate_phase3_report.py` 检查已生成日报是否存在且结构完整。

如果当前没有事件或日报，Phase 2/Phase 3 的验证可能失败，这是正常的阶段状态；先执行事件入库和日报生成即可。

---

## 数据与事实核验原则

这个项目可以快速生成结构化知识，但不应跳过事实核验。

建议遵守：

- 政策内容以政府门户、政策原文、官方公告为准。
- 企业信息优先使用企业官网、官方公众号、上市公司公告或政府发布。
- 媒体报道可以作为线索，但正式结论应标记来源等级。
- 对不确定内容使用 `pending_manual_verification`。
- 日报中的“初步研判”应与事实描述分开。
- 涉及金额、时间、主体、合同、落地状态时必须给出来源。

---

## 常见问题

### 这是网站吗？

不是。当前项目是 Obsidian Vault + 本地脚本。它可以被进一步产品化为 Web 应用，但当前版本的优势是轻量、可本地运行、可快速维护、可直接展示知识图谱。

### 必须联网吗？

不必须。打开 Obsidian、浏览 Wiki、运行现有脚本都可以离线完成。只有补充真实来源、访问外部链接或调用 LLM API 时才需要联网。

### 必须使用 Codex 吗？

不强制，但强烈建议。没有 Codex 也可以手工维护 Markdown 和运行脚本；有 Codex 后，可以更高效地做资料编译、模板填充、链接检查、日报润色和本地验证。

### 能否接入自动采集？

可以。当前项目已经预留 `source_state.json`、事件入库 JSON、来源清单和定时任务思路。正式接入时建议从权威来源白名单开始，先做人审入库，再逐步自动化。

### 为什么用 Obsidian？

Obsidian 对 Markdown、双链、Graph View 和本地 Vault 支持成熟，适合在短时间内搭建可演示、可解释、可迁移的知识图谱原型。它降低了前端和数据库开发成本，让项目把重点放在知识结构和业务价值上。

---

## 项目边界

当前版本重点验证“产业知识编译闭环”：

- 有南沙 8+2+3 产业主干。
- 有企业、政策、园区、技术、来源节点。
- 有事件动态入库。
- 有本地搜索和记忆索引。
- 有日报生成。
- 有 Obsidian 图谱展示。

当前版本暂不承诺：

- 完整 Web 后台。
- 多用户权限系统。
- 大规模自动爬虫。
- 全自动事实核验。
- 实时数据库。
- 生产级报表系统。

---

## 推荐演示脚本

1. 打开 Obsidian Vault。
2. 进入 `00_总览/南沙8+2+3现代化产业体系.md`，说明项目围绕南沙官方“8+2+3”产业体系组织。
3. 点击 `智能网联与新能源汽车`，展示产业页如何连接企业、技术、政策和园区。
4. 打开 Graph View，展示知识图谱。
5. 在终端运行：

```powershell
python .\scripts\search_wiki.py 智能网联
```

6. 演示事件入库 dry-run：

```powershell
python .\scripts\ingest_event.py --dry-run .\scripts\sample_events.json
```

7. 演示日报生成 dry-run：

```powershell
python .\scripts\generate_daily_report.py --date 2026-05-17 --dry-run
```

8. 总结商业价值：把产业资料从“散点信息”升级为“可运营、可追溯、可出报告的知识资产”。

---

## 后续演进方向

- 接入真实权威来源白名单。
- 增加来源去重、实体识别和变更检测。
- 引入人工审核队列。
- 生成周报、月报、专题报告。
- 迁移为 Web 版产业知识工作台。
- 支持多地区、多产业、多租户。
- 与招商 CRM、政策库、企业库、地理空间数据联动。
- 用 LLM 做更强的摘要、分类、标签和研判草稿，但保留人工核验。

