#!/usr/bin/env python3
"""One-off migration: L2 notes -> Resumen / Idea / Fuente — texto / Fuente — referencia structure.

Deterministic, idempotent restructure of every `L2 - Compiled/*.md` note to the
note structure agreed in claude.md (## Core invariant / ## Note rules):

  **Resumen:**            (renamed from **TL;DR:** if present)
  ## Idea                 (kept as-is)
  ## Fuente — texto       (kept if already present; none exist yet — verbatim artifacts
                           aren't in L2 today, so this is omitted for all current notes)
  ## Fuente — referencia  (GENERATED, ALWAYS present — the invariant's minimum:
                           [[src-...]] internal pointer + public URL if the source is
                           public + visibility hint)
  ## Why it matters...    (kept if present, moved after Fuente)
  ## Relacionadas         (GENERATED from frontmatter `related:`; replaces the old
                           `## Links` block)

Also adds `visibility: public|private` to the frontmatter if missing (public when any
source is public, else private). The old `## Links` section is dropped (Source moves to
Fuente — referencia, Related becomes Relacionadas). Any OTHER section is preserved.

Run:  PYTHONUTF8=1 python ".claude/scripts/sbmigrate_notes_v2.py" .
"""
import sys
import os
import re
import glob

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
L2 = os.path.join(ROOT, "L2 - Compiled")

# --- source pointer map (built from the 7 L1 fichas) ---
# url  = public pointer (only when the artifact is genuinely public)
# vis  = pública | privada
# label= human note when there is no public URL
# Decisión de diseño: TODO lo que está en el corpus es PÚBLICO (info para el público
# objetivo del agente). Ninguna fuente se marca privada.
SRC = {
    "src-diryge-corpus":                {"url": None, "vis": "pública",
                                         "label": "obra publicada de Miguel Ángel Sánchez (www.internationalcio.com)"},
    "src-internationalcio-web":         {"url": "https://internationalcio.com", "vis": "pública", "label": None},
    "src-poesiacantada-web":            {"url": "https://poesiacantada.com", "vis": "pública", "label": None},
    "src-poesianarrada-web":            {"url": "https://poesianarrada.com", "vis": "pública", "label": None},
    "src-mit-ia-agentica":              {"url": None, "vis": "pública",
                                         "label": "material del curso de Miguel Ángel Sánchez (MIT Professional Education)"},
    "src-cv-coverletter-anthropic-2026": {"url": None, "vis": "pública",
                                          "label": "perfil profesional de Miguel Ángel Sánchez"},
    "src-linkedin-profile-2026":        {"url": "https://www.linkedin.com/in/miguelangelsanchezrodriguez/",
                                         "vis": "pública", "label": None},
}


def wikilinks(s):
    return [t.strip() for t in re.findall(r"\[\[([^\]|#]+)", s)]


def ref_line(src):
    info = SRC.get(src)
    if not info:
        return f"- [[{src}]] — puntero interno (ficha de fuente) · visibilidad: desconocida"
    if info["url"]:
        return f"- [[{src}]] — publicado en {info['url']} · visibilidad: {info['vis']}"
    label = info["label"] or "original del autor, no publicado"
    return f"- [[{src}]] — {label} · visibilidad: {info['vis']}"


def is_dropped(header):
    hl = header.strip().lower()
    return (hl.startswith("## links")
            or hl.startswith("## relacionadas")
            or "fuente — referencia" in hl or "fuente - referencia" in hl)


def is_idea(h):  return h.strip().lower().startswith("## idea")
def is_texto(h): return "fuente — texto" in h.lower() or "fuente - texto" in h.lower()
def is_why(h):   return h.strip().lower().startswith("## why") or h.strip().lower().startswith("## por qué")


def migrate(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^(---\n.*?\n---\n)(.*)$", text, re.S)
    if not m:
        return None, "no frontmatter"
    fm, body = m.group(1), m.group(2)

    sources = wikilinks(re.search(r"^source:\s*(.+)$", fm, re.M).group(1)) if re.search(r"^source:\s*(.+)$", fm, re.M) else []
    rels = wikilinks(re.search(r"^related:\s*(.+)$", fm, re.M).group(1)) if re.search(r"^related:\s*(.+)$", fm, re.M) else []

    # visibility: TODO el corpus es público (decisión de diseño) → set/overwrite a public
    if re.search(r"^visibility:\s*", fm, re.M):
        fm = re.sub(r"^visibility:.*$", "visibility: public", fm, flags=re.M)
    else:
        fm = re.sub(r"\n---\n\Z", "\nvisibility: public\n---\n", fm)

    # rename TL;DR -> Resumen
    body = body.replace("**TL;DR:**", "**Resumen:**")

    # split body into head + ## sections
    parts = re.split(r"(?m)^(##\s+.+)$", body)
    head = parts[0]
    sections = [(parts[i], parts[i + 1]) for i in range(1, len(parts), 2)]

    idea = next(((h, c) for h, c in sections if is_idea(h)), None)
    texto = next(((h, c) for h, c in sections if is_texto(h)), None)
    why = next(((h, c) for h, c in sections if is_why(h)), None)
    others = [(h, c) for h, c in sections
              if not is_idea(h) and not is_texto(h) and not is_why(h) and not is_dropped(h)]

    ref_block = "## Fuente — referencia\n" + (
        "\n".join(ref_line(s) for s in sources) if sources
        else "- Pensamiento propio del autor (sin fuente externa) · visibilidad: pública")
    rel_block = ("## Relacionadas\n- " + " · ".join(f"[[{r}]]" for r in rels)) if rels else ""

    out = head.rstrip() + "\n\n"
    if idea:
        out += idea[0].strip() + "\n" + idea[1].strip() + "\n\n"
    if texto:
        out += texto[0].strip() + "\n" + texto[1].strip() + "\n\n"
    out += ref_block + "\n\n"
    if why:
        out += why[0].strip() + "\n" + why[1].strip() + "\n\n"
    for h, c in others:
        out += h.strip() + "\n" + c.strip() + "\n\n"
    if rel_block:
        out += rel_block + "\n"

    final = fm + re.sub(r"\n{3,}", "\n\n", out).rstrip() + "\n"
    open(path, "w", encoding="utf-8").write(final)
    return sources, "ok"


def main():
    notes = [p for p in glob.glob(os.path.join(L2, "*.md"))
             if not os.path.basename(p).startswith("_")]
    print(f"Migrating {len(notes)} notes in {L2}\n")
    for p in sorted(notes):
        srcs, status = migrate(p)
        name = os.path.basename(p)
        if status != "ok":
            print(f"  SKIP {name}: {status}")
        else:
            print(f"  ok   {name}  (sources: {', '.join(srcs) if srcs else '—'})")
    print("\nDone.")


if __name__ == "__main__":
    main()
