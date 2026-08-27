# claude.md — Schema (Layer 3)

> **Schema of this Second Brain**, following the Karpathy LLM-Wiki pattern. This file does **not** hold knowledge, does **not** hold the config (that lives in `config.md`), and does **not** duplicate the operating rules — it describes the structure and **points to where the config and the rules live**. It stays **100% generic** (no per-brain values), so it changes only when the *architecture* of the SB changes, not on every compile.

Portable, self-contained folder (take `Second Brain/`, take everything).

---

## The three layers (Karpathy LLM-Wiki)

| Layer | Where | Role |
|-------|-------|------|
| **L1 — Raw sources** | `L1 - Sources/` | Immutable ground truth. Pointer + excerpts per source (`location: in`/`out`). Never rewritten by the compiler. |
| **L2 — The wiki** | `L2 - Compiled/` | Atomic notes (one idea per file) **plus the index/MOC `_index.md`**. This is the knowledge + its map. A real **Obsidian vault**: openable in Obsidian and readable by a human, and also optimized for an LLM. It does **not** need to fit in a single context window; it can grow without limit. |
| **L3 — The schema** | `claude.md` (this file, generic) + `config.md` (per-brain values) | Structure + pointers to config/rules. Config values live in `config.md`, not here. |

Cross-cutting: **`log.md`** — append-only provenance journal (episodic memory: what each run ingested/changed).

Derived output (not a layer): **`L2 - Rendered/`** — the **Corpus Core**: the corpus **projected** from L2 (`/SBrender`), optimized to paste into an LLM prompt as the agent's first-cycle knowledge base. Each render is a dated snapshot named **`CorpusCore-<date>-<time>-<N>ktok.md`**. Read-only projection, regenerable and disposable — knowledge lives in L2, not here. (The agent that consumes it also needs an identity/behaviour prompt → **`Test/server/persona.md`**; `system prompt = persona.md + Corpus Core`. The `Test/` folder is the end-to-end test harness — not part of the brain.)

---

## Config — lives in `config.md` (not here)

The SB's tunables are **not** in this schema — they live in **`config.md`** at the vault root. Its **YAML frontmatter is the single source of truth**, read by the scripts (`sbrender.py`, `sblint.py`) via **`.claude/scripts/sbconfig.py`** and by the commands. This keeps `claude.md` **100% generic** (shareable/updatable across brains) while the per-brain values live in an **instance** file.

- **`config.md`** = the instance's values (per-brain; not synced from the generic repo).
- **`configtemplate.md`** (root) = the generic template with `{{tokens}}` + defaults. **`/SBInit`** merges it → `config.md`.
- **`/SBCreatePersona`** reads `config.md` to fill the agent's `persona.md`.

Fields (values + full descriptions in [`config.md`](<config.md>) / [`configtemplate.md`](<configtemplate.md>)):

| Frontmatter key | Governs |
|---|---|
| `sb_name` | Nombre del SB. Alimenta `/SBCreatePersona` (`{{SB_NAME}}`) y la web de prueba. |
| `sb_description` | Contexto/propósito del SB. Alimenta la persona (`{{SB_DESCRIPTION}}`) y la web. |
| `language` | Idioma de cada nota de L2 (default es-ES). Citas literales en su idioma original. |
| `note_length_words` | Objetivo/tope blando de prosa por nota (no tope duro; el render hace caber el corpus). |
| `verbatim_embed_limit_words` | Umbral para incrustar `## Fuente — texto` vs solo referencia. Lo usa `sblint.py`. |
| `corpus_budget_tokens` | Techo de tokens de un `/SBrender` (degrada referenciando, nunca descarta). Lo usa `sbrender.py`. |
| `chars_per_token` | Heurística offline tokens↔chars de `sbrender.py`. |

---

## Core invariant — the compile NEVER loses semantics or information
**Non-negotiable.** Compiling L1 → L2 may **optimize, compact, clean and structure** — it must **NEVER lose semantics or information.** The way it achieves this: it distils *and* **references**. Every piece of source information ends up in one of two states, never dropped:
- **Distilled** into an L2 note (in the author's voice, verbatim quotes where the exact words are the content), **or**
- **Referenced** with a **resolvable pointer** (exact URL / file path / anchor) so the full fidelity is always one hop away.

The only thing that may be discarded is **pure noise with no information** (logos, empty files, layout-only assets). Anything carrying information **survives** — as a note or as an actionable reference. "Distil ≠ discard." L1 (and the original) remain the immutable ground truth backing every reference. `lint` must flag any concept that has information but neither content nor a resolvable reference (an *information leak*).

**Pointer visibility (public vs internal).** A reference has two possible pointers, and the invariant requires **at least the internal one, always**:
- **Internal pointer** — the exact **source path** (the original file in its folder / the L1 ficha row / the `[[src-...]]` wikilink). Always resolvable **by the owner/system**, so information is **never lost** even when nothing is public.
- **Public pointer** — a shareable **URL** (e.g. a website / a song's page), stored when the artifact is public.

Behaviour, so the system stays **truthful without ever leaking or fabricating**:
- If the artifact is **public** → answer with its public pointer.
- If it's **private** (no public URL) → the information is still not lost (internal pointer + original), but the honest answer to a third party is *"not publicly available"* (optionally *"the author holds it"*) — **never invent a link, never expose private content** that isn't meant to be shared.
Each note therefore records the **internal pointer always**, the **public link when it exists**, and a **visibility** hint (public / private) so answers adapt to who is asking.

**Note structure & the embed-vs-reference decision.** Every L2 note is: **Resumen** (one-line gist) · **Idea** (distilled knowledge, in the author's voice) · **Fuente** — the invariant made structural, split into **two distinct fields** — and an optional **Why it matters** and a **Relacionadas** block:

- **`## Fuente — texto`** — the **verbatim text embedded**. Present **only** when the artifact's length **≤ the verbatim embed limit** (`verbatim_embed_limit_words` in `config.md`); omitted otherwise.
- **`## Fuente — referencia`** — the **resolvable pointer** (internal path/`[[src-...]]` always; public link if any; visibility hint). **Always present** — it is the invariant's minimum.

Three legal states, one illegal: **referencia alone** (artifact over the limit — pointer still resolves, nothing lost) · **texto + referencia** (artifact within the limit — embedded *and* pointed to) · ❌ **texto alone, no referencia** (forbidden: without a pointer there is no way back to ground truth).

The embed-vs-reference choice at **compile** time is **mechanical, by word count** of the artifact against the **verbatim embed limit** in `config.md`. This limit is generous on purpose: the note keeps the literal text whenever it reasonably fits. **What ends up in the Corpus Core is a separate, later decision made by the render** (see below) — the note stores richly; the render decides what to inline vs reference to fit the budget.

`lint` checks it: a note missing `## Fuente — referencia` = information leak; a `## Fuente — texto` block **over** the verbatim embed limit = flag (should have been reference-only).

(`## Why it matters / how I'd use it` is optional and secondary — the first prose dropped in a `--brief` render.)

## The render (Corpus Core) — invariant + degradation ladder
**Render invariant (twin of the compile's):** the render **optimizes for the prompt but NEVER loses information.** It inlines first-level content and **references (resolvable pointer)** the rest; it drops only **scaffolding with no knowledge** (frontmatter bookkeeping, wikilink syntax, blank lines). It must therefore **carry the pointers** (`## Fuente — referencia`) so the Corpus Core can answer *"where is it"*.

**The render is the decider of detail, not the compiler.** Notes are stored rich (up to the note length target); the render chooses, **per note**, how much detail to inline so the whole corpus fits the **token budget** (`corpus_budget_tokens` in `config.md`). Two rules make this lossless:

1. **It swaps pre-written blocks — it NEVER paraphrases.** Shortening by rewriting prose would lose nuance; instead the render picks among blocks the compiler already wrote. Degradation ladder, per note:
   - **L1 — full:** `Idea` (complete) + `Fuente — texto` (verbatim) + `Fuente — referencia`.
   - **L2 — medium:** `Idea` (complete) + `Fuente — referencia` (drop the verbatim).
   - **L3 — minimal:** `Resumen` + `Fuente — referencia` (gist + pointer to the full L2 note).
   At every level the dropped detail is **one hop away** via the reference (the full note lives in L2, the artifact behind its pointer) → **no information lost**.

2. **Pooled greedy allocation, not rigid equal shares.** Quick sanity heuristic: per-note budget ≈ **total budget / N notes** (with the 80 000-token / ~320 000-char budget, ~80 notes fit fully at the 1 000-word target). But the render does **not** hand every note an equal slice — that wastes budget on short notes and over-squeezes rich ones. Instead:
   - Start with **every note at L1 (full).**
   - If the total **≤ budget** → done, nothing degraded.
   - If **over budget** → degrade greedily (the notes that free the most tokens / are least central first: L1→L2, then L2→L3) **until it fits.**
   - **Report** what was degraded (so truncation is never silent).
   - If it still won't fit at L3-for-all without losing information → **flag the overflow**, never silently truncate.

**Access (public vs internal).** Today the SB is, by definition, **public** for its target audience via the agent → the Corpus Core is simply the whole corpus. Design for when categorization exists:
- **Default (`/SBrender`) = "B", shareable** — public links inline; private artifacts → *"no disponible públicamente — lo tiene el autor"*, **without** dumping internal paths. **This is the render that gets injected.**
- **`/SBrender --with-internal` = "A", owner-only** — also includes internal pointers (local paths). Generated on demand; **never** the injected one.

## Where the rules live (this schema does not repeat them)
- **Creation / compilation rules** → the **`/SBcompiler`** command (in `.claude/commands/`). It is the operator: how sources become atomic notes, hashing/incremental detection, index update, and the `lint` health-check. **Single source of truth for the workflow.**
- **Note-writing conventions** (one idea per note, Resumen first, Obsidian wikilinks, semantics-preserving, human+LLM readable) → **`README.md`**.
- **Agent identity/behaviour** (the system prompt that wraps the Corpus Core) → **`Test/server/persona.md`**, generated by **`/SBCreatePersona`** as a **merge of `personatemplate.md`** (root — the persona text + fixed veracity rules, with `{{tokens}}`) **and `config.md`** (the values). Edit the template to change behaviour; the config fills the tokens.
- **SB config & initialization** (generate/validate `config.md` from `configtemplate.md`) → **`/SBInit`**.

## Note rules (essentials)
1. **One idea per note** (if the title needs "and", it's two notes). For your **own corpus** (essays, book), the atomic unit may be an essay or a major concept — don't over-fragment your own work.
2. **Resumen first** — YAML frontmatter + a one-line `**Resumen:**` (the gist; a reader, human or LLM, gets the whole point from it). *(Legacy notes may still say `**TL;DR:**`; treated as equivalent.)*
3. **Obsidian wikilinks** — link between notes with `[[note-name]]` (or `[[note-name|visible text]]`) so Obsidian's graph and backlinks work. Obsidian resolves by filename, so the same form links across folders (e.g. a note to its source `[[src-...]]`). In frontmatter, `source:`/`related:` hold wikilinks as strings, e.g. `related: ["[[other-note]]"]`. No relative `[](<...>)` links between notes.
4. **Preserve semantics — don't lose content or voice.** Layer 2 is a wiki a human reads in Obsidian *and* an LLM consumes, so notes must read well as prose. For your **own writing**, keep your voice and quote verbatim the passages where the exact wording *is* the content; don't paraphrase nuance away. For **external sources**, distil in your own words but keep the key quotes. **Target length ~1 000 words** (see Config) — not a hard cap, but aim there; the **render**, not the note, enforces the corpus budget (by referencing, never truncating).
5. **The four sections** (see Core invariant for the full spec): `**Resumen:**` line · `## Idea` · `## Fuente — texto` (only if artifact ≤ verbatim embed limit) · `## Fuente — referencia` (always) · optional `## Why it matters / how I'd use it` · `## Relacionadas` (wikilinks to related notes). `## Fuente — referencia` is the invariant's minimum and must never be empty.
6. **Language (config)** — every note is written in the language set in **`config.md`** (`language`, currently es-ES), whatever the source language; verbatim quotes keep their original language. File names stay `kebab-case` (may be Spanish).

(Full workflow lives in `/SBcompiler`; this is just the always-loaded summary.)

## Entry point for a model
1. Read this schema to get oriented.
2. Go to the **wiki index → [`_index.md`](<L2 - Compiled/_index.md>)** for the compiled knowledge, grouped by topic, each idea linking to its atomic note.
3. Drop into individual `L2 - Compiled/*.md` for detail, or `L1 - Sources/` for ground truth.

## Map
- Knowledge index (L2): [`_index.md`](<L2 - Compiled/_index.md>)
- Rules & note conventions: [`README.md`](<README.md>)
- Compiler + lint: `/SBcompiler` (in `.claude/commands/`)
- Render — the **Corpus Core** (context pack for an LLM): `/SBrender` → `L2 - Rendered/CorpusCore-<date>-<time>-<N>ktok.md`
- Config: [`config.md`](<config.md>) (per-brain values) · template [`configtemplate.md`](<configtemplate.md>) → `/SBInit`
- Agent persona: template [`personatemplate.md`](<personatemplate.md>) + `config.md` → `/SBCreatePersona` → [`Test/server/persona.md`](<Test/server/persona.md>) · test harness: `Test/` (`public/` frontend, `server/` SBAgent, `start.bat`)
- Helper scripts: `.claude/scripts/` (e.g. `sbhash.py`, `sbconfig.py` — config loader)
- Run journal: [`log.md`](<log.md>)
- Templates: [note](<L2 - Compiled/_template-note.md>) · [source](<L1 - Sources/_template-source.md>)
- Backlog / decisions: [`TODO.md`](<TODO.md>)
