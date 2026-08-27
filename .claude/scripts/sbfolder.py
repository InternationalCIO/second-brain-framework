#!/usr/bin/env python3
"""List + content-hash every file in a folder, for /SBcompiler *folder sources*.

A folder source is a single `src-*.md` ficha (`location: out`, `kind: folder`)
that points to a directory living OUTSIDE the Second Brain (e.g. a OneDrive
folder). This script expands that directory into a per-file manifest so the
compiler can detect, file by file, what is new / changed / unchanged — without
ever moving the folder into `L1 - Sources/`.

Usage:
    python sbfolder.py [--recursive] [--ext .pdf,.docx,all] <folder>

  --recursive : descend into subfolders (default: first level only).
  --ext       : comma-separated extension allowlist (e.g. ".pdf,.docx").
                Use "all" for every readable file (binary denylist applies).
                Default: a sensible readable-document allowlist (see READABLE).

Output: one line per file, sorted, as
    <relative/path/with/forward-slashes>\t<sha256-16>
Hashes the raw BYTES (works for PDF/DOCX/PPTX and any binary), first 16 hex —
same width as sbhash.py. Skips hidden files/dirs and obvious binaries.

Home of all framework scripts: Second Brain/.claude/scripts/
"""
import sys
import os
import hashlib

# Readable document/text formats — the default allowlist ("todos los legibles").
READABLE = {
    ".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
    ".txt", ".md", ".markdown", ".rst", ".csv", ".tsv",
    ".rtf", ".odt", ".odp", ".ods", ".html", ".htm", ".json", ".yaml", ".yml",
}
# Never hash these, even under --ext all.
BINARY_DENY = {
    ".exe", ".dll", ".so", ".dylib", ".bin", ".zip", ".rar", ".7z", ".gz",
    ".tar", ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg", ".webp",
    ".mp3", ".mp4", ".mov", ".avi", ".mkv", ".wav", ".psd", ".ai", ".ttf",
    ".otf", ".woff", ".woff2", ".db", ".sqlite", ".lnk", ".tmp",
}


def parse_args(argv):
    recursive = "--recursive" in argv
    rest = [a for a in argv if a != "--recursive"]
    exts = None
    excludes = []
    if "--ext" in rest:
        i = rest.index("--ext")
        try:
            spec = rest[i + 1]
        except IndexError:
            sys.exit("usage: python sbfolder.py [--recursive] [--ext .pdf,.docx,all] [--exclude a,b] <folder>")
        del rest[i:i + 2]
        if spec.strip().lower() == "all":
            exts = "ALL"
        else:
            exts = {e if e.startswith(".") else "." + e for e in
                    (x.strip().lower() for x in spec.split(",")) if e}
    if "--exclude" in rest:
        i = rest.index("--exclude")
        try:
            spec = rest[i + 1]
        except IndexError:
            sys.exit("usage: python sbfolder.py [--recursive] [--ext .pdf,.docx,all] [--exclude a,b] <folder>")
        del rest[i:i + 2]
        excludes = [s.strip() for s in spec.split(",") if s.strip()]
    if not rest:
        sys.exit("usage: python sbfolder.py [--recursive] [--ext .pdf,.docx,all] [--exclude a,b] <folder>")
    return recursive, exts, excludes, rest[0]


def wanted(name, exts):
    ext = os.path.splitext(name)[1].lower()
    if ext in BINARY_DENY:
        return False
    if exts == "ALL":
        return True
    if exts is None:
        return ext in READABLE
    return ext in exts


def hash_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def excluded(rel, excludes):
    return any(x in rel for x in excludes)


def main():
    recursive, exts, excludes, folder = parse_args(sys.argv[1:])
    if not os.path.isdir(folder):
        sys.exit(f"not a directory: {folder}")

    rows = []
    if recursive:
        for root, dirs, files in os.walk(folder):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for name in files:
                if name.startswith(".") or not wanted(name, exts):
                    continue
                full = os.path.join(root, name)
                rel = os.path.relpath(full, folder).replace(os.sep, "/")
                if excluded(rel, excludes):
                    continue
                rows.append((rel, hash_file(full)))
    else:
        for name in sorted(os.listdir(folder)):
            full = os.path.join(folder, name)
            if not os.path.isfile(full) or name.startswith(".") or not wanted(name, exts):
                continue
            if excluded(name, excludes):
                continue
            rows.append((name, hash_file(full)))

    for rel, digest in sorted(rows):
        print(f"{rel}\t{digest}")


if __name__ == "__main__":
    main()
