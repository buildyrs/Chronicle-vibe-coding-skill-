---
name: chronicle-setup
description: "Bootstrap the Project Chronicle documentation system in the current project. Use this skill when the user says /chronicle-setup, wants to 'set up chronicle', 'install chronicle', 'add changelog system', 'set up project documentation', or needs to initialize the chronicle infrastructure before running /chronicle for the first time."
---

# /chronicle-setup — Bootstrap Project Chronicle

You are setting up the **Project Chronicle** system for the current project. This creates the full interactive changelog infrastructure so the user can run `/chronicle` after each session.

## Pre-flight Check

```bash
git rev-parse --is-inside-work-tree 2>/dev/null || echo "NOT_A_GIT_REPO"
```

If `NOT_A_GIT_REPO`, tell the user: "This directory isn't a git repository. Chronicle needs git to detect changes. Run `git init` first." and stop.

## Step 1: Detect Project Info

```bash
basename $(git rev-parse --show-toplevel 2>/dev/null || pwd)
git remote get-url origin 2>/dev/null || echo "no remote"
ls -d */ 2>/dev/null | head -20
```

Scan the project structure to understand what areas exist. Look for patterns like:
- `frontend/`, `src/components/` → Frontend
- `backend/`, `server/`, `api/` → Backend
- `prisma/`, `migrations/`, `models/` → Database
- `agents/`, `nodes/`, `alpha_src/` → AI/Agents
- `tests/`, `__tests__/`, `spec/` → Testing
- `.github/`, `deploy/` → DevOps
- Any other project-specific top-level dirs

## Step 2: Locate the Chronicle source

Find where the chronicle repo/files live. The user may have cloned it or copied it:

```bash
# Check common locations
CHRONICLE_SRC=""
for dir in "chronicle" "../chronicle" "$HOME/chronicle"; do
  if [ -f "$dir/skills/chronicle.md" ]; then
    CHRONICLE_SRC="$dir"
    break
  fi
done
echo "Chronicle source: ${CHRONICLE_SRC:-NOT_FOUND}"
```

If not found, ask the user where the chronicle repo is located.

## Step 3: Create directories

```bash
mkdir -p .claude/commands overview/sessions
```

## Step 4: Copy the chronicle skill

Copy the skill from the chronicle source — do NOT embed a duplicate:

```bash
cp "$CHRONICLE_SRC/skills/chronicle.md" .claude/commands/chronicle.md
```

After copying, customize the area categorization table in `.claude/commands/chronicle.md` to match the actual project structure detected in Step 1.

Use the Edit tool to replace the generic area table with project-specific paths. Examples:
- If project has `src/pages/`, `src/components/` → Frontend row: `src/pages/, src/components/, *.jsx, *.tsx, *.css`
- If project has `app/api/`, `lib/services/` → Backend row: `app/api/, lib/services/`
- If project has no AI code → remove the AI/Agents row entirely
- If project has `mobile/` or `ios/` → add a Mobile row

## Step 5: Copy the viewer template

Copy the pre-built HTML viewer — do NOT generate it from scratch:

```bash
cp "$CHRONICLE_SRC/template/index.html" overview/index.html
```

## Step 6: Copy the scripts

The scripts handle reliable diff generation and tree updates:

```bash
mkdir -p chronicle/scripts
cp "$CHRONICLE_SRC/scripts/generate_diffs.py" chronicle/scripts/
cp "$CHRONICLE_SRC/scripts/update_tree.py" chronicle/scripts/
```

## Step 7: Add to .gitignore (optional)

Check if `.gitignore` exists. If it does, check if `overview/` is already listed. If not, ask the user:
- **Track it** — keep chronicle in git (good for team visibility)
- **Ignore it** — add `overview/` to .gitignore (good for personal use)

## Step 8: Confirm Setup

Tell the user:

```
Chronicle system installed:

  .claude/commands/chronicle.md  — run /chronicle after each session
  overview/index.html            — open in browser for interactive tree
  overview/sessions/             — session data stored here
  chronicle/scripts/             — helper scripts for diffs and tree updates

Areas detected: [list the areas you configured]

Try it now: run /chronicle to document your current changes.
```

## IMPORTANT RULES

- Always scan the project structure FIRST to customize area categories
- COPY the template HTML — never regenerate it from scratch
- COPY the chronicle skill — never embed a duplicate
- The chronicle.md skill must have project-specific paths, not generic placeholders
- Do not add any npm dependencies or build steps
