#!/usr/bin/env python3
"""Update the Chronicle index.html with data from all session metadata files.

Usage:
    python update_tree.py <overview_dir>

Reads all overview/sessions/*/metadata.json files, combines them into a single
sorted array, and injects it between the CHRONICLE_DATA markers in index.html.
"""

import json
import glob
import sys
import os
import re


def main():
    if len(sys.argv) < 2:
        print("Usage: python update_tree.py <overview_dir>", file=sys.stderr)
        sys.exit(1)

    overview_dir = sys.argv[1]
    index_path = os.path.join(overview_dir, "index.html")

    if not os.path.exists(index_path):
        print(f"Error: {index_path} not found. Run /chronicle-setup first.", file=sys.stderr)
        sys.exit(1)

    # Find all metadata.json files
    pattern = os.path.join(overview_dir, "sessions", "*", "metadata.json")
    metadata_files = glob.glob(pattern)

    if not metadata_files:
        print("No session metadata files found.")
        sessions = []
    else:
        sessions = []
        for mf in metadata_files:
            try:
                with open(mf, encoding="utf-8") as f:
                    sessions.append(json.load(f))
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: skipping {mf}: {e}", file=sys.stderr)

        # Sort by date, newest first
        sessions.sort(key=lambda s: s.get("date", ""), reverse=True)

    # Read current index.html
    with open(index_path, encoding="utf-8") as f:
        html_content = f.read()

    # Build replacement block
    data_json = json.dumps(sessions, ensure_ascii=False)
    replacement = (
        "<!-- CHRONICLE_DATA_START -->\n"
        "<script>\n"
        f"const CHRONICLE_DATA = {data_json};\n"
        "</script>\n"
        "<!-- CHRONICLE_DATA_END -->"
    )

    # Replace between markers
    marker_pattern = r'<!-- CHRONICLE_DATA_START -->.*?<!-- CHRONICLE_DATA_END -->'
    new_html, count = re.subn(marker_pattern, replacement, html_content, flags=re.DOTALL)

    if count == 0:
        print("Error: CHRONICLE_DATA markers not found in index.html", file=sys.stderr)
        sys.exit(1)

    with open(index_path, 'w', encoding="utf-8") as f:
        f.write(new_html)

    print(f"Updated index.html with {len(sessions)} sessions from {len(metadata_files)} metadata files")


if __name__ == "__main__":
    main()
