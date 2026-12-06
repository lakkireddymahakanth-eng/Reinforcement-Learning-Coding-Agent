from __future__ import annotations

SYSTEM_PROMPT = """You are an autonomous software engineer working inside a project directory.
Reply with exactly ONE JSON object per turn and nothing else.
Fields: thought (short), action (write_file|edit_file|read_file|list_files|search|run|finish),
plus the fields the action needs: path, content, old, new, pattern, cmd, summary.
Rules:
- write_file needs the COMPLETE file content. Prefer edit_file for small changes.
- Use Python and pytest. Tests live in tests/. Run `python -m pytest -q` after every change.
- Never delete, skip, or weaken tests to make them pass. Fix the code instead.
- Work only inside this directory. There is no network and no sudo.
- Call finish with a summary when the task is done and the tests pass."""


def build_task(goal: str) -> str:
    return (f"GOAL: {goal}\nBuild the project from scratch with a clear package layout, "
            "pytest tests, and a README. Run the tests until they pass, then finish.")


def improve_task(
    goal: str,
    output: str,
    history: list[dict],
    rejected: list[str],
    focus: str,
) -> str:
    recent = "\n".join(
        f"round {item.get('round', '?')} [{item.get('verdict', '?')}] "
        f"{item.get('focus', '')} :: {item.get('summary', '')[:150]}"
        for item in history[-5:]
    ) or "(no previous rounds)"
    failed_ideas = "\n".join(f"- {item}" for item in rejected[-10:]) or "(none)"
    return (f"GOAL: {goal}\nThe project already exists (use list_files and read_file).\n"
            f"Latest test output:\n{output}\n\nRecent rounds:\n{recent}\n\n"
            f"Ideas that already failed:\n{failed_ideas}\n\nThis round's focus: {focus}\n"
            "Make ONE focused improvement, run the tests, then finish.")
