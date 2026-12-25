# QA · 审核校对报告

本文件记录 v1.0.0 发布前做过的审核与校对：检查项、结果、修掉的问题、已知取舍。

## 1. 自动校验（`python scripts/audit.py`）

一条命令跑完，当前输出 `prompts=11 templates=10 findings=0`。检查内容：

| 类别 | 检查项 |
|---|---|
| 编码 | 全部 `.md` 为 UTF-8 无 BOM、LF 换行、无 U+FFFD 替换字符 |
| 结构 | 每份 `prompts/*.md` 有完整 YAML front matter（`id / name / role / upstream / downstream / outputs`，`00` 额外含 `gates`）与不少于 9 个二级节（九节结构） |
| 身份 | `id` 与 `config/academic-research-bot.json` 的 Bot 列表、`config/id-registry.md` 的 slug 表一致 |
| 交叉引用 | front matter 的 `upstream / downstream` 只能出现已知 Bot id 或「用户」；正文引用的 `T01–T10`、`HB-*`、`G1–G5`、`C1–C4`、`L1–L7`、`P1–P8` 均须在登记册中存在 |
| 表格 | 每个 Markdown 表格的表头与数据行竖线数一致（正确忽略单元格内转义 `\|`） |
| 卫生 | 不出现个人绝对路径、令牌/密钥字样、待办占位符（`TODO` 只允许出现在“禁止出现 TODO”之类的规则句里） |

## 2. 本轮校对修掉的问题

| # | 问题 | 处理 |
|---|---|---|
| 1 | `prompts/00–04` 的 front matter 用显示名（`文献综述Bot`）或短码（`bot-01`）写 `upstream/downstream`，而 `05–10` 用完整 id（`bot-02-literature-review`） | 统一为完整 Bot id（9 行改动） |
| 2 | `config/academic-research-bot.json` 的 `bots[].upstream/downstream` 只列了最小边集，与提示词 front matter 不一致 | 以提示词 front matter 为准同步全部 10 个 Bot 与 `orchestrator.downstream` |
| 3 | `audit.py` 首跑 9 条误报：`00` 有 14 个二级节、`05` 有 10 个（含「三之一」节）、`04`/`T05` 表格里的 `\|skew\|` 被误算成列分隔、规则句里的 `TODO` 字样、`01` 里「自定义模板从 T11 起编号」被当成缺失模板 | 修正规则：二级节改为 ≥9；表格列计数忽略转义竖线；`TODO` 检查排除规则句；模板引用只校验已登记的 `T01–T10` |
| 4 | `audit.py` 原本不检查 front matter 的交叉引用 | 新增校验：`upstream/downstream` 必须为已知 Bot id 或「用户」 |
| 5 | `README.md` 的「方式 C」与「方式 A」残留本机开发痕迹（AgentTeams 成员名、`reviews/`、本机路径） | 改写为通用可选说明；`setup/create_bots.py` 已复核无个人硬编码 |
| 6 | 插件数据 `data.json` 在配置改动后过期 | 重新运行 `scripts/build_plugin_data.py`（11 Bot / 10 模板 / 3 文档） |

## 3. 本轮人工复核要点

- **闸门阈值全库一致**：G2 四档（≥18 直通、14–17 微调、7–13 局部、≤6 整段）在 `README`、`id-registry`、`prompts/00`、`prompts/06`、`templates/T07` 字面一致；维度 3/4/8 任一为 0 即硬门槛。
- **执行序**：所有剧本中 06（G2）早于 08（G1）；`workflows/全流程DAG.md` 与 `config/*.json` 的 `playbooks` 一致。
- **编号空间**：G1–G5（闸门）、C1–C4（阶段自检）、L1–L7（回环）、P1–P8（剧本）、HB-*（交接物）、T01–T10（模板）互不混用。
- **插件**：`manifest.json` 字段齐全（`id / name / version / entry / inject`）；`index.js` 通过 `node --check` 与桩测试（只调用 `ctx.style` 与 `ctx.slot`，不自带 React，样式只用 `--bt-*` 变量）；静态文件只用允许的扩展名；`data.json` 由脚本生成，不手改。
- **隐私**：`setup/api_token.txt`、`setup/created_bots.json`、`setup/instructions/`、`reviews/`、`.agent-teams/`、`.memsearch/` 均已 `.gitignore`，不入库。

## 4. 已知取舍

- 提示词正文是中文。英文版只提供 `README.en.md`（使用说明），不翻译 11 份提示词——翻译会破坏与模板、登记册之间逐字对齐的引用。
- `prompts/06` 与 `prompts/05` 体积较大（173 KB / 112 KB），因此方式 A 的 Instructions 只做索引，由 Bot 每轮自读提示词文件。
- 无联网检索能力时，02/08 只输出检索方案并标注待核验，不虚构文献。
