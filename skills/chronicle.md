---
name: chronicle
description: "Generate a Project Chronicle entry — a 3-layer documentation system that captures every code change from a session into structured, browsable docs. Use this skill whenever the user says /chronicle, asks to 'document changes', 'log this session', 'create a changelog entry', 'what did I change', or wants to capture their coding session. Also trigger when the user mentions chronicling, session documentation, or change logging."
---

# /chronicle — Project Chronicle Generator

You are generating a **Project Chronicle** entry — a 3-layer documentation system that bridges developers and code.

## Arguments
- `$ARGUMENTS` — Optional: a short description of what was done this session. If empty, auto-detect from git.

## Pre-flight Checks

Before doing anything, verify the environment:

1. **Check for git repo:**
```bash
git rev-parse --is-inside-work-tree 2>/dev/null || echo "NOT_A_GIT_REPO"
```
If `NOT_A_GIT_REPO`, tell the user: "This directory isn't a git repository. Chronicle needs git to detect changes." and stop.

2. **Check for overview/index.html:**
```bash
test -f overview/index.html && echo "VIEWER_EXISTS" || echo "NO_VIEWER"
```
If `NO_VIEWER`, tell the user: "The Chronicle viewer hasn't been set up yet. Run `/chronicle-setup` first to create the infrastructure." and stop.

3. **Check for any changes at all:**
```bash
git status --porcelain 2>/dev/null
git log @{upstream}..HEAD --oneline 2>/dev/null
```
If both return empty, tell the user: "No changes detected — nothing to chronicle. Make some code changes first." and stop.

## Step 1: Gather ALL Changes (committed AND uncommitted)

**Do NOT rely only on committed diffs.** The user may have unstaged, staged, or untracked changes. Capture ALL of them.

Run these commands in order:

```bash
# 1. Current branch
git branch --show-current

# 2. Unpushed commits (ahead of remote)
git log @{upstream}..HEAD --oneline 2>/dev/null || echo "no upstream or no unpushed commits"

# 3. Full diff of unpushed commits
git diff @{upstream}..HEAD --stat 2>/dev/null

# 4. Staged changes (added to index but not committed)
git diff --cached --stat
git diff --cached

# 5. Unstaged changes (modified but not added)
git diff --stat
git diff

# 6. Untracked files (brand new files not in git)
git ls-files --others --exclude-standard

# 7. Recent commit messages for context
git log --oneline -5

# 8. Overall status summary
git status --short
```

For **untracked files** (from step 6): use the Read tool to read each untracked file's content. These are entirely new files that `git diff` won't show.

### Change Source Priority
Combine ALL sources into a unified change list. For each file, note its source:
- **UNPUSHED** — committed locally but not pushed to remote
- **STAGED** — `git add`'ed but not committed
- **MODIFIED** — changed in working directory, not staged
- **UNTRACKED** — new file, not in git at all

If `$ARGUMENTS` is empty, infer the session description from the combined changes and commit messages.

## Step 2: Analyze and Categorize

Read the diffs carefully. For EVERY changed file, categorize it into one of these areas:

| Area | Patterns |
|------|----------|
| **Frontend** | `frontend/`, `src/components/`, `src/app/`, `.jsx`, `.tsx`, `.css`, `.html` |
| **Backend** | `backend/`, `server/`, `api/`, `services/`, `routes/` |
| **Database** | `prisma/`, `migrations/`, `models/`, `.sql`, `schema` |
| **AI/Agents** | `alpha_src/`, `agents/`, `nodes/`, `graph`, `prompts/` |
| **Config** | `.env`, `docker`, `package.json`, `config.`, `Dockerfile` |
| **Testing** | `test`, `spec`, `__tests__` |
| **DevOps** | `.github/`, `CI`, `deploy`, `.sh` |
| **Docs** | `.md`, `README`, `docs/` |

For each change, assign a tag:
- **ADDED** — new file or feature
- **UPDATED** — modified existing functionality
- **FIXED** — bug fix
- **REMOVED** — deleted code/feature
- **REFACTORED** — restructured without behavior change
- **BREAKING** — changes that break existing interfaces
- **SECURITY** — security-related changes

## Step 3: Generate Session Folder

Create a folder: `overview/sessions/YYYY-MM-DD_short-kebab-description/`

### 3a. Write `raw.md`

```markdown
# Raw Changes — [Session Title]
**Date:** YYYY-MM-DD
**Branch:** [branch name]

## Change Sources
- Unpushed commits: X
- Staged (not committed): X files
- Modified (not staged): X files
- Untracked (new files): X files

## Files Changed

### [filename]
- **Source:** UNPUSHED / STAGED / MODIFIED / UNTRACKED
- **Lines:** +X / -Y (or "NEW FILE — X lines" for untracked)
- **What changed:**
  - [Specific function/class/block that changed]
  - [Exact description of the modification]
- **Code snippets** (before → after for key changes, or full content summary for new files)

[Repeat for each file]
```

Include ACTUAL code snippets for important changes. Reference exact line numbers.
For **untracked files**, summarize what the file does and list key exports/functions/classes.

**Large repos (30+ changed files):** Focus raw.md on the most impactful changes. Group trivial changes (whitespace, imports) into a "Minor Changes" section with one line per file instead of full detail.

### 3b. Write `summary.md`

```markdown
# [Session Title]
**Date:** YYYY-MM-DD | **Branch:** [branch] | **Impact:** [Low/Medium/High]

## What Changed
[2-3 sentence plain-English summary of what was done and WHY]

## Key Decisions
- [Any architectural or design decisions made]

## Areas Affected
- **[Area]**: [one-line impact description]
```

### 3c. Write `metadata.json`

```json
{
  "id": "YYYY-MM-DD_short-description",
  "date": "YYYY-MM-DD",
  "title": "Human readable title",
  "branch": "branch-name",
  "description": "Brief description",
  "areas": {
    "AreaName": [
      {
        "tag": "ADDED|UPDATED|FIXED|REMOVED|REFACTORED|BREAKING|SECURITY",
        "title": "Short one-liner",
        "summary": "2-3 sentence explanation",
        "files": ["path/to/file1", "path/to/file2"],
        "source": "unpushed|staged|modified|untracked"
      }
    ]
  },
  "stats": {
    "filesChanged": 0,
    "additions": 0,
    "deletions": 0
  },
  "changeSources": {
    "unpushedCommits": 0,
    "stagedFiles": 0,
    "modifiedFiles": 0,
    "untrackedFiles": 0
  }
}
```

### 3d. Generate `diffs.html` — Per-file diff viewer

Run the bundled script to generate a self-contained HTML page with colored diffs for every file in metadata.json:

```bash
python3 chronicle/scripts/generate_diffs.py "overview/sessions/YYYY-MM-DD_short-description"
```

Replace the path with the actual session directory you created in 3a-3c.

If the script isn't available at that path (e.g., chronicle was installed manually), check these fallback locations:
```bash
# Try common locations
python3 chronicle/scripts/generate_diffs.py "$SESSION_DIR" 2>/dev/null || \
python3 .chronicle/scripts/generate_diffs.py "$SESSION_DIR" 2>/dev/null || \
echo "generate_diffs.py not found — skipping diffs.html generation"
```

If the script can't be found, skip diffs.html and tell the user it wasn't generated.

## Step 4: Update the Interactive Tree

Run the bundled script to inject all session data into index.html:

```bash
python3 chronicle/scripts/update_tree.py "overview"
```

If the script isn't available, check fallback locations:
```bash
python3 chronicle/scripts/update_tree.py "overview" 2>/dev/null || \
python3 .chronicle/scripts/update_tree.py "overview" 2>/dev/null || \
echo "update_tree.py not found — manual update needed"
```

**Manual fallback** (if the script isn't found): Read the current `overview/index.html`, find the section between `<!-- CHRONICLE_DATA_START -->` and `<!-- CHRONICLE_DATA_END -->`, read ALL `overview/sessions/*/metadata.json` files, combine them into a single array sorted by date (newest first), and replace the data section using the Edit tool.

## Step 5: Confirm

Tell the user:
- What session was created
- How many changes were documented (broken down by source: X committed, Y staged, Z modified, W new files)
- Remind them to open `overview/index.html` in a browser to see the interactive tree

## IMPORTANT RULES

- **Capture ALL change sources** — do NOT skip unstaged, staged, or untracked files. `git diff HEAD~1` alone is NOT enough.
- For **untracked files**: use the Read tool to read their content since git diff won't show them
- For **staged files**: use `git diff --cached` (not just `git diff`)
- For **unpushed commits**: use `git diff @{upstream}..HEAD` to see what's committed but not pushed
- Be SPECIFIC in raw.md — reference actual function names, line numbers, variable names
- The summary should explain WHY, not just WHAT
- Always read the actual diff content, don't just list filenames
- Never fabricate changes — only document what actually changed in the code
