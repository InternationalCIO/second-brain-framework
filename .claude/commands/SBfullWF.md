---
allowed-tools: Read, Glob, Grep, Edit, Write, Bash, WebFetch
description: Pipeline completo del Second Brain de punta a punta — encadena /SBcompiler → /SBrender → /SBCreatePersona → /SBPublish en un solo paso. Deja SBAgent listo (solo falta reiniciar el server). Acepta un argumento opcional que se pasa a /SBcompiler (URL/ruta/in/out/all).
---

# /SBfullWF — Workflow completo (compilar → render → persona → publish)

Comando **del Second Brain**. Ejecuta **el pipeline entero** en orden, invocando la lógica de los cuatro
comandos base, para pasar de *fuentes* a *SBAgent listo* en un solo paso:

```
/SBcompiler  →  /SBrender  →  /SBCreatePersona  →  /SBPublish
 (L1 → L2)     (L2 → Corpus)   (plantilla+config.md  (persona + corpus
                                → persona.md)         → Test/server/)
```

No inventa comportamiento: **reutiliza tal cual** las reglas de cada comando (son la fuente de verdad).
Este comando solo **orquesta** el orden.

## Uso
- `/SBfullWF` — compila **todo lo nuevo/cambiado** (`all`) y sigue con render → persona → publish.
- `/SBfullWF www.ejemplo.com` — el argumento se **pasa a `/SBcompiler`** (URL/ruta/`in`/`out`/`all`/carpeta), luego render → persona → publish.
- `/SBfullWF in` · `/SBfullWF "C:/ruta/carpeta"` — igual, con ese modo/fuente.

El primer token (si lo hay) es **la entrada de `/SBcompiler`**; si no hay, equivale a `all`.

## Localizar el SB
Como el resto de comandos SB (`.` si el directorio actual es un SB; si no `./Second Brain/`; etc.).

## Flujo (en orden, parando si algo pide confirmación)
1. **`/SBcompiler <arg|all>`** — seguir su flujo completo (detección incremental, notas atómicas con la
   estructura Resumen/Idea/Fuente, índice, `log.md`, **ronda de lint de cierre**). Si `/SBcompiler`
   necesita **preguntar** (fuente ambigua, contradicción, borrado) → **parar y preguntar** antes de seguir.
2. **`/SBrender`** — generar el **Corpus Core** de todo el vault (`sbrender.py`). Si hubo **desbordamiento**
   de presupuesto → reportarlo (no truncar).
3. **`/SBCreatePersona`** — regenerar `Test/server/persona.md` (merge `personatemplate.md` + `config.md`),
   preservando `## Ajustes manuales`.
4. **`/SBPublish`** — colocar el `CorpusCore-*.md` recién generado en `Test/server/corpus/` (dejando solo uno).
5. **Registrar** en `log.md` una línea de cierre del pipeline (`## <hoy> — SBfullWF: compile+render+persona+publish`),
   además de las entradas que ya escribe cada comando.

## Entrega (resumen final)
En español, breve: qué se **compiló** (nuevas/cambiadas/saltadas + lint), el **Corpus Core** generado
(notas, tokens vs presupuesto, reparto N1/N2/N3), la **persona** regenerada, y el **corpus publicado** en
`Test/server/corpus/`. Cerrar recordando: **reiniciar el server** (`Test/start.bat`) para que SBAgent
cargue persona + corpus nuevos → http://127.0.0.1:8787.

## Notas
- **No reinicia el server** (el server lee persona/corpus al arrancar): tras `/SBfullWF`, reiniciar a mano.
- **No sube nada a GitHub**; solo prepara `Test/server/` en local (la clave sigue en `.env`, gitignoreada).
- Si solo quieres una parte, usa el comando suelto (`/SBrender`, `/SBPublish`, …). Este es el atajo del "todo seguido".
