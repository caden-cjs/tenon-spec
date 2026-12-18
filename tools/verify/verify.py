"""Offline evidence consistency checks. Never authorize merge or release."""
import argparse
import json
from pathlib import Path
import re

SHA = re.compile(r"[a-f0-9]{40}")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
STATUSES = {"passed", "failed", "skipped", "cancelled", "not_run", "running"}
CANDIDATE_KEYS = {"repo", "target", "pr", "base", "head", "tree"}


def require(test, message):
    if not test:
        raise ValueError(message)


def present(value):
    return isinstance(value, str) and bool(value.strip())


def candidate(data):
    require(isinstance(data, dict) and data.keys() == CANDIDATE_KEYS, "候选字段不完整或有额外字段")
    require(all(isinstance(data[k], str) and SHA.fullmatch(data[k]) for k in ("base", "head", "tree")),
            "base/head/tree 必须是完整 SHA")
    require(present(data["repo"]) and present(data["target"]) and type(data["pr"]) is int and data["pr"] > 0,
            "候选仓、目标分支或 PR 无效")
    return data


def check_evidence(policy, current, report):
    require(all(isinstance(x, dict) for x in (policy, current, report)), "输入必须是 JSON 对象")
    catalog = policy.get("checks")
    profiles = policy.get("profiles")
    require(isinstance(catalog, dict) and catalog and all(ID.fullmatch(k) and present(v) for k, v in catalog.items()),
            "政策中的检查目录无效")
    require(isinstance(profiles, dict) and profiles, "政策缺少变更分类")
    for name, required in profiles.items():
        require(ID.fullmatch(name) and isinstance(required, list) and required
                and all(isinstance(k, str) and k in catalog for k in required)
                and len(set(required)) == len(required), "政策中必测项无效、未注册或重复")
    profile = current.get("profile")
    require(isinstance(profile, str) and profile in profiles, "未经识别的变更分类")
    current_key = candidate(current.get("candidate"))
    require(candidate(report.get("candidate")) == current_key, "候选已变化；旧证据失效")
    review = report.get("review")
    require(isinstance(review, dict) and present(review.get("actor")) and present(report.get("author")) and
            review["actor"].strip().casefold() != report["author"].strip().casefold(), "缺少独立评审")
    require(candidate(review.get("candidate")) == current_key, "评审未绑定当前候选")
    rows = report.get("checks")
    omitted = report.get("not_run")
    require(isinstance(rows, list) and isinstance(omitted, list), "checks/not_run 都应显式给出")
    observed = {}
    for label in omitted:
        require(isinstance(label, str) and label in catalog, "not_run 中有未知检查")
        require(label not in observed, f"{label}: 重复状态")
        observed[label] = "not_run"
    for row in rows:
        require(isinstance(row, dict), "检查项必须是对象")
        label, status = row.get("id"), row.get("status")
        require(isinstance(label, str) and label in catalog, "未知检查 ID")
        require(label not in observed, f"{label}: 重复或矛盾状态")
        require(isinstance(status, str) and status in STATUSES, f"{label}: 未识别状态")
        require(candidate(row.get("candidate")) == current_key, f"{label}: 不属于该候选")
        code = row.get("exit_code")
        if status == "passed":
            require(type(code) is int and code == 0 and present(row.get("run")) and present(row.get("evidence")),
                    f"{label}: 缺少通过所需的退出状态、运行或证据")
        observed[label] = status
    for label in profiles[profile]:
        require(observed.get(label) == "passed", f"{label}: 必测未通过 ({observed.get(label, 'missing')})")


def check_docs(root):
    root = root.resolve()
    required = ["AGENTS.md", "docs/engineering.md", "docs/consensus.md", "docs/evidence.md"]
    require(all((root / name).is_file() for name in required), "底座文档入口不全")
    for path in sorted(root.rglob("*.md")):
        if ".git" in path.relative_to(root).parts:
            continue
        for link in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
            if link.startswith("#") or "://" in link:
                continue
            target = (path.parent / link.split("#", 1)[0]).resolve()
            require(target.is_relative_to(root) and target.exists(), f"{path.relative_to(root)}: 无效相对引用 {link}")


def no_duplicate_keys(items):
    result = {}
    for k, v in items:
        require(k not in result, f"JSON 重复字段：{k}")
        result[k] = v
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("check-docs").add_argument("root", type=Path)
    evidence = sub.add_parser("check-evidence")
    for name in ("policy", "current", "report"):
        evidence.add_argument(name, type=Path)
    a = p.parse_args()
    try:
        if a.action == "check-docs":
            check_docs(a.root)
            print("文档入口及相对链接通过")
        else:
            check_evidence(read_json(a.policy), read_json(a.current), read_json(a.report))
            print("记录校验通过；未认证 Git/CI/评审，不可作为合并授权")
    except (ValueError, OSError, TypeError) as e:
        p.exit(1, f"{e}\n")


if __name__ == "__main__":
    main()
