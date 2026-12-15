from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup, NavigableString, Tag

from .config import PROBLEMS_DIR


def _html_to_markdown(html: str) -> str:
    """Convert LeetCode HTML problem description to clean Markdown."""
    if not html:
        return "_No problem description available._\n"
    soup = BeautifulSoup(html, "html.parser")

    def render(node: Any) -> str:
        if isinstance(node, NavigableString):
            return str(node)
        if not isinstance(node, Tag):
            return ""
        name = node.name.lower()
        if name == "pre":
            text = node.get_text()
            return f"\n```text\n{text.strip()}\n```\n\n"
        if name == "code":
            if node.parent and node.parent.name == "pre":
                return node.get_text()
            return f"`{node.get_text()}`"
        if name in ("strong", "b"):
            inner = "".join(render(c) for c in node.children).strip()
            return f"**{inner}**" if inner else ""
        if name in ("em", "i"):
            inner = "".join(render(c) for c in node.children).strip()
            return f"*{inner}*" if inner else ""
        if name == "sup":
            return f"^{node.get_text()}"
        if name == "sub":
            return f"_{node.get_text()}"
        if name == "br":
            return "\n"
        if name == "p":
            inner = "".join(render(c) for c in node.children).strip()
            return f"{inner}\n\n" if inner else ""
        if name in ("ul", "ol"):
            items = []
            for idx, li in enumerate(node.find_all("li", recursive=False), 1):
                prefix = f"{idx}. " if name == "ol" else "- "
                body = "".join(render(c) for c in li.children).strip()
                items.append(f"{prefix}{body}")
            return "\n".join(items) + "\n\n"
        if name == "img":
            src = node.get("src", "")
            alt = node.get("alt", "image")
            return f"![{alt}]({src})\n\n" if src else ""
        if name == "a":
            href = node.get("href", "")
            text = "".join(render(c) for c in node.children).strip() or href
            return f"[{text}]({href})" if href else text
        return "".join(render(c) for c in node.children)

    md = "".join(render(c) for c in soup.children)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def _scrape_expected_outputs(html: str) -> list[Any]:
    """Best-effort extraction of example Output values from LeetCode HTML."""
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    raw_outputs: list[str] = []

    # Modern LeetCode uses <div class="example-block"> with <span class="example-io">
    for block in soup.select("div.example-block"):
        for p in block.find_all("p"):
            text = p.get_text(" ", strip=True)
            m = re.match(r"Output:\s*(.+)", text, re.DOTALL)
            if m:
                raw_outputs.append(m.group(1).strip())
                break

    # Classic LeetCode uses <pre> with Output: ...
    if not raw_outputs:
        for pre in soup.find_all("pre"):
            text = pre.get_text()
            m = re.search(
                r"Output:\s*(.+?)(?:\n\s*Explanation:|\Z)",
                text,
                re.DOTALL,
            )
            if m:
                raw_outputs.append(m.group(1).strip())

    parsed: list[Any] = []
    for raw in raw_outputs:
        val = _safe_parse_json_value(raw)
        parsed.append(val)
    return parsed


def _safe_parse_json_value(raw: str) -> Any:
    text = raw.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Handle occasional single-quoted strings or trailing text
        first_line = text.splitlines()[0].strip()
        try:
            return json.loads(first_line)
        except json.JSONDecodeError:
            return None


def _ensure_valid_stub(code: str) -> str:
    """Keep the LeetCode starter stub empty, adding 'pass' only if needed for valid syntax."""
    lines = code.rstrip().splitlines()
    if not lines:
        return "class Solution:\n    pass\n"

    def indent_of(ln: str) -> int:
        return len(ln) - len(ln.lstrip())

    # Design-problem stubs have several empty methods, so every header ending in ':'
    # with no indented body after it gets its own 'pass' (not just the last one).
    out: list[str] = []
    for i, ln in enumerate(lines):
        out.append(ln)
        stripped = ln.strip()
        if not stripped.endswith(":") or stripped.startswith("#"):
            continue
        nxt = next((l for l in lines[i + 1:] if l.strip() and not l.strip().startswith("#")), None)
        if nxt is None or indent_of(nxt) <= indent_of(ln):
            out.append(" " * (indent_of(ln) + 4) + "pass")
    return "\n".join(out) + "\n"


def _infer_compare_mode(html: str, return_type: str) -> str:
    rt = (return_type or "").lower()
    if "double" in rt or "float" in rt:
        return "float"
    plain = BeautifulSoup(html or "", "html.parser").get_text(" ").lower()
    if "any order" in plain:
        return "unordered"
    return "exact"


def build_tests_schema(question: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Build tests.json structure from GraphQL question data.

    Returns (schema_dict, scraped_all_outputs_ok).
    """
    raw_meta = question.get("metaData") or "{}"
    try:
        meta = json.loads(raw_meta)
    except json.JSONDecodeError:
        meta = {}

    html = question.get("content") or ""
    expected_outputs = _scrape_expected_outputs(html)
    example_list: list[str] = question.get("exampleTestcaseList") or []

    is_design = bool(meta.get("systemdesign"))
    base: dict[str, Any] = {
        "question_id": str(question.get("questionId") or ""),
        "frontend_id": str(question.get("questionFrontendId") or ""),
        "slug": question.get("titleSlug") or "",
        "title": question.get("title") or "",
        "difficulty": question.get("difficulty") or "",
        "mode": "design" if is_design else "function",
    }

    if is_design:
        base["class_name"] = meta.get("classname") or ""
        base["compare"] = "exact"
        base["tol"] = 1e-5
        cases = []
        all_ok = True
        for idx, raw_case in enumerate(example_list):
            lines = [ln.strip() for ln in raw_case.strip().splitlines() if ln.strip()]
            methods = _safe_parse_json_value(lines[0]) if len(lines) >= 1 else []
            args = _safe_parse_json_value(lines[1]) if len(lines) >= 2 else []
            exp = expected_outputs[idx] if idx < len(expected_outputs) else None
            if exp is None:
                all_ok = False
            cases.append({
                "name": f"Example {idx + 1}",
                "methods": methods if isinstance(methods, list) else [],
                "args": args if isinstance(args, list) else [],
                "expected": exp,
            })
        base["cases"] = cases
        return base, all_ok

    params = [
        {"name": p.get("name", f"arg{i}"), "type": p.get("type", "")}
        for i, p in enumerate(meta.get("params") or [])
    ]
    return_type = (meta.get("return") or {}).get("type", "")
    base["method"] = meta.get("name") or ""
    base["params"] = params
    base["return_type"] = return_type
    base["compare"] = _infer_compare_mode(html, return_type)
    base["tol"] = 1e-5

    cases = []
    all_ok = True
    for idx, raw_case in enumerate(example_list):
        lines = [ln for ln in raw_case.strip().splitlines() if ln.strip() != ""]
        parsed_args = [_safe_parse_json_value(ln) for ln in lines]
        exp = expected_outputs[idx] if idx < len(expected_outputs) else None
        if exp is None:
            all_ok = False
        cases.append({
            "name": f"Example {idx + 1}",
            "args": parsed_args,
            "expected": exp,
        })
    base["cases"] = cases
    return base, all_ok


def scaffold_problem(
    question: dict[str, Any],
    *,
    force: bool = False,
) -> tuple[Path, bool, bool]:
    """Create problems/<id>-<slug>/ with README.md, solution.py, and tests.json.

    Returns (problem_dir, created_solution, scraped_all_outputs_ok).
    """
    fid = str(question.get("questionFrontendId") or question.get("questionId") or "0")
    slug = question["titleSlug"]
    title = question["title"]
    difficulty = question.get("difficulty") or "Unknown"
    tags = [t["name"] for t in (question.get("topicTags") or []) if t.get("name")]

    folder_name = f"{fid}-{slug}"
    prob_dir = PROBLEMS_DIR / folder_name
    prob_dir.mkdir(parents=True, exist_ok=True)

    # 1. README.md
    readme_path = prob_dir / "README.md"
    tag_line = f"**Topics:** {', '.join(tags)}  \n" if tags else ""
    readme_md = (
        f"# {fid}. {title}\n\n"
        f"**Difficulty:** {difficulty}  \n"
        f"{tag_line}"
        f"**Link:** https://leetcode.com/problems/{slug}/\n\n"
        f"---\n\n"
        f"{_html_to_markdown(question.get('content') or '')}"
    )
    if force or not readme_path.exists():
        readme_path.write_text(readme_md, encoding="utf-8")

    # 2. solution.py (keep empty stub, never overwrite unless --force)
    solution_path = prob_dir / "solution.py"
    created_solution = False
    if force or not solution_path.exists():
        snippets = question.get("codeSnippets") or []
        py3 = next(
            (s["code"] for s in snippets if s.get("langSlug") == "python3"),
            "class Solution:\n    pass\n",
        )
        solution_path.write_text(_ensure_valid_stub(py3), encoding="utf-8")
        created_solution = True

    # 3. tests.json
    tests_path = prob_dir / "tests.json"
    tests_schema, scraped_ok = build_tests_schema(question)
    if force or not tests_path.exists():
        tests_path.write_text(json.dumps(tests_schema, indent=2) + "\n", encoding="utf-8")

    return prob_dir, created_solution, scraped_ok


def scaffold_brute_template(prob_dir: Path, *, force: bool = False) -> Path:
    """Create a starter brute.py for stress testing and max-limit speed testing."""
    brute_path = prob_dir / "brute.py"
    if brute_path.exists() and not force:
        return brute_path

    tests_path = prob_dir / "tests.json"
    param_names = ["arg"]
    if tests_path.exists():
        try:
            data = json.loads(tests_path.read_text(encoding="utf-8"))
            params = data.get("params") or []
            if params:
                param_names = [p.get("name", f"arg{i}") for i, p in enumerate(params)]
        except (json.JSONDecodeError, OSError):
            pass

    sig = ", ".join(param_names)
    tuple_ret = f"({sig},)" if len(param_names) == 1 else f"({sig})"

    content = f'''"""Optional brute-force oracle & input generators for stress/perf testing.

Usage:
    lc test --stress          # Compare Solution against brute() on random inputs
    lc test --perf            # Benchmark Solution on generate_max_input()
    lc test --all             # Run examples + stress + perf
"""
import random


def brute({sig}):
    """Slow, obviously-correct reference solution."""
    raise NotImplementedError("Implement brute() to enable --stress testing.")


def generate_input(rng: random.Random):
    """Return a tuple of positional arguments for one small random test case."""
    raise NotImplementedError(
        "Return a tuple of args matching Solution's signature, e.g. {tuple_ret}"
    )


def generate_max_input():
    """Return a tuple of positional arguments at the problem's maximum constraints."""
    raise NotImplementedError(
        "Return a max-size tuple of args for --perf benchmarking."
    )
'''
    brute_path.write_text(content, encoding="utf-8")
    return brute_path


def open_in_vscode(readme_path: Path, solution_path: Path) -> bool:
    """Open README.md and solution.py in VS Code (best-effort)."""
    code_bin = shutil.which("code") or shutil.which("code.cmd")
    if not code_bin:
        return False
    try:
        subprocess.Popen(
            [code_bin, "-r", str(readme_path), str(solution_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except OSError:
        return False
