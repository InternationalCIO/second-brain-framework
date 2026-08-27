#!/usr/bin/env python3
"""Mechanical health-check for /SBcompiler `lint` mode.

Traverses the Second Brain vault and reports (does NOT edit anything):
  - Broken wikilinks: `[[target]]` whose target is not an existing note/source.
  - Orphan notes: L2 notes with no inbound links (from notes or the index) and
    no outbound links.
  - Index coverage: L2 notes not referenced anywhere in `_index.md`; and
    `_index.md` wikilinks pointing to missing notes.
  - Uncompiled sources: `src-*.md` with `status: captured` or with unchecked
    `- [ ]` items under `## To compile`.

Semantic checks (contradictions, concepts-without-a-note) are done by the model
per the command's Lint section — this script only covers the mechanical part.

Usage:
    python sblint.py [<vault-root>]     # default: current directory

Home of all framework scripts: Second Brain/.claude/scripts/
"""
import sys
import os
import re
import glob

from sbconfig import load_config   # single source of truth: config.md (frontmatter)

root = sys.argv[1] if len(sys.argv) > 1 else "."
L1 = os.path.join(root, "L1 - Sources")
L2 = os.path.join(root, "L2 - Compiled")

WIKILINK = re.compile(r"\[\[([^\]]+)\]\]")


def base(path):
    return os.path.splitext(os.path.basename(path))[0]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def targets(text):
    """All wikilink targets in text, normalized to a bare note name."""
    out = []
    for raw in WIKILINK.findall(text):
        t = raw.split("|")[0].split("#")[0].strip()
        if t:
            out.append(t)
    return out


def is_template(path):
    return base(path).startswith("_template")


# --- collect files ---
l2_notes = [p for p in glob.glob(os.path.join(L2, "*.md"))
            if base(p) != "_index" and not is_template(p)]
l1_srcs = [p for p in glob.glob(os.path.join(L1, "*.md")) if not is_template(p)]
index_path = os.path.join(L2, "_index.md")

valid = {base(p) for p in l2_notes} | {base(p) for p in l1_srcs}

broken = []          # (file, target)
outbound = {}        # note -> set(targets)
inbound = {base(p): set() for p in l2_notes}

all_note_files = l2_notes + l1_srcs + ([index_path] if os.path.exists(index_path) else [])
for p in all_note_files:
    text = read(p)
    tg = targets(text)
    if base(p) in outbound or base(p) not in {"_index"}:
        outbound[base(p)] = set(t for t in tg if t in valid)
    for t in tg:
        if t not in valid:
            broken.append((os.path.basename(p), t))
        elif t in inbound and base(p) != t:
            inbound[t].add(base(p))

# --- index coverage ---
index_text = read(index_path) if os.path.exists(index_path) else ""
index_targets = set(targets(index_text))
not_in_index = sorted(base(p) for p in l2_notes if base(p) not in index_targets)
index_dangling = sorted(t for t in index_targets if t not in valid)

# --- orphans: no inbound (notes/index) and no outbound ---
orphans = []
for p in l2_notes:
    b = base(p)
    has_out = bool(outbound.get(b))
    has_in = bool(inbound.get(b))
    if not has_out and not has_in:
        orphans.append(b)
orphans.sort()

# --- uncompiled sources ---
uncompiled = []
for p in l1_srcs:
    text = read(p)
    m = re.search(r"^status:\s*(\w+)", text, re.M)
    status = m.group(1) if m else "?"
    pending = len(re.findall(r"^\s*-\s*\[ \]", text, re.M))
    if status == "captured" or pending:
        uncompiled.append((base(p), status, pending))

# --- Fuente checks (Core invariant: never lose information) ---
VERBATIM_LIMIT = load_config(root)["verbatim_embed_limit_words"]  # from config.md


def section_body(text, header_regex):
    m = re.search(r"(?ms)^##\s+" + header_regex + r"\s*$(.*?)(?=^##\s|\Z)", text)
    return m.group(1).strip() if m else None


fuente_missing = []   # notes with no '## Fuente — referencia' (information leak)
verbatim_over = []    # (note, wordcount) '## Fuente — texto' over the embed limit
for p in l2_notes:
    t = read(p)
    ref = section_body(t, r"Fuente\s*[—-]\s*referencia")
    if not ref:
        fuente_missing.append(base(p))
    texto = section_body(t, r"Fuente\s*[—-]\s*texto")
    if texto:
        wc = len(texto.split())
        if wc > VERBATIM_LIMIT:
            verbatim_over.append((base(p), wc))

# --- report ---
print("=== SB LINT (mechanical) ===")
print(f"L2 notes: {len(l2_notes)} | L1 sources: {len(l1_srcs)}")
print()
print(f"[1] Broken wikilinks: {len(broken)}")
for f, t in broken:
    print(f"    - {f} -> [[{t}]]")
print()
print(f"[2] Orphan notes (no in/out links): {len(orphans)}")
for o in orphans:
    print(f"    - {o}")
print()
print(f"[3a] L2 notes NOT referenced in _index.md: {len(not_in_index)}")
for n in not_in_index:
    print(f"    - {n}")
print(f"[3b] _index.md wikilinks to MISSING notes: {len(index_dangling)}")
for d in index_dangling:
    print(f"    - [[{d}]]")
print()
print(f"[4] Uncompiled / pending sources: {len(uncompiled)}")
for b, s, pend in uncompiled:
    print(f"    - {b} (status: {s}, pending items: {pend})")
print()
print(f"[5a] Notes MISSING '## Fuente — referencia' (INFORMATION LEAK): {len(fuente_missing)}")
for n in fuente_missing:
    print(f"    - {n}")
print(f"[5b] '## Fuente — texto' OVER verbatim limit ({VERBATIM_LIMIT} words): {len(verbatim_over)}")
for n, wc in verbatim_over:
    print(f"    - {n} ({wc} words) -> should be reference-only")
print()
print("=== end ===")
