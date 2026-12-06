from __future__ import annotations

from collections import Counter
from pathlib import Path

from autodev.memory import RunMemory


def generate_report(run_dir: Path) -> Path:
    memory = RunMemory(run_dir)
    state = memory.read_state()
    records = memory.history()
    accepted = sum(record.get("verdict") == "ACCEPTED" for record in records)
    rejected = sum(record.get("verdict") == "REJECTED" for record in records)
    reasons = Counter(reason for record in records for reason in record.get("reasons", []))
    build = state.get("build", {})
    total_tokens = (
        build.get("prompt_tokens", 0) + build.get("completion_tokens", 0)
        + sum(r.get("prompt_tokens", 0) + r.get("completion_tokens", 0) for r in records)
    )
    total_seconds = build.get("seconds", 0.0) + sum(r.get("seconds", 0.0) for r in records)
    lines = [
        "# Autodev Run Report", "",
        f"- **Goal:** {state.get('goal', 'unknown')}",
        f"- **Model:** {state.get('model', 'unknown')}",
        f"- **Rounds completed:** {len(records)}",
        f"- **Accepted:** {accepted}",
        f"- **Rejected:** {rejected}",
        f"- **Total tokens:** {total_tokens:,}",
        f"- **Wall time:** {total_seconds:.1f}s", "",
        "| Round | Focus | Verdict | Reasons | Passed before | Passed after |",
        "|---:|---|---|---|---:|---:|",
    ]
    for record in records:
        before = record.get("before", {})
        after = record.get("after", {})
        lines.append(
            f"| {record.get('round', '-')} | {record.get('focus', '').replace('|', '/')} "
            f"| {record.get('verdict', '')} | {', '.join(record.get('reasons', []))} "
            f"| {before.get('passed', '-')} | {after.get('passed', '-')} |"
        )
    baseline = state.get("baseline_metrics", {}).get("passed")
    trajectory = ([baseline] if baseline is not None else []) + [
        record.get("after", {}).get("passed", 0) for record in records
    ]
    lines.extend(
        [
            "",
            "## Passed-test trajectory",
            "",
            " -> ".join(str(value) for value in trajectory)
            or "(no improvement rounds recorded)",
            "",
            "## Top rejection reasons",
            "",
        ]
    )
    lines.extend(f"- {reason}: {count}" for reason, count in reasons.most_common(5))
    if not reasons:
        lines.append("- None")
    destination = run_dir / "report.md"
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return destination
