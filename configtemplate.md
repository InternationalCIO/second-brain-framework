<!--
  PLANTILLA de configuración del Second Brain (GENÉRICA, portable a cualquier SB).
  /SBInit genera `config.md` a partir de este fichero: sustituye los {{tokens}} por
  los valores que confirmes y deja los campos numéricos con su default (editables).
  NO edites `config.md` a mano si puedes usar /SBInit; edita ESTA plantilla para
  cambiar defaults/estructura de la config en TODOS los cerebros.

  El bloque de frontmatter (--- ... ---) es la parte máquina-legible: la leen los
  scripts (sbrender.py, sblint.py) vía .claude/scripts/sbconfig.py, sin PyYAML.
  La tabla de debajo es la parte humano/LLM-legible (explica cada campo).
-->
---
sb_name: "{{SB_NAME}}"
sb_description: "{{SB_DESCRIPTION}}"
language: "Spanish (Spain / es-ES)"
note_length_words: 1000
verbatim_embed_limit_words: 1000
corpus_budget_tokens: 80000
chars_per_token: 4
---

# config.md — Configuración de este Second Brain (instancia)

> **Fuente única de verdad** de los ajustes del SB. Lo genera `/SBInit` desde `configtemplate.md`.
> El **frontmatter** de arriba es lo que leen los scripts y comandos; esta tabla lo explica para el humano/LLM.
> Es un fichero **de instancia** (propio de este cerebro): no se sincroniza desde el repo genérico.

| Campo (frontmatter) | Valor | Gobierna |
|---|---|---|
| `sb_name` | *(lo fija /SBInit)* | Identifica este SB. Alimenta `/SBCreatePersona` (`{{SB_NAME}}` de la persona) y la web de prueba. |
| `sb_description` | *(lo fija /SBInit)* | Contexto/propósito del SB. Alimenta la persona (`{{SB_DESCRIPTION}}`) y la web. |
| `language` | Spanish (Spain / es-ES) | Idioma en que se escribe cada nota de L2, sea cual sea el idioma de la fuente. Excepción: las citas literales conservan su idioma original. Alimenta la persona (`{{LANGUAGE}}`). |
| `note_length_words` | 1000 | Objetivo/tope blando de prosa por nota (`Resumen` + `Idea` + `Why`). No es tope duro; el **render**, no el compilador, hace caber el corpus (referenciando, nunca truncando). |
| `verbatim_embed_limit_words` | 1000 | Umbral que decide si una nota incrusta el texto literal del artefacto: artefacto **≤ límite** → rellena `## Fuente — texto` **y** conserva `## Fuente — referencia`; **> límite** → solo `## Fuente — referencia`. Lo usa `sblint.py` para el check `[5b]`. |
| `corpus_budget_tokens` | 80000 | Techo de tokens de un `/SBrender`. Si el corpus se pasa, el render **degrada referenciando** (nunca descarta conocimiento). Lo usa `sbrender.py`. |
| `chars_per_token` | 4 | Heurística offline tokens↔chars que usa `sbrender.py` (sin red ni tokenizer, por portabilidad). |
