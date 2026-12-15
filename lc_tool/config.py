from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
PROBLEMS_DIR = ROOT_DIR / "problems"
STATE_FILE = ROOT_DIR / ".lc_state.json"
LOG_FILE = ROOT_DIR / "log.md"


def load_state() -> dict[str, Any]:
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_state(state: dict[str, Any]) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def set_active_problem(
    folder_name: str,
    *,
    question_id: str = "",
    slug: str = "",
    title: str = "",
    difficulty: str = "",
) -> dict[str, Any]:
    state = {
        "folder": folder_name,
        "question_id": str(question_id),
        "slug": slug,
        "title": title,
        "difficulty": difficulty,
        "started_at": datetime.now().isoformat(timespec="seconds"),
    }
    save_state(state)
    return state


def resolve_problem_dir(target: str | None = None) -> tuple[Path, dict[str, Any]]:
    """Resolve a problem directory from an explicit target (folder/id/slug) or active state."""
    state = load_state()

    if target:
        direct = PROBLEMS_DIR / target
        if direct.is_dir():
            meta = _load_meta_or_state(direct, state)
            return direct, meta
        if PROBLEMS_DIR.is_dir():
            folders = [p for p in sorted(PROBLEMS_DIR.iterdir()) if p.is_dir()]
            # An exact ID ("1" -> "1-two-sum") wins over a partial-slug match
            # ("1" is also inside "10-regular-expression-matching").
            matches = [p for p in folders if p.name.startswith(f"{target}-")]
            if not matches:
                matches = [p for p in folders if target.lower() in p.name.lower()]
            if len(matches) == 1:
                return matches[0], _load_meta_or_state(matches[0], state)
            if len(matches) > 1:
                names = ", ".join(m.name for m in matches)
                raise ValueError(f"Multiple matching problem folders for '{target}': {names}")
        raise FileNotFoundError(f"Problem folder not found for '{target}' in {PROBLEMS_DIR}")

    folder = state.get("folder")
    if not folder:
        raise FileNotFoundError(
            "No active problem set. Run 'lc potd', 'lc fetch <slug>', or 'lc use <id>' first."
        )
    prob_dir = PROBLEMS_DIR / folder
    if not prob_dir.is_dir():
        raise FileNotFoundError(f"Active problem folder no longer exists: {prob_dir}")
    return prob_dir, _load_meta_or_state(prob_dir, state)


def _load_meta_or_state(prob_dir: Path, state: dict[str, Any]) -> dict[str, Any]:
    meta: dict[str, Any] = {}
    tests_file = prob_dir / "tests.json"
    if tests_file.exists():
        try:
            data = json.loads(tests_file.read_text(encoding="utf-8"))
            for key in ("question_id", "frontend_id", "slug", "title", "difficulty"):
                if data.get(key):
                    meta[key] = data[key]
        except (json.JSONDecodeError, OSError):
            pass
    if state.get("folder") == prob_dir.name:
        for key, val in state.items():
            if val and not meta.get(key):
                meta[key] = val
        if state.get("started_at"):
            meta["started_at"] = state["started_at"]
    meta["folder"] = prob_dir.name
    return meta
