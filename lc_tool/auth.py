from __future__ import annotations

import getpass

SERVICE_NAME = "leetcode-local-cli"
SESSION_KEY = "LEETCODE_SESSION"
CSRF_KEY = "csrftoken"


def _require_keyring():
    try:
        import keyring  # type: ignore[import-not-found]
        return keyring
    except ImportError as exc:
        raise RuntimeError(
            "The 'keyring' package is required for Windows Credential Manager storage.\n"
            "Install it with: py -m pip install keyring"
        ) from exc


def save_credentials(session_cookie: str, csrf_token: str) -> None:
    kr = _require_keyring()
    kr.set_password(SERVICE_NAME, SESSION_KEY, session_cookie.strip())
    kr.set_password(SERVICE_NAME, CSRF_KEY, csrf_token.strip())


def load_credentials() -> tuple[str | None, str | None]:
    kr = _require_keyring()
    session_cookie = kr.get_password(SERVICE_NAME, SESSION_KEY)
    csrf_token = kr.get_password(SERVICE_NAME, CSRF_KEY)
    return session_cookie, csrf_token


def clear_credentials() -> None:
    kr = _require_keyring()
    for key in (SESSION_KEY, CSRF_KEY):
        try:
            kr.delete_password(SERVICE_NAME, key)
        except Exception:
            pass


def prompt_credentials() -> tuple[str, str]:
    print("Copy your cookies from DevTools (Application -> Cookies -> https://leetcode.com).")
    print("Input is hidden while pasting.\n")
    session_cookie = getpass.getpass("LEETCODE_SESSION: ").strip()
    csrf_token = getpass.getpass("csrftoken: ").strip()
    if not session_cookie or not csrf_token:
        raise ValueError("Both LEETCODE_SESSION and csrftoken are required.")
    return session_cookie, csrf_token
