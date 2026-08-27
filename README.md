# Second Brain (SB) — the framework

A personal knowledge base in Markdown, **optimized to be read and reasoned over by LLMs — and by a human in Obsidian**. Layer 2 is a real **Obsidian vault**: plain Markdown with `[[wikilinks]]` so the graph and backlinks work, while any tool or model can still consume the files. It preserves the author's meaning and voice (no lossy over-summarizing), and it does **not** need to fit in a single context window — a model enters via the index and drills into the notes it needs.

> **This README only *explains* the framework.** To *operate*, the system needs just two things: **`claude.md`** (the schema, always loaded) and the **`.claude/commands/`** (the engine). Everything else is data.

**Self-contained & portable:** knowledge, schema *and* commands all live inside this `Second Brain/` folder. Take the folder, take the whole system. The `/SB*` commands work when you use `Second Brain/` as your project.

---

## The philosophy (Karpathy LLM-Wiki pattern)

Following Andrej Karpathy's **LLM-Wiki** pattern (April 2026): an LLM acts as a **compiler** that turns raw sources into a self-maintained markdown wiki. Our adaptation: the wiki is a navigable **Obsidian vault** (a model enters through its index `_index.md` and drills into notes; it need not fit in one context window) that stays faithful to the sources' meaning. Three layers — **raw sources → the wiki → the schema**:

```
Layer 1  L1 - Sources/     raw captured material — immutable ground truth (1 file per source)
   │        │  compiled by /SBcompiler
   ▼        ▼
Layer 2  L2 - Compiled/    THE WIKI: atomic notes (one idea per file) + the index (_index.md)
   │        │  (the index / MOC lives INSIDE the wiki)
   ▼
Layer 3  claude.md         THE SCHEMA: structure + note rules + pointers to the commands
```

Cross-cutting: **`log.md`** — append-only provenance journal (what each run ingested/changed).

**Key point:** the **index lives inside the wiki** (`_index.md`), and the top layer is the **schema** (`claude.md`) — always loaded, lightweight, it holds the structure + the essential note rules and points to the commands. The **operating rules** are **not** duplicated anywhere: they live in the commands.

**Note-type lineage (Zettelkasten):** `L1 - Sources/` = literature notes · `L2 - Compiled/*.md` = permanent/atomic notes · `L2 - Compiled/_index.md` = structure/index note (MOC).

---

## The commands (the engine)

They live in `.claude/commands/` and run with `Second Brain/` as the project.

**Setup & config**
- **`/SBInit`** — initialize/validate the SB configuration. Shows every field of **`config.md`** (SB **name** + **description**, language, note target, verbatim limit, Corpus Core budget, chars/token) with its default so you validate/edit, then generates `config.md` from `configtemplate.md`. Can also do a full **reset** (wipe L1/L2/renders/agent corpus, reset log & index) to start a brand-new brain, with explicit confirmation. Run it first on a new SB.

**Sources & compile**
- **`/SBaddsourceout`** — register an external source (pointer, no copy).
- **`/SBlistsource`** `in|out|all` — list sources.
- **`/SBcompiler`** — the compiler. Turns new/changed sources into atomic notes and updates the wiki index. Incremental (content-hash detection). **Single source of truth for the note-writing rules.** Also a **`lint`** mode: health-check for contradictions, concepts without a note, stale index entries, orphan notes, broken links, **information leaks** (`## Fuente — referencia` missing) and verbatim over the limit (no auto-deletion).
- **`/SBdeletesourceout`** — **undo** an external source by number (deletes its single-source notes, detaches multi-source ones, cleans the index, removes the ficha) — plan + confirmation; never bulk.

**Render & agent**
- **`/SBrender`** — generate the **Corpus Core**: **project** L2 into a single LLM-ready file (`L2 - Rendered/CorpusCore-<date>-<time>-<N>ktok.md`), the agent's first-cycle knowledge base. No argument = everything; a note = that note + its related cascade (`--depth N`); also `topic:`/`tag:`/`--brief`/`--with-sources`/`--with-internal`/`--budget`. **Render invariant (twin of the compile's):** optimizes for the prompt but **never loses information** — inlines first-level content and **references** the rest (carries the pointers), degrading by a block-swap ladder (full → medium → minimal) to fit the token **budget** (config.md `corpus_budget_tokens`, 80 000), never paraphrasing, never truncating silently. The **vault is to live in; the Corpus Core is to send**.
- **`/SBCreatePersona`** — generate the agent's **`Test/server/persona.md`** (its system prompt) from `config.md` + the **fixed veracity rules** (which live in the command). Asks the open choices (voice/language/tone) or takes defaults. Regenerable; preserves your `## Ajustes manuales`.
- **`/SBPublish`** — leave **SBAgent** ready: (re)generate the persona and place the chosen `CorpusCore-*.md` into `Test/server/corpus/` (`--render` to render fresh first). Then run `Test/start.bat`.
- **`/SBfullWF`** — the **full pipeline in one step**: chains `/SBcompiler → /SBrender → /SBCreatePersona → /SBPublish`. Optional argument is forwarded to `/SBcompiler` (URL/path/`in`/`out`/`all`). Leaves SBAgent ready — just restart the server.

**Distribution (master ↔ brains)**
- **`/SBUpdateFromMaster`** — pull generic framework updates from the **master repo** into this brain. Checks the remote SHA (`git ls-remote`) against `.sbframework.json`; if it changed, clones to a temp dir, **previews** which generic files are new/changed, and on confirmation copies **only** the manifest files over — **never** touching your instance (`config.md`, `.env`, `L1/L2`, `persona.md`, `corpus/`, `log.md`). First run asks the master URL once and stores it. Only downloads when something actually changed.
- **`/SBUpdateToMaster`** — *(master/dev brain only — NOT distributed)* the reverse: publish this brain's changed **generic** files (those in `framework-manifest.txt`) up to the master, with a diff + confirmation before the push. Requires write access to the repo.

---

## Files & folders

```
Second Brain/                     ← self-contained, portable
├── claude.md                     ← LAYER 3: schema (100% generic) + pointers to config/rules
├── config.md                     ← per-brain config VALUES (frontmatter = single source of truth)
├── configtemplate.md             ← generic config template → /SBInit generates config.md
├── framework-manifest.txt        ← list of GENERIC files (what the update commands sync)
├── .sbframework.json             ← per-brain: master repo URL + last-synced version (instance)
├── README.md                     ← this file — explains the framework (not needed to operate)
├── log.md                        ← append-only run journal (provenance)
├── TODO.md                       ← backlog + design decisions (done / pending)
├── .claude/
│   ├── commands/                 ← the engine: SBInit, SBaddsourceout, SBlistsource, SBcompiler,
│   │                                SBdeletesourceout, SBrender, SBCreatePersona, SBPublish, SBfullWF,
│   │                                SBUpdateFromMaster (+ SBUpdateToMaster, master/dev brain only)
│   └── scripts/                  ← helper scripts: sbconfig (config loader), sbhash, sbfolder,
│                                    sbextract, sblint, sbrender, sbundo, sbmigrate_notes_v2
├── L1 - Sources/                 ← LAYER 1: reference notes (pointer + excerpts, NOT full copies)
│   └── _template-source.md
├── L2 - Compiled/                ← LAYER 2: the wiki
│   ├── _index.md                 ← the wiki index / MOC (knowledge entry point)
│   └── _template-note.md
├── L2 - Rendered/                ← DERIVED output (not a layer): CorpusCore-*.md snapshots (/SBrender)
└── Test/                         ← end-to-end test harness (NOT part of the brain)
    ├── start.bat                 ← one-click: installs deps, launches server, opens the browser
    ├── public/                   ← frontend: index.html (dumb chat UI)  [future GitHub repo]
    └── server/                   ← backend: SBAgent  [future GitHub repo]
        ├── main.py               ← FastAPI + Anthropic (Haiku); system = persona.md + Corpus Core
        ├── persona.md            ← agent identity/behaviour (generated by /SBCreatePersona)
        ├── corpus/               ← Corpus Core snapshot the agent serves (placed by /SBPublish)
        ├── requirements.txt · .env.example · .gitignore   (.env with the API key is gitignored)
```

> The helper folder is **`scripts`**, not `skills`: in Claude Code `.claude/skills/` is reserved for *Skills* (auto-discovered `SKILL.md` capabilities). `sbhash.py` is a plain helper script, so it lives in `.claude/scripts/`.

---

## Distribution — generic framework vs per-brain instance

The framework lives in a **public master repo** (`second-brain-framework`), and each brain is an **instance** that consumes it. Code flows between them with two commands; **your knowledge and secrets never travel**.

**The split — what's generic vs what's yours:**

| Generic (synced with the master) | Instance (never leaves the brain) |
|---|---|
| `claude.md` (schema), `configtemplate.md`, `personatemplate.md`, `README.md` | `config.md` (your values), `.env` (your API key) |
| `.claude/commands/SB*` (except `/SBUpdateToMaster`), `.claude/scripts/*.py` | `L1 - Sources/*` sources, `L2 - Compiled/*` notes, `_index.md` |
| `L1`/`L2` **templates** (`_template-*`) | `L2 - Rendered/*`, `Test/server/persona.md`, `Test/server/corpus/*` |
| `Test/` agent **code** (`main.py`, `index.html`, `start.bat`, …) | `log.md`, `.sbframework.json` |

The exact generic list is **`framework-manifest.txt`** — the update commands read it to know what to copy. Anything not in it is instance and is never touched.

**Bootstrapping a NEW brain (first time) → clone the repo directly.** You can't run `/SBUpdateFromMaster` yet: the command lives *inside* the repo, so it doesn't exist until you have the repo (chicken-and-egg). That first download brings the whole skeleton **and** the commands:

```
git clone https://github.com/InternationalCIO/second-brain-framework.git "My New Brain"
rm -rf "My New Brain/.git"          # detach: this brain won't push its data to the public repo
```
Then open it in Claude Code and: **`/SBInit`** (create `config.md`) · set `Test/server/.env` (your API key) · add sources · **`/SBfullWF`**.

**Keeping a brain up to date → `/SBUpdateFromMaster`.** Run it whenever you want. It compares the remote SHA against `.sbframework.json`, **only pulls what changed**, previews the diff, and never touches your instance. It's *pull* — you trigger it; nothing changes behind your back. (For hands-off updates, hang it off a scheduled task.)

**Publishing framework changes → `/SBUpdateToMaster` (maintainer only).** Edit the generic files in the **master/dev brain**, then this command pushes the changed manifest files up, with a diff + confirmation. It lives **only** in the master brain and is **not** in the manifest, so consumer brains can't push. To add a new generic file: create it, add its path to `framework-manifest.txt`, and `/SBUpdateToMaster` publishes both.

**Access:** the master is **public** → anyone can read/clone, but only the owner (and explicit collaborators) can push. Nothing sensitive is in it: `config.md`, `.env`, knowledge, persona and corpus stay out by design.

---

## Note conventions (Layer 2)
> **Core invariant (non-negotiable):** the compile **never loses semantics or information.** It optimizes, compacts, cleans and structures — and what it doesn't distil into L2, it **references with a resolvable pointer** (exact URL / path / anchor). If the compiler decides a song's full lyric isn't first-level info and leaves it out, it **must still know where it is** so it can point the user to it. Only pure noise (logos, empty files) is discarded. Distil ≠ discard.

The compiler follows these when writing notes (full workflow in `/SBcompiler`, config in **`config.md`**):
1. **One idea per note.** For the author's **own corpus** (essays, book), the atomic unit can be an essay or a major concept — don't over-fragment original work.
2. **Structure:** `**Resumen:**` (one-line gist; legacy `TL;DR:` = equivalent) · `## Idea` · `## Fuente — texto` (verbatim, **only** if the artifact ≤ the verbatim embed limit in config.md, currently 1000 words) · `## Fuente — referencia` (**always** — internal pointer `[[src-...]]` + public URL if public + visibility) · optional `## Why it matters / how I'd use it` · `## Relacionadas`.
3. **Obsidian `[[wikilinks]]`** between notes — `[[note-name]]` or `[[note-name|visible text]]`, so the graph and backlinks work. Obsidian resolves by filename, so a note links to its source the same way: `[[src-...]]`. Frontmatter `source:`/`related:` hold wikilinks as strings (e.g. `related: ["[[other-note]]"]`).
4. **Preserve semantics, human + LLM readable.** Notes read well as prose for a person in Obsidian and stay faithful to the source: keep the author's voice and quote verbatim where the exact wording *is* the content; distil external sources in your own words but keep key quotes. **Target length ~1000 words** (see config.md) — not a hard cap; the **render** enforces the Corpus Core budget by referencing, never truncating.
5. **`## Fuente — referencia` is the invariant's minimum** and must never be empty — `lint` flags a missing one as an information leak.
6. **Language** — every note is written in the language set in `config.md` (`language`; currently Spanish, Spain / es-ES), regardless of the source language; verbatim quotes keep their original language.
7. **Naming:** `kebab-case.md`; sources prefixed `src-`.

## The Corpus Core & SBAgent (the test harness)

The vault (L2) is where knowledge **lives**; the **Corpus Core** is what you **send** to an LLM. `/SBrender` projects L2 into `L2 - Rendered/CorpusCore-<date>-<time>-<N>ktok.md`, fitting the token budget (config.md `corpus_budget_tokens`, 80 000) with a lossless **degradation ladder** (full → drop verbatim → gist + pointer) — it never paraphrases and never drops the pointers, so the corpus can always answer *"where is it"*.

**`Test/`** is a small end-to-end harness (not part of the brain) to try the whole circuit — *compile → render → the agent answers*:

- **`Test/server/`** — **SBAgent**: a FastAPI backend (`main.py`) that calls **Claude Haiku** with `system = persona.md + Corpus Core`. The corpus is cached between calls to cut cost.
- **`Test/public/`** — a dumb chat web (`index.html`).
- **`persona.md`** — the agent's identity/behaviour, generated by `/SBCreatePersona`. Presents itself as the **"Agente del Segundo Cerebro de <owner>"** (3rd person, never impersonates), and enforces the **veracity rules** derived from the core invariant (answers only from the Corpus Core; if it's not there, says so; public → link, private → *"not publicly available"*; never fabricates or leaks internal paths).

**Run it locally:**
1. `/SBInit` (once) → set the SB name/description and config.
2. `/SBrender` → produce a Corpus Core.
3. `/SBPublish` → generate the persona and place the corpus into `Test/server/corpus/`.
4. Put your Anthropic key in `Test/server/.env` (copy from `.env.example`; it's gitignored).
5. Double-click **`Test/start.bat`** (installs deps, launches the server, opens the browser) → **http://127.0.0.1:8787**.
   *(Or `cd Test/server && python main.py`.)* Restart the server after changing `persona.md` or the corpus.

## Using it with a model
Hand the model **`claude.md`** (the schema). It explains the structure, carries the essential note rules, and routes to the wiki index `L2 - Compiled/_index.md`. For focused work, add the relevant `L2 - Compiled/*.md`; ground-truth checks go to `L1 - Sources/`. Naming: `kebab-case.md`, sources prefixed `src-`.
