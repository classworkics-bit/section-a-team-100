"""
Week 9 — Security: auth + rate limiting. Maps to rubric: "Auth correctly implemented and
enforced" (Auto, 10), "Rate limiting functional" (Auto, 6). Total auto-checkable: 16 pts
(out of 25; docs update and security audit are graded manually).
"""
from .common import safe_request, result


def run(config, base_url, spec):
    results = []
    auth_cfg = config.get("auth", {})

    if auth_cfg:
        protected_url = base_url + auth_cfg.get("protected_path", "/")

        # 1. No key -> should be rejected
        r_no_key = safe_request("GET", protected_url)
        rejected = r_no_key.status_code == 401
        results.append(result("request_without_key_is_rejected", rejected, 5,
                               f"Got status {r_no_key.status_code} with no auth header (expected 401)."))

        # 2. Valid key -> should succeed
        header_name = auth_cfg.get("header_name", "X-API-Key")
        prefix = auth_cfg.get("header_prefix", "")
        headers = {header_name: prefix + auth_cfg.get("valid_key", "")}
        r_with_key = safe_request("GET", protected_url, headers=headers)
        accepted = r_with_key.status_code == 200
        results.append(result("request_with_valid_key_succeeds", accepted, 5,
                               f"Got status {r_with_key.status_code} with a valid key (expected 200)."))

    rate_cfg = config.get("rate_limit", {})
    if rate_cfg:
        url = base_url + rate_cfg["path"]
        n = rate_cfg.get("requests_to_trigger", 120)
        expected = rate_cfg.get("expected_status", 429)
        triggered = False
        for _ in range(n):
            r = safe_request("GET", url)
            if r.status_code == expected:
                triggered = True
                break
        results.append(result("rate_limit_triggers_429", triggered, 6,
                               f"Sent up to {n} rapid requests; rate limit {'triggered' if triggered else 'never triggered'}."))

    return results
