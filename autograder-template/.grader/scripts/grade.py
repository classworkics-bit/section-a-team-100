#!/usr/bin/env python3
"""
Master autograder dispatcher.

Usage:
    python grade.py --week 5 --base-url http://localhost:3000 \
                     --config config/endpoints.yml --spec openapi.yaml

Prints a JSON summary to stdout and writes results.json + results.md (for the PR comment).
Exit code is always 0 -- a failing check is a *grade*, not a CI failure, so it never
blocks a team from merging their own work.
"""
import argparse
import json
import importlib
import sys
import yaml

WEEK_MODULES = {
    4: "week04_openapi",
    5: "week05_get",
    6: "week06_write",
    7: "week07_tests",
    9: "week09_auth",
    12: "week12_monitoring",
    13: "week13_versioning",
}


def load_config(path):
    if not path:
        return {}
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        print(f"WARNING: config file {path} not found -- checks needing it will be skipped/fail.", file=sys.stderr)
        return {}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--week", type=int, required=True)
    parser.add_argument("--base-url", default="http://localhost:3000")
    parser.add_argument("--config", default="config/endpoints.yml")
    parser.add_argument("--spec", default="openapi.yaml")
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args()

    module_name = WEEK_MODULES.get(args.week)
    if not module_name:
        print(json.dumps({"week": args.week, "message": "No automated checks defined for this week -- grade manually from the rubric spreadsheet.", "auto_points": 0, "auto_max": 0, "checks": []}, indent=2))
        return

    config = load_config(args.config)
    mod = importlib.import_module(f"checks.{module_name}")

    if args.week == 7:
        check_results = mod.run(config, args.base_url, args.spec, repo_root=args.repo_root)
    else:
        check_results = mod.run(config, args.base_url, args.spec)

    total_points = sum(c["points"] for c in check_results)
    max_points = sum(c["max_points"] for c in check_results)

    summary = {
        "week": args.week,
        "auto_points": total_points,
        "auto_max": max_points,
        "checks": check_results,
    }

    with open("results.json", "w") as f:
        json.dump(summary, f, indent=2)

    with open("results.md", "w") as f:
        f.write(f"### Autograder results -- Week {args.week}\n\n")
        f.write(f"**Auto-graded score: {total_points} / {max_points}**\n\n")
        f.write("| Check | Result | Points | Detail |\n|---|---|---|---|\n")
        for c in check_results:
            status = "PASS" if c["passed"] else "FAIL"
            f.write(f"| {c['check']} | {status} | {c['points']}/{c['max_points']} | {c['detail']} |\n")
        f.write("\n_This covers only the machine-checkable part of this week's rubric. "
                "Judgment-required items (design quality, docs clarity, reflections, live "
                "demos) are graded separately by the instructor -- see Rubric_and_Gradebook.xlsx._\n")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
