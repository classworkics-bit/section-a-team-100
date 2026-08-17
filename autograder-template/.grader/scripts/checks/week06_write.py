"""
Week 6 — Build II: write endpoints + validation. Maps to rubric: "All write endpoints
functional" (Auto, 10), "Validation rejects bad input" (Auto, 8), "Error responses
consistent" (Auto, 4). Total auto-checkable: 22 pts (out of 25; "contract deviations
documented" is graded manually).
"""
from .common import fill_path, safe_request, result


def run(config, base_url, spec):
    results = []
    created_id = None

    # 1. POST creates a resource
    create_cfg = config.get("create", {})
    if create_cfg:
        url = base_url + create_cfg["path"]
        r = safe_request("POST", url, json=create_cfg.get("valid_body", {}))
        ok = r.status_code in (200, 201)
        results.append(result("create_returns_2xx", ok, 5, f"Got status {r.status_code} from POST {url}"))
        try:
            body = r.json()
            created_id = body.get("id") or body.get("_id")
        except Exception:
            pass

        # 2. POST rejects invalid body with 400
        if create_cfg.get("invalid_body"):
            r2 = safe_request("POST", url, json=create_cfg["invalid_body"])
            ok400 = r2.status_code == 400
            results.append(result("create_rejects_invalid_body_with_400", ok400, 8,
                                   f"Got status {r2.status_code} for a payload missing required fields (expected 400)."))

    # 3. PUT/PATCH updates a resource
    update_cfg = config.get("update", {})
    if update_cfg:
        sample_id = created_id or update_cfg.get("sample_id")
        url = base_url + fill_path(update_cfg["path"], sample_id)
        r = safe_request("PUT", url, json=update_cfg.get("valid_body", {}))
        ok = r.status_code in (200, 204)
        results.append(result("update_returns_2xx", ok, 5, f"Got status {r.status_code} from PUT {url}"))

    # 4. DELETE removes a resource
    delete_cfg = config.get("delete", {})
    if delete_cfg:
        sample_id = created_id or delete_cfg.get("sample_id")
        url = base_url + fill_path(delete_cfg["path"], sample_id)
        r = safe_request("DELETE", url)
        ok = r.status_code in (200, 202, 204)
        results.append(result("delete_returns_2xx", ok, 4, f"Got status {r.status_code} from DELETE {url}"))

    return results
