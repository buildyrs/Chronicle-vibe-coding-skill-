#!/usr/bin/env python3
"""Generate a self-contained diffs.html viewer for a Chronicle session.

Usage:
    python generate_diffs.py <session_dir>

Reads metadata.json from the session directory, runs git diff for each file,
and writes a colored, navigable diffs.html page.
"""

import subprocess
import html
import re
import json
import sys
import os


def file_to_anchor(fp):
    return re.sub(r'[^a-zA-Z0-9_-]', '-', fp).replace('--', '-').strip('-')


def get_diff(fp):
    """Try multiple git diff strategies to find the diff for a file."""
    strategies = [
        (["git", "diff", "--", fp], "unstaged"),
        (["git", "diff", "--cached", "--", fp], "staged"),
        (["git", "diff", "HEAD~1", "--", fp], "committed"),
    ]
    for cmd, source in strategies:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if r.stdout.strip():
                return r.stdout, source
        except (subprocess.TimeoutExpired, FileNotFoundError):
            continue
    return None, None


def colorize(diff_text):
    """Apply CSS classes to diff lines for syntax highlighting."""
    out = []
    for line in diff_text.split('\n'):
        e = html.escape(line)
        if line.startswith('+++') or line.startswith('---'):
            out.append(f'<span class="diff-meta">{e}</span>')
        elif line.startswith('@@'):
            out.append(f'<span class="diff-hunk">{e}</span>')
        elif line.startswith('+'):
            out.append(f'<span class="diff-add">{e}</span>')
        elif line.startswith('-'):
            out.append(f'<span class="diff-del">{e}</span>')
        elif line.startswith('diff '):
            out.append(f'<span class="diff-header">{e}</span>')
        elif line.startswith('index '):
            out.append(f'<span class="diff-meta">{e}</span>')
        else:
            out.append(f'<span class="diff-ctx">{e}</span>')
    return '\n'.join(out)


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_diffs.py <session_dir>", file=sys.stderr)
        sys.exit(1)

    session_dir = sys.argv[1]
    metadata_path = os.path.join(session_dir, "metadata.json")

    if not os.path.exists(metadata_path):
        print(f"Error: {metadata_path} not found", file=sys.stderr)
        sys.exit(1)

    with open(metadata_path, encoding="utf-8") as f:
        meta = json.load(f)

    # Collect all unique file paths from metadata
    all_files = []
    for area_changes in meta.get("areas", {}).values():
        for change in area_changes:
            for fp in change.get("files", []):
                if fp not in all_files:
                    all_files.append(fp)

    if not all_files:
        print("No files found in metadata.json")
        sys.exit(0)

    nav_items = []
    sections = []

    for fp in all_files:
        anc = file_to_anchor(fp)
        dt, src = get_diff(fp)
        if dt:
            additions = sum(1 for l in dt.split('\n') if l.startswith('+') and not l.startswith('+++'))
            deletions = sum(1 for l in dt.split('\n') if l.startswith('-') and not l.startswith('---'))
            nav_items.append(
                f'<a class="nf" href="#{anc}">'
                f'<span class="nn">{html.escape(fp)}</span>'
                f'<span class="ns">+{additions}/-{deletions}</span></a>'
            )
            sections.append(
                f'<div class="ds" id="{anc}">'
                f'<div class="dh"><span class="dn">{html.escape(fp)}</span>'
                f'<span class="dst">+{additions}/-{deletions}</span>'
                f'<span class="dso">{src}</span></div>'
                f'<pre class="dc">{colorize(dt)}</pre></div>'
            )
        else:
            nav_items.append(
                f'<a class="nf" href="#{anc}">'
                f'<span class="nn">{html.escape(fp)}</span>'
                f'<span class="ns">new</span></a>'
            )
            sections.append(
                f'<div class="ds" id="{anc}">'
                f'<div class="dh"><span class="dn">{html.escape(fp)}</span>'
                f'<span class="dst">new file</span></div>'
                f'<pre class="dc"><span class="diff-ctx">Untracked file. Open directly to view.</span></pre></div>'
            )

    title = html.escape(meta.get("title", "Diffs"))
    nav_html = "".join(nav_items)
    secs_html = "".join(sections)

    page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>Diffs — {title}</title>
<style>:root{{--bg:#0d1117;--bg2:#161b22;--bg3:#1c2333;--border:#30363d;--text:#e6edf3;--muted:#8b949e;--dim:#6e7681;--accent:#58a6ff;--green:#3fb950;--red:#f85149;--cyan:#39d2c0;--purple:#bc8cff}}*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;background:var(--bg);color:var(--text);display:flex;min-height:100vh}}.nav{{width:280px;border-right:1px solid var(--border);background:var(--bg2);padding:16px 0;position:sticky;top:0;height:100vh;overflow-y:auto;flex-shrink:0}}.nh{{padding:12px 16px;font-size:14px;font-weight:600;color:var(--muted);border-bottom:1px solid var(--border);margin-bottom:8px}}.nf{{display:flex;justify-content:space-between;align-items:center;padding:6px 16px;font-size:12px;color:var(--text);text-decoration:none;transition:background .1s}}.nf:hover{{background:var(--bg3)}}.nn{{font-family:'SF Mono','Fira Code',monospace;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1}}.ns{{font-family:'SF Mono','Fira Code',monospace;color:var(--dim);font-size:11px;margin-left:8px;flex-shrink:0}}.main{{flex:1;padding:24px 32px;overflow-x:auto}}.ph{{margin-bottom:24px;padding-bottom:16px;border-bottom:1px solid var(--border)}}.ph h1{{font-size:20px;font-weight:600;margin-bottom:4px}}.ph .pm{{font-size:13px;color:var(--muted)}}.ds{{margin-bottom:24px;border:1px solid var(--border);border-radius:8px;overflow:hidden}}.dh{{display:flex;align-items:center;gap:12px;padding:10px 16px;background:var(--bg2);border-bottom:1px solid var(--border);font-size:13px;position:sticky;top:0;z-index:1}}.dn{{font-family:'SF Mono','Fira Code',monospace;font-weight:600;color:var(--accent);flex:1}}.dst{{font-family:'SF Mono','Fira Code',monospace;font-size:12px;color:var(--muted)}}.dso{{font-size:11px;color:var(--dim);background:var(--bg3);padding:2px 8px;border-radius:4px}}.dc{{padding:12px 16px;font-family:'SF Mono','Fira Code',monospace;font-size:12px;line-height:1.6;overflow-x:auto;white-space:pre;background:var(--bg)}}.diff-add{{color:var(--green);background:#12261e;display:inline-block;width:100%}}.diff-del{{color:var(--red);background:#2d1215;display:inline-block;width:100%}}.diff-hunk{{color:var(--cyan);font-weight:600}}.diff-header{{color:var(--purple);font-weight:600}}.diff-meta{{color:var(--muted);font-weight:600}}.diff-ctx{{color:var(--dim)}}.ds:target{{outline:2px solid var(--accent);outline-offset:-2px}}.ds:target .dh{{background:var(--bg3)}}@media(max-width:768px){{body{{flex-direction:column}}.nav{{width:100%;height:auto;position:relative;max-height:200px}}.main{{padding:16px}}}}</style></head>
<body><nav class="nav"><div class="nh">{len(all_files)} files</div>{nav_html}</nav>
<main class="main"><div class="ph"><h1>{title}</h1><div class="pm">{meta.get("date", "")} · {meta.get("branch", "")}</div></div>{secs_html}</main></body></html>'''

    output_path = os.path.join(session_dir, "diffs.html")
    with open(output_path, 'w', encoding="utf-8") as f:
        f.write(page)

    print(f"Generated diffs.html with {len(all_files)} files in {output_path}")


if __name__ == "__main__":
    main()
