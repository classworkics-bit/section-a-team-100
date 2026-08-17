"""
Week 4 — Design contract: is the OpenAPI spec valid and does it cover the endpoints
the team says they built? Corresponds to Rubric_Master rows: "Spec valid" (Auto, 8 pts).
"""
from openapi_spec_validator import validate
from openapi_spec_validator.readers import read_from_filename
from .common import result


def run(config, base_url, spec_path):
    results = []

    try:
        spec_dict, _ = read_from_filename(spec_path)
        validate(spec_dict)
        results.append(result("openapi_spec_is_valid", True, 8, "Spec parses and validates cleanly."))
    except Exception as e:
        results.append(result("openapi_spec_is_valid", False, 8, f"Validation error: {e}"))
        return results  # no point checking further if the spec doesn't even parse

    paths = spec_dict.get("paths", {})
    if len(paths) >= 5:
        results.append(result("spec_has_minimum_endpoints", True, 2, f"{len(paths)} paths found."))
    else:
        results.append(result("spec_has_minimum_endpoints", False, 2, f"Only {len(paths)} paths found, expected 5+."))

    return results
