#!/usr/bin/env python3
"""Deterministic CLI helper for the wf-pipeline Antigravity plugin.

Commands:
  init <slug> [--mode auto|greenfield|brownfield] [--stack s1,s2] [--root DIR]
  index <slug> [--root DIR]
  check <slug> <stage> [--strict] [--root DIR]
  set-stage <slug> <stage> <status> [--root DIR]
  status [--root DIR]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STAGES = [
    "discover",
    "business-flow",
    "architect",
    "mockup",
    "project-task",
    "build",
    "verify",
    "ship",
]

STAGE_FILES = {
    "discover": "01-discovery-log.md",
    "business-flow": "02-spec.md",
    "architect": "03-architecture.md",
    "mockup": "mockup",
    "project-task": "04-tasks.md",
    "verify": "05-verify-report.md",
    "ship": "06-ship-summary.md",
}

STAGE_PREREQS = {
    "discover": [],
    "business-flow": ["01-discovery-log.md"],
    "architect": ["01-discovery-log.md", "02-spec.md"],
    "mockup": ["02-spec.md", "03-architecture.md"],
    "project-task": ["02-spec.md", "03-architecture.md"],
    "build": ["03-architecture.md", "04-tasks.md"],
    "verify": ["02-spec.md", "04-tasks.md"],
    "ship": ["05-verify-report.md"],
}

ID_PATTERNS = {
    "D": re.compile(r"\b(D-\d{2,4})\b"),
    "BF": re.compile(r"\b(BF-\d{2,4})\b"),
    "FR": re.compile(r"\b(FR-\d{2,4})\b"),
    "BR": re.compile(r"\b(BR-\d{2,4})\b"),
    "AC": re.compile(r"\b(AC-\d{2,4})\b"),
    "TS": re.compile(r"\b(TS-\d{2,4})\b"),
    "T": re.compile(r"\b(T-\d{2,4})\b"),
}

TABLE_ROW_RE = re.compile(r"^\|\s*`?((?:D|BF|FR|BR|AC|TS|T)-\d{2,4})`?\s*\|(.+)$")
HEADING_ID_RE = re.compile(r"^#{2,4}\s+`?((?:D|BF|FR|BR|AC|TS|T)-\d{2,4})`?\s*[:\-–—]?\s*(.+)$")
TASK_LINE_RE = re.compile(r"^\s*-\s*\[( |x|X)\]\s*`?(T-\d{2,4})`?\s*[:\-–—]?\s*(.+)$")
COVERAGE_ROW_RE = re.compile(r"^\|\s*`?(K-\d{2,4})`?\s*\|\s*([^|]+?)\s*\|\s*`?([A-Za-z/]+)`?\s*\|")
LOG_STATUS_RE = re.compile(r"\*\*Status\*\*\s*:\s*`?([A-Za-z]+)`?")


def discovery_status(path: Path) -> dict[str, Any]:
    """Parse 01-discovery-log.md and report whether discovery grilling is complete.

    Complete means: header `**Status**: FINAL` AND every Knowledge Coverage row (`K-*`)
    is `RESOLVED` or `N/A` AND at least one coverage row exists.
    """
    if not path.is_file():
        return {"status": "MISSING", "coverage": [], "open": [], "complete": False}
    text = path.read_text(encoding="utf-8", errors="ignore")
    m = LOG_STATUS_RE.search(text)
    status = m.group(1).upper() if m else "DRAFT"
    coverage = []
    for line in text.splitlines():
        row = COVERAGE_ROW_RE.match(line)
        if row:
            coverage.append({"id": row.group(1), "dimension": row.group(2).strip(), "status": row.group(3).upper()})
    open_ids = [c["id"] for c in coverage if c["status"] not in ("RESOLVED", "N/A")]
    complete = status == "FINAL" and bool(coverage) and not open_ids
    return {"status": status, "coverage": coverage, "open": open_ids, "complete": complete}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def workflows_root(root: Path) -> Path:
    return root / "docs" / "workflows"


def detect_mode(root: Path) -> str:
    ignore = {".git", "docs", ".agents", ".gemini", ".vscode", ".idea", "node_modules", "__pycache__"}
    code_markers = {
        "package.json", "pom.xml", "build.gradle", "build.gradle.kts", "composer.json",
        "pyproject.toml", "requirements.txt", "go.mod", "Cargo.toml", "Makefile", "src", "app",
    }
    if not root.exists():
        return "greenfield"
    entries = {p.name for p in root.iterdir() if p.name not in ignore}
    if entries & code_markers:
        return "brownfield"
    return "greenfield"


def detect_stack(root: Path) -> list[str]:
    stack: list[str] = []
    if not root.exists():
        return stack

    resolved = str(root.resolve())
    if "OJT_AVANTRADE" in resolved or "avantrade" in resolved.lower():
        stack.append("avantrade")
    if (root / "graphify-out").is_dir():
        stack.append("graphify")
    if (root / "sonar-project.properties").is_file():
        stack.append("sonarqube")
    if (root / "playwright.config.ts").is_file() or (root / "playwright.config.js").is_file():
        stack.append("playwright")

    pkg = root / "package.json"
    if pkg.is_file():
        stack.append("node")
        try:
            text = pkg.read_text(encoding="utf-8", errors="ignore").lower()
            if '"react"' in text:
                stack.append("react")
            if '"next"' in text:
                stack.append("nextjs")
            if '"vite"' in text:
                stack.append("vite")
            if '"typescript"' in text or (root / "tsconfig.json").is_file():
                stack.append("typescript")
        except OSError:
            pass

    if (root / "pom.xml").is_file() or (root / "build.gradle").is_file() or (root / "build.gradle.kts").is_file():
        stack.append("java-spring")
    if (root / "composer.json").is_file() and (root / "artisan").is_file():
        stack.append("laravel")
    if (root / "pyproject.toml").is_file() or (root / "requirements.txt").is_file():
        stack.append("python")
    if (root / "go.mod").is_file():
        stack.append("go")
    if (root / "Cargo.toml").is_file():
        stack.append("rust")

    return sorted(set(stack))


def load_state(wf_dir: Path) -> dict[str, Any]:
    state_path = wf_dir / "state.json"
    if state_path.is_file():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {}


def save_state(wf_dir: Path, state: dict[str, Any]) -> None:
    state["updated_at"] = utc_now()
    (wf_dir / "state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def extract_items(path: Path, allowed_prefixes: tuple[str, ...]) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    items: dict[str, dict[str, Any]] = {}
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    for lineno, line in enumerate(lines, start=1):
        m_task = TASK_LINE_RE.match(line)
        if m_task and "T" in allowed_prefixes:
            done = m_task.group(1).lower() == "x"
            item_id = m_task.group(2)
            title = m_task.group(3).strip()
            refs = sorted({ref for p in ID_PATTERNS.values() for ref in p.findall(line) if ref != item_id})
            items[item_id] = {
                "id": item_id,
                "prefix": "T",
                "title": title,
                "status": "DONE" if done else "PENDING",
                "refs": refs,
                "source": f"{path.name}#L{lineno}",
            }
            continue

        m_row = TABLE_ROW_RE.match(line)
        if m_row:
            item_id = m_row.group(1)
            prefix = item_id.split("-")[0]
            if prefix not in allowed_prefixes:
                continue
            cols = [c.strip() for c in m_row.group(2).strip().rstrip("|").split("|")]
            title = cols[0] if cols else ""
            upper_line = line.upper()
            status = "SUPERSEDED" if "SUPERSEDED" in upper_line else "ACTIVE"
            refs = sorted({ref for p in ID_PATTERNS.values() for ref in p.findall(line) if ref != item_id})
            items.setdefault(item_id, {
                "id": item_id,
                "prefix": prefix,
                "title": title,
                "status": status,
                "refs": refs,
                "source": f"{path.name}#L{lineno}",
            })
            continue

        m_head = HEADING_ID_RE.match(line)
        if m_head:
            item_id = m_head.group(1)
            prefix = item_id.split("-")[0]
            if prefix not in allowed_prefixes:
                continue
            title = m_head.group(2).strip()
            status = "SUPERSEDED" if "SUPERSEDED" in line.upper() else "ACTIVE"
            refs = sorted({ref for p in ID_PATTERNS.values() for ref in p.findall(line) if ref != item_id})
            items.setdefault(item_id, {
                "id": item_id,
                "prefix": prefix,
                "title": title,
                "status": status,
                "refs": refs,
                "source": f"{path.name}#L{lineno}",
            })
    return list(items.values())


def infer_next_command(stages: dict[str, str]) -> str:
    for stage in STAGES:
        st = stages.get(stage, "pending")
        if st in ("pending", "in_progress"):
            if stage == "mockup":
                continue
            return f"/wf-{stage}"
    return "COMPLETE"


def rebuild_global_index(root: Path) -> None:
    wf_root = workflows_root(root)
    wf_root.mkdir(parents=True, exist_ok=True)
    rows: list[str] = []
    for child in sorted(wf_root.iterdir()):
        if not child.is_dir() or child.name.startswith("_"):
            continue
        state = load_state(child)
        if not state:
            continue
        slug = state.get("slug", child.name)
        mode = state.get("mode", "unknown")
        stages = state.get("stages", {})
        done_count = sum(1 for s in STAGES if stages.get(s) == "done")
        next_cmd = infer_next_command(stages)
        counts = state.get("counts", {})
        summary = (
            f"D:{counts.get('D', 0)} "
            f"BF:{counts.get('BF', 0)} "
            f"FR:{counts.get('FR', 0)} "
            f"TS:{counts.get('TS', 0)} "
            f"T:{counts.get('T_done', 0)}/{counts.get('T', 0)}"
        )
        rows.append(
            f"| `{slug}` | {mode} | {done_count}/{len(STAGES)} | `{summary}` | `{next_cmd}` | [index.md](./{slug}/index.md) |"
        )

    lines = [
        "# Workflow Index",
        "",
        f"> Auto-generated by `wf_cli.py` at `{utc_now()}`. Read this first to locate active workflows.",
        "",
        "| Slug | Mode | Stages Done | Traceability | Next Step | Index |",
        "|---|---|---|---|---|---|",
    ]
    if rows:
        lines.extend(rows)
    else:
        lines.append("| *(none yet)* | - | 0/8 | - | `/wf-discover` | - |")
    lines.append("")
    (wf_root / "_index.md").write_text("\n".join(lines), encoding="utf-8")


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    slug = re.sub(r"[^a-z0-9\-]+", "-", args.slug.lower()).strip("-")
    if not slug:
        print("Error: invalid slug", file=sys.stderr)
        return 1

    wf_dir = workflows_root(root) / slug
    wf_dir.mkdir(parents=True, exist_ok=True)
    state_path = wf_dir / "state.json"

    if state_path.is_file():
        state = load_state(wf_dir)
        print(f"Workflow '{slug}' already initialized at {wf_dir}")
    else:
        mode = detect_mode(root) if args.mode == "auto" else args.mode
        stack = (
            [s.strip() for s in args.stack.split(",") if s.strip()]
            if args.stack
            else detect_stack(root)
        )
        state = {
            "slug": slug,
            "mode": mode,
            "detected_stack": stack,
            "spec_version": "0.1",
            "created_at": utc_now(),
            "updated_at": utc_now(),
            "stages": {s: "pending" for s in STAGES},
            "counts": {"D": 0, "BF": 0, "FR": 0, "BR": 0, "AC": 0, "TS": 0, "T": 0, "T_done": 0},
        }
        save_state(wf_dir, state)
        print(f"Initialized workflow '{slug}' (mode={mode}, stack={stack}) at {wf_dir}")

    cmd_index(argparse.Namespace(slug=slug, root=str(root)))
    return 0


def cmd_index(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    wf_dir = workflows_root(root) / args.slug
    if not wf_dir.is_dir():
        print(f"Error: workflow directory not found: {wf_dir}", file=sys.stderr)
        return 1

    state = load_state(wf_dir)
    if not state:
        state = {
            "slug": args.slug,
            "mode": detect_mode(root),
            "detected_stack": detect_stack(root),
            "spec_version": "0.1",
            "created_at": utc_now(),
            "stages": {s: "pending" for s in STAGES},
        }

    decisions = extract_items(wf_dir / "01-discovery-log.md", ("D",))
    spec_items = extract_items(wf_dir / "02-spec.md", ("BF", "FR", "BR", "AC"))
    tsd_items = extract_items(wf_dir / "03-architecture.md", ("TS",))
    tasks = extract_items(wf_dir / "04-tasks.md", ("T",))

    by_prefix: dict[str, list[dict[str, Any]]] = {"D": decisions, "BF": [], "FR": [], "BR": [], "AC": [], "TS": tsd_items, "T": tasks}
    for it in spec_items:
        by_prefix[it["prefix"]].append(it)

    # Traceability gap check: FR-* and AC-* referenced in 04-tasks.md
    tasks_text = (wf_dir / "04-tasks.md").read_text(encoding="utf-8", errors="ignore") if (wf_dir / "04-tasks.md").is_file() else ""
    referenced_in_tasks = set(ID_PATTERNS["FR"].findall(tasks_text)) | set(ID_PATTERNS["AC"].findall(tasks_text))
    missing_in_tasks = [
        it["id"]
        for it in (by_prefix["FR"] + by_prefix["AC"])
        if it["status"] == "ACTIVE" and tasks_text and it["id"] not in referenced_in_tasks
    ]

    # Auto-infer stage presence without overwriting explicit 'done'/'skipped'
    stages = state.setdefault("stages", {s: "pending" for s in STAGES})
    disc = discovery_status(wf_dir / "01-discovery-log.md")
    for st_name, rel in STAGE_FILES.items():
        target = wf_dir / rel
        exists = target.is_dir() and any(target.iterdir()) if rel == "mockup" else target.is_file()
        if st_name == "discover":
            # Discovery is only done when grilling is complete (issue #1).
            if disc["complete"] and stages.get(st_name) in ("pending", "in_progress"):
                stages[st_name] = "done"
            elif exists and not disc["complete"] and stages.get(st_name) in ("pending", "done"):
                stages[st_name] = "in_progress"
            continue
        if exists and stages.get(st_name) == "pending":
            stages[st_name] = "done"

    t_done = sum(1 for t in tasks if t["status"] == "DONE")
    state["counts"] = {
        "D": len(decisions),
        "BF": len(by_prefix["BF"]),
        "FR": len(by_prefix["FR"]),
        "BR": len(by_prefix["BR"]),
        "AC": len(by_prefix["AC"]),
        "TS": len(tsd_items),
        "T": len(tasks),
        "T_done": t_done,
    }
    save_state(wf_dir, state)

    # Render per-workflow index.md
    lines = [
        f"# Workflow Index: `{args.slug}`",
        "",
        f"- **Mode**: `{state.get('mode')}` | **Stack**: `{', '.join(state.get('detected_stack', [])) or 'generic'}` | **Updated**: `{utc_now()}`",
        f"- **Next Recommended Step**: `{infer_next_command(stages)}`",
        "",
        "## Stage Progress",
        "",
        "| Stage | Status | Artifact |",
        "|---|---|---|",
    ]
    for st in STAGES:
        art = STAGE_FILES.get(st, "-")
        art_link = f"[{art}](./{art})" if art != "-" and (wf_dir / art).exists() else art
        lines.append(f"| `/wf-{st}` | `{stages.get(st, 'pending')}` | {art_link} |")

    def render_table(heading: str, items: list[dict[str, Any]]) -> None:
        lines.extend(["", f"## {heading}", ""])
        if not items:
            lines.append("_None recorded yet._")
            return
        lines.extend(["| ID | Status | Summary | Refs | Source |", "|---|---|---|---|---|"])
        for it in items:
            refs = ", ".join(f"`{r}`" for r in it["refs"]) or "-"
            safe_title = it["title"].replace("|", "\\|")
            lines.append(f"| `{it['id']}` | `{it['status']}` | {safe_title} | {refs} | `{it['source']}` |")

    lines.extend(["", "## Knowledge Coverage (`K-*`)", ""])
    if disc["coverage"]:
        lines.append(f"- **Discovery Log Status**: `{disc['status']}` | **Open**: {', '.join(f'`{x}`' for x in disc['open']) or 'none'}")
        lines.extend(["", "| ID | Dimension | Status |", "|---|---|---|"])
        for c in disc["coverage"]:
            lines.append(f"| `{c['id']}` | {c['dimension']} | `{c['status']}` |")
    else:
        lines.append("_No coverage table recorded yet._")

    render_table("Decisions (`D-*`)", by_prefix["D"])
    render_table("Business Flows (`BF-*`)", by_prefix["BF"])
    render_table("Functional Requirements (`FR-*`)", by_prefix["FR"])
    render_table("Business Rules (`BR-*`)", by_prefix["BR"])
    render_table("Acceptance Criteria (`AC-*`)", by_prefix["AC"])
    render_table("Technical Specs / TSD (`TS-*`)", by_prefix["TS"])
    render_table("Project Tasks (`T-*`)", by_prefix["T"])

    if missing_in_tasks:
        lines.extend([
            "",
            "## Traceability Gaps (Needs Attention)",
            "",
            f"- Spec items not yet referenced in `04-tasks.md`: {', '.join(f'`{x}`' for x in missing_in_tasks)}",
        ])

    lines.append("")
    (wf_dir / "index.md").write_text("\n".join(lines), encoding="utf-8")
    rebuild_global_index(root)
    print(
        f"Indexed '{args.slug}': D={len(decisions)}, BF={len(by_prefix['BF'])}, "
        f"FR={len(by_prefix['FR'])}, BR={len(by_prefix['BR'])}, AC={len(by_prefix['AC'])}, "
        f"TS={len(tsd_items)}, T={t_done}/{len(tasks)}"
        + (f" | GAPS: {missing_in_tasks}" if missing_in_tasks else " | GAPS: 0")
        + (f" | DISCOVERY: {disc['status']} open={disc['open']}" if disc["status"] != "MISSING" else "")
    )
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    wf_dir = workflows_root(root) / args.slug
    stage = args.stage.removeprefix("wf-")
    if stage not in STAGE_PREREQS:
        print(f"Error: unknown stage '{args.stage}'. Valid: {', '.join(STAGES)}", file=sys.stderr)
        return 1

    prereqs = STAGE_PREREQS[stage]
    missing: list[str] = []
    print(f"Gate check for '{args.slug}' -> /wf-{stage}:")
    for req in prereqs:
        exists = (wf_dir / req).exists()
        status = "OK" if exists else "MISSING (soft-gate)"
        print(f"  - {req}: {status}")
        if not exists:
            missing.append(req)

    if not prereqs:
        print("  - (no prerequisites)")

    if stage != "discover" and (wf_dir / "01-discovery-log.md").is_file():
        disc = discovery_status(wf_dir / "01-discovery-log.md")
        if disc["complete"]:
            print("  - discovery grilling: COMPLETE")
        else:
            print(
                f"  - discovery grilling: INCOMPLETE (status={disc['status']}, open={disc['open'] or 'no coverage table'})"
                " -> resume /wf-discover before locking downstream specs"
            )
            missing.append("discovery-complete")

    if missing and args.strict:
        return 2
    return 0


def cmd_set_stage(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    wf_dir = workflows_root(root) / args.slug
    stage = args.stage.removeprefix("wf-")
    if stage not in STAGES:
        print(f"Error: unknown stage '{args.stage}'", file=sys.stderr)
        return 1
    if args.status not in ("pending", "in_progress", "done", "skipped"):
        print("Error: status must be pending|in_progress|done|skipped", file=sys.stderr)
        return 1
    state = load_state(wf_dir)
    if not state:
        print(f"Error: workflow '{args.slug}' not initialized", file=sys.stderr)
        return 1
    if stage == "discover" and args.status == "done":
        disc = discovery_status(wf_dir / "01-discovery-log.md")
        if not disc["complete"]:
            print(
                "Refused: discovery grilling is not complete "
                f"(status={disc['status']}, open={disc['open'] or 'no coverage table'}). "
                "Keep grilling until every K-* row is RESOLVED or N/A and set **Status**: FINAL.",
                file=sys.stderr,
            )
            return 2
    state.setdefault("stages", {})[stage] = args.status
    save_state(wf_dir, state)
    cmd_index(argparse.Namespace(slug=args.slug, root=str(root)))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    wf_root = workflows_root(root)
    if not wf_root.is_dir():
        print("No workflows found (docs/workflows/ does not exist yet). Run /wf-discover to start.")
        return 0
    rebuild_global_index(root)
    print((wf_root / "_index.md").read_text(encoding="utf-8"))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="wf-pipeline workflow state & traceability CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a new workflow slug")
    p_init.add_argument("slug")
    p_init.add_argument("--mode", choices=["auto", "greenfield", "brownfield"], default="auto")
    p_init.add_argument("--stack", default="")
    p_init.add_argument("--root", default=".")
    p_init.set_defaults(func=cmd_init)

    p_idx = sub.add_parser("index", help="Index IDs and rebuild index.md + _index.md")
    p_idx.add_argument("slug")
    p_idx.add_argument("--root", default=".")
    p_idx.set_defaults(func=cmd_index)

    p_chk = sub.add_parser("check", help="Check stage prerequisites (soft-gate by default)")
    p_chk.add_argument("slug")
    p_chk.add_argument("stage")
    p_chk.add_argument("--strict", action="store_true")
    p_chk.add_argument("--root", default=".")
    p_chk.set_defaults(func=cmd_check)

    p_set = sub.add_parser("set-stage", help="Update a stage status")
    p_set.add_argument("slug")
    p_set.add_argument("stage")
    p_set.add_argument("status")
    p_set.add_argument("--root", default=".")
    p_set.set_defaults(func=cmd_set_stage)

    p_st = sub.add_parser("status", help="List all workflows and their progress")
    p_st.add_argument("--root", default=".")
    p_st.set_defaults(func=cmd_status)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
