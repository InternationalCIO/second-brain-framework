---
allowed-tools: Read, Glob, Edit, Write
description: Genera Test/server/persona.md (el system prompt de SBAgent) haciendo un MERGE de la plantilla personatemplate.md (raíz) con config.md (frontmatter). Sustituye los tokens {{...}} por los valores de config y preserva la sección ## Ajustes manuales. Regenerable/idempotente.
---

# /SBCreatePersona — Generar la persona del agente (merge plantilla + config)

Comando **del Second Brain**. Genera **`Test/server/persona.md`** — la identidad y el comportamiento del
agente **SBAgent** (`system prompt = persona.md + Corpus Core`). La persona **no se escribe a mano**: es un
**artefacto compilado** por **merge** de dos fuentes:

- **`personatemplate.md`** (en la **raíz** del SB) — la **plantilla**: el texto de la persona (identidad,
  idioma, tono, **formato/longitud**, **reglas fijas de veracidad**) con **tokens `{{...}}`**. Es lo que
  editas para cambiar el comportamiento del agente.
- **`config.md`** (frontmatter) — los **valores** que rellenan los tokens.

## Tokens que se sustituyen (plantilla ← config)
| Token en `personatemplate.md` | Clave en `config.md` (frontmatter) |
|---|---|
| `{{SB_NAME}}` | `sb_name` |
| `{{SB_DESCRIPTION}}` | `sb_description` |
| `{{LANGUAGE}}` | `language` |

*(Si añades más tokens a la plantilla, mapéalos aquí a su clave de `config.md`.)*
*(Para leer los valores de forma fiable: `python ".claude/scripts/sbconfig.py" .` los imprime en JSON.)*

## Localizar el SB
Como el resto de comandos SB (`.` si el directorio actual es un SB; si no `./Second Brain/`; etc.).

## Flujo
1. **Leer** `personatemplate.md` (raíz) y `config.md` (frontmatter; o `python ".claude/scripts/sbconfig.py" .`).
2. **Merge**: sustituir cada `{{token}}` por su valor de config. **Quitar** el comentario `<!-- ... -->`
   de cabecera de la plantilla (son instrucciones, no persona).
3. **Preservar ajustes manuales**: si `Test/server/persona.md` ya existe y tiene contenido bajo
   `## Ajustes manuales`, **conservarlo** tal cual en el fichero regenerado.
4. **Escribir** `Test/server/persona.md`.
5. **Registrar** en `log.md` (`## <hoy> — SBCreatePersona: persona regenerada desde plantilla`).

## Decisiones de comportamiento
Viven **en la plantilla** (voz 3ª persona, idioma del usuario, tono cercano, **respuestas breves**, reglas
de veracidad). Para cambiarlas, **edita `personatemplate.md`** y vuelve a ejecutar este comando — no hay
que tocar el código del server (lee `persona.md` al arrancar).

## Entrega
Resumen breve: qué tokens se rellenaron y ruta del `persona.md` generado. Recordar: para que el agente lo
use, **reiniciar el server** (o pasar por `/SBPublish`).

## Notas
- **Regenerable/idempotente**: recrea la zona generada; **preserva `## Ajustes manuales`**.
- Las **reglas fijas de veracidad** son parte de la plantilla (portables a cualquier SB); la plantilla es
  la fuente de verdad del *texto* de la persona, `config.md` la de los *valores*.
