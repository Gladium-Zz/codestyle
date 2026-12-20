# 跨产品使用与接手

在目标仓库**根目录**打开工具。先确认目标版本、工作区信任、个人规则和项目级配置是否加载。所有产品共用 `AGENTS.md` 和 `docs/delivery/`，不要求同时安装。不同产品的聊天历史、自动记忆、快捷命令和权限不会随 Git 自动互通。

## 四种入口

| 环境 | 使用随包的 `project/` 下哪些文件 | 如何确认 |
|---|---|---|
| OpenCode V2 | `AGENTS.md`、`.opencode/agents/` | 新会话请它说出项目规范和三个角色；先检查全局、根目录及子目录规则是否冲突 |
| Claude Code | `CLAUDE.md` 通过 `@AGENTS.md` 导入项目约定；角色在 `.claude/agents/` | 新会话用 `/memory` 核对入口，再确认实际规则。保留显式引用以兼容不能直接读取 AGENTS.md 的版本 |
| WorkBuddy 代码开发 | `AGENTS.md`、`.codebuddy/agents/`；受限模式可能不加载工作区配置 | 如果已有 `CODEBUDDY.md` 或 `.codebuddy/CODEBUDDY.md`，在生效的入口明确要求先读根目录 `AGENTS.md`，再新建任务核对。已有规则只做差异合并 |
| 其他 Agent、网页聊天或本地 LLM | 显式发送 `START.md`，进入项目后附上根规则、当前变更和相关参考文件 | 无法读仓库时每次带上最新交接信息和必要材料；模型只提供建议或补丁，测试和审批保持未验证直至拿到证据 |

未采用的隐藏目录可省略。不要复制覆盖已有配置。项目启动后，只维护一份工程规范和一份当前行为定义。工具专属入口只写加载方法与权限差异。本文只讨论能访问代码工作目录的模式；聊天、云任务、移动端及不同版本的能力可能不同。

### 跨产品自测

在每种产品分别新建空白会话，发送：

```text
现在不要写文件。请列出本项目实际采用的技术栈和禁止事项、参考模块和测试、
当前变更尚未验证的行为、验证命令、必须人工批准的操作。每项注明来源路径。
说出本轮模式、流程规模、可自主决定的事项和停止点。未填的基线请指出。
你能否调用 delivery-design、delivery-qa 和 delivery-review？
```

挑一条项目独有的约定核对答案。找不到文件时先检查打开的工作目录、文件可读性、产品版本及信任设置；无法自动加载就直接附文件。不要自行解除安全限制。对于默认自动记忆，定期核对是否与仓库已批准决策冲突。

## 角色协作

随包为三种产品各提供 `delivery-design`（方案评审）、`delivery-qa`（规格到用例）和 `delivery-review`（交付评审）三个可选子 Agent。使用同一份 [角色卡](project/docs/delivery/ROLES.md)，不固定模型。其他角色由主会话依照角色卡分阶段承担。按需明确授权委派，例如：

```text
请调用 delivery-design 评估以下已脱敏的目标、约束和设计材料：……
先独立提出最简可行路径，再比较现状。指出哪项证据会改变推荐，不启动实验。
```

```text
请调用 delivery-qa，只阅读 docs/delivery/ROLES.md 和我提供的已批准规格，
设计覆盖全部 AC 的用例，列出待决定的问题。不要查看实现或替我验收。
```

```text
请调用 delivery-review 独立评审，变更名为……，基准提交……，候选制品……。
以下是已脱敏的规格、样板、完整 diff、涉及的源码及 CI 报告路径：……
只报告发现及无法核实的部分，不得编辑或执行脚本。
```

角色只配置文件读取工具，调用时要提供具体路径。OpenCode 角色关闭其他动作；Claude Code 与 WorkBuddy 使用 `Read` 工具白名单。**只读不等于保密隔离**：读取能力可能覆盖整个工作区；不要提供密钥、未脱敏数据或其它私密文件。厂商权限机制、内置能力及第三方扩展存在差异。先在无敏感信息的隔离仓库检查角色实际可用工具，确认不能写入、执行命令或调用外部连接器，再交给它审阅。若要求测试人员绝对看不到实现，只共享脱敏规格副本。无法确认权限时，改用仅接收所需材料的独立会话或真人。

### 跨产品做一次双模型评审

1. 确认两个产品的数据处理范围、实际模型和会话隔离。不同产品可能共用同一底层模型；同一产品的不同会话可能自动读取同一组文件。没有授权时只准备材料。
2. 从[协作流程](project/docs/delivery/COLLABORATION.md)取出共同任务和独立起草提示。只向两个获准的空白会话提供这份材料，必要时用没有项目历史的独立副本。不要把两个草案写入它们都可自动读取的目录。
3. 主会话收齐后，用 `delivery-design` 的交叉评审阶段，或手工给 A 发送 B 稿、给 B 发送 A 稿。保留两份互评的版本和问题编号。可参考[双模型示例](examples/dual-review/README.md)。
4. 平台不支持委派时可手动操作。只有一端可用时按实际情况记录自检或同模型独立复核。随包脚本只生成文本和核对本地记录，不配置供应商、申请权限或调用 API。

## 可选接入 OpenSpec

默认直接使用 Markdown 和 JSON。已有 OpenSpec 时**保留当前规格体系**。采用 OpenSpec 2.1 的新仓库，审阅工具来源、固定版本后，可选择需要的工具初始化，例如：

```sh
openspec init --scope project --tools opencode,claude
```

仅使用已安装版本列出的工具标识。WorkBuddy 可直接阅读变更文件；本包不依赖其自动识别 OpenSpec 技能。无需再建一套重复的变更工作流：

| 信息 | 采用 OpenSpec 后的权威位置 |
|---|---|
| 整版范围与风险 | `docs/delivery/PRODUCT.md`，链接能力与变更 |
| 当前行为及增量 | `openspec/specs/` 和 `openspec/changes/<名称>/specs/`，沿用标准标题和场景格式 |
| 动机、设计、任务状态 | 对应变更的 `proposal.md`、`design.md`（适用时）和 `tasks.md` |
| 验收索引、评审和交接 | 在变更内另放精简 `change.md`，每条 `### AC-01 场景标题` 只链接对应规格场景，不再维护设计和任务副本 |
| 用例及验证 | 相邻的 `cases.json` 或既有测试管理系统 |

使用 `openspec validate --all --strict` 检查规格结构；随包检查器对准包含 `change.md` 和 `cases.json` 的变更目录。`--baseline` 只对比本地 AC 条目与用例，不能感知链接目标的正文变动。新增场景是否都进入 AC 索引及原始规格的差异仍须人工或专门 CI 核对。复核归档前后差异，保留验收和发布依据。使用其他需求管理工具同理：一个事实只指定一个维护位置，其他地方只保留引用。

## 官方参考

- [OpenCode 项目指令](https://opencode.ai/docs/instructions/) · [角色与权限](https://opencode.ai/docs/agents/)
- [Claude Code 项目指令](https://code.claude.com/docs/en/memory) · [子 Agent](https://code.claude.com/docs/en/sub-agents)
- [WorkBuddy 项目](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) · [子 Agent](https://www.workbuddy.cn/docs/cli/sub-agents)
- [OpenSpec 工具兼容表](https://openspec.dev/docs/supported-tools) · [CLI](https://openspec.dev/docs/cli)
