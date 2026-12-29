"""Verify the design record and local documentation links in the repository."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
rounds = sorted((root / "docs/design").glob("[0-9]*.md"))
questions = [int(q) for doc in rounds for q in
             re.findall(r"^### Q(\d+) ", doc.read_text(encoding="utf-8"), re.M)]
if len(rounds) != 23 or questions != list(range(1, 385)):
    raise SystemExit("Expected 23 design rounds, Q1 through Q384 in order")
for doc in [*root.glob("*.md"), *(root / "docs").rglob("*.md")]:
    for href in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
        if "://" not in href and not (doc.parent / href.split("#")[0]).exists():
            raise SystemExit(f"{doc}: missing {href}")
print("Verified the design record and local links.")
