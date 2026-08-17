#!/bin/bash
# bulk_create_repos.sh
#
# OPTIONAL. Only use this if you'd rather create all 45 team repos yourself than
# have teams self-serve with "Use this template" (see README.md for that simpler
# default path). This script uses the GitHub CLI to create one repo per team from
# this template, in one pass, from a CSV list of team names.
#
# WHAT THIS REPLACES: this is the direct equivalent of what GitHub Classroom did
# automatically when a student accepted an assignment link.
#
# REQUIREMENTS:
#   - GitHub CLI installed and authenticated: https://cli.github.com  (run `gh auth login` once)
#   - You must own or have admin rights on the template repo
#   - A GitHub organization for the course is recommended (free), so all 45 repos
#     live in one place instead of scattered across personal accounts. Create one at
#     https://github.com/organizations/new -- free tier is enough for this.
#
# USAGE:
#   1. Edit teams.csv (same folder) -- one team name per line, e.g.:
#        section-a-team-01
#        section-a-team-02
#        ...
#   2. Run:
#        bash bulk_create_repos.sh <template-owner>/<template-repo> <destination-org> teams.csv
#      Example:
#        bash bulk_create_repos.sh myuniversity/api-course-template api-dev-2026 teams.csv
#   3. The script prints each new repo's URL as it's created -- paste these into
#      your roster spreadsheet (or redirect this script's output straight into a
#      CSV: `bash bulk_create_repos.sh ... > roster_urls.csv`).
#
# WHAT IT DOES NOT DO:
#   - Add student collaborators (GitHub's API can do this, but it needs each
#     student's username in advance, which defeats the point of letting teams
#     self-organize in Week 1). Teams still add their own teammates as
#     collaborators per the Week 1 Lab Handout.
#   - Enable GitHub Actions automatically on the new repos -- each team still needs
#     to click the one-time "enable workflows" prompt the first time (see README.md).

set -e

TEMPLATE="$1"
DEST_ORG="$2"
CSV="$3"

if [ -z "$TEMPLATE" ] || [ -z "$DEST_ORG" ] || [ -z "$CSV" ]; then
  echo "Usage: bash bulk_create_repos.sh <template-owner>/<template-repo> <destination-org> teams.csv"
  exit 1
fi

if ! command -v gh &> /dev/null; then
  echo "GitHub CLI (gh) not found. Install it from https://cli.github.com and run 'gh auth login' first."
  exit 1
fi

while IFS= read -r team_name || [ -n "$team_name" ]; do
  [ -z "$team_name" ] && continue
  echo "Creating $DEST_ORG/$team_name from template $TEMPLATE ..."
  gh repo create "$DEST_ORG/$team_name" \
    --template "$TEMPLATE" \
    --private \
    --description "API Development course repo for $team_name"
  echo "https://github.com/$DEST_ORG/$team_name"
  echo "---"
done < "$CSV"

echo "Done. Paste the URLs above into your roster spreadsheet."
