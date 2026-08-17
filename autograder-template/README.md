# API Course Autograder Template

This is a drop-in GitHub Actions autograder for the "API Development: From Web Apps to
Connected Systems" course. It automatically checks the **machine-checkable** portion of
each week's rubric every time a team opens a Pull Request, and posts the results as a PR
comment. You (the instructor) only grade the **judgment-required** portion by hand — the
split is documented in `Rubric_and_Gradebook.xlsx`.

## Why this exists
With 3 sections × 60 students × 14 weeks and no TA, you cannot manually re-check "does
GET /tasks return 200 and match the schema" every week for 45 teams. This template does
that check in ~30 seconds per PR, for free, on every submission.

## One-time setup (do this once — no GitHub Classroom required)

GitHub Classroom is not required for any of this. Everything here runs on plain
GitHub Actions, which works the same on a free personal account, a free
organization, or a paid plan. Classroom would only have automated the repo
provisioning step below — without it, you (or your students) do that step manually,
which takes a couple of minutes per team instead of being instant, and is the only
real difference.

1. **Create a new, empty repository on GitHub** to hold this template (e.g.
   `api-dev-2026-template`). Private or public is your call — private repos on a
   free account still get free Actions minutes. Don't add a README when creating
   it; leave it empty since you're about to upload these files.
2. **Get these files into that repo** — three ways, pick whichever you're comfortable with:
   - **GitHub Desktop (recommended if you're not comfortable with git commands,
     especially on Windows):** install the free [GitHub Desktop](https://desktop.github.com)
     app, sign in, then **File → Add local repository**, point it at your unzipped
     `autograder-template` folder, publish it to GitHub. Because this works through
     your real filesystem instead of a browser drag-and-drop, it never has the
     "did the hidden folders actually upload" problem below.
   - **No git needed (browser upload):** unzip this template locally, then on the
     new (empty) repo's GitHub page click **"uploading an existing file"** and drag
     in the contents of the unzipped folder — including the `.github` and `.grader`
     folders. Browser drag-and-drop of nested folders is a little unreliable across
     browsers, so **verify it worked**: after uploading, check the repo's **Actions**
     tab on GitHub.com — if you see a workflow called **"Autograde Weekly
     Submission"** listed there, `.github/workflows/` made it in correctly. If the
     Actions tab shows no workflows, it didn't, and you'll need to re-upload that
     folder specifically.
     - *Windows note:* unlike Mac, Windows does not hide dot-folders like `.github`
       by name — they should already be visible in File Explorer after unzipping. If
       you don't see them, tick **View → Hidden items** in File Explorer as a safety
       net, but the Actions-tab check above is the real test either way.
     - *Mac note:* dot-folders are hidden by convention in Finder — `Cmd+Shift+.`
       toggles them visible before you drag files in.
   - **Git command line:**
     ```bash
     cd path/to/unzipped/autograder-template
     git init && git add . && git commit -m "Initial autograder template"
     git branch -M main
     git remote add origin https://github.com/<you>/api-dev-2026-template.git
     git push -u origin main
     ```
3. **Mark it as a Template repository:** open that repo's **Settings** tab, stay on
   **General**, and tick the checkbox labeled **"Template repository"** near the
   top. No save button needed, it applies immediately. Go back to the repo's main
   page and confirm you now see a green **"Use this template"** button next to
   "Code" — that's the button every team clicks in Week 1, and is the direct
   replacement for what GitHub Classroom did with the assignment template.
4. Decide who provisions the 45 team repos (pick one):
   - **Self-serve (recommended, zero work for you):** share the template repo's URL.
     Each team clicks "Use this template" → "Create a new repository" themselves in
     Week 1, per the Week 1 Lab Handout. This is what the handout assumes.
   - **Bulk-create it yourself:** if you'd rather not rely on 45 teams doing this
     correctly, use `scripts/bulk_create_repos.sh` (included in this template) with
     the GitHub CLI (`gh`) to create every team's repo from a CSV in one pass. See
     that script's header comment for usage.
5. No secrets or API keys are required — everything runs against the team's own server,
   started locally inside the CI runner.
6. **Track team repos with a roster, not a Classroom dashboard.** Add a shared
   Google Form or spreadsheet column where each team pastes their repo URL once
   it exists (the `Rubric_and_Gradebook.xlsx` gradebook already has a Repo URL
   column for this — see its Legend sheet). This is your full roster.
7. **New repos sometimes need Actions enabled once.** The first time a team's repo
   runs a workflow, GitHub may show an "I understand my workflows, go ahead and
   enable them" prompt under the Actions tab. This is a one-time per-repo click,
   not a per-PR thing — mention it once in Week 1 and it's done.

## What each team must add to their own repo (Week 1 task, takes 10 minutes)

1. **`run.sh`** at the repo root — a single script that installs dependencies and starts
   their API server on **port 3000**, regardless of stack. Two examples are provided in
   `examples/`. This is the only stack-specific thing the autograder needs — everything
   else (Express, Flask, Django, FastAPI, Rails, etc.) works identically once `run.sh`
   boots the server on port 3000.
2. **`config/endpoints.yml`** (template in `config/endpoints.example.yml`) — a small file
   mapping their *actual* routes to the *logical* actions the grader checks (list, get
   one, create, update, delete, auth header name, etc.). Filled in once in Week 5, updated
   in Weeks 9 (auth) and 13 (versioning).
3. **`openapi.yaml`** at the repo root (already required by Week 4 of the course).

## How grading week-to-week works

The GitHub Actions workflow (`.github/workflows/autograde.yml`) triggers on every PR and:

1. Reads the target branch name to figure out which week is being submitted
   (branches must be named `week05-submission`, `week09-submission`, etc. — teach this
   convention in Week 1, it's the only "rule" students need to remember).
2. Runs `bash run.sh` in the background and waits for port 3000 to respond.
3. Runs the week-specific checks from `scripts/checks/weekNN_*.py`.
4. Posts a PR comment with a pass/fail breakdown and an auto-graded point total.
5. Writes `results.json` as a build artifact — this is what you paste into the
   **Auto Score** column of the section Gradebook in `Rubric_and_Gradebook.xlsx`.

You never need to open the code to grade the automated portion — the PR comment and
`results.json` are the grade. You only open the code for the weeks/criteria marked
**Manual** in the rubric spreadsheet (design quality, docs clarity, live demos, etc.).

## Weeks covered out of the box

| Week | Script | What it checks |
|---|---|---|
| 4 | `week04_openapi.py` | OpenAPI spec is valid and parses |
| 5 | `week05_get.py` | GET endpoints return 200/404 correctly, response matches schema |
| 6 | `week06_write.py` | POST/PUT/DELETE work, bad input is rejected with 400 |
| 7 | `week07_tests.py` | Team's own automated test suite runs and passes |
| 9 | `week09_auth.py` | Requests without a key are rejected (401), valid key succeeds, rate limit triggers a 429 |
| 12 | `week12_monitoring.py` | `/stats` or `/health` endpoint exists and returns expected fields |
| 13 | `week13_versioning.py` | `/v1/` still works, `/v2/` exists and differs as expected |

Weeks 1, 2, 3, 8, 10, 11, 14 are **entirely judgment-based** (needs statements, design
review, live demos, reflections) — there is intentionally no script for these; grade them
directly from the rubric spreadsheet.

## Extending it
Each check module in `scripts/checks/` is a small, independent Python file with one
`run(config, base_url, spec)` function returning a list of `(check_name, passed, points)`
tuples. Copy the simplest one (`week05_get.py`) as a starting point if you want to add
checks for a week that isn't covered yet, or tighten the checks for your specific stack.

## Local testing (before rolling out to students)
```bash
pip install -r .grader/requirements.txt
cd path/to/a/sample/student/repo   # a repo created from this template, with run.sh etc. added
bash run.sh &
sleep 5
python .grader/scripts/grade.py --week 5 \
  --base-url http://localhost:3000 \
  --config config/endpoints.yml \
  --spec openapi.yaml
```
