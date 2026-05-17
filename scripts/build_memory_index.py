from __future__ import annotations

import json
import re
import sys
from hashlib import sha256
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Iterable


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
MEMORY_DIR = ROOT / "09_记忆"
EXCLUDED_DIRS = {".obsidian", "spec", "templates", "09_记忆"}
FRONTMATTER_FIELDS = {
    "type",
    "name",
    "tags",
    "updated",
    "sources",
    "confidence",
    "verification_status",
}
LINK_RE = re.compile(r"\[\[([^\]\|#]+)(?:[|#][^\]]*)?\]\]")


@dataclass
class Page:
    path: Path
    rel_path: str
    title: str
    metadata: dict[str, object]
    body: str
    summary: str
    outbound_links: list[str]
    content_hash: str
    inbound_links: int = 0
    tier: str = "C"


def normalize_rel_path(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8-sig", errors="replace")


def parse_scalar(value: str) -> object:
    value = value.strip()
    if not value:
        return ""
    if value[0:1] in {'"', "'"} and value[-1:] == value[0]:
        return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part.strip()) for part in split_inline_list(inner)]
    return value


def split_inline_list(value: str) -> list[str]:
    parts: list[str] = []
    current: list[str] = []
    quote = ""
    for char in value:
        if char in {'"', "'"}:
            if quote == char:
                quote = ""
            elif not quote:
                quote = char
        if char == "," and not quote:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    parts.append("".join(current).strip())
    return [part for part in parts if part]


def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text

    end_index = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_index = index
            break
    if end_index is None:
        return {}, text

    metadata: dict[str, object] = {}
    current_key: str | None = None
    for raw_line in lines[1:end_index]:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("-") and current_key:
            metadata.setdefault(current_key, [])
            if isinstance(metadata[current_key], list):
                metadata[current_key].append(parse_scalar(line[1:].strip()))
            continue
        if ":" not in raw_line:
            continue
        key, value = raw_line.split(":", 1)
        key = key.strip()
        if key not in FRONTMATTER_FIELDS:
            current_key = None
            continue
        metadata[key] = parse_scalar(value)
        current_key = key if value.strip() == "" else None

    body = "\n".join(lines[end_index + 1 :]).strip()
    return metadata, body


def first_heading(body: str) -> str | None:
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
    return None


def clean_wiki_links(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        raw = match.group(1)
        return raw.split("|")[-1].strip()

    return LINK_RE.sub(replace, text)


def summarize(body: str) -> str:
    paragraphs: list[str] = []
    current: list[str] = []
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            if current:
                paragraphs.append(" ".join(current))
                current = []
            continue
        if line.startswith("- "):
            line = line[2:].strip()
        current.append(line)
        if len(current) >= 2:
            paragraphs.append(" ".join(current))
            current = []
            break
    if current:
        paragraphs.append(" ".join(current))

    summary = clean_wiki_links(" ".join(paragraphs)).strip()
    summary = re.sub(r"\s+", " ", summary)
    return summary[:240] if summary else "暂无正文摘要。"


def to_list(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [str(value).strip()] if str(value).strip() else []


def metadata_text(metadata: dict[str, object], key: str) -> str:
    value = metadata.get(key, "")
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    return str(value)


def scan_markdown_files() -> Iterable[Path]:
    for path in ROOT.rglob("*.md"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(ROOT).parts
        if any(part in EXCLUDED_DIRS for part in rel_parts):
            continue
        yield path


def parse_pages() -> list[Page]:
    pages: list[Page] = []
    for path in sorted(scan_markdown_files(), key=lambda item: normalize_rel_path(item)):
        text = read_text(path)
        metadata, body = parse_frontmatter(text)
        title = str(metadata.get("name") or first_heading(body) or path.stem)
        outbound_links = sorted({match.group(1).strip() for match in LINK_RE.finditer(body)})
        pages.append(
            Page(
                path=path,
                rel_path=normalize_rel_path(path),
                title=title,
                metadata=metadata,
                body=body,
                summary=summarize(body),
                outbound_links=outbound_links,
                content_hash=sha256(text.encode("utf-8")).hexdigest()[:16],
            )
        )
    return pages


def assign_scores(pages: list[Page]) -> None:
    by_title = {page.title: page for page in pages}
    by_stem = {page.path.stem: page for page in pages}

    for page in pages:
        for link in page.outbound_links:
            target = by_title.get(link) or by_stem.get(link)
            if target:
                target.inbound_links += 1

    today = date.today()
    for page in pages:
        updated_raw = metadata_text(page.metadata, "updated")
        recent = False
        try:
            updated = datetime.strptime(updated_raw[:10], "%Y-%m-%d").date()
            recent = (today - updated).days <= 180
        except ValueError:
            recent = False

        if page.inbound_links >= 6 or (page.inbound_links >= 3 and recent):
            page.tier = "A"
        elif page.inbound_links >= 2 or recent:
            page.tier = "B"
        else:
            page.tier = "C"


def markdown_escape(value: object) -> str:
    text = str(value) if value is not None else ""
    return text.replace("|", "\\|").replace("\n", " ").strip()


def write_index(pages: list[Page]) -> None:
    lines = [
        "# 记忆索引",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "| 标题 | type | 路径 | 标签 | updated | verification_status |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for page in pages:
        tags = ", ".join(to_list(page.metadata.get("tags")))
        lines.append(
            "| "
            + " | ".join(
                [
                    markdown_escape(page.title),
                    markdown_escape(metadata_text(page.metadata, "type")),
                    markdown_escape(page.rel_path),
                    markdown_escape(tags),
                    markdown_escape(metadata_text(page.metadata, "updated")),
                    markdown_escape(metadata_text(page.metadata, "verification_status")),
                ]
            )
            + " |"
        )
    (MEMORY_DIR / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_summaries(pages: list[Page]) -> None:
    lines = [
        "# 页面摘要",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]
    for page in pages:
        lines.extend(
            [
                f"## {page.title}",
                "",
                f"- 路径：`{page.rel_path}`",
                f"- 摘要：{page.summary}",
                "",
            ]
        )
    (MEMORY_DIR / "summaries.md").write_text("\n".join(lines), encoding="utf-8")


def write_page_scores(pages: list[Page]) -> None:
    payload = [
        {
            "path": page.rel_path,
            "title": page.title,
            "type": metadata_text(page.metadata, "type"),
            "inbound_links": page.inbound_links,
            "outbound_links": page.outbound_links,
            "tier": page.tier,
            "summary": page.summary,
            "tags": to_list(page.metadata.get("tags")),
            "updated": metadata_text(page.metadata, "updated"),
            "content_hash": page.content_hash,
            "source_path": page.rel_path,
        }
        for page in pages
    ]
    (MEMORY_DIR / "page_scores.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_log(pages: list[Page]) -> None:
    lines = [
        "# 记忆索引日志",
        "",
        f"- 时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 页面数：{len(pages)}",
        f"- A 层页面数：{sum(1 for page in pages if page.tier == 'A')}",
        f"- B 层页面数：{sum(1 for page in pages if page.tier == 'B')}",
        f"- C 层页面数：{sum(1 for page in pages if page.tier == 'C')}",
        "",
    ]
    (MEMORY_DIR / "log.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    pages = parse_pages()
    assign_scores(pages)
    write_index(pages)
    write_summaries(pages)
    write_page_scores(pages)
    write_log(pages)

    print("Memory index built")
    print(f"Project root: {ROOT}")
    print(f"Pages indexed: {len(pages)}")
    print(f"Wrote: {(MEMORY_DIR / 'index.md').relative_to(ROOT)}")
    print(f"Wrote: {(MEMORY_DIR / 'summaries.md').relative_to(ROOT)}")
    print(f"Wrote: {(MEMORY_DIR / 'page_scores.json').relative_to(ROOT)}")
    print(f"Wrote: {(MEMORY_DIR / 'log.md').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
