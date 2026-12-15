from __future__ import annotations

import subprocess
from datetime import date, datetime
from pathlib import Path
from typing import Any

from .config import LOG_FILE, ROOT_DIR

HEADER = (
    "# LeetCode Log\n\n"
    "| Date | Problem | Difficulty | Time | Key Idea |\n"
    "|------|---------|------------|------|----------|\n"
)


def estimate_elapsed_minutes(started_at: str | None) -> str:
    if not started_at:
        return ""
    try:
        start = datetime.fromisoformat(started_at)
        minutes = max(1, round((datetime.now() - start).total_seconds() / 60))
        return f"{minutes}m"
    except ValueError:
        return ""


def append_log_entry(
    meta: dict[str, Any],
    *,
    time_spent: str,
    note: str,
    entry_date: str | None = None,
) -> Path:
    if not LOG_FILE.exists():
        LOG_FILE.write_text(HEADER, encoding="utf-8")

    day = entry_date or date.today().isoformat()
    fid = meta.get("frontend_id") or meta.get("question_id") or ""
    title = meta.get("title") or meta.get("folder") or "Unknown"
    folder = meta.get("folder") or ""
    difficulty = meta.get("difficulty") or "-"
    problem_label = f"[{fid}. {title}](problems/{folder}/solution.py)" if fid else f"[{title}](problems/{folder}/solution.py)"

    clean_note = note.replace("|", "\\|").strip()
    clean_time = (time_spent or "-").replace("|", "\\|").strip()
    row = f"| {day} | {problem_label} | {difficulty} | {clean_time} | {clean_note} |\n"

    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(row)
    return LOG_FILE


def git_commit_problem(prob_dir: Path, meta: dict[str, Any]) -> tuple[bool, str]:
    git_dir = ROOT_DIR / ".git"
    if not git_dir.exists():
        return False, "Not a git repository (run 'git init' first to use --commit)."

    fid = meta.get("frontend_id") or meta.get("question_id") or ""
    title = meta.get("title") or prob_dir.name
    difficulty = meta.get("difficulty") or ""
    diff_part = f" ({difficulty})" if difficulty else ""
    msg = f"Solved #{fid} {title}{diff_part}" if fid else f"Solved {title}{diff_part}"

    rel_prob = prob_dir.relative_to(ROOT_DIR)
    try:
        subprocess.run(
            ["git", "add", str(rel_prob), LOG_FILE.name],
            cwd=ROOT_DIR,
            check=True,
            capture_output=True,
            text=True,
        )
        res = subprocess.run(
            ["git", "commit", "-m", msg],
            cwd=ROOT_DIR,
            check=True,
            capture_output=True,
            text=True,
        )
        return True, res.stdout.strip() or msg
    except subprocess.CalledProcessError as exc:
        err = (exc.stderr or exc.stdout or str(exc)).strip()
        return False, err
