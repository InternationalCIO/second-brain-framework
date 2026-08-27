#!/usr/bin/env python3
"""Content hash for /SBcompiler incremental detection.

Usage:
    python sbhash.py [--body] <file>

  --body  : hash only the body below the YAML frontmatter
            (use for `location: in` fichas, so metadata-only edits don't
            trigger a re-compile).
  default : hash the whole file content
            (use for raw files / fetched external originals).

Prints the first 16 hex chars of the sha256. Home of all framework
scripts: Second Brain/.claude/scripts/
"""
import sys
import hashlib
import re

args = sys.argv[1:]
body_only = "--body" in args
paths = [a for a in args if a != "--body"]
if not paths:
    sys.exit("usage: python sbhash.py [--body] <file>")

text = open(paths[0], encoding="utf-8").read()
if body_only:
    text = re.sub(r"^---.*?---\n", "", text, count=1, flags=re.S)

print(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16])
