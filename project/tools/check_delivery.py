"""Offline consistency check for one change. Never runs tests or grants approval."""

import argparse
import json
import re
import sys
from pathlib import Path


def filled(value):
    return isinstance(value, str) and value.strip().casefold() not in {
        "", "待填", "待定", "todo", "tbd", "n/a", "none", "-", "…", "...",
    }


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"JSON 字段重复：{key}")
        result[key] = value
    return result


def criteria(text, errors):
    # Keep each heading and its body up to the next non-fenced H1/H2/H3.
    lines = text.splitlines()
    blocks = {}
    active = None
    fence = ""
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not fence and re.match(r"^#{1,3}(?:\s|$)", line):
            active = None
        if active is not None:
            blocks[active].append(raw)
        if fence:
            if re.fullmatch(fence[0] + "{" + str(len(fence)) + ",}", line):
                fence = ""
            continue
        opener = re.match(r"(`{3,}|~{3,})", line)
        if opener:
            fence = opener[1]
            continue
        if not re.match(r"^#+\s*AC(?:\b|\d)", line, re.I):
            continue
        heading = re.fullmatch(r"###\s+(AC-[0-9]{2,})\s+(.+)", line)
        if not heading or not filled(heading[2]):
            errors.append(f"change.md:{number} 请用 ### AC-01 具体标题")
            continue
        active = heading[1]
        if active in blocks:
            errors.append(f"change.md:{number} 重复编号 {active}")
        blocks[active] = [line]
    if fence:
        errors.append("change.md 有未闭合的代码块")
    if not blocks:
        errors.append("change.md 缺少验收条件")
    return {key: "\n".join(body).rstrip() for key, body in blocks.items()}


def load_plan(folder, candidate):
    errors = []
    ac = criteria((folder / "change.md").read_text(encoding="utf-8-sig"), errors)
    data = json.loads((folder / "cases.json").read_text(encoding="utf-8-sig"),
                      object_pairs_hook=unique_keys)
    cases = data.get("cases") if isinstance(data, dict) else None
    if not isinstance(cases, list) or not cases:
        return ac, {}, errors + ["cases.json 必须包含非空 cases 数组"]
    by_id = {}
    covered = set()
    for index, case in enumerate(cases, 1):
        label = f"cases.json 第 {index} 项"
        if not isinstance(case, dict):
            errors.append(f"{label} 必须是对象")
            continue
        cid = case.get("id")
        if not isinstance(cid, str) or not re.fullmatch(r"TC-[0-9]{2,}", cid):
            errors.append(f"{label} 编号格式应为 TC-01")
        else:
            label = cid
            if cid in by_id:
                errors.append(f"{cid} 用例编号重复")
            by_id[cid] = case
        refs = case.get("covers")
        if not isinstance(refs, list) or not refs or not all(map(filled, refs)):
            errors.append(f"{label} 缺少有效的 covers 数组")
        else:
            if len(set(refs)) != len(refs):
                errors.append(f"{label} covers 重复引用")
            for ref in sorted(set(refs) - ac.keys()):
                errors.append(f"{label} 引用不存在的 {ref}")
            covered.update(refs)
        for field in ("level", "given", "when", "then"):
            if not filled(case.get(field)):
                errors.append(f"{label} 缺少 {field}")
        status = case.get("status")
        if status not in ("pending", "pass", "fail", "blocked", "skipped"):
            errors.append(f"{label} status 无效")
        if status == "pass":
            for field in ("candidate", "evidence"):
                if not filled(case.get(field)):
                    errors.append(f"{label} 通过记录缺少 {field}")
        if candidate is not None:
            if status != "pass":
                errors.append(f"{label} 未通过：{status}")
            elif case.get("candidate") != candidate:
                errors.append(f"{label} 被测版本与 {candidate} 不符")
    for missing in sorted(ac.keys() - covered):
        errors.append(f"{missing} 未关联用例")
    return ac, by_id, errors


def check(folder, candidate, baseline=None):
    ac, cases, errors = load_plan(folder, candidate)
    if baseline is None:
        return errors
    if folder.samefile(baseline) or any(
        (folder / name).samefile(baseline / name) for name in ("change.md", "cases.json")
    ):
        raise ValueError("基线必须来自独立的已批准目录")
    old_ac, old_cases, issues = load_plan(baseline, None)
    if issues:
        return errors + [f"基线无效：{issue}" for issue in issues]
    if errors:
        return errors
    for key in sorted(ac.keys() | old_ac.keys()):
        if ac.get(key) != old_ac.get(key):
            errors.append(f"{key} 验收条件与基线不一致，请复核范围")
    for key, previous in old_cases.items():
        if key not in cases:
            errors.append(f"{key} 基线用例缺失")
            continue
        current = cases[key]
        for field in ("level", "given", "when", "then"):
            if previous[field] != current[field]:
                errors.append(f"{key} 的 {field} 与基线不一致")
        if set(previous["covers"]) != set(current["covers"]):
            errors.append(f"{key} 的 covers 与基线不一致")
    return errors


def main():
    parser = argparse.ArgumentParser(description="核对验收记录，不执行测试或部署")
    parser.add_argument("folder", type=Path, help="包含 change.md 和 cases.json 的目录")
    parser.add_argument("--baseline", type=Path, help="独立的已批准验收计划目录")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true", help="只核对用例计划")
    mode.add_argument("--candidate", help="另核对全部通过记录与该候选标识")
    args = parser.parse_args()
    if args.candidate is not None and (
        not filled(args.candidate) or args.candidate.strip().casefold() == "latest"
    ):
        parser.error("请指定真实的固定候选标识")
    try:
        errors = check(args.folder, args.candidate, args.baseline)
    except (OSError, ValueError) as exc:
        print(f"无法读取记录：{exc}", file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    scope = "计划覆盖" if args.plan else f"候选 {args.candidate} 的通过记录"
    if args.baseline:
        scope += "及基线约束"
    print(f"{scope}一致。未执行测试，未核实证据真伪，不代表发布批准。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
