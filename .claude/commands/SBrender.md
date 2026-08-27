---
allowed-tools: Read, Glob, Bash
description: Genera el CORPUS CORE — proyecta la wiki (Capa 2) en UN fichero optimizado para inyectar en un prompt de LLM. Sin argumento renderiza todo; con una nota renderiza esa y su cascada de relacionadas (profundidad completa o --depth N). Salida en L2 - Rendered/CorpusCore-<fecha>-<hora>-<N>ktok.md. Solo lectura: nunca muta el vault.
---

# /SBrender — Generar el Corpus Core (para inyectar en un LLM)

Comando **del Second Brain** (vive en `.claude/commands/`). **Proyecta** la Capa 2 (`L2 - Compiled/`) en **un único fichero** — el **Corpus Core** — listo para **pegar en el prompt de un LLM** como su **base de conocimiento de primer ciclo**. No es una capa nueva ni compila nada: es una **operación de solo-lectura** que ensambla lo ya compilado, **optimizado al máximo para el prompt** (máxima señal por token, sin andamiaje).

## Objetivo
El Corpus Core **no es para leerlo un humano**, es para **meterlo en un prompt**. Por eso:
- **Maximiza señal**: la `## Idea` (extensa y autosuficiente) + `Fuente` + `Por qué importa`, en orden coherente.
- **Elimina solo ruido/tokens sin conocimiento**: frontmatter de bookkeeping (`status/created/updated/type/tags`), sintaxis de wikilinks (`[[ ]]` → texto plano), la sección `## Relacionadas` (navegación del vault), negritas/cursivas, líneas en blanco. **Nunca** elimina los punteros (`## Fuente — referencia`).

## Invariante del render (gemelo del compile — NUNCA pierde información)
El Corpus Core **optimiza para el prompt pero nunca pierde información**: **inlinea lo de primer nivel y referencia (puntero resoluble) lo demás**; solo descarta **andamiaje sin conocimiento**. Por eso **lleva siempre los punteros** (`## Fuente — referencia`) para poder responder *"está aquí: …"*.

**El render es quien decide el nivel de detalle** (no el compilador). Las notas se guardan ricas (~1000 palabras); el render elige, **nota a nota**, cuánto inlinea para caber en el **presupuesto de tokens**. Dos reglas lo hacen sin pérdida:

1. **Cambia de bloque, NO parafrasea.** Escalera de degradación por nota (cada nivel conserva el puntero → nada se pierde, la nota completa está a un salto en L2):
   - **N1 completa:** `Idea` + `Fuente — texto` (verbatim) + `Fuente — referencia`.
   - **N2 media:** `Idea` + `Fuente — referencia` (quita el verbatim).
   - **N3 mínima:** `Resumen` + `Fuente — referencia` (gist + puntero).
2. **Reparto por necesidad (greedy), no partes iguales.** Cota rápida: presupuesto/nota ≈ presupuesto_total / N notas (con 80k tokens / ~320k chars, ~80 notas caben completas). Pero el render **arranca todo en N1**; si se pasa, **degrada primero los bloques más grandes** (N1→N2→N3) **hasta que quepa**, y **reporta** qué degradó. Si aun con todo en N3 no cabe sin perder info → **avisa** del desbordamiento (nunca trunca en silencio).

**Presupuesto (config en `config.md` → `corpus_budget_tokens`) → 80 000 tokens por defecto.** Lo lee `sbrender.py` vía `sbconfig.py`; se puede sobrescribir con `--budget`.

**Acceso público/privado.** Hoy el SB es, por definición, **público** para su público objetivo vía el agente → el Corpus Core es simplemente **todo el corpus**. Cuando exista categorización: por defecto **B compartible** (links públicos; privado → *"no disponible públicamente — lo tiene el autor"*, sin rutas internas), y `--with-internal` = **A solo-dueño** (añade los punteros internos). **El que se inyecta siempre es B (por defecto).**

## Uso
- `/SBrender` — renderiza **todo** el vault, en el orden temático del índice.
- `/SBrender modelo-gan-transformacion-digital` — esa nota **+ su cascada de relacionadas a profundidad completa**.
- `/SBrender <nota> --depth 2` — limita la cascada a **2 saltos**.
- `/SBrender <nota-a> <nota-b>` — varias semillas; su cascada combinada.
- `/SBrender topic:"Transformación Digital"` — solo ese topic del índice.
- `/SBrender tag:ia` — solo notas con ese tag.
- `--brief` — quita el "por qué importa" (baseline más apretado).
- `--with-sources` — añade un apéndice con los extractos de las fuentes (L1), sin manifiestos.
- `--with-internal` — render **A solo-dueño**: añade los punteros internos (rutas locales). **No** es el que se inyecta.
- `--budget <TOKENS>` — sobrescribe el presupuesto (por defecto el de `config.md`).

## Localizar el SB
Igual que el resto de comandos SB: si el directorio actual es un Second Brain (`L1 - Sources/`, `L2 - Compiled/`, `claude.md`), usar `.`; si no, `./Second Brain/`; si no, la ruta por defecto del proyecto.

## Script que usa este comando
- **`sbrender.py`** (en `.claude/scripts/`):
  `python ".claude/scripts/sbrender.py" [SELECTOR] [--depth N] [--brief] [--with-sources] [--with-internal] [--budget TOKENS] [--root .]`
  - SELECTOR: **vacío/`all`** (todo), `<nota> ...` (cascada por `related:` + wikilinks del cuerpo), `topic:"X"`, `tag:Y`. **Ojo:** la raíz va por `--root`, no como argumento suelto (`.` suelto se interpreta como nombre de nota).
  - Escribe `L2 - Rendered/CorpusCore-<fecha>-<hora>-<N>ktok.md` (el nombre lleva siempre **`CorpusCore`** + la **estimación de tokens** ≈ chars/4; la cabecera del fichero indica notas, tokens, presupuesto, reparto de detalle N1/N2/N3, modo A/B y si hubo desbordamiento) y **no toca el vault**.

## Flujo
1. Determinar el SELECTOR y flags desde `$ARGUMENTS`.
2. Ejecutar `sbrender.py` con esos parámetros (raíz por `--root .`).
3. Devolver al usuario la **ruta del fichero generado**, cuántas notas incluye, tokens (vs presupuesto) y reparto de detalle. (No volcar el contenido íntegro en el chat.)

## Notas
- Cada render es una **foto fechada** con su tamaño en tokens (`CorpusCore-<fecha>-<hora>-<N>ktok.md`): no se pisan entre sí; son artefactos **desechables/regenerables**.
- `L2 - Rendered/` es una **salida derivada**, no conocimiento: se puede borrar y regenerar en cualquier momento.
- Para desplegar **SBAgent** (`Test/server/`), se copia el `CorpusCore-*.md` elegido a `Test/server/corpus/`.
- **Solo lectura**: `/SBrender` nunca crea/edita/borra notas ni fuentes.
