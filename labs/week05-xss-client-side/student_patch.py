"""Week 5 student work: replace the three intentionally unsafe returns."""
import html
import secrets


def render_name(value: str) -> str:
    return html.escape(value)


def render_comment(value: str) -> str:
    return html.escape(value)


def allow_post(session_cookie: str | None, submitted_token: str, expected_token: str) -> bool:
    if session_cookie != "abc123":
        return False
    if not submitted_token:
        return False
    if not secrets.compare_digest(submitted_token, expected_token):
        return False
    return True