"""
Week 5 — Build I: read endpoints. Maps to rubric: "All GET endpoints implemented and
functional" (Auto, 10), "Response shape matches contract" (Auto, 8), "Correct status
codes" (Auto, 4). Total auto-checkable: 22 pts (out of 25; the remaining 3 — clean PR —
is graded manually).
"""
from .common import fill_path, safe_request, result, has_fields


def run(config, base_url, spec):
    results = []

    # 1. List endpoint returns 200 and a list
    list_cfg = config.get("list", {})
    if list_cfg:
        url = base_url + list_cfg["path"]
        r = safe_request("GET", url)
        ok = r.status_code == 200
        results.append(result("list_endpoint_returns_200", ok, 5, f"Got status {r.status_code} from {url}"))

        try:
            body = r.json()
            is_listlike = isinstance(body, list) or (isinstance(body, dict) and any(isinstance(v, list) for v in body.values()))
            results.append(result("list_endpoint_returns_list_shape", is_listlike, 3, "Response should be a JSON array or contain one."))
        except Exception:
            results.append(result("list_endpoint_returns_list_shape", False, 3, "Response was not valid JSON."))

    # 2. Get-one endpoint: happy path + 404 handling
    get_one_cfg = config.get("get_one", {})
    if get_one_cfg:
        url = base_url + fill_path(get_one_cfg["path"], get_one_cfg.get("sample_id"))
        r = safe_request("GET", url)
        ok = r.status_code == 200
        results.append(result("get_one_returns_200_for_existing_id", ok, 4, f"Got status {r.status_code} from {url}"))

        if get_one_cfg.get("missing_id"):
            missing_url = base_url + fill_path(get_one_cfg["path"], get_one_cfg["missing_id"])
            r2 = safe_request("GET", missing_url)
            ok404 = r2.status_code == 404
            results.append(result("get_one_returns_404_for_missing_id", ok404, 4, f"Got status {r2.status_code} for a non-existent id (expected 404)."))

    # 3. Response schema sanity: does the object at least look like a resource (non-empty dict)?
    if get_one_cfg:
        try:
            body = safe_request("GET", base_url + fill_path(get_one_cfg["path"], get_one_cfg.get("sample_id"))).json()
            has_shape = isinstance(body, dict) and len(body.keys()) >= 1
            results.append(result("get_one_response_is_well_formed_object", has_shape, 3, "Response should be a non-empty JSON object."))
        except Exception:
            results.append(result("get_one_response_is_well_formed_object", False, 3, "Could not parse response as JSON."))

    # 4. Content-Type header sanity check
    if list_cfg:
        r = safe_request("GET", base_url + list_cfg["path"])
        ct_ok = "application/json" in r.headers.get("Content-Type", "") if hasattr(r, "headers") else False
        results.append(result("list_endpoint_sets_json_content_type", ct_ok, 3, "Content-Type header should include application/json."))

    return results
