# Test/ — Arnés para probar el Second Brain de punta a punta

Esta carpeta **no es parte del "cerebro"** (el conocimiento vive en `L1 - Sources/`,
`L2 - Compiled/` y la config en `claude.md`). Es el **arnés de prueba**: un agente
conversacional (**SBAgent**) + una web tonta para **probar** que el circuito completo
funciona — *compilar → render (Corpus Core) → el agente responde al público objetivo*.

## Estructura

```
Test/
├── public/     # frontend: HTML/JS tonto para chatear con SBAgent (futuro repo GitHub)
└── server/     # backend: código del agente SBAgent (futuro repo GitHub)
    ├── persona.md   # identidad/comportamiento del agente = su system prompt
    └── corpus/      # copia-instantánea del Corpus Core que sirve el agente
```

## Idea de diseño (autocontenido para desplegar)

Cada subcarpeta está pensada para acabar siendo **su propio repositorio GitHub**, así que
es **autocontenida**:

- **`public/`** — sitio estático que habla con el `server` por API.
- **`server/`** — el agente **SBAgent**, que toma:
  - su **personalidad** de `server/persona.md`, y
  - su **conocimiento** de una **copia del Corpus Core** en `server/corpus/`
    (se genera con `/SBrender` en el SB y se copia aquí al desplegar).

Así el servidor se despliega sin arrastrar todo el Second Brain: `system prompt =
persona.md + Corpus Core`.

## SBAgent (pendiente — se decide con preguntas, una cada vez)

- Modelo: **Claude Haiku** vía API (para pruebas baratas).
- Lenguaje/stack del server, formato de la web, tono e identidad del agente: **por decidir**.
- Ver el backlog en [`../TODO.md`](../TODO.md).
