---
allowed-tools: Read, Glob, Edit, Write, Bash
description: Actualiza SOLO la parte genérica del framework Second Brain desde un repo maestro en GitHub. Comprueba el SHA remoto y, si hay cambios, clona en un temporal y copia los ficheros genéricos (schema, plantillas, comandos, scripts, código del agente) sobre este cerebro — NUNCA toca la instancia (config.md, .env, L1/L2, persona.md, corpus, log). Con confirmación explícita.
---

# /SBUpdateFromMaster — Traer actualizaciones del framework genérico

Comando **del Second Brain** (vive en `.claude/commands/`). Sincroniza la **capa genérica** del framework
(comandos, scripts, schema, plantillas, código del agente) desde un **repo maestro** en GitHub hacia este
cerebro. Es *pull*, no *push*: **solo baja cuando hay cambios** y **solo lo genérico** — el conocimiento y
la configuración de esta instancia **jamás se tocan**.

> ⚠️ **Sobrescribe ficheros genéricos.** Nunca copies nada sin (1) comprobar que hay cambios, (2) mostrar
> la lista exacta que se va a actualizar y (3) recibir un **"sí"** claro. La lista de **preservación**
> (instancia) es sagrada: no se toca bajo ningún concepto.

## Localizar el SB
Como el resto de comandos SB: `.` si el directorio actual es un Second Brain (`L1 - Sources/`,
`L2 - Compiled/`, `claude.md`); si no `./Second Brain/`; si no, la ruta por defecto.

## Estado de sincronización — `.sbframework.json`
Fichero **de instancia** en la raíz (no se sincroniza, no se borra). Guarda de dónde y en qué versión está
el framework de este cerebro:
```json
{ "repo": "https://github.com/<usuario>/<repo-generico>.git", "version": "<sha-del-ultimo-sync>", "updated": "<fecha>" }
```
- Si **no existe** o le falta `repo` → **preguntar la URL del repo maestro** al usuario y crearlo (con
  `version` vacío para forzar el primer sync completo).
- `version` = SHA del último commit sincronizado (así se detecta "no hay cambios").

## Qué se actualiza vs qué se preserva

**GENÉRICO — se sincroniza (se sobrescribe desde el maestro):**
- Raíz: `claude.md` (schema, ya 100% genérico), `configtemplate.md`, `personatemplate.md`, `README.md`
- Comandos: `.claude/commands/*.md`
- Scripts: `.claude/scripts/*.py`
- Plantillas: `L1 - Sources/_template-source.md`, `L2 - Compiled/_template-note.md`
- Agente (código, no datos): `Test/start.bat`, `Test/public/*`, `Test/server/main.py`,
  `Test/server/requirements.txt`, `Test/server/README.md`, `Test/server/.env.example`, `Test/server/.gitignore`

**INSTANCIA — NUNCA se toca (lista de preservación):**
- `config.md` (la config de este cerebro) y `.sbframework.json` (este estado)
- `.env` / `Test/server/.env` (secretos), `Test/server/persona.md`, `Test/server/corpus/*`
- Conocimiento: todo `L1 - Sources/*` **salvo** `_template-source.md`; todo `L2 - Compiled/*`
  **salvo** `_template-note.md` (incluye `_index.md`, que es de instancia); todo `L2 - Rendered/*`
- Journals: `log.md`, `TODO.md`
- `.obsidian/`

> La lista genérica **también** puede venir del maestro en un `framework-manifest.txt` (una ruta/glob por
> línea). Si existe en el clon, **úsalo** (así el maestro decide qué envía); si no, usa la lista de arriba.

## Flujo
1. **Localizar** el SB y **leer/crear** `.sbframework.json` (pedir la URL del repo si falta).
2. **Comprobar cambios sin descargar** — `git ls-remote <repo> HEAD` → SHA remoto.
   - Si el SHA remoto == `version` guardada → **"Ya estás al día"** y **terminar** (no clona nada).
3. **Clonar superficial** a un temporal fuera del SB:
   `git clone --depth 1 <repo> <tmp>` (repos privados: usa el credential helper / SSH ya configurados).
4. **Determinar la lista genérica**: `framework-manifest.txt` del clon si existe; si no, la lista GENÉRICO
   de arriba. **Restar** cualquier ruta que caiga en la lista de preservación (defensa en profundidad).
5. **Previsualizar** — comparar clon vs cerebro y **mostrar** qué ficheros son **nuevos** y cuáles
   **cambian** (p. ej. `diff -rq` acotado a la lista genérica). Si nada cambia → informar y terminar.
6. **Confirmar** — pedir "sí" explícito. Si no → abortar (no se ha tocado nada).
7. **Copiar** los ficheros genéricos del clon al cerebro (crear carpetas si faltan; respetar rutas con
   espacios → comillas). **Nunca** copiar fuera de la lista genérica ni sobre la de preservación.
8. **Actualizar** `.sbframework.json`: `version` = SHA remoto, `updated` = hoy.
9. **Registrar** en `log.md` (`## <hoy> — SBUpdateFromMaster: framework actualizado a <sha-corto>` + qué
   ficheros cambiaron).
10. **Limpiar** el temporal.

## Entrega
Resumen breve en español: versión anterior → nueva (SHA corto), **qué ficheros se actualizaron** (nuevos /
cambiados) y confirmación de que la instancia quedó intacta. Avisos útiles:
- Si cambió `Test/server/main.py` o `Test/public/*` → **reiniciar el server** (o botón ⟳) para aplicarlo.
- Si cambió `configtemplate.md` → puede haber **nuevos campos de config**; sugerir revisar con `/SBInit`
  (sin reset) para completarlos en `config.md`.
- Si cambió `sbrender.py`/`sblint.py`/comandos → ya están activos en la próxima invocación.

## Notas
- **Pull, no push.** Este comando no publica nada; solo trae. Para "propagación automática" entre varios
  cerebros, engancha este comando a una **tarea programada** por máquina (como el backup diario) — git por
  sí solo no empuja.
- **Idempotente**: si no hay cambios remotos, no hace nada. Si algo falla a mitad, `version` no se avanza,
  así que reintentar es seguro.
- **Seguridad**: la lista de preservación se aplica como filtro final; ante la duda sobre un fichero, **no
  copiarlo** y reportarlo, nunca arriesgar datos de la instancia.
- **Requisitos**: `git` disponible (o `gh` para clonar repos privados). El SB en sí **no** necesita ser un
  repo git — clonamos el maestro aparte y copiamos ficheros.
