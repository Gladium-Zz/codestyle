"""Print a minimal delivery brief from explicit facts. No file access or approval."""

import argparse
import json


IMPACTS = {
    "unknown": "先查清影响范围",
    "security": "验证访问边界和拒绝路径",
    "privacy": "核对数据最小化、留存和脱敏",
    "money": "核对幂等、对账与补偿",
    "migration": "演练新旧兼容、恢复与对账",
    "contract": "验证现有调用方兼容性",
    "architecture": "记录架构取舍和迁移路径",
    "dependency": "评估新核心依赖、许可与退出成本",
    "scope": "重新确认范围与受影响的验收条件",
    "irreversible": "验证不可逆影响的补偿方案",
    "production": "核对发布授权、制品、窗口与停止条件",
}
MODES = {
    "explore": "比较现状和备选，按已有授权在隔离环境验证，报告收益与反例。",
    "engineering": "对照样板与批准范围，从最小可验收行为开始，验证后继续。",
    "maintenance": "先复现，做最小兼容修复并回归；无关优化另记。",
}
CADENCE = {
    "limited": "一次一个可复查断言或小补丁；缺少执行能力时移交验证。",
    "standard": "一次一个任务，验证后更新交接。",
    "proven": "可连续做同一已批范围内的相邻任务，逐项验证，失败即缩小批次。",
}


def plan(mode, scope, impacts, feedback="standard"):
    impacts = sorted(set(impacts or ["unknown"]))
    if "none" in impacts and len(impacts) > 1:
        raise ValueError("none 不能与其他影响同时使用")
    elevated = impacts != ["none"]
    tier = "extended" if elevated else {
        "local": "lite", "feature": "standard", "system": "extended",
    }[scope]
    read = ["ENGINEERING.md"]
    stop = ["不突破 L1；涉及 L2 须确认。"]
    if mode == "explore":
        read.append("EVOLUTION.md")
        stop.append("止于建议与证据，实验不并入交付分支。")
        evidence = "现状、比较指标、隔离实验结果或未验证原因、清理记录。"
    elif tier == "lite":
        evidence = "问题单或 PR 记录范围、差异、验证结果与撤销方式。"
    else:
        read.append("PLAYBOOK.md")
        evidence = "需求、AC、TC、评审结论与候选版本的执行证据。"
    if tier == "extended":
        read.extend(["PRODUCT.md", "PROFILES.md"])
        evidence += "列影响面、独立复核安排及回退或补偿验证。"
    if elevated:
        stop.append("实施前核实影响并取得相应确认；继续无依赖任务。")
        evidence += "；".join(IMPACTS[i] for i in impacts) + "。"
    return {
        "mode": mode, "scope": scope, "impact": impacts, "tier": tier,
        "read": read, "next": MODES[mode], "cadence": CADENCE[feedback],
        "evidence": evidence, "stop": "".join(stop),
    }


def main():
    parser = argparse.ArgumentParser(description="按任务事实生成交付建议，不授予权限")
    parser.add_argument("--mode", required=True, choices=MODES)
    parser.add_argument("--scope", required=True, choices=("local", "feature", "system"))
    parser.add_argument("--impact", action="append", choices=["none", *IMPACTS],
                        help="可重复；未指定按 unknown 处理。明确排除重大影响后才选 none")
    parser.add_argument("--feedback", choices=CADENCE, default="standard")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = plan(args.mode, args.scope, args.impact, args.feedback)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"{args.mode} / {result['tier']} · 影响：{', '.join(result['impact'])}")
    print("在当前任务与项目规则之外，按需读 docs/delivery/：", "、".join(result["read"]))
    for key, title in (("next", "下一步"), ("cadence", "节奏"),
                       ("evidence", "证据"), ("stop", "边界")):
        print(f"{title}：{result[key]}")


if __name__ == "__main__":
    main()
