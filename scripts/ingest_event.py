import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


ROOT = Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "06_事件动态"
MEMORY_DIR = ROOT / "09_记忆"
SOURCE_STATE = MEMORY_DIR / "source_state.json"
LOG_FILE = MEMORY_DIR / "log.md"
INBOX_FILE = MEMORY_DIR / "inbox" / "2026-05-17.md"
HANDOFF_FILE = MEMORY_DIR / "handoff" / "2026-05-17.md"

NODE_DIRS = {
    "industries": ROOT / "01_产业体系",
    "companies": ROOT / "02_企业",
    "parks": ROOT / "04_园区与平台",
    "policies": ROOT / "03_政策",
    "technologies": ROOT / "05_技术",
}

REQUIRED_FIELDS = [
    "title",
    "event_date",
    "industries",
    "companies",
    "parks",
    "policies",
    "technologies",
    "source_name",
    "source_url",
    "confidence",
    "verification_status",
    "dedupe_key",
]


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def slugify(value):
    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", value.strip())
    value = re.sub(r"\s+", "-", value)
    value = re.sub(r"-{2,}", "-", value).strip("-")
    return value[:80] or "event"


def yaml_scalar(value):
    text = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{text}"'


def yaml_list(values):
    if not values:
        return "[]"
    return "[" + ", ".join(yaml_scalar(item) for item in values) + "]"


def wiki_link(name):
    return f"[[{name}]]"


def list_links(values):
    if not values:
        return "无"
    return "、".join(wiki_link(item) for item in values)


def load_events(path):
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    if isinstance(payload, dict):
        return [payload]
    if isinstance(payload, list):
        return payload
    raise ValueError("Input JSON must be an object or an array of objects.")


def validate_event(event):
    missing = [field for field in REQUIRED_FIELDS if field not in event]
    if missing:
        raise ValueError(f"Missing required fields for event {event.get('title', '<untitled>')}: {', '.join(missing)}")
    for field in ["industries", "companies", "parks", "policies", "technologies"]:
        if not isinstance(event[field], list):
            raise ValueError(f"{field} must be a list for event {event['title']}")
    if not event["dedupe_key"].strip():
        raise ValueError(f"dedupe_key cannot be empty for event {event['title']}")


def existing_dedupe_keys():
    keys = set()
    if not EVENT_DIR.exists():
        return keys
    for path in EVENT_DIR.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"(?m)^dedupe_key:\s*[\"']?([^\"'\n]+)[\"']?\s*$", text)
        if match:
            keys.add(match.group(1).strip())
    return keys


def find_existing_node(name, root):
    if not name:
        return None
    direct = root / f"{name}.md"
    if direct.exists():
        return direct
    if root.exists():
        for candidate in root.rglob(f"{name}.md"):
            return candidate
    return None


def ensure_placeholder(kind, name):
    root = NODE_DIRS[kind]
    existing = find_existing_node(name, root)
    if existing:
        return None
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{slugify(name)}.md"
    if path.exists():
        return None
    content = "\n".join([
        "---",
        f'type: "{kind[:-1] if kind.endswith("s") else kind}"',
        f"title: {yaml_scalar(name)}",
        'status: "placeholder"',
        f"created: {yaml_scalar(now_iso())}",
        "---",
        "",
        f"# {name}",
        "",
        "Phase 2 自动入库创建的最小占位页，待后续补充正式资料与来源核验。",
        "",
    ])
    path.write_text(content, encoding="utf-8")
    return path


def ensure_referenced_nodes(event):
    created = []
    for kind in NODE_DIRS:
        for name in event.get(kind, []):
            path = ensure_placeholder(kind, name)
            if path:
                created.append(path)
    return created


def event_markdown(event, created_at):
    summary = event.get("summary", "待补充动态摘要。")
    significance = event.get("significance", "待补充对南沙产业体系的意义。")
    follow_up = event.get("follow_up") or ["核验正式来源", "跟踪后续进展"]
    follow_up_lines = "\n".join(f"- {item}" for item in follow_up)
    return "\n".join([
        "---",
        f"type: {yaml_scalar(event.get('type', 'industry_event'))}",
        f"title: {yaml_scalar(event['title'])}",
        f"event_date: {yaml_scalar(event['event_date'])}",
        f"date: {yaml_scalar(event['event_date'])}",
        f"industries: {yaml_list(event['industries'])}",
        f"companies: {yaml_list(event['companies'])}",
        f"parks: {yaml_list(event['parks'])}",
        f"policies: {yaml_list(event['policies'])}",
        f"technologies: {yaml_list(event['technologies'])}",
        f"source_name: {yaml_scalar(event['source_name'])}",
        f"source_url: {yaml_scalar(event['source_url'])}",
        f"confidence: {yaml_scalar(event['confidence'])}",
        f"verification_status: {yaml_scalar(event['verification_status'])}",
        f"dedupe_key: {yaml_scalar(event['dedupe_key'])}",
        f"created: {yaml_scalar(created_at)}",
        "---",
        "",
        f"# {event['title']}",
        "",
        "## 动态摘要",
        "",
        summary,
        "",
        "## 结构化关联",
        "",
        f"- 产业：{list_links(event['industries'])}",
        f"- 企业：{list_links(event['companies'])}",
        f"- 园区与平台：{list_links(event['parks'])}",
        f"- 政策：{list_links(event['policies'])}",
        f"- 技术：{list_links(event['technologies'])}",
        "",
        "## 对南沙产业体系的意义",
        "",
        significance,
        "",
        "## 后续跟踪",
        "",
        follow_up_lines,
        "",
        "## 来源",
        "",
        f"- 来源名称：{event['source_name']}",
        f"- 来源链接：{event['source_url']}",
        f"- 核验状态：{event['verification_status']}",
        f"- 去重键：`{event['dedupe_key']}`",
        "",
    ])


def write_event(event):
    EVENT_DIR.mkdir(parents=True, exist_ok=True)
    created_at = now_iso()
    filename = f"{event['event_date']}-{slugify(event['title'])}.md"
    path = EVENT_DIR / filename
    counter = 2
    while path.exists():
        text = path.read_text(encoding="utf-8")
        if f'dedupe_key: "{event["dedupe_key"]}"' in text or f"dedupe_key: {event['dedupe_key']}" in text:
            return None
        path = EVENT_DIR / f"{event['event_date']}-{slugify(event['title'])}-{counter}.md"
        counter += 1
    path.write_text(event_markdown(event, created_at), encoding="utf-8")
    return path


def load_source_state():
    if not SOURCE_STATE.exists():
        return {}
    return json.loads(SOURCE_STATE.read_text(encoding="utf-8"))


def save_source_state(state):
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    SOURCE_STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def update_source_state(source_name, processed_count):
    state = load_source_state()
    entry = state.get(source_name, {})
    entry["processed_count"] = int(entry.get("processed_count", 0)) + processed_count
    entry["last_check"] = now_iso()
    entry["status"] = "ok"
    state[source_name] = entry
    save_source_state(state)


def append_log(created, skipped):
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    lines = [
        f"- {now_iso()} Phase 2 ingest: created={len(created)}, skipped={len(skipped)}, source=demo-manual"
    ]
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def write_daily_memory(created, skipped):
    (MEMORY_DIR / "inbox").mkdir(parents=True, exist_ok=True)
    (MEMORY_DIR / "handoff").mkdir(parents=True, exist_ok=True)
    created_lines = [f"- [[{path.stem}]]" for path in created] or ["- 无新增，全部命中去重。"]
    skipped_lines = [f"- {item['dedupe_key']}：{item['title']}" for item in skipped] or ["- 无"]
    inbox = "\n".join([
        "# 2026-05-17 Phase 2 入库收件箱",
        "",
        "## 新增事件",
        "",
        *created_lines,
        "",
        "## 去重跳过",
        "",
        *skipped_lines,
        "",
    ])
    handoff = "\n".join([
        "# 2026-05-17 Phase 2 Handoff",
        "",
        "## 已完成",
        "",
        f"- 本地产业动态入库：新增 {len(created)} 条，去重跳过 {len(skipped)} 条。",
        "- 维护 `source_state.json`、`log.md`、当日 inbox 与 handoff。",
        "",
        "## 下一阶段提示",
        "",
        "- Phase 3 可读取 `06_事件动态` 与 `09_记忆/source_state.json` 生成日报。",
        "- 当前样例来源为 demo-manual，正式使用前需要替换为真实来源并完成人工核验。",
        "",
    ])
    INBOX_FILE.write_text(inbox, encoding="utf-8")
    HANDOFF_FILE.write_text(handoff, encoding="utf-8")


def ingest(path, dry_run=False):
    events = load_events(path)
    keys = existing_dedupe_keys()
    created = []
    skipped = []
    placeholder_count = 0
    source_counts = {}
    for event in events:
        validate_event(event)
        if event["dedupe_key"] in keys:
            skipped.append(event)
            prefix = "dry-run skipped" if dry_run else "skipped"
            print(f"{prefix} {event['dedupe_key']} {event['title']}")
            continue
        if dry_run:
            created.append(EVENT_DIR / f"{event['event_date']}-{slugify(event['title'])}.md")
            print(f"dry-run would_create {event['dedupe_key']} {event['title']}")
            continue
        placeholders = ensure_referenced_nodes(event)
        placeholder_count += len(placeholders)
        output = write_event(event)
        if output:
            created.append(output)
            keys.add(event["dedupe_key"])
            source_counts[event["source_name"]] = source_counts.get(event["source_name"], 0) + 1
            print(f"created {output}")
        else:
            skipped.append(event)
            print(f"skipped {event['dedupe_key']} {event['title']}")
    if not dry_run and created:
        for source_name, count in source_counts.items():
            update_source_state(source_name, count)
        append_log(created, skipped)
        write_daily_memory(created, skipped)
    action = "dry-run summary" if dry_run else "summary"
    print(f"{action} created={len(created)} skipped={len(skipped)} placeholders={placeholder_count}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Ingest local Nansha industry events into the wiki.")
    parser.add_argument("--dry-run", action="store_true", help="Validate and report actions without writing files.")
    parser.add_argument("input_json", type=Path, help="Path to a JSON object or array of event objects.")
    args = parser.parse_args()
    return ingest(args.input_json, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
