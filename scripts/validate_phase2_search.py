from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
MEMORY_DIR = ROOT / "09_记忆"
INDEX_FILE = MEMORY_DIR / "index.md"
SUMMARIES_FILE = MEMORY_DIR / "summaries.md"
PAGE_SCORES_FILE = MEMORY_DIR / "page_scores.json"
SEARCH_SCRIPT = ROOT / "scripts" / "search_wiki.py"


def display(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def run_search(query: str) -> str:
    completed = subprocess.run(
        [sys.executable, str(SEARCH_SCRIPT), query],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"search failed for {query!r}: {completed.stderr.strip() or completed.stdout.strip()}"
        )
    return completed.stdout


def result_paths(output: str) -> list[str]:
    paths: list[str] = []
    for line in output.splitlines():
        match = re.match(r"\s+path:\s+(.+)$", line)
        if match:
            paths.append(match.group(1).strip())
    return paths


def validate_phase2() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    for path in [INDEX_FILE, SUMMARIES_FILE, PAGE_SCORES_FILE]:
        if not path.exists():
            errors.append(f"索引文件缺失：{display(path)}")
        elif not path.is_file():
            errors.append(f"不是文件：{display(path)}")
        else:
            notes.append(f"文件存在：{display(path)}")

    if PAGE_SCORES_FILE.exists() and PAGE_SCORES_FILE.is_file():
        try:
            parsed = json.loads(PAGE_SCORES_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"page_scores.json 解析失败：{exc}")
        else:
            if not isinstance(parsed, list):
                errors.append("page_scores.json 顶层必须是列表")
            else:
                notes.append(f"page_scores.json 可解析，页面数：{len(parsed)}")

    if SEARCH_SCRIPT.exists():
        try:
            output = run_search("智能网联")
        except RuntimeError as exc:
            errors.append(str(exc))
        else:
            paths = result_paths(output)
            expected = "01_产业体系/8个战略性新兴产业/智能网联与新能源汽车.md"
            if expected not in paths:
                errors.append("搜索“智能网联”未返回 智能网联与新能源汽车.md")
            elif paths[0] != expected:
                errors.append(f"搜索“智能网联”第一名不是产业主节点：{paths[0]}")
            else:
                notes.append("搜索“智能网联”第一名命中 智能网联与新能源汽车.md")

        try:
            output = run_search("庆盛")
        except RuntimeError as exc:
            errors.append(str(exc))
        else:
            if not any(keyword in output for keyword in ["庆盛枢纽区块.md", "智能网联与新能源汽车.md", "现代金融业.md"]):
                errors.append("搜索“庆盛”未返回相关园区或产业")
            else:
                notes.append("搜索“庆盛”命中相关园区或产业")

        try:
            typed_output = subprocess.run(
                [sys.executable, str(SEARCH_SCRIPT), "--type", "industry", "智能网联"],
                cwd=ROOT,
                text=True,
                encoding="utf-8",
                errors="replace",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        except OSError as exc:
            errors.append(f"类型过滤搜索失败：{exc}")
        else:
            if typed_output.returncode != 0:
                errors.append(f"类型过滤搜索返回失败：{typed_output.stderr.strip()}")
            elif "type: industry" not in typed_output.stdout or "type: industry_event" in typed_output.stdout:
                errors.append("类型过滤搜索未稳定限制为 industry")
            else:
                notes.append("类型过滤搜索可用：--type industry")

        try:
            json_output = subprocess.run(
                [sys.executable, str(SEARCH_SCRIPT), "--json", "--explain", "智能网联"],
                cwd=ROOT,
                text=True,
                encoding="utf-8",
                errors="replace",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        except OSError as exc:
            errors.append(f"JSON 搜索失败：{exc}")
        else:
            if json_output.returncode != 0:
                errors.append(f"JSON 搜索返回失败：{json_output.stderr.strip()}")
            else:
                try:
                    parsed = json.loads(json_output.stdout)
                except json.JSONDecodeError as exc:
                    errors.append(f"JSON 搜索输出不可解析：{exc}")
                else:
                    first = parsed.get("results", [{}])[0]
                    if "explain" not in first or "content_hash" not in first:
                        errors.append("JSON 搜索缺少 explain 或 content_hash")
                    else:
                        notes.append("JSON/explain 搜索输出可用")
    else:
        errors.append(f"搜索脚本缺失：{display(SEARCH_SCRIPT)}")

    return errors, notes


def main() -> int:
    errors, notes = validate_phase2()

    print("Phase 2 search validation")
    print(f"Project root: {ROOT}")
    print()
    print("Checks:")
    for note in notes:
        print(f"  - {note}")

    if errors:
        print()
        print(f"FAILED: {len(errors)} issue(s)")
        for error in errors:
            print(f"  - {error}")
        return 1

    print()
    print("PASSED: phase 2 search is available")
    return 0


if __name__ == "__main__":
    sys.exit(main())
