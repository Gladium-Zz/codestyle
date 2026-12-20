# Qwen4-Max 和 GLM-5.3 如何一起做一次选型

这是一个**模拟演练**。A、B 草案及互评是教学材料，未调用这两个模型，也没有获批的设计、性能测量或真实系统。练习源自[导出工单](../export-report/change.md)，只把这里的 [brief.md](brief.md) 发给设计者，原需求文件含有参考答案。

## 先试一次

从模板包根目录执行。没有 Python 时直接使用[两段提示](../../project/docs/delivery/COLLABORATION.md)。

```sh
python3 -B project/tools/design_review.py prompt examples/dual-review
```

在两边均获准处理该材料时，分别新开 Qwen4-Max 和 GLM-5.3 会话，把上述同一段输出发给两边。不要发送整个示例目录。可互换 A、B；可用 GLM-5.4 后也能沿用这套方法。

**自己试模型时**另建一个目录，只复制 `brief.md` 和空白的[评审模板](../../project/docs/delivery/templates/review.json)。收齐真实答案后存为 `A.md`、`B.md`，以下命令换用自己的目录。**只想看演示时**保留原路径，使用随包的[草案 A](A.md) 和[草案 B](B.md)。

```sh
python3 -B project/tools/design_review.py prompt examples/dual-review --target B
python3 -B project/tools/design_review.py prompt examples/dual-review --target A
```

第一份是给 A 的评审材料，第二份给 B。收齐互评后，主会话登记问题和处置。演示目录已填好 [review.json](review.json)。

```sh
python3 -B project/tools/design_review.py check examples/dual-review
```

## 在哪里停下

| 问题 | 发现 | 处置 |
|---|---|---|
| D-01，A 评 B | 按 B 的读已提交语义，计数时有 5000 行，另一事务提交一行后，第二次读取可能返回 5001 行。此时边读边发可能违反超限约定 | 排除原 B，保留并发反例。依据是语义推演，尚未运行数据库测试 |
| D-02，B 评 A | A 单次取至多 5001 行，但行宽、并发上限和可用内存未知 | 保持未决，服务负责人确认资源预算。命令预期返回 `1` |

**给负责人的摘要示例**：建议先验证 A。需确认单行最大字节数、并发目标、可用内存和是否授权隔离压测。若预算允许，用相同合成数据验证 5000、5001 行和并发插入，测量进程峰值并确认超限时未发送文件内容。若超过预算，重新考虑一致快照内的分批读取及其事务成本。

**有新证据后**：保留首轮快照。把新报告、处置和复核答复记入第二轮，检查 `--previous` 指向首轮。没有新证据就停止。第二轮仍未解决交负责人；即使记录检查返回 `0`，也须另行取得必要批准。

**确认设计后**：例如由 GLM-5.3 负责导出模块，Qwen4-Max 从规格补反例并只读审查差异。按[试用题](../../project/docs/delivery/CALIBRATION.md)和实际结果调整分工，避免两边轮流改同一份代码。
