---
allowed-tools: Read, Grep, Glob, Bash, Edit, AskUserQuestion
description: Deshace una fuente EXTERNA del Second Brain — muestra la lista enumerada de fichas location: out, y al elegir una la deshace por completo (borra sus notas de fuente única, desvincula las multi-fuente, limpia el índice y borra la ficha), confirmando antes.
---

# /SBdeletesourceout — Deshacer una fuente externa del Second Brain (SB)

Comando **del Second Brain** (vive dentro de la carpeta, en `.claude/commands/`). **Deshace** una fuente externa (`location: out`): no solo borra su ficha `src-*.md`, también **revierte lo que compiló** en la Capa 2, de forma segura y determinista (vía `sbundo.py`).

## Uso
- `/SBdeletesourceout` — lista las fuentes externas y pregunta cuál deshacer.
- `/SBdeletesourceout 2` — señala la nº 2 (siempre muestra el plan y pide confirmación antes de borrar).

## Localizar el SB
Este comando vive **dentro** del propio Second Brain, así que normalmente el SB es el directorio actual.
1. Si el directorio actual **es** un Second Brain (contiene `L1 - Sources/`, `L2 - Compiled/` y `claude.md`), usar `.` como raíz.
2. Si no, si existe `./Second Brain/`, usarlo.
3. Si no, usar por defecto: `C:/MSZ/OneDrive/Documentos/MSZ/PERSONAL BRANDING/Projects and CV/Second Brain`.

## Script que usa este comando
- **`sbundo.py`** (en `.claude/scripts/`) — calcula y (con `--apply`) ejecuta la reversión a nivel de notas:
  `python ".claude/scripts/sbundo.py" <src-basename> [--apply] .`
  - Notas cuya **única** fuente es esa → **BORRAR**.
  - Notas con **varias** fuentes → **DESVINCULAR** (reescribe su `source:` sin esa fuente; la nota se queda).
  - Sin `--apply` es **dry-run** (solo imprime el plan). No toca índice, ficha, log ni lint (eso lo hace este comando).

## Flujo
1. **Listar** (igual que `/SBlistsource out`): fichas `src-*.md` con `location: out` (excluir la plantilla) en lista enumerada (nº, título, origen `url`/`path`).
2. Elegir el número (de `$ARGUMENTS` o preguntando). Aceptar varios separados por comas.
3. **Plan (dry-run):** ejecutar `python ".claude/scripts/sbundo.py" <src-basename> .` y **mostrar el plan** al usuario: cuántas notas se **borran**, cuántas se **desvinculan**, y sus nombres.
4. **Confirmar** explícitamente (mostrar título/ruta de la ficha + el impacto en notas). Sin "sí" → no se toca nada.
5. **Aplicar:** `python ".claude/scripts/sbundo.py" <src-basename> --apply .` (borra notas de fuente única, desvincula las multi-fuente).
6. **Limpiar `_index.md`:** eliminar del índice las líneas que enlazan a las notas borradas (usar la lista "Deleted note basenames" que imprime el script). No tocar las notas desvinculadas (siguen válidas).
7. **Borrar la ficha** `src-*.md` (`rm`).
8. **Registrar** en `log.md` (append-only): fuente deshecha, notas borradas/desvinculadas, entradas de índice limpiadas.
9. **Ronda de `lint`:** ejecutar `python ".claude/scripts/sblint.py" .` para confirmar que no quedan wikilinks rotos ni huérfanas tras la reversión; arreglar lo trivial y reportar.

## Seguridad — NUNCA borrado masivo
Este comando **jamás deshace todo**. Aunque se pase `all` o cualquier argumento, su función es **deshacer la(s) fuente(s) que el usuario señale por número**, con plan + confirmación previos. Sin número explícito → no se deshace nada. `all` (si se usa) solo significa "muéstrame todas para elegir".

## Entrega
En español y breve:
1. **🗺️ Plan** — notas a borrar / desvincular (antes de confirmar).
2. **🗑️ Deshecha** — ficha borrada + notas borradas + notas desvinculadas.
3. **🧹 Índice + lint** — entradas de `_index.md` limpiadas y resultado del health-check.
4. **📓 log.md** — entrada añadida.

Nunca deshacer sin confirmación explícita. No tocar `claude.md`.
