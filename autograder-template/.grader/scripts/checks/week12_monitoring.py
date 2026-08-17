"""
Week 12 — Monitoring: logging + stats endpoint. Maps to rubric: "Logging captures right
fields" is graded manually by spot-checking log output (6 pts — code review needed to
confirm sensitive data isn't logged), "Stats/health endpoint functional" (Auto, 8).
"""
from .common import safe_request, result, has_fields


def run(config, base_url, spec):
    results = []
    mon_cfg = config.get("monitoring", {})

    if mon_cfg:
        url = base_url + mon_cfg["path"]
        r = safe_request("GET", url)
        ok = r.status_code == 200
        results.append(result("monitoring_endpoint_returns_200", ok, 4, f"Got status {r.status_code} from {url}"))

        try:
            body = r.json()
            fields_ok = has_fields(body, mon_cfg.get("expected_fields", []))
            results.append(result("monitoring_endpoint_has_expected_fields", fields_ok, 4,
                                   f"Expected fields {mon_cfg.get('expected_fields', [])} in response."))
        except Exception:
            results.append(result("monitoring_endpoint_has_expected_fields", False, 4, "Response was not valid JSON."))

    return results
