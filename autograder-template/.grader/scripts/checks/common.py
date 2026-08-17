"""
Shared helpers for week-specific autograder checks.
Every check module imports from here to stay consistent and short.
"""
import requests


def fill_path(path_template, sample_id=None):
    """Replace {id} in a path template with a real sample id."""
    if sample_id is not None and "{id}" in path_template:
        return path_template.replace("{id}", str(sample_id))
    return path_template


def safe_request(method, url, **kwargs):
    """Wrap requests calls so a crash/timeout is a failed check, not a workflow crash."""
    try:
        return requests.request(method, url, timeout=6, **kwargs)
    except requests.RequestException as e:
        return _FakeFailedResponse(str(e))


class _FakeFailedResponse:
    """Stand-in for a response object when the request itself failed (timeout, connection refused)."""
    def __init__(self, error):
        self.status_code = -1
        self.error = error
        self.ok = False

    def json(self):
        return {}


def result(name, passed, points, detail=""):
    """Standard shape for every check result."""
    return {"check": name, "passed": bool(passed), "points": points if passed else 0, "max_points": points, "detail": detail}


def has_fields(payload, fields):
    """True if a dict (or first item of a list) contains all given keys."""
    if isinstance(payload, list):
        if not payload:
            return False
        payload = payload[0]
    if not isinstance(payload, dict):
        return False
    return all(f in payload for f in fields)
