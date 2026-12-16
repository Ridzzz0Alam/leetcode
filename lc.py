from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rich.console import Console

from lc_tool import api, auth
from lc_tool.config import resolve_problem_dir, set_active_problem
from lc_tool.log import append_log_entry, estimate_elapsed_minutes, git_commit_problem
from lc_tool.runner import run_examples, run_perf, run_stress
from lc_tool.scaffold import open_in_vscode, scaffold_brute_template, scaffold_problem

console = Console()


def _load_optional_creds() -> tuple[str | None, str | None]:
    try:
        return auth.load_credentials()
    except RuntimeError:
        return None, None


def cmd_potd(args: argparse.Namespace) -> int:
    session_cookie, csrf_token = _load_optional_creds()
    daily = api.fetch_potd(session_cookie=session_cookie, csrf_token=csrf_token)
    question = daily["question"]
    return _setup_question(question, daily_date=daily.get("date"), no_open=args.no_open, force=args.force)


def cmd_fetch(args: argparse.Namespace) -> int:
    session_cookie, csrf_token = _load_optional_creds()
    slug = args.slug.strip()
    if slug.isdigit():
        slug = api.find_slug_by_number(str(int(slug)), session_cookie=session_cookie, csrf_token=csrf_token)
    question = api.fetch_problem(slug, session_cookie=session_cookie, csrf_token=csrf_token)
    return _setup_question(question, daily_date=None, no_open=args.no_open, force=args.force)


def _setup_question(
    question: dict,
    *,
    daily_date: str | None,
    no_open: bool,
    force: bool,
) -> int:
    prob_dir, created_solution, scraped_ok = scaffold_problem(question, force=force)
    fid = str(question.get("questionFrontendId") or question.get("questionId") or "")
    set_active_problem(
        prob_dir.name,
        # Submitting needs LeetCode's internal questionId (2193 for #2088), not the display number.
        question_id=str(question.get("questionId") or fid),
        slug=question.get("titleSlug") or "",
        title=question.get("title") or "",
        difficulty=question.get("difficulty") or "",
    )

    header = f"POTD ({daily_date})" if daily_date else "Fetched"
    console.print(
        f"[bold green]{header}:[/] #{fid} {question['title']} "
        f"[cyan]({question.get('difficulty', 'Unknown')})[/]"
    )
    console.print(f"  Folder:   {prob_dir}")
    if not created_solution and not force:
        console.print("  [yellow]solution.py already existed, so it was kept untouched (use --force to reset).[/]")
    if not scraped_ok:
        console.print(
            "  [yellow]Note:[/] Some expected outputs could not be scraped from HTML. "
            "Edit [bold]tests.json[/] by hand to fill in any null 'expected' values."
        )

    if not no_open:
        opened = open_in_vscode(prob_dir / "README.md", prob_dir / "solution.py")
        if opened:
            console.print("  Opened README.md and solution.py in VS Code.")
    return 0


def cmd_use(args: argparse.Namespace) -> int:
    prob_dir, meta = resolve_problem_dir(args.target)
    set_active_problem(
        prob_dir.name,
        question_id=meta.get("question_id", ""),
        slug=meta.get("slug", ""),
        title=meta.get("title", prob_dir.name),
        difficulty=meta.get("difficulty", ""),
    )
    console.print(f"[bold green]Active problem set to:[/] {prob_dir.name}")
    return 0


def cmd_test(args: argparse.Namespace) -> int:
    prob_dir, _ = resolve_problem_dir(args.target)

    if args.init_brute:
        brute_path = scaffold_brute_template(prob_dir)
        console.print(f"[bold green]Created/found brute template:[/] {brute_path}")
        return 0

    ok = True
    run_ex = args.all or (not args.stress and not args.perf)
    if run_ex:
        ok &= run_examples(prob_dir)
    if args.stress or args.all:
        ok &= run_stress(prob_dir, count=args.count, seed=args.seed)
    if args.perf or args.all:
        ok &= run_perf(prob_dir)

    return 0 if ok else 1


def cmd_auth(args: argparse.Namespace) -> int:
    if args.clear:
        auth.clear_credentials()
        console.print("[green]Cleared stored LeetCode credentials from Windows Credential Manager.[/]")
        return 0

    if args.status:
        session_cookie, csrf_token = auth.load_credentials()
        if not session_cookie or not csrf_token:
            console.print("[yellow]No credentials stored.[/] Run [bold]lc auth[/] to save them.")
            return 1
        status = api.check_auth(session_cookie, csrf_token)
        if status.get("isSignedIn"):
            console.print(f"[bold green]Signed in as:[/] {status.get('username')}")
            return 0
        console.print("[bold red]Stored cookies are not signed in (likely expired).[/] Run [bold]lc auth[/].")
        return 1

    session_cookie, csrf_token = auth.prompt_credentials()
    auth.save_credentials(session_cookie, csrf_token)
    console.print("[green]Saved credentials to Windows Credential Manager.[/]")
    try:
        status = api.check_auth(session_cookie, csrf_token)
        if status.get("isSignedIn"):
            console.print(f"[bold green]Verified! Signed in as:[/] {status.get('username')}")
            return 0
        console.print("[yellow]Warning:[/] LeetCode reports not signed in. Double-check your cookies.")
        return 1
    except api.LeetCodeAPIError as exc:
        console.print(f"[yellow]Saved, but could not verify right now:[/] {exc}")
        return 1


def cmd_submit(args: argparse.Namespace) -> int:
    prob_dir, meta = resolve_problem_dir(args.target)
    solution_path = prob_dir / "solution.py"
    tests_path = prob_dir / "tests.json"
    if not solution_path.exists():
        raise FileNotFoundError(f"Missing {solution_path}")

    slug = meta.get("slug") or ""
    question_id = meta.get("question_id") or ""
    if tests_path.exists():
        spec = json.loads(tests_path.read_text(encoding="utf-8"))
        slug = spec.get("slug") or slug
        question_id = str(spec.get("question_id") or question_id)

    if not slug or not question_id:
        raise ValueError(
            "Missing 'slug' or 'question_id' in tests.json. "
            "Run 'lc potd' or 'lc fetch <slug>' first, or submit via Leetnotion / leetcode.com."
        )

    session_cookie, csrf_token = auth.load_credentials()
    if not session_cookie or not csrf_token:
        console.print(
            "[yellow]No saved credentials.[/] Run [bold]lc auth[/] first, "
            "or submit using the Leetnotion extension."
        )
        return 1

    code = solution_path.read_text(encoding="utf-8")
    console.print(f"Submitting [bold]{prob_dir.name}[/] to LeetCode...")
    result = api.submit_solution(
        slug=slug,
        question_id=question_id,
        code=code,
        session_cookie=session_cookie,
        csrf_token=csrf_token,
    )

    status_msg = result.get("status_msg") or result.get("state") or "Unknown"
    color = "bold green" if status_msg == "Accepted" else "bold red"
    console.print(f"\n[{color}]{status_msg}[/]")

    if result.get("status_runtime"):
        rt_pct = result.get("runtime_percentile")
        rt_extra = f" (beats {rt_pct:.1f}%)" if isinstance(rt_pct, (int, float)) else ""
        console.print(f"  Runtime: {result['status_runtime']}{rt_extra}")
    if result.get("status_memory"):
        mem_pct = result.get("memory_percentile")
        mem_extra = f" (beats {mem_pct:.1f}%)" if isinstance(mem_pct, (int, float)) else ""
        console.print(f"  Memory:  {result['status_memory']}{mem_extra}")
    if result.get("total_correct") is not None and result.get("total_testcases") is not None:
        console.print(f"  Passed:  {result['total_correct']} / {result['total_testcases']}")
    if status_msg != "Accepted":
        if result.get("last_testcase"):
            console.print(f"  Last input:\n{result['last_testcase']}")
        if result.get("code_output"):
            console.print(f"  Output:    {result['code_output']}")
        if result.get("expected_output"):
            console.print(f"  Expected:  {result['expected_output']}")
        if result.get("runtime_error") or result.get("full_runtime_error"):
            console.print(f"  Error:\n{result.get('full_runtime_error') or result.get('runtime_error')}")

    return 0 if status_msg == "Accepted" else 1


def cmd_done(args: argparse.Namespace) -> int:
    prob_dir, meta = resolve_problem_dir(args.target)
    est = estimate_elapsed_minutes(meta.get("started_at"))

    time_spent = args.time
    if time_spent is None:
        prompt = f"Time spent [{est or 'e.g. 25m'}]: "
        entered = input(prompt).strip()
        time_spent = entered or est or "-"

    note = args.note
    if note is None:
        note = input("Key idea (1 sentence): ").strip() or "-"

    log_path = append_log_entry(meta, time_spent=time_spent, note=note)
    console.print(f"[bold green]Logged[/] {prob_dir.name} to {log_path.name}")

    if args.commit:
        ok, msg = git_commit_problem(prob_dir, meta)
        if ok:
            console.print(f"[green]Git commit:[/] {msg}")
        else:
            console.print(f"[yellow]Git commit skipped:[/] {msg}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lc",
        description="Local LeetCode POTD, testing, stress-testing, and logging CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_potd = sub.add_parser("potd", help="Fetch today's Problem of the Day.")
    p_potd.add_argument("--no-open", action="store_true", help="Do not auto-open files in VS Code.")
    p_potd.add_argument("--force", action="store_true", help="Overwrite existing files.")
    p_potd.set_defaults(func=cmd_potd)

    p_fetch = sub.add_parser("fetch", help="Fetch any problem by number or URL slug (shortcut: lc <number>).")
    p_fetch.add_argument("slug", help="Problem number (e.g. 2) or titleSlug (e.g. two-sum)")
    p_fetch.add_argument("--no-open", action="store_true", help="Do not auto-open files in VS Code.")
    p_fetch.add_argument("--force", action="store_true", help="Overwrite existing files.")
    p_fetch.set_defaults(func=cmd_fetch)

    p_use = sub.add_parser("use", help="Switch the active problem to an existing folder.")
    p_use.add_argument("target", help="Folder name, problem ID, or partial slug (e.g. 2088)")
    p_use.set_defaults(func=cmd_use)

    p_test = sub.add_parser("test", help="Run example, stress, and/or max-limit perf tests.")
    p_test.add_argument("target", nargs="?", default=None, help="Optional problem folder/ID.")
    p_test.add_argument("--stress", action="store_true", help="Run random stress tests vs brute.py.")
    p_test.add_argument("--count", type=int, default=300, help="Number of random stress tests (default: 300).")
    p_test.add_argument("--seed", type=int, default=0, help="Random seed for stress tests (default: 0).")
    p_test.add_argument("--perf", action="store_true", help="Run max-limit speed test from brute.py.")
    p_test.add_argument("--all", action="store_true", help="Run examples + stress + perf tests.")
    p_test.add_argument("--init-brute", action="store_true", help="Create a brute.py template in the problem folder.")
    p_test.set_defaults(func=cmd_test)

    p_auth = sub.add_parser("auth", help="Manage LeetCode cookies in Windows Credential Manager.")
    p_auth.add_argument("--status", action="store_true", help="Check if stored credentials are signed in.")
    p_auth.add_argument("--clear", action="store_true", help="Delete stored credentials.")
    p_auth.set_defaults(func=cmd_auth)

    p_submit = sub.add_parser("submit", help="Submit solution.py to LeetCode using saved credentials.")
    p_submit.add_argument("target", nargs="?", default=None, help="Optional problem folder/ID.")
    p_submit.set_defaults(func=cmd_submit)

    p_done = sub.add_parser("done", help="Record completed problem in log.md (and optionally git commit).")
    p_done.add_argument("target", nargs="?", default=None, help="Optional problem folder/ID.")
    p_done.add_argument("--time", default=None, help="Time taken, e.g. '25m'.")
    p_done.add_argument("--note", default=None, help="One-sentence key idea.")
    p_done.add_argument("--commit", action="store_true", help="Create a git commit for this problem and log.md.")
    p_done.set_defaults(func=cmd_done)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    if argv is None:
        argv = sys.argv[1:]
    # Shortcut: "lc 2" means "lc fetch 2".
    if argv and argv[0].isdigit():
        argv = ["fetch", *argv]
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, ValueError, AttributeError, RuntimeError, api.LeetCodeAPIError) as exc:
        console.print(f"[bold red]Error:[/] {exc}")
        return 1
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled.[/]")
        return 130


if __name__ == "__main__":
    sys.exit(main())
