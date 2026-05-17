from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
SCORES_FILE = ROOT / "09_记忆" / "page_scores.json"
EXCLUDED_DIRS = {".obsidian", "spec", "templates", "09_记忆"}
FRONTMATTER_FIELDS = {"type", "name", "tags", "updated", "sources", "confidence", "verification_status"}
LINK_RE = re.compile(r"\[\[([^\]\|#]+)(?:[|#][^\]]*)?\]\]")
PRIMARY_TYPES = {"industry", "overview", "park", "policy", "company", "technology"}


def normalize_rel_path(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8-sig", errors="replace")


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
        return [parse_scalar(part) for part in split_inline_list(inner)]
    return value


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
    return metadata, "\n".join(lines[end_index + 1 :]).strip()


def first_heading(body: str) -> str | None:
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
    return None


def clean_wiki_links(text: str) -> str:
    return LINK_RE.sub(lambda match: match.group(1).strip(), text)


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
            break
    if current and not paragraphs:
        paragraphs.append(" ".join(current))
    summary = re.sub(r"\s+", " ", clean_wiki_links(" ".join(paragraphs))).strip()
    return summary[:240] if summary else "暂无正文摘要。"


def to_list(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if value is None:
        return []
    return [str(value).strip()] if str(value).strip() else []


def scan_markdown_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*.md"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(ROOT).parts
        if any(part in EXCLUDED_DIRS for part in rel_parts):
            continue
        files.append(path)
    return sorted(files, key=normalize_rel_path)


def load_scores() -> dict[str, dict[str, object]]:
    if not SCORES_FILE.exists():
        return {}
    try:
        raw = json.loads(SCORES_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, list):
        return {}
    return {str(item.get("path", "")): item for item in raw if isinstance(item, dict)}


def count_occurrences(text: str, query: str) -> int:
    if not query:
        return 0
    return text.lower().count(query.lower())


def score_page(page: dict[str, object], query: str) -> tuple[float, dict[str, float]]:
    title = str(page["title"])
    rel_path = str(page["path"])
    tags = " ".join(page["tags"])
    summary = str(page["summary"])
    links = " ".join(page["links"])
    body_excerpt = str(page["body_excerpt"])

    explain: dict[str, float] = {}
    explain["title"] = count_occurrences(title, query) * 80
    explain["filename"] = count_occurrences(Path(rel_path).stem, query) * 60
    explain["path"] = count_occurrences(rel_path, query) * 20
    explain["tags"] = count_occurrences(tags, query) * 30
    explain["summary"] = count_occurrences(summary, query) * 16
    explain["links"] = count_occurrences(links, query) * 12
    explain["body_excerpt"] = count_occurrences(body_excerpt, query) * 4

    page_type = str(page.get("type", ""))
    title_matches = count_occurrences(title, query)
    if page_type == "industry" and title_matches:
        explain["type_priority"] = 40
    elif page_type in PRIMARY_TYPES and title_matches:
        explain["type_priority"] = 12
    elif page_type.endswith("event"):
        explain["type_priority"] = -20
    else:
        explain["type_priority"] = 0

    tier = str(page.get("tier", "C"))
    explain["tier"] = {"A": 8, "B": 4, "C": 1}.get(tier, 0)
    explain["inbound_links"] = min(int(page.get("inbound_links", 0)), 10) * 0.5
    score = sum(explain.values())
    return score, {key: value for key, value in explain.items() if value}


def build_search_pages() -> list[dict[str, object]]:
    scores = load_scores()
    pages: list[dict[str, object]] = []
    for path in scan_markdown_files():
        text = read_text(path)
        metadata, body = parse_frontmatter(text)
        rel_path = normalize_rel_path(path)
        score_record = scores.get(rel_path, {})
        title = str(metadata.get("name") or first_heading(body) or score_record.get("title") or path.stem)
        summary = str(score_record.get("summary") or summarize(body))
        links = sorted({match.group(1).strip() for match in LINK_RE.finditer(body)})
        tags = to_list(metadata.get("tags") or score_record.get("tags"))
        body_excerpt = clean_wiki_links(body[:1200])
        pages.append(
            {
                "path": rel_path,
                "title": title,
                "type": str(metadata.get("type") or score_record.get("type") or ""),
                "summary": summary,
                "tags": tags,
                "links": links,
                "body_excerpt": body_excerpt,
                "tier": str(score_record.get("tier", "C")),
                "inbound_links": int(score_record.get("inbound_links", 0) or 0),
                "content_hash": str(score_record.get("content_hash", "")),
            }
        )
    return pages


def search(query: str, limit: int = 8, type_filter: str | None = None) -> list[tuple[float, dict[str, float], dict[str, object]]]:
    results: list[tuple[float, dict[str, float], dict[str, object]]] = []
    for page in build_search_pages():
        if type_filter and str(page.get("type")) != type_filter:
            continue
        score, explain = score_page(page, query)
        if score > 0:
            results.append((score, explain, page))
    return sorted(results, key=lambda item: (-item[0], str(item[2]["path"])))[:limit]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Search the Nansha industry wiki.")
    parser.add_argument("query", nargs="+", help="Search terms.")
    parser.add_argument("--type", dest="type_filter", help="Only return pages with this frontmatter type.")
    parser.add_argument("--limit", type=int, default=8, help="Maximum number of results.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    parser.add_argument("--explain", action="store_true", help="Show score contribution by field.")
    args = parser.parse_args(argv)
    query = " ".join(args.query).strip()
    if not query:
        print("Usage: python .\\scripts\\search_wiki.py <query>")
        return 2

    results = search(query, limit=args.limit, type_filter=args.type_filter)
    if args.json:
        payload = {
            "query": query,
            "type_filter": args.type_filter,
            "results": [
                {
                    "rank": index,
                    "score": round(score, 2),
                    "explain": explain,
                    "title": page["title"],
                    "path": page["path"],
                    "type": page["type"],
                    "summary": page["summary"],
                    "content_hash": page.get("content_hash", ""),
                }
                for index, (score, explain, page) in enumerate(results, start=1)
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0 if results else 1

    print(f"Search query: {query}")
    if args.type_filter:
        print(f"Type filter: {args.type_filter}")
    print(f"Results: {len(results)}")
    print()

    if not results:
        print("No candidates found.")
        return 1

    for index, (score, explain, page) in enumerate(results, start=1):
        print(f"{index}. {page['title']}")
        print(f"   path: {page['path']}")
        print(f"   type: {page['type']}")
        print(f"   summary: {page['summary']}")
        print(f"   score: {score:.1f}")
        if args.explain:
            details = ", ".join(f"{key}={value:.1f}" for key, value in sorted(explain.items()))
            print(f"   explain: {details}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
