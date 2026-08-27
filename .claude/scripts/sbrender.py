#!/usr/bin/env python3
"""Render the L2 wiki into the CORPUS CORE — a single LLM-ready file, for /SBrender.

A READ-ONLY projection of Layer 2 — it never mutates the vault. It assembles the
compiled notes into ONE document, optimized to be pasted into a prompt as the
agent's first-cycle knowledge base.

RENDER INVARIANT (twin of the compile's): optimize for the prompt but NEVER lose
information. Inline first-level content, REFERENCE (resolvable pointer) the rest,
drop only scaffolding with no knowledge. The render carries the pointers
(`## Fuente — referencia`) so the Corpus Core can answer "where is it".

The render is the DECIDER OF DETAIL (not the compiler). It fits the corpus into
the token budget by SWAPPING pre-written blocks — it never paraphrases. Per-note
degradation ladder (each level keeps the pointer, so nothing is lost — the full
note is one hop away in L2):
    L1 full    : Idea (complete) + Fuente — texto (verbatim) + Fuente — referencia
    L2 medium  : Idea (complete) + Fuente — referencia            (drop verbatim)
    L3 minimal : Resumen + Fuente — referencia                    (gist + pointer)
Allocation is POOLED GREEDY, not equal shares: start every note at L1; if over
budget, degrade the biggest blocks first (L1->L2->L3) until it fits; report what
was degraded; if it still won't fit at L3-for-all, FLAG the overflow (never
truncate silently).

Access (public vs internal):
    default            -> "B" shareable: public URLs inline; private artifacts stay
                          honest ("no publicado"); NO internal paths. This is the
                          render that gets injected.
    --with-internal    -> "A" owner-only: also appends the internal path of each
                          source. Generated on demand; never the injected one.

Usage:
    python sbrender.py [SELECTOR] [--depth N] [--brief] [--with-sources]
                       [--with-internal] [--budget TOKENS] [--out PATH] [--root PATH]

  SELECTOR (what to include; default: everything):
    (nothing) / all          every note, in the index's topical order
    <note> [<note> ...]      those notes + their RELATED cascade (graph walk)
    topic:"Transformación..." only that index topic
    tag:ia                   only notes whose frontmatter tags include this tag

  --depth N        cascade depth for a note selector (N hops). Omit = FULL depth.
  --brief          drop the optional "why it matters" prose (tighter baseline)
  --with-sources   append an appendix of L1 source excerpts (not the manifests)
  --with-internal  include internal source paths (owner-only render "A")
  --budget TOKENS  override the Corpus Core token budget (default from ## Config)
  --out PATH       output file (default: "L2 - Rendered/CorpusCore-<date>-<time>-<N>ktok.md")
  --root PATH      vault root (default: current directory)

Home of all framework scripts: Second Brain/.claude/scripts/
"""
import sys
import os
import re
import datetime
from collections import deque

from sbconfig import load_config   # single source of truth: config.md (frontmatter)

argv = sys.argv[1:]
brief = "--brief" in argv
with_sources = "--with-sources" in argv
with_internal = "--with-internal" in argv


def take_opt(name, default):
    if name in argv:
        i = argv.index(name)
        try:
            val = argv[i + 1]
        except IndexError:
            sys.exit(f"missing value for {name}")
        del argv[i:i + 2]
        return val
    return default


out_path = take_opt("--out", None)
root = take_opt("--root", ".")
depth_raw = take_opt("--depth", None)
depth = int(depth_raw) if depth_raw is not None else None

# Config from config.md (frontmatter); --budget overrides the token budget.
cfg = load_config(root)
CHARS_PER_TOKEN = cfg["chars_per_token"]
budget_raw = take_opt("--budget", None)
budget_tokens = int(budget_raw) if budget_raw is not None else cfg["corpus_budget_tokens"]
budget_chars = budget_tokens * CHARS_PER_TOKEN
positionals = [a for a in argv if not a.startswith("--")]

L2 = os.path.join(root, "L2 - Compiled")
L1 = os.path.join(root, "L1 - Sources")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def read_note(basename):
    p = os.path.join(L2, basename + ".md")
    return read(p) if os.path.isfile(p) else None


def frontmatter_tags(text):
    m = re.search(r"^tags:\s*\[(.*?)\]", text, re.M)
    return ([t.strip().strip('"').lower() for t in m.group(1).split(",") if t.strip()]
            if m else [])


def strip_wikilinks(s):
    s = re.sub(r"\[\[([^\]|#]+)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]|#]+)\]\]", r"\1", s)
    return s


def strip_emphasis(s):
    """Remove Markdown bold/italic markers (cosmetic, no info): **x**/*x* -> x."""
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s, flags=re.S)
    s = re.sub(r"(?<![\w*])\*(\S(?:[^*\n]*?\S)?)\*(?![\w*])", r"\1", s)
    return s


def section(text, header_regex):
    pat = re.compile(r"(?ms)^##\s+" + header_regex + r"\s*$(.*?)(?=^##\s|\Z)")
    m = pat.search(text)
    return m.group(1).strip() if m else ""


def parse_note(text):
    body = re.sub(r"^---.*?---\n", "", text, count=1, flags=re.S)
    tm = re.search(r"^#\s+(.+)$", body, re.M)
    title = tm.group(1).strip() if tm else ""
    rm = re.search(r"^\*\*(?:Resumen|TL;DR):\*\*\s*(.+)$", body, re.M)
    resumen = rm.group(1).strip() if rm else ""
    return dict(
        title=title,
        resumen=resumen,
        idea=section(body, r"Idea"),
        texto=section(body, r"Fuente\s*[—-]\s*texto"),
        referencia=section(body, r"Fuente\s*[—-]\s*referencia"),
        why=section(body, r"Why it matters.*"),
    )


def edges(basename):
    """Related notes: `related:` targets + body wikilinks (excluding sources)."""
    txt = read_note(basename)
    if not txt:
        return []
    tgs = set()
    m = re.search(r"^related:\s*(.+)$", txt, re.M)
    if m:
        for t in re.findall(r"\[\[([^\]|#]+)", m.group(1)):
            tgs.add(t.strip())
    body = re.sub(r"^---.*?---\n", "", txt, count=1, flags=re.S)
    for t in re.findall(r"\[\[([^\]|#]+)", body):
        t = t.strip()
        if not t.startswith("src-"):
            tgs.add(t)
    tgs.discard(basename)
    return [t for t in tgs if read_note(t)]


# --- source internal-path map (for --with-internal) ---
src_path = {}
if os.path.isdir(L1):
    for fn in os.listdir(L1):
        if not fn.endswith(".md") or fn.startswith("_"):
            continue
        t = read(os.path.join(L1, fn))
        m = re.search(r"^path:\s*(.+)$", t, re.M)
        if m and m.group(1).strip():
            src_path[os.path.splitext(fn)[0]] = m.group(1).strip()


def render_reference(ref_text):
    """Clean the '## Fuente — referencia' block for the corpus: strip wikilink
    syntax; if --with-internal, append each source's internal path (owner-only)."""
    if not ref_text:
        return ""
    lines = []
    for ln in ref_text.splitlines():
        if not ln.strip():
            continue
        clean = strip_wikilinks(ln)
        if with_internal:
            for src in re.findall(r"\[\[([^\]|#]+)", ln):
                p = src_path.get(src.strip())
                if p:
                    clean = clean.rstrip() + f" · interno: {p}"
        lines.append(clean)
    return "\n".join(lines)


def render_block(nd, level):
    """Render one note at a degradation level (1 full, 2 medium, 3 minimal)."""
    out = [f"### {strip_emphasis(nd['title'])}"]
    ref = render_reference(nd["referencia"])
    if level <= 2:
        if nd["idea"]:
            out.append(strip_emphasis(strip_wikilinks(nd["idea"])))
        if level == 1 and nd["texto"]:
            out += ["", "Fuente (texto literal):", nd["texto"]]
        if ref:
            out += ["", "Fuente: " + ref if "\n" not in ref else "Fuente:\n" + ref]
        if not brief and nd["why"]:
            out += ["", "» Uso: " + strip_emphasis(strip_wikilinks(nd["why"]))]
    else:  # level 3 — minimal
        gist = nd["resumen"] or nd["idea"]
        if gist:
            out.append(strip_emphasis(strip_wikilinks(gist)))
        if ref:
            out += ["", "Fuente: " + ref if "\n" not in ref else "Fuente:\n" + ref]
    return "\n".join(out)


# --- topical order from the index ---
pairs = []  # (topic, note)
index = read(os.path.join(L2, "_index.md"))
topic, in_ideas = None, False
for line in index.splitlines():
    if line.startswith("## "):
        in_ideas = "Ideas clave" in line
        topic = None
    elif line.startswith("### "):
        topic = line[4:].strip()
    elif in_ideas and topic:
        m = re.search(r"\[\[([^\]|#]+)", line)
        if m:
            pairs.append((topic, m.group(1).strip()))

# --- selection ---
selector = positionals[0] if positionals else "all"
groups = []  # list of (heading, [notes]) preserving order

if selector == "all":
    order, seen = [], set()
    for t, n in pairs:
        if n not in seen:
            order.append((t, n))
            seen.add(n)
    for t, n in order:
        if not groups or groups[-1][0] != t:
            groups.append((t, []))
        groups[-1][1].append(n)
    scope = "todo"

elif selector.startswith("topic:"):
    want = selector[len("topic:"):].strip().strip('"').lower()
    notes = [n for t, n in pairs if want in t.lower()]
    groups.append((next((t for t, n in pairs if want in t.lower()), want), notes))
    scope = f'topic="{want}"'

elif selector.startswith("tag:"):
    want = selector[len("tag:"):].strip().lower()
    notes, seen = [], set()
    for t, n in pairs:
        if n in seen:
            continue
        txt = read_note(n)
        if txt and want in frontmatter_tags(txt):
            notes.append(n)
            seen.add(n)
    groups.append((f"tag: {want}", notes))
    scope = f"tag={want}"

else:  # note selector -> cascade
    seeds = [re.sub(r"[\[\]]", "", p).split("|")[0].strip() for p in positionals]
    seeds = [s for s in seeds if read_note(s)]
    visited, order = {}, []
    q = deque((s, 0) for s in seeds)
    while q:
        name, d = q.popleft()
        if name in visited:
            continue
        visited[name] = d
        order.append(name)
        if depth is None or d < depth:
            for nb in edges(name):
                if nb not in visited:
                    q.append((nb, d + 1))
    seed_titles = ", ".join(parse_note(read_note(s))["title"] for s in seeds)
    dtxt = "completa" if depth is None else f"{depth} salto(s)"
    groups.append((f"Red de: {seed_titles} (profundidad {dtxt})", order))
    scope = f"cascada<{','.join(seeds)}>@{('full' if depth is None else depth)}"

# flat ordered list of unique notes across groups
flat = []
seen = set()
for _, notes in groups:
    for n in notes:
        if n not in seen and read_note(n):
            flat.append(n)
            seen.add(n)
n_notes = len(flat)

# --- parse + build levels ---
parsed = {n: parse_note(read_note(n)) for n in flat}
levels = {n: {lv: render_block(parsed[n], lv) for lv in (1, 2, 3)} for n in flat}

# --- pooled greedy allocation to fit the budget ---
HEADER_OVERHEAD = 600  # doc + group headers, approx
level = {n: 1 for n in flat}


def body_chars():
    return sum(len(levels[n][level[n]]) for n in flat) + HEADER_OVERHEAD + 2 * n_notes


degraded = []  # (note, new_level)
while body_chars() > budget_chars and any(level[n] < 3 for n in flat):
    cand = max((n for n in flat if level[n] < 3), key=lambda n: len(levels[n][level[n]]))
    level[cand] += 1
    degraded.append((cand, level[cand]))

overflow = body_chars() > budget_chars  # still over even at L3-for-all
est_tokens = body_chars() // CHARS_PER_TOKEN
n_full = sum(1 for n in flat if level[n] == 1)
n_med = sum(1 for n in flat if level[n] == 2)
n_min = sum(1 for n in flat if level[n] == 3)

# --- assemble ---
mode = "A (owner-only, con punteros internos)" if with_internal else "B (compartible)"
lines = [
    "# Corpus Core — Second Brain (render para LLM)",
    f"> Base de conocimiento destilado del Second Brain de Miguel Ángel Sánchez. "
    f"Úsalo para razonar y responder. Proyección de solo-lectura de la Capa 2 · "
    f"{n_notes} notas · ~__TOK__ tokens (aprox) · presupuesto {budget_tokens:,} · "
    f"detalle: {n_full} completas / {n_med} medias / {n_min} mínimas · alcance: {scope} · "
    f"modo: {mode} · {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}",
]
if overflow:
    lines.append("> ⚠️ AVISO: el corpus no cabe en el presupuesto ni degradando todo al nivel "
                 "mínimo sin perder información. Sube --budget o reduce el alcance. No se ha truncado.")
if degraded:
    degraded_notes = sorted(set(n for n, _ in degraded))
    lines.append(f"> Nota: {len(degraded_notes)} nota(s) degradadas a referencia para caber en el "
                 f"presupuesto (su contenido completo sigue en la Capa 2, a un salto vía la Fuente).")
lines.append("")

for heading, notes in groups:
    present = [n for n in notes if n in parsed]
    if not present:
        continue
    lines.append(f"## {heading}")
    lines.append("")
    for n in present:
        lines.append(levels[n][level[n]])
        lines.append("")

if with_sources:
    lines += ["---", "", "## Apéndice — Fuentes (extractos)", ""]
    for fn in sorted(os.listdir(L1)):
        if not fn.startswith("src-") or not fn.endswith(".md"):
            continue
        txt = read(os.path.join(L1, fn))
        tm = re.search(r"^title:\s*(.+)$", txt, re.M)
        sm = re.search(r"\*\*One-line summary:\*\*\s*(.+)$", txt, re.M)
        exc = section(txt, r"Key excerpts / notes")
        lines.append(f"### {tm.group(1).strip() if tm else fn}")
        if sm:
            lines.append(strip_wikilinks(sm.group(1).strip()))
        if exc:
            lines += ["", strip_wikilinks(exc)]
        lines.append("")

# --- finalize ---
content = "\n".join(lines)
content = re.sub(r"[ \t]+\n", "\n", content)
content = re.sub(r"\n{3,}", "\n\n", content)
tokens = len(content) // CHARS_PER_TOKEN
content = content.replace("__TOK__", f"{tokens:,}")
ktok = max(1, round(tokens / 1000))

# --- write ---
out_dir = os.path.join(root, "L2 - Rendered")
os.makedirs(out_dir, exist_ok=True)
if not out_path:
    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S")
    out_path = os.path.join(out_dir, f"CorpusCore-{stamp}-{ktok}ktok.md")

with open(out_path, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Rendered {n_notes} notes ({scope}) -> {out_path}")
print(f"~{tokens:,} tokens (budget {budget_tokens:,}) | detail: {n_full} full / {n_med} med / {n_min} min"
      + (f" | degraded: {len(set(n for n, _ in degraded))}" if degraded else "")
      + (" | OVERFLOW" if overflow else ""))
print(f"Size: {os.path.getsize(out_path)} bytes")
