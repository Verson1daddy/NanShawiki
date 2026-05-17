from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "06_事件动态"
REPORT_DIR = ROOT / "07_报告"
MEMORY_DIR = ROOT / "09_记忆"
LOG_FILE = MEMORY_DIR / "log.md"
INBOX_FILE = MEMORY_DIR / "inbox" / "2026-05-17.md"
HANDOFF_FILE = MEMORY_DIR / "handoff" / "2026-05-17.md"

LIST_FIELDS = {"industries", "companies", "parks", "policies", "technologies"}


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_scalar(value: str) -> object:
    value = value.strip()
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [str(parse_scalar(part.strip())) for part in split_inline_list(inner)]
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
    for raw_line in lines[1:end_index]:
        if ":" not in raw_line:
            continue
        key, value = raw_line.split(":", 1)
        key = key.strip()
        if key in LIST_FIELDS:
            parsed = parse_scalar(value)
            metadata[key] = parsed if isinstance(parsed, list) else [str(parsed)]
        else:
            metadata[key] = parse_scalar(value)
    return metadata, "\n".join(lines[end_index + 1 :]).strip()


def as_list(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if value is None:
        return []
    text = str(value).strip()
    return [text] if text else []


def wiki_link(value: str) -> str:
    return f"[[{value}]]"


def links(values: list[str]) -> str:
    return "、".join(wiki_link(value) for value in values) if values else "无"


def event_link(path: Path) -> str:
    return wiki_link(path.stem)


def extract_summary(body: str) -> str:
    match = re.search(r"## 动态摘要\s+(.+?)(?:\n## |\Z)", body, re.S)
    source = match.group(1) if match else body
    lines = [line.strip("- ").strip() for line in source.splitlines() if line.strip()]
    text = re.sub(r"\s+", " ", " ".join(lines)).strip()
    return text[:220] if text else "暂无摘要。"


def load_events(date: str) -> list[dict[str, object]]:
    events: list[dict[str, object]] = []
    if not EVENT_DIR.exists():
        return events
    for path in sorted(EVENT_DIR.glob(f"{date}-*.md")):
        text = path.read_text(encoding="utf-8")
        metadata, body = parse_frontmatter(text)
        event_date = str(metadata.get("event_date") or metadata.get("date") or "")
        if event_date != date:
            continue
        metadata["path"] = path
        metadata["summary"] = extract_summary(body)
        events.append(metadata)
    return events


def report_path(date: str) -> Path:
    return REPORT_DIR / f"{date}-南沙区产业动态日报.md"


def render_distribution(events: list[dict[str, object]]) -> str:
    counter: Counter[str] = Counter()
    for event in events:
        counter.update(as_list(event.get("industries")))
    if not counter:
        return "- 暂无事件。"
    return "\n".join(f"- {wiki_link(name)}：{count} 条" for name, count in counter.most_common())


def render_key_events(events: list[dict[str, object]]) -> str:
    blocks: list[str] = []
    for index, event in enumerate(events, start=1):
        path = event["path"]
        assert isinstance(path, Path)
        blocks.append(
            "\n".join(
                [
                    f"{index}. {event_link(path)}",
                    f"   - 摘要：{event['summary']}",
                    f"   - 涉及产业：{links(as_list(event.get('industries')))}",
                    f"   - 关联企业：{links(as_list(event.get('companies')))}",
                    f"   - 园区/平台：{links(as_list(event.get('parks')))}",
                    f"   - 相关政策：{links(as_list(event.get('policies')))}",
                    f"   - 关键技术：{links(as_list(event.get('technologies')))}",
                ]
            )
        )
    return "\n\n".join(blocks) if blocks else "暂无重点动态。"


def render_company_and_park(events: list[dict[str, object]]) -> str:
    companies = sorted({item for event in events for item in as_list(event.get("companies"))})
    parks = sorted({item for event in events for item in as_list(event.get("parks"))})
    return "\n".join(
        [
            f"- 企业动向：{links(companies)}",
            f"- 园区/平台动向：{links(parks)}",
        ]
    )


def render_policy_signals(events: list[dict[str, object]]) -> str:
    policies = sorted({item for event in events for item in as_list(event.get("policies"))})
    technologies = sorted({item for event in events for item in as_list(event.get("technologies"))})
    return "\n".join(
        [
            f"- 政策信号：{links(policies)}",
            f"- 技术/场景信号：{links(technologies)}",
        ]
    )


def render_verification(events: list[dict[str, object]]) -> str:
    lines: list[str] = []
    for event in events:
        status = str(event.get("verification_status") or "pending")
        if status == "verified":
            continue
        path = event["path"]
        assert isinstance(path, Path)
        lines.append(
            f"- {event_link(path)}：`{status}`，需核验来源 {event.get('source_url', '')}"
        )
    return "\n".join(lines) if lines else "- 今日事件均已标记为 verified。"


def render_sources(events: list[dict[str, object]]) -> str:
    lines: list[str] = []
    seen: set[str] = set()
    for event in events:
        url = str(event.get("source_url") or "").strip()
        name = str(event.get("source_name") or "未命名来源").strip()
        key = f"{name}|{url}"
        if not url or key in seen:
            continue
        seen.add(key)
        lines.append(f"- [{name}]({url})")
    return "\n".join(lines) if lines else "- 暂无来源 URL。"


def render_evidence_findings(events: list[dict[str, object]]) -> str:
    lines = []
    for event in events:
        path = event["path"]
        assert isinstance(path, Path)
        lines.append(
            f"- {event_link(path)} 支持“{links(as_list(event.get('industries')))} 有新增动态”这一事实；来源：{event.get('source_url', '')}；核验状态：`{event.get('verification_status', 'pending')}`。"
        )
    return "\n".join(lines) if lines else "- 暂无证据化发现。"


def render_non_obvious_insight(events: list[dict[str, object]]) -> str:
    industries = {item for event in events for item in as_list(event.get("industries"))}
    parks = {item for event in events for item in as_list(event.get("parks"))}
    policies = {item for event in events for item in as_list(event.get("policies"))}
    return (
        f"今日样例并不是单点企业新闻，而是同时触发 {len(industries)} 个产业、"
        f"{len(parks)} 个园区/平台和 {len(policies)} 类政策节点。对演示而言，价值不在“新闻数量”，"
        "而在每条动态都能被编译成产业、空间载体、政策工具和技术场景之间的关系。"
    )


def render_recommended_actions(events: list[dict[str, object]]) -> str:
    pending = [
        event
        for event in events
        if str(event.get("verification_status") or "") != "verified"
    ]
    actions = [
        "- 优先把 `demo-manual` 来源替换为政府官网、园区发布或企业公告。",
        "- 对待核验事件补充项目阶段、投资额、建设周期和主管部门口径。",
        "- 将已确认事件反向更新到对应产业页的“最新动态”章节。",
        "- 用 `python .\\scripts\\search_wiki.py --json --explain 智能网联` 给后续 agent 提供可解释检索结果。",
    ]
    if pending:
        actions.insert(0, f"- 今日共有 {len(pending)} 条事件仍需人工核验，不能作为正式事实发布。")
    return "\n".join(actions)


def render_limitations(events: list[dict[str, object]]) -> str:
    source_names = {str(event.get("source_name") or "") for event in events}
    limitations = [
        "- 当前日报基于本地事件页生成，不等同于实时互联网监测。",
        "- 当前样例来源包含 `example.com`，仅用于比赛演示链路。",
        "- 自动研判只基于事件中的结构化字段，不能替代官方统计、项目台账或人工核验。",
    ]
    if "demo-manual" in source_names:
        limitations.append("- 存在 `demo-manual` 来源，因此所有相关事件默认保持 `pending_manual_verification`。")
    return "\n".join(limitations)


def render_report(date: str, events: list[dict[str, object]]) -> str:
    created = now_iso()
    event_count = len(events)
    industry_count = len({item for event in events for item in as_list(event.get("industries"))})
    overview = f"今日新增产业动态 {event_count} 条，涉及 {industry_count} 个产业方向。样例数据用于演示每日更新链路，正式使用前需完成官方来源核验。"
    analysis = "今日动态集中体现“产业场景 + 园区载体 + 政策支撑”的编译路径：事件进入 Wiki 后，可通过产业、企业、园区、政策和技术节点形成可追溯图谱，并支撑后续招商研判。"
    return "\n".join(
        [
            "---",
            "type: report",
            f"name: {date} 南沙区产业动态日报",
            f"date: {date}",
            "region: 南沙",
            "tags: [南沙, 日报, 产业报告]",
            "generated_from: 06_事件动态",
            f"created: {created}",
            "---",
            "",
            f"# {date} 南沙区产业动态日报",
            "",
            "## 执行摘要",
            f"- 结论：今日产业 Wiki 新增/纳入 {event_count} 条动态，覆盖 {industry_count} 个产业方向。",
            "- 价值：动态已被编译为事件、产业、企业、园区、政策和技术之间的可检索关系。",
            "- 置信边界：当前样例仍需人工核验，报告中的事实不应脱离来源链接单独使用。",
            "",
            "## 今日概览",
            overview,
            "",
            "## 证据化发现",
            render_evidence_findings(events),
            "",
            "## 重点动态",
            render_key_events(events),
            "",
            "## 涉及产业分布",
            render_distribution(events),
            "",
            "## 企业与园区动向",
            render_company_and_park(events),
            "",
            "## 政策与平台信号",
            render_policy_signals(events),
            "",
            "## 初步研判",
            analysis,
            "",
            "## 非显而易见洞察",
            render_non_obvious_insight(events),
            "",
            "## 建议行动",
            render_recommended_actions(events),
            "",
            "## 局限与取舍",
            render_limitations(events),
            "",
            "## 待核验事项",
            render_verification(events),
            "",
            "## 来源列表",
            render_sources(events),
            "",
            "## 关联检索入口",
            "- 运行 `python .\\scripts\\search_wiki.py 智能网联` 查看产业主节点与事件联动。",
            "- 运行 `python .\\scripts\\search_wiki.py 庆盛` 查看园区相关节点。",
            "- 打开 [[南沙8+2+3现代化产业体系]] 回到总览。",
            "",
        ]
    )


def append_section(path: Path, heading: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    marker = f"## {heading}"
    if marker in existing:
        existing = existing.split(marker)[0].rstrip() + "\n\n"
    path.write_text(existing + marker + "\n\n" + body.rstrip() + "\n", encoding="utf-8")


def update_memory(date: str, output: Path, events: list[dict[str, object]]) -> None:
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    log = LOG_FILE.read_text(encoding="utf-8") if LOG_FILE.exists() else "# 记忆索引日志\n"
    log += f"\n- {now_iso()} Phase 3 report: date={date}, events={len(events)}, output={output.relative_to(ROOT).as_posix()}\n"
    LOG_FILE.write_text(log, encoding="utf-8")
    verification_body = "\n".join(
        f"- {event_link(event['path'])}：{event.get('verification_status', 'pending')}，{event.get('source_url', '')}"
        for event in events
        if str(event.get("verification_status") or "") != "verified"
    ) or "- 暂无待核验事项。"
    append_section(INBOX_FILE, "Phase 3 日报待核验事项", verification_body)
    append_section(
        HANDOFF_FILE,
        "Phase 3 日报生成",
        "\n".join(
            [
                f"- 已生成日报：[[{output.stem}]]",
                f"- 纳入事件数：{len(events)}",
                "- 下一步：如接入真实来源，优先把 demo-manual 替换为官方来源并更新核验状态。",
            ]
        ),
    )


def generate(date: str, dry_run: bool) -> int:
    events = load_events(date)
    if not events:
        print(f"No events found for {date}.")
        return 1
    output = report_path(date)
    if dry_run:
        print(f"dry-run report_path={output.relative_to(ROOT)} events={len(events)}")
        return 0
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    output.write_text(render_report(date, events), encoding="utf-8")
    update_memory(date, output, events)
    print(f"report written: {output.relative_to(ROOT)}")
    print(f"events included: {len(events)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a Nansha daily industry report.")
    parser.add_argument("--date", required=True, help="Date in YYYY-MM-DD format.")
    parser.add_argument("--dry-run", action="store_true", help="Print target report without writing files.")
    args = parser.parse_args()
    return generate(args.date, args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
