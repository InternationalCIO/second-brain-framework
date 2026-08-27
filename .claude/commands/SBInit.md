---
allowed-tools: Read, Glob, Edit, Write, Bash
description: Inicializa un Second Brain NUEVO desde cero. Genera/valida config.md (desde configtemplate.md) y, tras confirmación explícita, hace un RESET total — borra fuentes (L1), notas compiladas (L2), renders (Corpus Core) y el corpus/persona del agente, y reinicia log.md e _index.md. Preserva plantillas, schema, config, README, comandos y persona-template.
---

# /SBInit — Inicializar un Second Brain nuevo (config + reset total)

Comando **del Second Brain** (vive en `.claude/commands/`). Tiene **dos trabajos** en un flujo:

1. **Fijar la configuración** — muestra todos los campos de config con sus valores actuales/por
   defecto, tú los validas o editas, y los escribe en **`config.md`** (la fuente única de verdad,
   generada desde `configtemplate.md`). `claude.md` es el schema genérico y **no** se toca.
2. **Reset total (empezar un cerebro nuevo)** — tras **confirmación explícita**, **borra todo el
   conocimiento** (fuentes, notas, renders, corpus/persona del agente) y **reinicia** el log y el índice,
   dejando el SB vacío y listo para construir desde cero.

Su compañero es **`/SBCreatePersona`**, que lee esta config para generar la persona del agente una vez
haya conocimiento.

> ⚠️ **Operación destructiva e irreversible.** El reset elimina ficheros. **Nunca** borres nada antes de
> mostrar la lista exacta de lo que se va a eliminar y recibir un **"sí"** claro del usuario.

## Localizar el SB
Igual que el resto de comandos SB: si el directorio actual es un Second Brain (`L1 - Sources/`,
`L2 - Compiled/`, `claude.md`), usar `.`; si no, `./Second Brain/`; si no, la ruta por defecto.
Si falta la estructura base (carpetas, `_index.md`, plantillas, `log.md`), **crearla** según `README.md`
(esto es un SB nuevo).

## Qué se preserva vs qué se borra

**SIEMPRE se preserva (nunca tocar):**
- `claude.md` (schema genérico), `README.md`, `TODO.md`, `personatemplate.md`, `configtemplate.md`
- `config.md` (se (re)genera en el Paso 1 y **sobrevive** al reset — es la config de esta instancia)
- `.claude/` (comandos y scripts), `.obsidian/`
- Plantillas: `L1 - Sources/_template-source.md` y `L2 - Compiled/_template-note.md`
- El código del agente: `Test/server/*.py`, `.env`, `.env.example`, `README.md`, `requirements.txt`
  (solo se vacía la carpeta `corpus/` y se borra `persona.md` — ver abajo)

**Se BORRA en el reset:**
- **Fuentes L1** — todas las fichas `src-*.md` y **todos los ficheros originales/adjuntos** (PDF, etc.)
  de `L1 - Sources/`, **excepto** `_template-source.md`.
- **Notas L2** — todas las notas atómicas `*.md` de `L2 - Compiled/`, **excepto** `_template-note.md`
  e `_index.md` (este último se **reinicia** al scaffold, no se borra).
- **Renders** — todos los `CorpusCore-*.md` de `L2 - Rendered/`.
- **Corpus/persona del agente** — todo el contenido de `Test/server/corpus/` y el fichero
  `Test/server/persona.md` (se regenerará con `/SBCreatePersona` cuando haya conocimiento).

## Flujo

### Paso 1 — Config (genera `config.md`)
1. **Leer** `config.md` si ya existe (para mostrar valores actuales); si no, leer `configtemplate.md`
   para los **defaults**. La plantilla es la fuente de la estructura (frontmatter + tabla explicativa).
2. **Mostrar cada campo** con su valor actual o su **default**, y pedir validación/edición. Los campos
   son las claves del frontmatter de `config.md`:
   | Clave (frontmatter) | Default | Nota |
   |---|---|---|
   | `sb_name` | *(pide)* | Identifica el SB (p. ej. "Segundo Cerebro de <persona>"). |
   | `sb_description` | *(pide)* | Una línea de qué es / propósito. Alimenta la persona y la web. |
   | `language` | `Spanish (Spain / es-ES)` | Idioma de las notas; citas literales en su original. |
   | `note_length_words` | `1000` | Objetivo por nota (no tope duro). |
   | `verbatim_embed_limit_words` | `1000` | Umbral para incrustar `## Fuente — texto`. |
   | `corpus_budget_tokens` | `80000` | Techo del render. |
   | `chars_per_token` | `4` | Heurística offline de tokens. |
3. **Preguntar de forma breve**, campo a campo si el usuario lo prefiere; aceptar "usa el default".
4. **Escribir `config.md`** a partir de `configtemplate.md`: sustituir `{{SB_NAME}}`/`{{SB_DESCRIPTION}}`
   por los valores confirmados y fijar los numéricos. Mantener **el frontmatter** (lo leen los scripts vía
   `.claude/scripts/sbconfig.py`) **y** la tabla explicativa (para humano/LLM). **No** tocar `claude.md`.
5. **Validar** que `config.md` se parsea: opcionalmente `python ".claude/scripts/sbconfig.py" .` para ver
   los valores efectivos.

### Paso 2 — Reset total (confirmación obligatoria)
5. **Inventariar** con `Glob`/`ls` lo que existe hoy y **mostrar al usuario la lista exacta** a borrar:
   - nº de fichas `src-*.md` + nº de adjuntos en `L1 - Sources/`
   - nº de notas en `L2 - Compiled/` (excluyendo `_index.md` y `_template-note.md`)
   - nº de renders en `L2 - Rendered/`
   - contenido de `Test/server/corpus/` y si existe `persona.md`
   - aviso de que `log.md` se reinicia y `_index.md` se vacía
6. **Pedir confirmación explícita.** Solo continuar si el usuario responde afirmativamente
   (p. ej. "sí", "adelante", "confirmo"). Si duda o dice no → **abortar el reset** (la config del Paso 1
   ya quedó guardada; no pasa nada más).
7. **Ejecutar el borrado** (usar Bash; preservar la lista de arriba). Sugerencia de comandos (adaptar
   rutas al SB localizado; ojo con espacios en la ruta → comillas):
   - Fuentes: borrar `L1 - Sources/*` **salvo** `_template-source.md`.
   - Notas: borrar `L2 - Compiled/*.md` **salvo** `_index.md` y `_template-note.md`.
   - Renders: borrar `L2 - Rendered/CorpusCore-*.md`.
   - Agente: vaciar `Test/server/corpus/*` y borrar `Test/server/persona.md` si existe.
8. **Reiniciar `_index.md`** al scaffold vacío (cabecera + nota de que aún no hay conocimiento):
   ```markdown
   # Índice de la wiki (MOC) — Capa 2

   > Mapa de contenido (MOC) de la wiki compilada. Punto de entrada al conocimiento: ideas compiladas, agrupadas por tema, cada una enlazando a su nota atómica. Regenerado por `/SBcompiler`.

   Autor: <nombre del autor/SB> · Actualizado: <hoy> (SB reinicializado — sin conocimiento aún)

   ---

   ## Qué contiene este SB
   *(vacío — aún no se ha compilado ninguna fuente. Añade fuentes con `/SBaddsourceout` o coloca fichas `src-*.md` en `L1 - Sources/`, y compila con `/SBcompiler`.)*

   ## Ideas clave (compiladas)
   *(ninguna todavía)*
   ```
9. **Reiniciar `log.md`** dejando solo la cabecera + una entrada de init (se pierde el historial anterior,
   según lo elegido):
   ```markdown
   # log.md — Run Journal (append-only)

   > Provenance of the Second Brain. Each `/SBcompiler` run appends one entry: which sources were new or changed, which compiled notes were created/updated, and what changed in the wiki index (`_index.md`). Never edit past entries — only append.

   ---

   ## <hoy> — SB reinicializado (/SBInit)
   - Reset total: borradas fuentes (L1), notas (L2), renders y corpus/persona del agente.
   - Config fijada/validada en `config.md` (desde `configtemplate.md`).
   - `_index.md` reiniciado al scaffold. Sin fuentes ni notas todavía.
   ```

## Entrega
Resumen breve en español: (1) qué campos de config quedaron y con qué valor; (2) qué se borró
(conteos) y qué se preservó. Confirmar que el SB está **vacío y listo**. Sugerir el siguiente paso:
añadir fuentes (`/SBaddsourceout` o colocar `src-*.md` en `L1 - Sources/`), compilar (`/SBcompiler`),
y luego `/SBrender` + `/SBCreatePersona` (o el pipeline `/SBfullWF`).

## Notas
- **No** hardcodear valores en scripts: la fuente de verdad es `config.md` (frontmatter), que los
  scripts leen vía `.claude/scripts/sbconfig.py`.
- **Nunca borrar sin confirmación** ni tocar la lista de preservación (plantillas, schema, config,
  comandos, código del agente).
- El reset **no** modifica `claude.md`, `config.md`, `configtemplate.md`, `README.md`,
  `personatemplate.md` ni los comandos: solo vacía conocimiento. La config sobrevive al reset (se acaba
  de fijar/regenerar en el Paso 1).
- Idempotente en la parte de config; el reset, si ya está todo vacío, simplemente no encuentra nada que
  borrar y deja el SB igual.
