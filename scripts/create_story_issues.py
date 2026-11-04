"""Create one GitHub issue per user story in docs/requirements/user-stories.md.

Usage (from the repository root):
    python scripts/create_story_issues.py            # dry run: prints what it would create
    python scripts/create_story_issues.py --create   # creates the issues with the GitHub CLI

Needs the GitHub CLI (gh), signed in with `gh auth login`.
"""

import re
import subprocess
import sys
from pathlib import Path

REPO = "Sumtu777/cuecheck"
STORIES_FILE = Path("docs/requirements/user-stories.md")
LABEL = "user-story"


def read_stories(path: Path) -> list[tuple[str, str]]:
    """Return (title, body) pairs, one for each '## US-' section."""
    text = path.read_text(encoding="utf-8")
    sections = re.split(r"^## (?=US-\d+)", text, flags=re.MULTILINE)[1:]
    stories = []
    for section in sections:
        heading, _, body = section.partition("\n")
        body = body.split("\n---")[0].strip()  # stop at the totals section
        stories.append((f"[Story] {heading.strip()}", body))
    return stories


def main() -> None:
    create = "--create" in sys.argv
    stories = read_stories(STORIES_FILE)
    print(f"Found {len(stories)} stories in {STORIES_FILE}")

    for title, body in stories:
        if not create:
            print(f"- would create: {title}")
            continue
        subprocess.run(
            ["gh", "issue", "create", "--repo", REPO, "--title", title,
             "--label", LABEL, "--body-file", "-"],
            input=body, text=True, check=True,
        )

    if not create:
        print("Dry run only. Add --create to create the issues.")


if __name__ == "__main__":
    main()