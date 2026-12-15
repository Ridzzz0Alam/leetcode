# LeetCode Local Setup

A small Python tool for solving LeetCode problems locally without leaving VS Code. It pulls the Problem of the Day or any problem by number, runs example and stress tests, submits your solution, and keeps a log of what you solved.

## Setup

Install the required packages.

```powershell
py -m pip install -r requirements.txt
```

Add a shortcut to your PowerShell profile (`notepad $PROFILE`) so you can type `lc` from anywhere.

```powershell
function lc { py C:\Users\ridz\Desktop\leetcode\lc.py @args }
```

The same shortcut works in other terminals. All of them run the same `lc.py`, so the commands below are identical everywhere.

```bash
# Git Bash (~/.bashrc)
lc() { PYTHONUNBUFFERED=1 py "C:/Users/ridz/Desktop/leetcode/lc.py" "$@"; }

# WSL (~/.bashrc), using Windows Python so it shares the saved cookies
lc() { PYTHONUNBUFFERED=1 py.exe "C:/Users/ridz/Desktop/leetcode/lc.py" "$@"; }
```

### Signing in

`lc submit` (and `lc auth --status`) need your LeetCode cookies. Run `lc auth` once and paste two values when asked:

1. Open https://leetcode.com while logged in and press F12.
2. Go to **Application → Cookies → https://leetcode.com**.
3. Copy the value of `LEETCODE_SESSION`, paste it at the first prompt, then do the same for `csrftoken`.

Input stays hidden while you paste. In Git Bash, paste with Shift+Insert or right-click. The session cookie expires every few weeks; run `lc auth` again when submits start failing.

## Command reference

| Command | What it does |
|---|---|
| `lc potd` | Fetch today's Problem of the Day, create its folder, and open it in VS Code. |
| `lc <number>` | Fetch a problem by its number, e.g. `lc 2`. Shortcut for `lc fetch <number>`. |
| `lc fetch <number or slug>` | Fetch a problem by number (`2`) or URL slug (`two-sum`). |
| `lc use <target>` | Make an existing folder in `problems/` the active problem. Takes a folder name, number, or part of the slug. |
| `lc test [target]` | Run the examples from `tests.json` against `solution.py`. |
| `lc submit [target]` | Submit `solution.py` to LeetCode and show the verdict, runtime, and memory. |
| `lc done [target]` | Add the problem to `log.md` with time spent and a one-line key idea. |
| `lc auth` | Save your LeetCode cookies to Windows Credential Manager. |

Commands that take an optional `target` use the active problem when you leave it out. Fetching a problem makes it the active one.

### Options

| Option | Used with | What it does |
|---|---|---|
| `--no-open` | `potd`, `fetch`, `<number>` | Don't open the files in VS Code. |
| `--force` | `potd`, `fetch`, `<number>` | Recreate the files, overwriting your existing `solution.py`. Without it, an existing solution is kept. |
| `--init-brute` | `test` | Create a `brute.py` template for stress and speed tests. |
| `--stress` | `test` | Compare `solution.py` with `brute.py` on random inputs. |
| `--count N` | `test --stress` | Number of random tests (default 300). |
| `--seed N` | `test --stress` | Random seed, so a failing case can be repeated (default 0). |
| `--perf` | `test` | Time `solution.py` on the max-size input from `brute.py`. |
| `--all` | `test` | Run examples, stress, and speed tests together. |
| `--time 25m` | `done` | Time spent; skips the prompt. If left out, an estimate from when you fetched the problem is suggested. |
| `--note "..."` | `done` | Key idea; skips the prompt. |
| `--commit` | `done` | Also make a git commit of the problem folder and `log.md`. |
| `--status` | `auth` | Check whether the saved cookies are still signed in. |
| `--clear` | `auth` | Delete the saved cookies. |

Run `lc -h` or `lc <command> -h` for the built-in help.

## Daily workflow

Pull today's Problem of the Day and open `README.md` and `solution.py` in VS Code.

```powershell
lc potd
```

Pull any specific problem by its number or URL slug.

```powershell
lc 2
lc fetch two-sum
```

Switch to an existing problem folder in `problems/`.

```powershell
lc use 2088
```

Run the example tests from `tests.json`.

```powershell
lc test
```

If you want random stress tests against a brute force version or a max-size speed check, create a `brute.py` template and run it.

```powershell
lc test --init-brute
lc test --stress
lc test --perf
lc test --all
```

Submit your solution to LeetCode using saved cookies, or submit through the Leetnotion extension if Cloudflare gets in the way.

```powershell
lc auth
lc submit
```

Log the problem to `log.md` when you finish. Add `--commit` to make a git commit at the same time.

```powershell
lc done
lc done --commit
```

## Folder layout

- `lc.py` is the main command line script.
- `lc_tool/` holds the API client, credential helper, problem scaffolder, test runner, and logger.
- `problems/` stores one folder per problem (`README.md`, `solution.py`, `tests.json`, and an optional `brute.py`).
- `log.md` tracks the problems you have finished along with time spent and key ideas.

## Notes

- Credentials (`LEETCODE_SESSION` and `csrftoken`) are stored in Windows Credential Manager through `keyring`, never in plain text files.
- The test runner passes deep copies of inputs to your code and to `brute.py`, so in-place edits will not break comparisons.
- Standard LeetCode imports (`typing`, `collections`, `heapq`, `bisect`, `itertools`, `functools`, `ListNode`, `TreeNode`) are loaded automatically when running tests.
