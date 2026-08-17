"""
Week 7 — Test: this week's automated check does NOT hit the live server. Instead it
runs the team's OWN test suite and checks it passes. Maps to rubric: "tests cover happy
path + failure cases" is graded manually (10 pts, since coverage quality needs judgment),
"tests actually pass" (Auto, 6 pts).

Detects the project type automatically: package.json -> `npm test`, else
requirements.txt/pytest -> `pytest`.
"""
import subprocess
import os
from .common import result


def run(config, base_url, spec, repo_root="."):
    results = []

    if os.path.exists(os.path.join(repo_root, "package.json")):
        cmd = ["npm", "test", "--", "--ci"]
    elif os.path.exists(os.path.join(repo_root, "requirements.txt")) or os.path.exists(os.path.join(repo_root, "pytest.ini")):
        cmd = ["pytest", "-q"]
    else:
        results.append(result("test_suite_detected", False, 6, "Could not detect a Node or Python test setup. Add package.json or pytest.ini."))
        return results

    try:
        proc = subprocess.run(cmd, cwd=repo_root, capture_output=True, text=True, timeout=120)
        passed = proc.returncode == 0
        detail = (proc.stdout[-800:] + proc.stderr[-400:]) if not passed else "Test suite passed."
        results.append(result("test_suite_passes", passed, 6, detail))
    except Exception as e:
        results.append(result("test_suite_passes", False, 6, f"Could not run test suite: {e}"))

    return results
