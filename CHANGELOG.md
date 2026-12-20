# 版本和迁移

## v2.2

新增 [GitHub 反馈入口](https://github.com/Gladium-Zz/codestyle/issues/new/choose)：工具或流程问题、模型与 Agent 兼容性、改进建议、文档问题。提交需要登录，账号和内容公开。可先让 Agent 整理脱敏草案，默认不联网、不上报。

[反馈指南](FEEDBACK.md)说明如何检索重复问题、核实原因、补回归验证、关联目标版本和回复修复结果。反馈记录集中在当前 GitHub 仓库，不增加后端、第三方表单、运行时依赖或后台任务。

### 从 2.1 升级

- **只用启动书**：换用 [START.md](START.md)，初始化提示词见 [README](README.md#初始化提示词)。不需要重新立项。
- **已集成模板**：按需合入 `project/AGENTS.md` 的反馈段和 `project/docs/delivery/FEEDBACK.md`。原工具、角色权限和验收记录格式保持不变。仓库根目录的 `.github/ISSUE_TEMPLATE/` 仅服务于 AI Delivery，勿复制到业务项目。
- **检查**：让 Agent 根据虚构的交接遗漏生成草案，核对目标为 AI Delivery、敏感内容已移除、尚未发送。无需发布测试 Issue。若不使用反馈功能，保留原有项目配置即可。

## v2.1

新增[独立设计与交叉评审](project/docs/delivery/COLLABORATION.md)、[模型试用与评分](project/docs/delivery/CALIBRATION.md)和[Qwen / GLM 使用示例](examples/dual-review/README.md)。有实质取舍时再启用；只用一个模型也可继续按原流程工作。默认两轮为上限，未决事项需明确处置。

### 从 2.0 升级

1. **单文件使用**：换用 [START.md](START.md)。已有批准、样板与未交付工作保持有效，不需要重新立项。
2. **已集成项目**：对比 `v2.0` 和 `v2.1` 的 `project/`。新增 `COLLABORATION.md` 和 `CALIBRATION.md`，合并项目入口、任务分级、角色、交付流程及变更和决策模板中的增量。保留本项目规则与已填记录。按需同步所用平台的 `delivery-design.md` 提示，不扩展工具权限。
3. **可选离线工具**：更新 `plan_delivery.py` 后可加 `--collaboration solo|peer|dual`。采用双模型记录时增加 `templates/review.json` 和 `tools/design_review.py`，保留同目录 2.0 的 `check_delivery.py`。旧规划命令、`--plan`、`--candidate`、`--baseline` 和验收文件格式不变。
4. **升级检查**：跑旧命令及 [README 演示](README.md)，核对轻量任务没有强制双方案，模拟评审仍因 D-02 未决而停止。回退可撤销本次模板差异，保留新增的决策与未决问题；已要求的复核改用等效人工检查。

从 1.0 直接升级时，结合下方 2.0 的迁移清单一次合入最新版本。

## v2.0

同一套启动方式，按实际任务调整约束、验证和工作量。两个输入仍是需求及框架要求。

| 能力 | 在哪里使用 |
|---|---|
| L1 硬约束、L2 需批准、L3 默认约定、L4 自主决定 | [项目入口](project/AGENTS.md)、[单文件启动书](START.md) |
| 探索、工程、维护；轻量、标准、增强；按任务加载文档，按实际表现调节批次 | [任务分级](project/docs/delivery/ADAPT.md)、[可选建议工具](project/tools/plan_delivery.py) |
| 发现缺失需求、补反例、区分范围外建议 | [产品基线](project/docs/delivery/PRODUCT.md) |
| 方案对比、隔离实验、规范替换、例外和技术债 | [演进流程](project/docs/delivery/EVOLUTION.md)、[样例](examples/decisions.md) |
| 新的只读方案评审角色 `delivery-design` | [角色职责](project/docs/delivery/ROLES.md)、[三个产品的入口](PLATFORMS.md) |
| 对照已批准 AC 和 TC，防止仅检查覆盖关系漏掉已删除用例 | [验收检查器](project/tools/check_delivery.py) 的 `--baseline` |

### 从 1.0 升级

1. **只用启动书**：下次新会话发送 2.0 版 START.md，说明原范围、批准和未交付工作。已有约定继续有效。
2. **已集成模板**：在独立分支对比两个版本的 `project/`，合并 AGENTS.md 的分级和加载规则，保留实际路径、命令、用户约定。新增 `ADAPT.md`、`EVOLUTION.md` 和需要的模板；将其他文档的变化逐段合入。不要用空白模板覆盖已填写的基线、决策、用例与报告。
3. **只读角色按需升级**：更新 `ROLES.md` 后选择对应产品的 `delivery-design.md`。已有 `delivery-qa` 和 `delivery-review` 沿用原入口。检查工具权限和工作区信任，无法委派时用手动提示。
4. **工具保持兼容**：原 `change.md`、`cases.json` 和 `--plan`、`--candidate` 可继续使用。两个新功能均为可选：按任务生成建议，或向检查器传入独立的获批目录。没有可信基线时明确报告未对比，不要把当前待审文件当作已批准版本。
5. **验收升级**：先用既有用例验证旧命令；再在临时副本删除仍有其他用例覆盖的 TC，指定原获批目录后必须失败。用新会话复述一条硬约束、一项自主选择和下一步。核对低风险修复没有被要求重新立项。

回退时撤销本次模板集成变更并同步恢复对应工具命令；保留项目新增的业务记录和证据。若团队已要求强制基线检查，应保持该检查或安排等效人工复核。

## v1.0

提交 `e7617db`。首次提供通用启动书、产品和工程基线、测试设计与交付评审角色、单目录验收检查及跨产品交接说明。
