# Chronicle

### *Bridge the gap between vibe coding and shipped code.*

You vibe code fast. Features fly, bugs get squashed, architecture evolves. But a week later — what changed? Why? Where?

**Chronicle** is a self-hosted, zero-dependency documentation system that plugs into AI coding agents. After each session, one command generates a 3-layer changelog with an interactive tree viewer. Every change categorized. Every file diffed. Every decision captured.

No SaaS. No build step. Just a local HTML file you open in your browser.

---

## Repo Structure

```
chronicle/
├── README.md                       <-- You are here
├── assets/
│   └── chronicle-demo.svg          <-- Animated preview (used in README)
├── skills/
│   ├── chronicle.md                <-- /chronicle skill (run after each session)
│   └── chronicle-setup.md          <-- /chronicle-setup skill (one-time project bootstrap)
├── scripts/
│   ├── generate_diffs.py           <-- Generates per-file colored diff viewer
│   └── update_tree.py              <-- Injects session data into index.html
├── template/
│   └── index.html                  <-- Clean viewer template (empty data, ready to use)
└── example/
    ├── index.html                  <-- Live example with dummy session data
    └── sessions/
        ├── 2025-01-15_add-user-auth/
        │   ├── raw.md              <-- Line-by-line changes with code snippets
        │   ├── summary.md          <-- Plain English what + why
        │   ├── metadata.json       <-- Structured data for the tree
        │   └── diffs.html          <-- Per-file colored diff viewer
        └── 2025-01-14_fix-pagination-bug/
            ├── raw.md
            ├── summary.md
            ├── metadata.json
            └── diffs.html
```

**Want to see it in action?** Open `example/index.html` in your browser right now.

---

## What You Get

After running `/chronicle`, your project gets:

```
your-project/
├── overview/
│   ├── index.html                     <-- Interactive tree (open in browser)
│   └── sessions/
│       ├── 2026-02-26_add-auth-flow/
│       │   ├── raw.md                 <-- Line-by-line: what changed, where, code snippets
│       │   ├── summary.md             <-- Plain English: what and WHY
│       │   ├── metadata.json          <-- Structured data for the tree
│       │   └── diffs.html             <-- Per-file colored diffs (click any file)
│       └── 2026-02-25_fix-pricing/
│           └── ...
```

**Three layers, progressive disclosure:**

| Layer | Purpose | Example |
|-------|---------|---------|
| **Tree** | One-liner per change, scan in 5 seconds | `[ADDED] JWT auth flow` |
| **Summary** | What + why in plain English | "Replaced session cookies with JWT to support mobile..." |
| **Raw + Diff** | Exact files, functions, line numbers, colored diff | `deepagent.py:86 — added DialogLogger callback` |

---

## Preview

> The animation cycles through 4 steps: **Install** → **Run /chronicle** → **Browse the tree** → **Inspect diffs**

<p align="center">
  <img src="assets/chronicle-demo.svg" alt="Chronicle demo — install, run, tree viewer, diff viewer" width="880"/>
</p>

| Step | What happens |
|------|-------------|
| **1. Install** | Copy the skill + viewer template into your project |
| **2. Run** | Type `/chronicle` in Claude Code — it scans all git changes, categorizes by area, generates 4 files per session |
| **3. Browse** | Open `overview/index.html` — interactive tree with expand/collapse, search, dark/light theme, color-coded tags |
| **4. Inspect** | Click any file badge to jump to its colored diff in `diffs.html` — green additions, red deletions, cyan hunks |

**Tags:** ADDED (green) UPDATED (blue) FIXED (orange) REMOVED (red) REFACTORED (purple) BREAKING (red) SECURITY (pink)
**Badges:** `modified` `staged` `untracked` `unpushed` — zero dependencies, works with `file://` protocol

---

## Installation

### Claude Code

**Option A: Auto-setup (recommended)**

Copy the setup skill, then run it:

```bash
mkdir -p .claude/commands
cp chronicle/skills/chronicle-setup.md .claude/commands/
```

Then in Claude Code:
```
/chronicle-setup
```

It scans your project, detects areas (Frontend, Backend, DB, etc.), and creates everything — including a project-specific `/chronicle` skill.

**Option B: Manual install**

```bash
# 1. Copy skills
mkdir -p .claude/commands
cp chronicle/skills/chronicle.md .claude/commands/
cp chronicle/skills/chronicle-setup.md .claude/commands/

# 2. Copy viewer template
mkdir -p overview/sessions
cp chronicle/template/index.html overview/index.html

# 3. Copy helper scripts
mkdir -p chronicle/scripts
cp chronicle/scripts/generate_diffs.py chronicle/scripts/
cp chronicle/scripts/update_tree.py chronicle/scripts/

# 4. Done — run /chronicle after each session
```

---

### Cursor

```bash
mkdir -p .cursor/prompts
cp chronicle/skills/chronicle.md .cursor/prompts/

mkdir -p overview/sessions
cp chronicle/template/index.html overview/index.html
```

Invoke in Cursor chat:
```
@chronicle.md Document the changes from this session
```

Or add it to `.cursorrules`:
```
When asked to chronicle or document changes, follow the instructions in .cursor/prompts/chronicle.md
```

---

### Windsurf (Codeium)

```bash
mkdir -p .windsurf/prompts
cp chronicle/skills/chronicle.md .windsurf/prompts/

mkdir -p overview/sessions
cp chronicle/template/index.html overview/index.html
```

Reference in Windsurf chat or `.windsurfrules`:
```
@chronicle.md Document the changes from this session
```

---

### Aider

```bash
mkdir -p overview/sessions
cp chronicle/template/index.html overview/index.html
```

Add to `.aider.conf.yml`:
```yaml
read:
  - chronicle/skills/chronicle.md
```

Then:
```
Follow the instructions in chronicle/skills/chronicle.md to document this session.
```

---

### GitHub Copilot (Chat)

```bash
mkdir -p .github/prompts
cp chronicle/skills/chronicle.md .github/prompts/

mkdir -p overview/sessions
cp chronicle/template/index.html overview/index.html
```

In Copilot Chat:
```
@workspace Follow the instructions in .github/prompts/chronicle.md to document changes
```

---

### Any Other AI Agent

The skill is a markdown file with step-by-step instructions. It works with any AI agent that can:
1. Run git commands (diff, status, log)
2. Read files
3. Write files

Copy `chronicle/skills/chronicle.md` into whatever prompt/instruction system your agent uses and tell it to follow the instructions.

---

## How It Works

```
You finish a coding session
        │
        ▼
  /chronicle  (or equivalent command in your agent)
        │
        ▼
┌──────────────────────────────────────┐
│  1. Gather ALL changes               │  git diff, status, untracked files
│  2. Categorize by area               │  Frontend, Backend, DB, AI, Config...
│  3. Tag each change                  │  ADDED, UPDATED, FIXED, REFACTORED...
│  4. Generate session folder          │
│     ├── raw.md                       │  Line-by-line details + code snippets
│     ├── summary.md                   │  Plain English what + why
│     ├── metadata.json                │  Structured data for the tree
│     └── diffs.html                   │  Per-file colored diff viewer
│  5. Update overview/index.html       │  Inject data between marker comments
└──────────────────────────────────────┘
        │
        ▼
  Open overview/index.html in your browser
```

### Change Sources

Chronicle captures **everything**, not just committed code:

| Source | How Detected | Badge Color |
|--------|-------------|-------------|
| Committed but not pushed | `git diff @{upstream}..HEAD` | blue — `unpushed` |
| Staged but not committed | `git diff --cached` | green — `staged` |
| Modified but not staged | `git diff` | orange — `modified` |
| Brand new files | `git ls-files --others` + file read | purple — `untracked` |

### Area Categories

Files are auto-categorized by path patterns:

| Area | Default Patterns | Tree Color |
|------|-----------------|------------|
| Frontend | `frontend/`, `src/components/`, `.jsx`, `.tsx`, `.css` | Blue |
| Backend | `backend/`, `server/`, `api/`, `services/` | Green |
| Database | `prisma/`, `migrations/`, `models/`, `.sql` | Orange |
| AI/Agents | `agents/`, `nodes/`, `graph`, `prompts/` | Purple |
| Config | `.env`, `docker`, `package.json`, `Dockerfile` | Gray |
| Testing | `test`, `spec`, `__tests__` | Cyan |
| DevOps | `.github/`, `CI`, `deploy`, `.sh` | Red |
| Docs | `.md`, `README`, `docs/` | Pink |

`/chronicle-setup` customizes these patterns to your actual project structure.

---

## Configuration

### Git tracking

After setup, decide whether to track `overview/` in git:

| Approach | When | How |
|----------|------|-----|
| **Track it** | Teams — shared project history | Just commit `overview/` |
| **Ignore it** | Solo — personal documentation | Add `overview/` to `.gitignore` |

### Customizing areas

Edit the area table in your chronicle skill to match your project. Add custom areas like `Mobile`, `ML`, `Infrastructure`, `Microservices` — whatever fits your codebase.

### Customizing the viewer

`overview/index.html` is plain HTML/CSS/JS. Modify colors, layout, or add features. The data contract is simple:

```html
<!-- CHRONICLE_DATA_START -->
<script>
const CHRONICLE_DATA = [ /* array of session objects */ ];
</script>
<!-- CHRONICLE_DATA_END -->
```

The skill replaces content between those markers on each run. Everything else in the HTML is yours to customize.

---

## FAQ

**Does this require a server?**
No. Everything is local files. The HTML viewer works with `file://` protocol.

**Does this slow down my workflow?**
No. Run `/chronicle` once at the end of a session. Takes 30-60 seconds.

**What if I forget to run it?**
Run it later. It reads your current git state, so it captures whatever is there when you run it.

**Can I run it multiple times in one day?**
Yes. Each run creates a separate session folder with a unique timestamp-based name.

**Does it modify my source code?**
Never. It only creates files inside `overview/` and reads git state.

**How big does index.html get?**
Data is embedded inline. After 50+ sessions it might reach 200-300KB — still loads instantly in any browser.

**What if two people run chronicle on the same branch?**
Each creates a session with their own timestamp. No conflicts. Git merge handles it cleanly since each session is a separate folder.

---

## Quick Start (30 seconds)

```bash
# 1. Copy into your project
mkdir -p .claude/commands overview/sessions chronicle/scripts
cp chronicle/skills/chronicle.md .claude/commands/
cp chronicle/template/index.html overview/
cp chronicle/scripts/*.py chronicle/scripts/

# 2. Done. After your next coding session:
#    In Claude Code, run:  /chronicle
#    Then open overview/index.html in your browser
```

---

*Built for developers who vibe fast and ship faster.*
