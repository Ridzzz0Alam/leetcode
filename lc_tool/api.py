from __future__ import annotations

import time
from typing import Any

import requests

GRAPHQL_URL = "https://leetcode.com/graphql"
BASE_URL = "https://leetcode.com"

USER_STATUS_QUERY = """
query globalData {
  userStatus {
    isSignedIn
    username
  }
}
"""

POTD_QUERY = """
query questionOfToday {
  activeDailyCodingChallengeQuestion {
    date
    link
    question {
      questionId
      questionFrontendId
      title
      titleSlug
      difficulty
      content
      exampleTestcaseList
      metaData
      codeSnippets {
        lang
        langSlug
        code
      }
      topicTags {
        name
        slug
      }
    }
  }
}
"""

QUESTION_QUERY = """
query questionData($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionId
    questionFrontendId
    title
    titleSlug
    difficulty
    content
    exampleTestcaseList
    metaData
    codeSnippets {
      lang
      langSlug
      code
    }
    topicTags {
      name
      slug
    }
  }
}
"""


SEARCH_QUERY = """
query problemSearch($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
  problemsetQuestionList: questionList(
    categorySlug: $categorySlug, limit: $limit, skip: $skip, filters: $filters
  ) {
    questions: data {
      questionFrontendId
      titleSlug
    }
  }
}
"""


class LeetCodeAPIError(RuntimeError):
    """Raised when a LeetCode HTTP/GraphQL request fails."""


def _make_session(
    session_cookie: str | None = None,
    csrf_token: str | None = None,
    referer: str = BASE_URL,
) -> requests.Session:
    s = requests.Session()
    headers = {
        "Content-Type": "application/json",
        "Origin": BASE_URL,
        "Referer": referer,
        "User-Agent": "leetcode-local-cli/1.0 (python-requests)",
    }
    if csrf_token:
        headers["x-csrftoken"] = csrf_token
        s.cookies.set("csrftoken", csrf_token, domain="leetcode.com")
    if session_cookie:
        s.cookies.set("LEETCODE_SESSION", session_cookie, domain="leetcode.com")
    s.headers.update(headers)
    return s


def _graphql(
    query: str,
    variables: dict[str, Any] | None = None,
    session_cookie: str | None = None,
    csrf_token: str | None = None,
) -> dict[str, Any]:
    s = _make_session(session_cookie, csrf_token)
    try:
        resp = s.post(
            GRAPHQL_URL,
            json={"query": query, "variables": variables or {}},
            timeout=20,
        )
    except requests.RequestException as exc:
        raise LeetCodeAPIError(f"Network error contacting LeetCode: {exc}") from exc

    if resp.status_code == 403:
        raise LeetCodeAPIError(
            "LeetCode returned HTTP 403 (request blocked or session expired). "
            "Try refreshing cookies with 'lc auth', or use the Leetnotion extension / leetcode.com."
        )
    if not resp.ok:
        raise LeetCodeAPIError(f"LeetCode GraphQL returned HTTP {resp.status_code}: {resp.text[:200]}")

    payload = resp.json()
    if payload.get("errors"):
        msg = "; ".join(e.get("message", str(e)) for e in payload["errors"])
        raise LeetCodeAPIError(f"GraphQL error: {msg}")
    return payload.get("data", {})


def check_auth(session_cookie: str, csrf_token: str) -> dict[str, Any]:
    data = _graphql(USER_STATUS_QUERY, session_cookie=session_cookie, csrf_token=csrf_token)
    return data.get("userStatus", {})


def fetch_potd(
    session_cookie: str | None = None,
    csrf_token: str | None = None,
) -> dict[str, Any]:
    data = _graphql(POTD_QUERY, session_cookie=session_cookie, csrf_token=csrf_token)
    daily = data.get("activeDailyCodingChallengeQuestion")
    if not daily or not daily.get("question"):
        raise LeetCodeAPIError("Could not retrieve Problem of the Day from LeetCode.")
    return daily


def fetch_problem(
    title_slug: str,
    session_cookie: str | None = None,
    csrf_token: str | None = None,
) -> dict[str, Any]:
    data = _graphql(
        QUESTION_QUERY,
        variables={"titleSlug": title_slug},
        session_cookie=session_cookie,
        csrf_token=csrf_token,
    )
    question = data.get("question")
    if not question:
        raise LeetCodeAPIError(f"Problem '{title_slug}' not found on LeetCode.")
    return question


def find_slug_by_number(
    number: str,
    session_cookie: str | None = None,
    csrf_token: str | None = None,
) -> str:
    """Map a problem number as shown on leetcode.com (e.g. '1992') to its titleSlug."""
    data = _graphql(
        SEARCH_QUERY,
        variables={"categorySlug": "", "skip": 0, "limit": 50, "filters": {"searchKeywords": number}},
        session_cookie=session_cookie,
        csrf_token=csrf_token,
    )
    questions = (data.get("problemsetQuestionList") or {}).get("questions") or []
    # The search also matches titles containing the number, so pick the exact ID.
    for q in questions:
        if str(q.get("questionFrontendId")) == number:
            return q["titleSlug"]
    raise LeetCodeAPIError(f"No LeetCode problem #{number} found.")


def submit_solution(
    slug: str,
    question_id: str,
    code: str,
    session_cookie: str,
    csrf_token: str,
    lang: str = "python3",
    poll_timeout: float = 45.0,
) -> dict[str, Any]:
    referer = f"{BASE_URL}/problems/{slug}/"
    s = _make_session(session_cookie, csrf_token, referer=referer)
    submit_url = f"{BASE_URL}/problems/{slug}/submit/"

    try:
        resp = s.post(
            submit_url,
            json={
                "lang": lang,
                "question_id": str(question_id),
                "typed_code": code,
            },
            timeout=20,
        )
    except requests.RequestException as exc:
        raise LeetCodeAPIError(f"Network error during submission: {exc}") from exc

    if resp.status_code in (401, 403):
        raise LeetCodeAPIError(
            f"Submission rejected (HTTP {resp.status_code}). "
            "Your cookies may have expired or Cloudflare blocked the request.\n"
            "Refresh cookies with 'lc auth', or submit via the Leetnotion extension / leetcode.com."
        )
    if not resp.ok:
        raise LeetCodeAPIError(f"Submission failed (HTTP {resp.status_code}): {resp.text[:250]}")

    body = resp.json()
    submission_id = body.get("submission_id")
    if not submission_id:
        raise LeetCodeAPIError(f"Unexpected submit response: {body}")

    check_url = f"{BASE_URL}/submissions/detail/{submission_id}/check/"
    deadline = time.monotonic() + poll_timeout
    while time.monotonic() < deadline:
        time.sleep(1.5)
        try:
            poll = s.get(check_url, timeout=15)
        except requests.RequestException as exc:
            raise LeetCodeAPIError(f"Network error polling submission {submission_id}: {exc}") from exc

        if poll.status_code in (401, 403):
            raise LeetCodeAPIError(
                f"Polling blocked (HTTP {poll.status_code}). "
                f"Check your submission on leetcode.com (ID: {submission_id})."
            )
        if not poll.ok:
            continue
        result = poll.json()
        state = result.get("state")
        if state == "SUCCESS":
            return result
        if state not in ("PENDING", "STARTED", None):
            return result

    raise LeetCodeAPIError(
        f"Timed out waiting for submission {submission_id}. Check results on leetcode.com."
    )
