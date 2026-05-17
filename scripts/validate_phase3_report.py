from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-05-17"
REPORT = ROOT / "07_报告" / f"{DATE}-南沙区产业动态日报.md"
GENERATOR = ROOT / "scripts" / "generate_daily_report.py"
STATE_FILES = [
    REPORT,
    ROOT / "09_记忆" / "log.md",
    ROOT / "09_记忆" / "inbox" / f"{DATE}.md",
    ROOT / "09_记忆" / "handoff" / f"{DATE}.md",
]
REQUIRED_SECTIONS = [
    "## 执行摘要",
    "## 今日概览",
    "## 证据化发现",
    "## 重点动态",
    "## 涉及产业分布",
    "## 企业与园区动向",
    "## 政策与平台信号",
    "## 初步研判",
    "## 非显而易见洞察",
    "## 建议行动",
    "## 局限与取舍",
    "## 待核验事项",
    "## 来源列表",
    "## 关联检索入口",
]


def snapshot(paths: list[Path]) -> dict[Path, bytes | None]:
    return {path: path.read_bytes() if path.exists() else None for path in paths}


def fail(message: str) -> int:
    print(f"FAIL {message}")
    return 1


def main() -> int:
    if not REPORT.exists():
        return fail(f"report missing: {REPORT.relative_to(ROOT)}")
    text = REPORT.read_text(encoding="utf-8")

    missing = [section for section in REQUIRED_SECTIONS if section not in text]
    if missing:
        return fail("missing sections: " + ", ".join(missing))

    event_links = re.findall(r"\[\[2026-05-17-[^\]]+\]\]", text)
    if len(set(event_links)) < 3:
        return fail(f"expected at least 3 event links, found {len(set(event_links))}")
    if "https://example.com/" not in text:
        return fail("source list does not include source URLs")
    if "pending_manual_verification" not in text:
        return fail("待核验事项缺少 pending_manual_verification")
    if "不能作为正式事实发布" not in text:
        return fail("建议行动未明确 demo 数据不能作为正式事实发布")
    if "不等同于实时互联网监测" not in text:
        return fail("局限与取舍未说明日报边界")

    before = snapshot(STATE_FILES)
    completed = subprocess.run(
        [sys.executable, str(GENERATOR), "--date", DATE, "--dry-run"],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    print(completed.stdout.strip())
    if completed.stderr.strip():
        print(completed.stderr.strip())
    if completed.returncode != 0:
        return fail(f"dry-run returned {completed.returncode}")
    after = snapshot(STATE_FILES)
    if after != before:
        changed = [str(path.relative_to(ROOT)) for path in STATE_FILES if after.get(path) != before.get(path)]
        return fail("dry-run changed state files: " + ", ".join(changed))

    print(
        f"PASS phase3 report validation: report={REPORT.relative_to(ROOT)}, event_links={len(set(event_links))}, dry_run_clean=true"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
