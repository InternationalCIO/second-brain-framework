---
title: <Natural-language title of the single idea>
type: note
tags: [topic, subtopic]
status: seed            # seed | growing | evergreen
created: 2026-08-25
updated: 2026-08-25
source: ["[[src-...]]"]            # Obsidian wikilink(s) to the source note(s); omit if original thought
related: []                       # e.g. ["[[other-note]]"] — Obsidian wikilinks
visibility: public                # public | private — is the underlying artifact publicly available?
---

# <Same title as frontmatter>

**Resumen:** <One sentence a human or an LLM can read to get the whole point. (Legacy notes may say **TL;DR:** — equivalent.)>

## Idea
<Language: write the note in the language configured in config.md (`language`; currently es-ES), whatever the source language; keep verbatim quotes in their original language.
The single idea, faithful to the source and readable as prose (this is an Obsidian vault a human reads too).
Keep it atomic — one idea per note — but DON'T over-fragment: for the author's OWN corpus (essays, book) the atomic unit can be a whole essay or a major concept, not 2–3 micro-notes.
Target length ~1000 words (see config.md `note_length_words`) — not a hard cap; the render, not the note, enforces the Corpus Core budget by referencing.
For the author's OWN writing: keep their voice and quote verbatim the passages where the exact wording *is* the content.
For EXTERNAL sources: distil in your own words, but keep the key quotes.>

> "<verbatim quote where the exact wording carries the meaning — this belongs to the Idea, not to Fuente — texto>"

## Fuente — texto
<OPTIONAL — include ONLY when the underlying artifact's literal text is ≤ the verbatim embed limit in config.md (`verbatim_embed_limit_words`; currently 1000 words): a poem, a song lyric, a short essay, a short quote whose exact wording IS the content. Paste the artifact VERBATIM here, in its original language. If the artifact is longer than the limit, OMIT this whole section and rely on Fuente — referencia. Never leave this present-but-empty; delete the header if unused.>

## Fuente — referencia
<ALWAYS present — the invariant's minimum. One line per source:
- [[src-...]] — público: <URL if the artifact is public> · interno: <original path> · visibilidad: pública|privada
Rules: the internal pointer (the [[src-...]] wikilink and/or the original path) is ALWAYS given. The public URL only if the artifact is genuinely public. Never invent a link; if private, say so honestly.>

## Why it matters / how I'd use it
<OPTIONAL, secondary — concrete application; turns a fact into a usable heuristic for a model. First prose dropped in a --brief render.>

## Relacionadas
- [[other-note]] · [[another-note]]
