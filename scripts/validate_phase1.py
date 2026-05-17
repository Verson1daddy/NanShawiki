from __future__ import annotations

import sys
from pathlib import Path


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]

OVERVIEW_PAGE = ROOT / "00_总览" / "南沙8+2+3现代化产业体系.md"

INDUSTRY_PAGES = [
    ROOT / "01_产业体系" / "8个战略性新兴产业" / "智能网联与新能源汽车.md",
    ROOT / "01_产业体系" / "8个战略性新兴产业" / "船舶与海洋工程.md",
    ROOT / "01_产业体系" / "8个战略性新兴产业" / "生物医药与健康.md",
    ROOT / "01_产业体系" / "8个战略性新兴产业" / "低空经济与航空航天.md",
    ROOT / "01_产业体系" / "8个战略性新兴产业" / "半导体与集成电路.md",
    ROOT / "01_产业体系" / "8个战略性新兴产业" / "绿色石化与新材料.md",
    ROOT / "01_产业体系" / "8个战略性新兴产业" / "新能源与新型储能.md",
    ROOT / "01_产业体系" / "8个战略性新兴产业" / "智能装备与机器人产业.md",
    ROOT / "01_产业体系" / "2个现代服务业" / "现代金融业.md",
    ROOT / "01_产业体系" / "2个现代服务业" / "物流与供应链.md",
    ROOT / "01_产业体系" / "3个未来产业" / "智能无人系统.md",
    ROOT / "01_产业体系" / "3个未来产业" / "细胞与基因.md",
    ROOT / "01_产业体系" / "3个未来产业" / "深海深空.md",
]

MINIMUM_MARKDOWN_COUNTS = {
    "02_企业": 12,
    "03_政策": 5,
    "04_园区与平台": 6,
    "05_技术": 10,
}

REQUIRED_TEMPLATES = [
    ROOT / "templates" / "industry.md",
    ROOT / "templates" / "company.md",
    ROOT / "templates" / "policy.md",
    ROOT / "templates" / "park.md",
    ROOT / "templates" / "technology.md",
    ROOT / "templates" / "source.md",
]


def read_utf8(path: Path, errors: list[str]) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"UTF-8 读取失败：{display(path)} ({exc})")
    except OSError as exc:
        errors.append(f"读取失败：{display(path)} ({exc})")
    return None


def display(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def has_frontmatter(text: str) -> bool:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return False
    return any(line.strip() == "---" for line in lines[1:])


def count_markdown_files(folder: Path, errors: list[str]) -> int:
    if not folder.exists():
        errors.append(f"目录缺失：{display(folder)}")
        return 0

    count = 0
    for path in folder.rglob("*.md"):
        if path.is_file():
            count += 1
            read_utf8(path, errors)
    return count


def validate_required_file(path: Path, errors: list[str]) -> str | None:
    if not path.exists():
        errors.append(f"文件缺失：{display(path)}")
        return None
    if not path.is_file():
        errors.append(f"不是文件：{display(path)}")
        return None
    return read_utf8(path, errors)


def validate_phase1() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    overview_text = validate_required_file(OVERVIEW_PAGE, errors)
    if overview_text is not None:
        notes.append(f"总览页存在：{display(OVERVIEW_PAGE)}")

    existing_industries = 0
    for page in INDUSTRY_PAGES:
        text = validate_required_file(page, errors)
        if text is None:
            continue

        existing_industries += 1
        if not has_frontmatter(text):
            errors.append(f"产业页缺少 YAML frontmatter：{display(page)}")
        if "[[" not in text or "]]" not in text:
            errors.append(f"产业页缺少 Obsidian 双链：{display(page)}")

    notes.append(f"产业页存在数量：{existing_industries}/{len(INDUSTRY_PAGES)}")

    for folder_name, minimum in MINIMUM_MARKDOWN_COUNTS.items():
        count = count_markdown_files(ROOT / folder_name, errors)
        notes.append(f"{folder_name} Markdown 数量：{count}/{minimum}")
        if count < minimum:
            errors.append(f"{folder_name} Markdown 数量不足：当前 {count}，要求不少于 {minimum}")

    for template in REQUIRED_TEMPLATES:
        text = validate_required_file(template, errors)
        if text is None:
            continue
        if not has_frontmatter(text):
            errors.append(f"模板缺少 YAML frontmatter：{display(template)}")

    for optional_phase_dir in ["06_事件动态", "07_报告"]:
        if not (ROOT / optional_phase_dir).exists():
            notes.append(f"第一阶段不要求目录存在：{optional_phase_dir}")

    for path in ROOT.rglob("*.md"):
        if path.is_file():
            read_utf8(path, errors)

    return errors, notes


def main() -> int:
    errors, notes = validate_phase1()

    print("Phase 1 validation")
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
    print("PASSED: phase 1 content is complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
