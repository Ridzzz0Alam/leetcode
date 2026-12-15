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
