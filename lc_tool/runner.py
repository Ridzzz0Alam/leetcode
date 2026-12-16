from __future__ import annotations

import copy
import importlib.util
import inspect
import json
import math
import random
import time
from pathlib import Path
from types import ModuleType
from typing import Any

from rich.console import Console
from rich.table import Table

from .types import ListNode, TreeNode, deserialize_value, serialize_value

console = Console()


_LEETCODE_PRELUDE = """
from typing import *
from collections import *
from heapq import *
from bisect import *
from itertools import *
from functools import *
from math import inf  # not 'import *': math.pow would shadow built-in pow(a, b, mod)
import collections, heapq, bisect, itertools, functools, math, string, re, random, operator
"""


def _load_module(path: Path, module_name: str, inject_lc_types: bool = False) -> ModuleType:
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load Python module from {path}")
    mod = importlib.util.module_from_spec(spec)
    if inject_lc_types:
        # LeetCode's Python 3 judge pre-imports these, so solutions often use deque, heappush,
        # List, inf, lru_cache... without importing them. Mirror that so local runs match.
        exec(_LEETCODE_PRELUDE, mod.__dict__)
        mod.__dict__["ListNode"] = ListNode
        mod.__dict__["TreeNode"] = TreeNode
    spec.loader.exec_module(mod)
    return mod


def _canonical_sort_key(item: Any) -> Any:
    """Produce a deterministic sort key for nested JSON-like structures."""
    if isinstance(item, list):
        return (1, tuple(_canonical_sort_key(x) for x in item))
    if isinstance(item, dict):
        return (2, tuple(sorted((str(k), _canonical_sort_key(v)) for k, v in item.items())))
    if item is None:
        return (0, "")
    return (3, type(item).__name__, item)


def _normalize_unordered(val: Any) -> Any:
    if isinstance(val, list):
        normalized = [_normalize_unordered(x) for x in val]
        return sorted(normalized, key=_canonical_sort_key)
    return val


def compare_outputs(
    got: Any,
    expected: Any,
    *,
    mode: str = "exact",
    tol: float = 1e-5,
) -> bool:
    """Compare serialized outputs according to exact, unordered, or float tolerance rules."""
    a = serialize_value(got)
    b = serialize_value(expected)

    if mode == "float":
        return _compare_float(a, b, tol)
    if mode == "unordered":
        return _normalize_unordered(a) == _normalize_unordered(b)
    return a == b


def _compare_float(a: Any, b: Any, tol: float) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        return math.isclose(float(a), float(b), rel_tol=tol, abs_tol=tol)
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return all(_compare_float(x, y, tol) for x, y in zip(a, b))
    return a == b


def _resolve_solution_callable(mod: ModuleType, method_name: str | None) -> tuple[Any, str]:
    sol_cls = getattr(mod, "Solution", None)
    if sol_cls is None:
        raise AttributeError("solution.py does not define a 'Solution' class.")
    instance = sol_cls()
    if method_name:
        fn = getattr(instance, method_name, None)
        if fn is None:
            raise AttributeError(f"Solution.{method_name} not found in solution.py.")
        return fn, method_name

    # Auto-detect the single public method on Solution
    public_methods = [
        name for name, member in inspect.getmembers(instance, predicate=inspect.ismethod)
        if not name.startswith("_")
    ]
    if len(public_methods) == 1:
        return getattr(instance, public_methods[0]), public_methods[0]
    raise AttributeError(
        f"Could not infer method on Solution (found: {public_methods}). Set 'method' in tests.json."
    )


def _prepare_args(raw_args: list[Any], params: list[dict[str, Any]]) -> list[Any]:
    """Deep-copy and deserialize JSON args into LeetCode runtime types."""
    copied = copy.deepcopy(raw_args)
    if not params:
        return copied
    out = []
    for i, val in enumerate(copied):
        lc_type = params[i].get("type") if i < len(params) else None
        out.append(deserialize_value(val, lc_type))
    return out


def _run_design_case(mod: ModuleType, methods: list[str], args_list: list[list[Any]]) -> list[Any]:
    if not methods:
        return []
    cls_name = methods[0]
    cls = getattr(mod, cls_name, None)
    if cls is None:
        raise AttributeError(f"Design class '{cls_name}' not found in solution.py.")
    init_args = copy.deepcopy(args_list[0]) if args_list else []
    obj = cls(*init_args)
    results: list[Any] = [None]
    for m_name, m_args in zip(methods[1:], args_list[1:]):
        fn = getattr(obj, m_name)
        results.append(fn(*copy.deepcopy(m_args)))
    return results


def _fmt_duration(seconds: float) -> str:
    if seconds < 0.001:
        return f"{seconds * 1_000_000:.0f} us"
    if seconds < 1.0:
        return f"{seconds * 1_000:.2f} ms"
    return f"{seconds:.3f} s"


def _short_repr(val: Any, limit: int = 120) -> str:
    text = repr(val)
    return text if len(text) <= limit else text[: limit - 3] + "..."


def run_examples(prob_dir: Path) -> bool:
    """Run all test cases in tests.json against solution.py."""
    tests_path = prob_dir / "tests.json"
    solution_path = prob_dir / "solution.py"
    if not tests_path.exists():
        raise FileNotFoundError(f"Missing {tests_path}")
    if not solution_path.exists():
        raise FileNotFoundError(f"Missing {solution_path}")

    spec = json.loads(tests_path.read_text(encoding="utf-8"))
    mod = _load_module(solution_path, "lc_solution", inject_lc_types=True)

    mode = spec.get("mode", "function")
    compare_mode = spec.get("compare", "exact")
    tol = float(spec.get("tol", 1e-5))
    cases = spec.get("cases") or []
    params = spec.get("params") or []

    table = Table(title=f"Examples for {prob_dir.name} (compare={compare_mode})")
    table.add_column("Case", style="cyan")
    table.add_column("Status")
    table.add_column("Time", justify="right")
    table.add_column("Details")

    all_passed = True

    if mode == "design":
        for idx, case in enumerate(cases, 1):
            name = case.get("name") or f"Case {idx}"
            methods = case.get("methods") or []
            args = case.get("args") or []
            expected = case.get("expected")
            t0 = time.perf_counter()
            try:
                got = _run_design_case(mod, methods, args)
                dt = time.perf_counter() - t0
            except Exception as exc:
                dt = time.perf_counter() - t0
                all_passed = False
                table.add_row(name, "[bold red]ERROR[/]", _fmt_duration(dt), f"{type(exc).__name__}: {exc}")
                continue

            if expected is None:
                table.add_row(name, "[yellow]NO EXPECTED[/]", _fmt_duration(dt), f"got {_short_repr(got)}")
            elif compare_outputs(got, expected, mode=compare_mode, tol=tol):
                table.add_row(name, "[bold green]PASS[/]", _fmt_duration(dt), _short_repr(serialize_value(got)))
            else:
                all_passed = False
                table.add_row(
                    name,
                    "[bold red]FAIL[/]",
                    _fmt_duration(dt),
                    f"got {_short_repr(serialize_value(got))} != expected {_short_repr(expected)}",
                )
    else:
        fn, _ = _resolve_solution_callable(mod, spec.get("method"))
        for idx, case in enumerate(cases, 1):
            name = case.get("name") or f"Case {idx}"
            raw_args = case.get("args") or []
            expected = case.get("expected")
            call_args = _prepare_args(raw_args, params)
            t0 = time.perf_counter()
            try:
                got = fn(*call_args)
                dt = time.perf_counter() - t0
            except Exception as exc:
                dt = time.perf_counter() - t0
                all_passed = False
                table.add_row(name, "[bold red]ERROR[/]", _fmt_duration(dt), f"{type(exc).__name__}: {exc}")
                continue

            ser_got = serialize_value(got)
            if expected is None:
                table.add_row(name, "[yellow]NO EXPECTED[/]", _fmt_duration(dt), f"got {_short_repr(ser_got)}")
            elif compare_outputs(ser_got, expected, mode=compare_mode, tol=tol):
                table.add_row(name, "[bold green]PASS[/]", _fmt_duration(dt), _short_repr(ser_got))
            else:
                all_passed = False
                table.add_row(
                    name,
                    "[bold red]FAIL[/]",
                    _fmt_duration(dt),
                    f"got {_short_repr(ser_got)} != expected {_short_repr(expected)}",
                )

    console.print(table)
    return all_passed


def _normalize_generated_args(generated: Any, expected_param_count: int) -> list[Any]:
    if isinstance(generated, tuple):
        return list(generated)
    if expected_param_count == 1:
        return [generated]
    if isinstance(generated, list) and len(generated) == expected_param_count:
        return generated
    return [generated]


def run_stress(prob_dir: Path, *, count: int = 300, seed: int = 0) -> bool:
    """Compare Solution against brute.py on random generated inputs (passing deep copies)."""
    brute_path = prob_dir / "brute.py"
    if not brute_path.exists():
        console.print(
            f"[yellow]No brute.py found in {prob_dir.name}.[/] "
            "Run [bold]lc test --init-brute[/] to create a template."
        )
        return False

    tests_path = prob_dir / "tests.json"
    spec = json.loads(tests_path.read_text(encoding="utf-8")) if tests_path.exists() else {}
    compare_mode = spec.get("compare", "exact")
    tol = float(spec.get("tol", 1e-5))
    params = spec.get("params") or []

    sol_mod = _load_module(prob_dir / "solution.py", "lc_solution_stress", inject_lc_types=True)
    brute_mod = _load_module(brute_path, "lc_brute", inject_lc_types=True)

    sol_fn, _ = _resolve_solution_callable(sol_mod, spec.get("method"))
    brute_fn = getattr(brute_mod, "brute", None) or getattr(brute_mod, "brute_force", None)
    gen_fn = getattr(brute_mod, "generate_input", None)
    if brute_fn is None:
        raise AttributeError("brute.py must define a 'brute(...)' (or 'brute_force(...)') function.")
    if gen_fn is None:
        raise AttributeError("brute.py must define a 'generate_input(rng)' function.")

    rng = random.Random(seed)
    t_start = time.perf_counter()

    for i in range(1, count + 1):
        raw_gen = gen_fn(rng)
        args = _normalize_generated_args(raw_gen, len(params) or 1)
        # Keep an untouched snapshot and pass independent deep copies to both functions
        snapshot = copy.deepcopy(args)
        sol_args = _prepare_args(args, params)
        brute_args = _prepare_args(args, params)

        try:
            got = sol_fn(*sol_args)
        except Exception as exc:
            console.print(f"[bold red]Stress test: solution CRASHED on trial {i}/{count} (seed={seed})[/]")
            console.print(f"  Input:    {_short_repr(snapshot, 300)}")
            console.print(f"  Error:    {type(exc).__name__}: {exc}")
            return False
        try:
            expected = brute_fn(*brute_args)
        except Exception as exc:
            console.print(f"[bold red]Stress test: brute.py CRASHED on trial {i}/{count} (seed={seed})[/]")
            console.print(f"  Input:    {_short_repr(snapshot, 300)}")
            console.print(f"  Error:    {type(exc).__name__}: {exc}")
            return False

        if not compare_outputs(got, expected, mode=compare_mode, tol=tol):
            console.print(f"[bold red]Stress test FAILED on trial {i}/{count} (seed={seed})[/]")
            console.print(f"  Input:    {_short_repr(snapshot, 300)}")
            console.print(f"  Got:      {_short_repr(serialize_value(got), 300)}")
            console.print(f"  Expected: {_short_repr(serialize_value(expected), 300)}")
            return False

    elapsed = time.perf_counter() - t_start
    console.print(
        f"[bold green]Stress test PASS:[/] {count} random tests vs brute.py "
        f"(seed={seed}, {_fmt_duration(elapsed)})"
    )
    return True


def run_perf(prob_dir: Path) -> bool:
    """Run Solution once on generate_max_input() from brute.py and report elapsed time."""
    brute_path = prob_dir / "brute.py"
    if not brute_path.exists():
        console.print(
            f"[yellow]No brute.py found in {prob_dir.name}.[/] "
            "Run [bold]lc test --init-brute[/] to create a template."
        )
        return False

    tests_path = prob_dir / "tests.json"
    spec = json.loads(tests_path.read_text(encoding="utf-8")) if tests_path.exists() else {}
    params = spec.get("params") or []

    sol_mod = _load_module(prob_dir / "solution.py", "lc_solution_perf", inject_lc_types=True)
    brute_mod = _load_module(brute_path, "lc_brute_perf", inject_lc_types=True)

    sol_fn, _ = _resolve_solution_callable(sol_mod, spec.get("method"))
    max_gen = getattr(brute_mod, "generate_max_input", None)
    if max_gen is None:
        raise AttributeError("brute.py must define a 'generate_max_input()' function.")

    raw_gen = max_gen()
    args = _normalize_generated_args(raw_gen, len(params) or 1)
    call_args = _prepare_args(args, params)

    t0 = time.perf_counter()
    try:
        result = sol_fn(*call_args)
    except Exception as exc:
        console.print(f"[bold red]Perf test: solution CRASHED on the max-size input:[/] {type(exc).__name__}: {exc}")
        return False
    dt = time.perf_counter() - t0

    status_color = "green" if dt < 2.0 else "yellow" if dt < 5.0 else "red"
    console.print(
        f"[bold {status_color}]Perf test (max limits):[/] {_fmt_duration(dt)} "
        f"(result={_short_repr(serialize_value(result), 80)})"
    )
    if dt >= 2.0:
        console.print("[yellow]Warning: Runtime >= 2.0s may risk Time Limit Exceeded on LeetCode.[/]")
    return True
