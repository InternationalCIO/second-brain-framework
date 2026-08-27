---
allowed-tools: Read, Glob, Edit, Write, Bash
description: Publica el agente para probar/desplegar — (re)genera la persona con /SBCreatePersona y coloca en Test/server/corpus/ el Corpus Core que indique el usuario (o el último render). Deja SBAgent listo para arrancar.
---

# /SBPublish — Publicar el agente (persona + corpus en su sitio)

Comando **del Second Brain**. Deja **SBAgent** listo para arrancar/desplegar: **genera la persona** y
**coloca el Corpus Core** elegido en `Test/server/corpus/`. Es el paso de "empaquetado" entre el SB
(fuente de verdad) y el server autocontenido.

## Uso
- `/SBPublish` — usa el **último** `CorpusCore-*.md` de `L2 - Rendered/`.
- `/SBPublish CorpusCore-2026-08-27-093201-26ktok.md` — publica **ese** render en concreto.
- `/SBPublish --render` — primero ejecuta `/SBrender` (genera un corpus fresco) y publica ese.

## Localizar el SB
Como el resto de comandos SB (`.` si el directorio actual es un SB; si no `./Second Brain/`; etc.).

## Flujo
1. **Persona:** ejecutar la lógica de **`/SBCreatePersona`** → (re)generar `Test/server/persona.md`
   (preservando su `## Ajustes manuales`). Si el usuario no quiere tocarla, dejarla como está.
2. **Corpus:** determinar el fichero a publicar:
   - argumento explícito → ese `CorpusCore-*.md`;
   - `--render` → ejecutar `/SBrender` y tomar el recién creado;
   - sin argumento → el **más reciente** de `L2 - Rendered/CorpusCore-*.md`.
3. **Colocarlo** en `Test/server/corpus/` **dejando solo uno** (el server concatena todos los `.md` de
   esa carpeta), con Bash:
   ```bash
   mkdir -p "Test/server/corpus"
   rm -f "Test/server/corpus/"*.md
   cp "L2 - Rendered/<CorpusCore elegido>.md" "Test/server/corpus/"
   ```
4. **Registrar** en `log.md` (`## <hoy> — SBPublish: persona + <corpus> colocados`).

## Entrega
Resumen breve: persona generada (sí/no), corpus publicado (qué fichero, cuántos tokens), y recordatorio:
**arranca con `Test/start.bat`** (o `cd Test/server && python main.py`) → http://127.0.0.1:8787.
Si el server estaba abierto, **reiniciarlo** para recargar persona + corpus.

## Notas
- El server lee `persona.md` + `corpus/*.md` **al arrancar**: tras `/SBPublish`, reiniciar.
- No sube nada a GitHub; solo prepara `Test/server/` en local. (La clave sigue en `.env`, gitignoreada.)
