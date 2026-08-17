"""
Week 13 — Versioning: v1 stays alive, v2 ships the breaking change. Maps to rubric:
"v2 implemented correctly, v1 still functional" (Auto, 8). Deprecation notice, migration
of the upstream dependency, and reflection are all graded manually.
"""
from .common import safe_request, result


def run(config, base_url, spec):
    results = []
    ver_cfg = config.get("versioning", {})

    if ver_cfg:
        v1_url = base_url + ver_cfg["v1_path"]
        v2_url = base_url + ver_cfg["v2_path"]

        r1 = safe_request("GET", v1_url)
        v1_ok = r1.status_code == 200
        results.append(result("v1_still_functional", v1_ok, 4, f"Got status {r1.status_code} from {v1_url} (v1 must still work)."))

        r2 = safe_request("GET", v2_url)
        v2_ok = r2.status_code == 200
        results.append(result("v2_endpoint_exists", v2_ok, 2, f"Got status {r2.status_code} from {v2_url}."))

        new_field = ver_cfg.get("v2_new_or_renamed_field")
        if new_field and v2_ok:
            try:
                body = r2.json()
                if isinstance(body, list):
                    body = body[0] if body else {}
                has_change = new_field in body
                results.append(result("v2_reflects_the_breaking_change", has_change, 2,
                                       f"Expected field '{new_field}' to be present in v2 response."))
            except Exception:
                results.append(result("v2_reflects_the_breaking_change", False, 2, "Could not parse v2 response as JSON."))

    return results
