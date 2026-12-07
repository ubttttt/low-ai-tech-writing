# low-ai-tech-writing

**语言：** 简体中文 | **[English (README.md)](README.md)**

一套面向英文技术规格说明、系统设计文档与课程实验报告的低 AI 率写作与改写工具包，包含原理说明、两阶段提示词、正反对比示例、Agent Skill 定义以及零外部依赖的 Python 3 风格指标分析脚本。在降低句法可预测性与跨句对称度的同时，严格守住语法准确性、因果逻辑与领域术语一致性。

仓库地址：`https://github.com/ubttttt/low-ai-tech-writing`

[Agent 一键安装](#让你的-ai-agent-一键安装) · [快速开始](#快速开始) · [底层机理](#底层机理) · [6 项核心改写技术](#6-项核心改写技术) · [5 条防降质红线](#5-条防降质红线) · [仓库目录结构](#仓库目录结构) · [开源协议](#开源协议)

---

## 快速导航

| 使用场景 | 对应入口 |
| :--- | :--- |
| 让你的 AI Agent 自动下载并安装本 Skill（复制提示词即用） | [让你的 AI Agent 一键安装](#让你的-ai-agent-一键安装) / [SKILL.md](SKILL.md) |
| 复制两阶段大模型提示词，改写并审计英文技术文档 | 第一阶段：[prompts/rewrite-tech-doc.md](prompts/rewrite-tech-doc.md) -> 第二阶段：[prompts/quality-audit.md](prompts/quality-audit.md) |
| 查看工程正反改写对比案例与常见机械降 AI 陷阱 | [examples/before-after.md](examples/before-after.md) |
| 零第三方依赖分析本地 `.md`、`.txt` 或 `.docx` 文档指标 | [快速开始](#快速开始) / [scripts/style_metrics.py](scripts/style_metrics.py) |

---

## 让你的 AI Agent 一键安装

把下面这段提示词直接复制发给 Claude Code、Codex、Cursor、OpenCode、Antigravity 或任意具备终端能力的 AI Agent，即可让它自动完成下载、安装与可用性校验：

```text
请帮我从 https://github.com/ubttttt/low-ai-tech-writing 下载并安装 low-ai-tech-writing Skill，按以下步骤执行：

1. 若当前环境中有 `npx`，优先尝试运行 `npx --yes skills add ubttttt/low-ai-tech-writing`（如确认全局安装可加 `-g -y`；若不确定应安装到全局还是当前项目目录，请先向我确认）。
2. 若 `npx` 不可用、执行失败，或未能完整同步配套目录（`prompts/`、`examples/`、`scripts/`），请运行 `git clone --depth 1 https://github.com/ubttttt/low-ai-tech-writing.git` 拉取到临时目录，识别当前 Agent 实际加载的本地技能目录（例如 `~/.agents/skills/`、`~/.claude/skills/`、`~/.codex/skills/`，或工作区 `.agents/skills/`、`.claude/skills/`），将 `SKILL.md`、`prompts/`、`examples/` 和 `scripts/` 完整复制到 `<skills-dir>/low-ai-tech-writing/`，然后删除临时目录。
3. 核对已安装目录中是否存在 `SKILL.md`、`prompts/rewrite-tech-doc.md`、`prompts/quality-audit.md`、`examples/before-after.md` 和 `scripts/style_metrics.py`，并运行 `python scripts/style_metrics.py --help`（或 `python3`）确认分析脚本可正常执行。
4. 向我汇报最终安装路径，并确认 `low-ai-tech-writing` Skill 已安装就绪、可直接调用。
```

或手动通过命令行安装：

```bash
npx skills add ubttttt/low-ai-tech-writing
# 若手动 clone，请将 SKILL.md、prompts/、examples/ 和 scripts/ 复制到 <skills-dir>/low-ai-tech-writing/
git clone https://github.com/ubttttt/low-ai-tech-writing.git
```

---

## 快速开始

### 1. 两阶段提示词工作流
1. **第一阶段（结构改写）：** 打开 [prompts/rewrite-tech-doc.md](prompts/rewrite-tech-doc.md)，复制代码块中的提示词到大模型会话中，随后粘贴待改写的英文段落。
2. **第二阶段（质量与风格核验）：** 打开 [prompts/quality-audit.md](prompts/quality-audit.md)，使用审计提示词检查成稿中是否仍残留 AI 模板或机械改写损伤。

### 2. 运行零依赖 Python 3 指标分析脚本
`scripts/style_metrics.py` 仅使用 Python 3 标准库，支持 `.md`、`.txt` 与 `.docx` 文档：

```bash
python scripts/style_metrics.py path/to/doc.md
python scripts/style_metrics.py --compare draft.md rewritten.md
python scripts/style_metrics.py --json path/to/doc.md
```

---

## 底层机理

仅仅替换几个 AI 高频词，或在原稿中保留拼写错误，通常无法骗过按滑动窗口评分的 AI 检测器。在一项约 `6,400` 词的脱敏英文技术规格文档对照实验中，高 AI 率原稿与低 AI 率改写稿呈现出以下定量特征：

| 指标 | 高 AI 率原稿 | 低 AI 率改写版 | 结论 |
| :--- | :---: | :---: | :--- |
| 文档宏观骨架 | `191` 段、`26` 张表、`450` 个单元格 | `191` 段、`26` 张表、`450` 个单元格 | 章节结构与表格布局完全一致 |
| 正文词数 | `6,413` 词 | `6,452` 词 | 总字数几乎无变化 |
| 句长均值 / 标准差 | `14.35 / 7.03` | `14.46 / 7.02` | 平均句长与句长分布几乎一致 |
| AI 常见词命中数 | `38` 次 | `40` 次 | 表面词汇计数不能解释分数差异 |
| 实际改写范围 | 原稿（含人工拼写错误） | `94 / 191` 个连续正文段 + `19 / 450` 个关键单元格 | 连续散文段的句法重构决定了检测表现 |

即使原稿中存在多处人工拼写错误，依然被判定为高 AI 率。原因在于检测器针对连续多句（`3` 句及以上）的滑动窗口，主要衡量两项统计特征：

1. **局部困惑度（Perplexity）：** 句子是否连续落入大模型的高概率模板（冠词高频主语、`that` 从句嵌套、单一情态动词锁定）。
2. **跨句对称度（Burstiness / 结构方差）：** 相邻几句话是否反复套用同一套“主语-谓语-宾语”骨架、衔接词或图表引导句式。

实验表明，集中改写 `94` 个连续散文段落以拉高句法多样性，即可显著改变检测特征，而标题、代码块、需求编号与绝大多数表格内容无需改动。

---

## 6 项核心改写技术

以下量化变化来自上述 `6,452` vs `6,413` 词脱敏规格文档实测对比。具体工程正反对比示例请查阅 [examples/before-after.md](examples/before-after.md)。

| 编号 | 核心技术 | 实测变化（高 AI -> 低 AI） | 操作规范 |
| :---: | :--- | :--- | :--- |
| 1 | **打散句首与引导套路** | `The` 句首 `-53%`（`74 -> 35`）；`A` 句首 `-59%`（`32 -> 13`）；`Figure X shows` `-69%`（`16 -> 5`）；`shown in Figure` `2 -> 11`；`is/are shown` `0 -> 6` | 减少连续 `The` / `A` 开头，将具体领域名词前移作主语；轮换 `Figure X shows` 与 `Details of ... are shown in Figure X`、`As shown in Figure X`；将部分 `To satisfy ...` 目的状语后置到句尾。 |
| 2 | **拆解 `that` 从句与 `when`/`its` 绑定** | `that` `95 -> 72`；`that the` `27 -> 16`；`check that` `7 -> 0`；`its` `45 -> 22`；`when` `32 -> 20`；`of` 短语 `86 -> 185`（`+115%`，其中 `of the` `25 -> 64`）；`upon` `0 -> 10` | 将部分 `动词 + that` 从句改为简洁名词短语或 `of` 名词化短语（避免连续 3 层以上 `of` 嵌套）；将部分 `When`/`After` 句首转为 `Upon ...` 或 `At the start of ...`。 |
| 3 | **分流高频情态词、动词与介词** | `must` `57 -> 35`（`-39%`）；`can` `105 -> 90`；`needs to` `6 -> 25`；`should be` `13 -> 26`；`able to` `6 -> 12`；`remains` `24 -> 7`（`-71%`，转向 `is still` `14 -> 22`）；`through -> via`（`15 -> 1` vs `1 -> 9`）；`there is/are` `2 -> 13` | 用 `needs to`、`should be`、`able to` 分流 `must` 与 `can`；高频动词轮换：`checks` -> `verifies`，`displays` -> `lists` / `is shown`，`remains` -> `is still` / `keeps`，`through` -> `via`；用存现句 `there is/are` 替代千篇一律的 `The list shows...`。 |
| 4 | **以分号与短句重塑节奏** | 分号 `;` `6.75×`（`4 -> 27`）；`while` `8 -> 1`；句尾分词 `, V-ing` `18 -> 12`；`and then` `4 -> 15`；直双引号 `18 -> 90`；长破折号 `0` | 拆分 35 词以上塞满条件、步骤与例外的长句；用分号 `;` 连接紧密因果或对比的独立分句，少用 `while` 与 `, ensuring...` 分词尾巴；操作顺承优先使用直白的 `and then`。 |
| 5 | **相邻句交替使用语态与句型** | 在 4 句段落内混用被动定位、主动操作、存现约束与结果句 | 同一段内至少组合三种语法骨架（例如：被动图表定位 -> 用户主动动作 -> `There are...` 规则约束 -> 直接状态变化），同时保持客观严谨的技术语域。 |
| 6 | **聚焦连续散文，保全结构标签** | 改写 `94 / 191` 个正文段；仅微调 `19 / 450` 个表格单元格 | 优先改写 3 句以上的方法论、场景走查与设计说明段落；保留各级标题、代码块、表头、需求编号（`FR-01`、`UC-01`）及双引号 UI 控件字面名称原样不动。 |

---

## 5 条防降质红线

机械降 AI 工具常通过破坏语法或歪曲语义来拉低分数。审校与改写过程中必须零容忍拦截以下 5 类问题：

1. **严禁吞掉必需冠词：** 不可省略单数可数名词前的 `a`、`an` 或 `the`（必须保留 `The system logs...`、`Each row shows...`，禁止写成 `System logs...` 或 `Row shows...`）。
2. **严禁从拼写错误中臆造单词或缩写：** 遇到原文拼写讹误时，应结合上下文核实，绝不能猜测不存在的大写缩写或形近错词（如把 `ensure` 改错为 `ensue`）。
3. **严禁颠倒因果与逻辑主语：** 必须保持真正的动作发起方与受事方关系，禁止因机械改写被动语态而反转“谁阻止谁”或“谁触发谁”。
4. **严禁漂移领域术语与正式语域：** 全文统一角色名、实体名与界面标签，绝不在正式规格文档中混入 `please see below` 等口语化网页措辞。
5. **严禁生造连字符复合词与断头残句：** 杜绝 `open-ticket`、`wide-supervisor`、`later-time` 等非标准连字符造词；完稿前逐句核查谓语与句末标点是否完整。

---

## 仓库目录结构

```text
low-ai-tech-writing/
├── README.md
├── README.zh-CN.md
├── SKILL.md
├── LICENSE
├── .gitignore
├── prompts/
│   ├── rewrite-tech-doc.md
│   └── quality-audit.md
├── examples/
│   └── before-after.md
├── scripts/
│   └── style_metrics.py
└── tests/
    └── test_style_metrics.py
```

---

## 开源协议

本项目基于 MIT 协议开源，详见 [LICENSE](LICENSE)。
