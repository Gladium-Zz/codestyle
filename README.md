# AI 软件项目交付手册 · 2.1

给需要长期维护软件的个人和小团队。你提供需求和框架约束，Agent 负责整理规格、提出设计、拆分版本、实现、验证和交接。**你保留业务取舍、重大设计和上线放行权。**

**快速入口**：[单文件启动书](START.md) · [Qwen 与 GLM 协作示例](examples/dual-review/README.md) · [三种任务示例](examples/decisions.md) · [升级指南](CHANGELOG.md) · [平台适配](PLATFORMS.md)

## 第一次用

把 [START.md](START.md) 和需求文档发给 Agent，附上这段话。没有文件上传功能时，直接粘贴启动书全文。

```text
请按 START.md 2.1 推进这个项目。需求：见附件（或在此粘贴）。
框架要求：……（必须用什么、禁止用什么、已有版本；未定的请提出建议）。
请自行判断流程规模，从仓库和附件提取其他信息。主动指出遗漏和更好的方案。
新项目第一轮给我范围、设计与验收草案，等我确认开工，再分批完成本期需求。
```

**有本地代码仓库时推荐用完整包。** 解压后把整个 `AI-Delivery/` 目录交给 Agent，指定目标项目根目录。在上面的话里加一句：“将 `project/` 内适用的文件合入目标仓库，保留已有配置；使用本包模板和检查脚本。” 不要把 `project/` 整个嵌套进目标仓库。空仓库也可直接把 `project/` 当项目根目录打开。隐藏目录中有可选角色配置，先审阅再信任。`START.md` 与本手册留作外部参考即可。

**已有项目**先让 Agent 报告当前分支、未提交修改、构建与测试基线，以及现有规范和模板的冲突。沿用原有路径和工具，在项目入口注明映射。不要批量覆盖同名文件、移动历史文档或重建项目。文件受限的聊天产品可以产出逐文件草案；实际修改和测试需有相应权限的环境。

## 什么时候用两个模型

修复错字、已有明确样板的功能，沿用原流程。重要架构选择可以让两个获准的独立会话先各自设计，再互相找反例。只需要一个会话也能使用 2.1；缺少必需的独立复核时，明确记录缺口。

例如，已允许 Qwen4-Max 和 GLM-5.3 处理指定的脱敏材料时，可在启动语后加：

```text
重要选型请先整理一份共同任务，分别交给两个隔离会话独立设计。
收齐后再交叉评审。没有委派权限或无法隔离时，给我两步可复制的提示。
先看证据，最多两轮；仍有分歧就列出影响和需要我决定的事项。
确定方案后，同一模块只交给一位写入者，另一位只读复核。
```

这套流程可手动运行，不要求订阅特定模型。切换到 GLM-5.4 等新版本时可先用[同一组试题](project/docs/delivery/CALIBRATION.md)比较表现。模型名称不会自动决定任务量或审批权限。

## 怎样用好强模型

让模型比较方案、指出盲点、选择局部算法、增加反例。把真正不能改变的事写清楚，将其余选择留给实现者。例如，报表导出必须保护组织隔离，5000 行上限经过确认后不能擅改；满足这些条件时，模型可以选择更节省内存的编码方式，并用测试证明结果相同。

| 你给的任务 | Agent 采用的方式 | 会在哪里停下 |
|---|---|---|
| “评估旧架构能否支撑新需求。” | 探索：对照现状比较备选，提出或按授权实施隔离验证 | 交回证据、局限和建议，不直接改正式实现 |
| “按已批规格完成这个功能。” | 工程：按目标与样板自主实现、逐项验证 | 遇到范围、契约等重大变化时确认；已批范围持续推进 |
| “修复现有页面上的显示错误。” | 维护：先复现，最小改动并回归 | 交付修复证据，其他优化单列 |

工作模式与风险分别判断。低风险小改动可只留 PR 记录；一般功能保留规格和用例；资金、权限等重大影响即使只改一行也要加强复核。工具受限时缩小任务，表现可靠后允许连续完成多项工作。具体见 [任务分级](project/docs/delivery/ADAPT.md)。

## 你需要做哪些决定

| 时间 | 打开看什么 | 建议回复（按实际情况改） |
|---|---|---|
| 开工前 | 目标、范围、框架、首个流程、失败场景、剩余版本计划 | “确认版本 V1 的范围和 AC-01 至 AC-04。按方案 A 开工，先完成第一个完整流程。” |
| 首个流程完成 | 实际运行效果、参考代码和测试、强制检查 | “确认这些文件作为同类功能的参考。继续已批准范围，出现重大变更再停。” |
| 有重大变更时 | 旧决策、选项、成本、影响和恢复方法 | “批准 ADR-003 方案 B，仅适用于……。重新验证受影响场景。” |
| 交付前 | 验收报告、候选制品、未通过项、上线与回退步骤 | “业务验收结果是……。本次只验收，未授权上线。” |

生产部署需要另行明确目标环境、制品、授权和操作窗口。正式审批在版本托管或发布系统留痕。填一张表不能替代审批。

## 模板地图

| 打开 | 解决的问题 |
|---|---|
| [启动书](START.md) | 单文件使用，或从粗略需求开始 |
| [AGENTS.md](project/AGENTS.md) | 每次进入项目都应遵循的短规则 |
| [交付流程](project/docs/delivery/PLAYBOOK.md) | 从需求清单到分批实现和维护，规定每一步的退出条件 |
| [产品与版本](project/docs/delivery/PRODUCT.md) | 哪些需求在本期，哪些仍未完成 |
| [工程规范](project/docs/delivery/ENGINEERING.md) | 同类代码参考谁、怎么检查、怎样变更规范 |
| [任务分级](project/docs/delivery/ADAPT.md) | 探索、工程和维护三种模式，按风险、上下文与实际表现调整执行方式 |
| [双模型协作](project/docs/delivery/COLLABORATION.md) · [评审记录](project/docs/delivery/templates/review.json) | 隔离起草、交叉评审、分歧处置、停止条件、单一写入者 |
| [模型试用题和评分表](project/docs/delivery/CALIBRATION.md) | 更换模型或宿主后，判断适合的职责与任务量 |
| [改进与演进](project/docs/delivery/EVOLUTION.md) | 怎样提出更好的方法、验证并替换旧规范 |
| [改进提案](project/docs/delivery/templates/proposal.md) · [技术债](project/docs/delivery/templates/debt.md) | 记录方案对比、实验、适用边界和延期复审 |
| [按类型选检查](project/docs/delivery/PROFILES.md) | Web、服务、移动、桌面、库、数据、AI、设备等的差异 |
| [角色与交接](project/docs/delivery/ROLES.md) | 角色输入、输出、评审尺度与可复制的提示词 |
| [变更模板](project/docs/delivery/templates/change.md) · [用例模板](project/docs/delivery/templates/cases.json) | 单个功能的设计、验收条件、测试、任务和接手记录 |
| [决策记录](project/docs/delivery/templates/decision.md) · [发布记录](project/docs/delivery/templates/release.md) | 长期技术取舍、候选版本验收、发布与恢复 |
| [完整样例](examples/export-report/change.md) · [样例用例](examples/export-report/cases.json) | 按“导出业务报表”演示从需求到用例，保留未验证状态 |
| [平台适配](PLATFORMS.md) | 三种产品、其他模型和可选的 OpenSpec 接法 |

## 如何检验这套流程确实适合你的团队

1. 用第一项真实业务验证从干净环境安装、构建、测试到预发布恢复的完整路径。保留失败记录和修复证据。
2. 用第二个产品开空白会话，仅给仓库和变更名。让它先说明业务边界、参考实现、下一项任务、验证命令和未决事项，并引用文件位置。说不清就改项目入口。
3. 用临时分支验证一次错误的跨层依赖、一次错误的业务结果都能被 CI 拦截；不要合并这些错误。工具和模型升级后复做。

## 可选：离线工具

只用 Python 3.9+ 标准库，Windows 可将 `python3` 换为 `py -3`。在解压后的 `AI-Delivery/` 目录执行：

```sh
python3 project/tools/plan_delivery.py --mode maintenance --scope local --impact none
python3 project/tools/check_delivery.py examples/export-report --plan
python3 project/tools/check_delivery.py examples/export-report --candidate build-42
```

第一条给出轻量维护建议，第二条应通过，第三条应失败：样例没有执行测试。实际项目在项目根目录运行，工具路径去掉 `project/`。`--plan` 和 `--candidate` 均可加 `--baseline <已批准变更目录>`，防止删掉用例后仍显示覆盖完整。详见[交付流程](project/docs/delivery/PLAYBOOK.md)。

**2.1 双模型演示**：先看流程建议和同题提示，再检查[模拟互评](examples/dual-review/README.md)。最后一条预期退出 `1`，指出内存预算问题 `D-02` 尚未解决。

```sh
python3 -B project/tools/plan_delivery.py --mode explore --scope system --impact architecture --collaboration dual
python3 -B project/tools/design_review.py prompt examples/dual-review
python3 -B project/tools/design_review.py check examples/dual-review
```

工具不执行项目代码、不联网、不写入配置。检查器只检查记录的结构、覆盖关系、候选版本及可选的基线差异；不能验证证据真伪、测试质量、需求是否遗漏或是否获准上线。模板包回归测试：`python3 -B -m unittest discover -s tests`。

**能力边界**：通用的是协作方法和验收依据。不同版本的工具、LLM 和执行环境有各自的限制。框架选择、性能目标、安全要求、实际 CI 和发布方式在立项后按项目落实。没有任何模板能保证所有模型一次生成可上线的系统。
