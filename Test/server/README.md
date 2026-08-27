# Test/server — Backend (SBAgent)

Código del agente **SBAgent**. Autocontenido para desplegar como repo GitHub.

`system prompt = persona.md + Corpus Core` → llama a **Claude Haiku** vía API.

## Contenido
- `persona.md` — identidad y comportamiento del agente (su system prompt). **Borrador.**
- `corpus/` — copia-instantánea del **Corpus Core** que sirve el agente. Se genera con
  `/SBrender` en el Second Brain (`L2 - Rendered/CorpusCore-*.md`) y se copia aquí al desplegar.

## API key (local)
La clave de Anthropic va en un **fichero de config local dentro de `server/`, ignorado por
git** (nombre exacto según el stack: `.env` para Node/Python, etc.). Se commitea un
`.env.example` de plantilla. **Nunca** se sube la clave real al repo.

**Estado:** placeholder de código. El stack/lenguaje del server se decidirá con preguntas,
una cada vez. Ver [`../../TODO.md`](../../TODO.md).
