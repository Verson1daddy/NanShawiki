import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "06_事件动态"
SAMPLE_EVENTS = ROOT / "scripts" / "sample_events.json"
INGEST_SCRIPT = ROOT / "scripts" / "ingest_event.py"
STATE_FILES = [
    ROOT / "09_记忆" / "source_state.json",
    ROOT / "09_记忆" / "log.md",
    ROOT / "09_记忆" / "inbox" / "2026-05-17.md",
    ROOT / "09_记忆" / "handoff" / "2026-05-17.md",
]

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def event_pages():
    if not EVENT_DIR.exists():
        return []
    return sorted(EVENT_DIR.rglob("*.md"))


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---", text, flags=re.DOTALL)
    if not match:
        return {}
    data = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def fail(message):
    print(f"FAIL {message}")
    return 1


def snapshot(paths):
    return {path: path.read_bytes() if path.exists() else None for path in paths}


def main():
    before = event_pages()
    if len(before) < 3:
        return fail(f"expected at least 3 event pages, found {len(before)}")

    missing = []
    for path in before:
        fm = frontmatter(path.read_text(encoding="utf-8"))
        for key in ["dedupe_key", "source_url", "verification_status"]:
            if not fm.get(key):
                missing.append(f"{path.name}:{key}")
    if missing:
        return fail("missing required frontmatter: " + ", ".join(missing))

    before_state = snapshot(STATE_FILES)
    result = subprocess.run(
        [sys.executable, str(INGEST_SCRIPT), "--dry-run", str(SAMPLE_EVENTS)],
        cwd=str(ROOT),
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    print(result.stdout.strip())
    if result.stderr.strip():
        print(result.stderr.strip())
    if result.returncode != 0:
        return fail(f"dedupe rerun returned {result.returncode}")

    after = event_pages()
    if len(after) != len(before):
        return fail(f"dedupe rerun changed event count: before={len(before)} after={len(after)}")
    after_state = snapshot(STATE_FILES)
    if after_state != before_state:
        changed = [str(path.relative_to(ROOT)) for path in STATE_FILES if after_state.get(path) != before_state.get(path)]
        return fail("dry-run validation changed state files: " + ", ".join(changed))

    print(f"PASS phase2 ingest validation: event_pages={len(after)}, dedupe_stable=true, dry_run_clean=true")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
