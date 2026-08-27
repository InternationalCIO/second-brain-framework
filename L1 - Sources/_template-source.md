---
title: <Title of the original source>
type: source
tags: [topic]
created: 2026-08-25
author: <who made it>
url: <original web link, if any>
path: <absolute path to the local original, if it lives elsewhere on disk>
format: article | pdf | video | podcast | conversation | book | note
location: in            # in = content stored in this note | out = external reference (fetched on compile)
kind: file              # file (default) | folder — folder = `path` points to a directory; the compiler expands it (see below)
recursive: false        # (folder only) also descend into subfolders
glob:                   # (folder only) optional extension filter, e.g. ".pdf,.docx"; empty = all readable formats
exclude:                # (folder only) optional path substrings to skip, e.g. "workshop agentes" (a code subproject)
status: captured        # captured | processed
source_hash: <sha256 of the body below — used when location: in — set by /SBcompiler>
origin_hash: <sha256 of the external original (url/path), or of the folder manifest when kind: folder — set by /SBcompiler>
compiled_at: <YYYY-MM-DD of last compilation — set by /SBcompiler>
compiled_into: []      # (L2 - Compiled/...md) files created from this source
---

# <Source title>

**One-line summary:** <What this source is, in a sentence.>

## Key excerpts / notes
<Quotes (marked as quotes) and raw notes. Preserve original meaning; don't editorialize here — that goes in compiled notes.>

> "<verbatim quote>"

## To compile
<Ideas worth turning into atomic notes in L2 - Compiled/.>
- [ ] <idea → future note>

<!-- FOLDER SOURCES ONLY (kind: folder). The compiler fills and maintains this
     per-file manifest via .claude/scripts/sbfolder.py — one row per document in
     the folder, with its content hash and the notes it compiled into. This is
     how incremental detection works file-by-file. Do not edit by hand.

## Files (manifest)
| file | hash | compiled_into |
|------|------|---------------|
| subfolder/report.pdf | a1b2c3d4e5f6a7b8 | (L2 - Compiled/some-note.md) |
-->

