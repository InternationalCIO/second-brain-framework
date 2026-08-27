#!/usr/bin/env python3
"""Undo a source: remove the notes it produced, safely, for /SBdeletesourceout.

Undoing a source is more than deleting its `src-*.md` ficha, because a compiled
note can draw from several sources (via dedup). This script computes — and with
--apply performs — the correct rollback:

  - A note whose ONLY `source:` is this source  -> DELETE the note file.
  - A note with several sources including this one -> DETACH: rewrite its
    `source:` list without this source (the note stays).

It never touches `_index.md`, the ficha, `log.md` or runs lint — the command
does those, guided by this script's output (so index/ficha/log stay a model job).

Usage:
    python sbundo.py <source-basename> [--apply] [<vault-root>]
      <source-basename>  e.g. src-diryge-corpus  (no path, no .md)
      --apply            perform changes; without it, DRY-RUN (plan only)
      <vault-root>       default: current directory

Home of all framework scripts: Second Brain/.claude/scripts/
"""
import sys
import os
import re
import glob

args = sys.argv[1:]
apply = "--apply" in args
rest = [a for a in args if a != "--apply"]
if not rest:
    sys.exit("usage: python sbundo.py <source-basename> [--apply] [<vault-root>]")
src = rest[0]
src = os.path.splitext(os.path.basename(src))[0]  # normalize to basename
root = rest[1] if len(rest) > 1 else "."

L1 = os.path.join(root, "L1 - Sources")
L2 = os.path.join(root, "L2 - Compiled")

ficha = os.path.join(L1, src + ".md")
if not os.path.isfile(ficha):
    sys.exit(f"source ficha not found: {ficha}")

WIKILINK = re.compile(r"\[\[([^\]|#]+)")


def base(p):
    return os.path.splitext(os.path.basename(p))[0]


def source_targets(text):
    """Wikilink targets on the frontmatter `source:` line (single-line list)."""
    m = re.search(r"^source:\s*(.+)$", text, re.M)
    if not m:
        return []
    return [t.strip() for t in WIKILINK.findall(m.group(1))]


to_delete, to_detach = [], []
for p in glob.glob(os.path.join(L2, "*.md")):
    if base(p) in ("_index",) or base(p).startswith("_template"):
        continue
    text = open(p, encoding="utf-8").read()
    tgs = source_targets(text)
    if src not in tgs:
        continue
    if len(tgs) <= 1:
        to_delete.append(p)
    else:
        to_detach.append((p, [t for t in tgs if t != src]))

print(f"=== SB UNDO {'(APPLY)' if apply else '(dry-run)'} — source: {src} ===")
print(f"Notes to DELETE (only source is {src}): {len(to_delete)}")
for p in sorted(to_delete):
    print(f"    - {base(p)}")
print(f"Notes to DETACH (multi-source, keep note): {len(to_detach)}")
for p, remaining in sorted(to_detach):
    print(f"    - {base(p)}  (source -> {', '.join(remaining)})")
print()
print("Deleted note basenames (for _index.md cleanup):")
print("    " + " ".join(sorted(base(p) for p in to_delete)) if to_delete else "    (none)")
print()

if apply:
    for p in to_delete:
        os.remove(p)
    for p, remaining in to_detach:
        text = open(p, encoding="utf-8").read()
        new_src = "source: [" + ", ".join(f'"[[{t}]]"' for t in remaining) + "]"
        text = re.sub(r"^source:\s*.+$", new_src, text, count=1, flags=re.M)
        open(p, "w", encoding="utf-8").write(text)
    print(f"APPLIED: deleted {len(to_delete)} note(s), detached {len(to_detach)} note(s).")
    print("Next (command does): remove deleted notes from _index.md, delete the ficha, log, lint.")
else:
    print("DRY-RUN: nothing changed. Re-run with --apply after confirmation.")
