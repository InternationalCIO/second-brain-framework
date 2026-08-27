---
allowed-tools: Read, Write, Glob, AskUserQuestion
description: Añade una fuente EXTERNA al Second Brain — pregunta los datos necesarios (título, url o ruta, formato, tags, resumen) y crea la ficha src-*.md con location: out, lista para /SBcompiler out.
---

# /SBaddsourceout — Añadir una fuente externa al Second Brain (SB)

Comando **del Second Brain** (vive dentro de la carpeta, en `.claude/commands/`). Crea una **ficha de referencia externa** (`location: out`) en `L1 - Sources/`: un puntero a una web o a un fichero de fuera del SB, sin copiar el original. Deja la ficha lista para que `/SBcompiler out` la lea y compile.

---

## Uso
- `/SBaddsourceout` — te pregunta los datos (título, url/ruta, formato, tags, resumen) y crea la ficha externa.
- Después: `/SBcompiler out` (o `/SBcompiler <url|ruta>`) para compilarla.

---

## Localizar el SB
Este comando vive **dentro** del propio Second Brain, así que normalmente el SB es el directorio actual.
1. Si el directorio actual **es** un Second Brain (contiene `L1 - Sources/`, `L2 - Compiled/` y `claude.md`), usar `.` como raíz.
2. Si no, si existe `./Second Brain/`, usarlo.
3. Si no, usar por defecto: `C:/MSZ/OneDrive/Documentos/MSZ/PERSONAL BRANDING/Projects and CV/Second Brain`.
4. Asegurar que existe `L1 - Sources/`. Leer `_template-source.md` para respetar el formato.

## Pedir los datos
Preguntar al usuario (usar `AskUserQuestion` o preguntas directas) lo **necesario**:
- **Título** de la fuente.
- **Origen**: una **URL**, una **ruta local a un fichero**, o una **ruta a una carpeta** (una de las tres, obligatoria).
- **Formato**: article | pdf | video | podcast | conversation | book | note.
- **Tags** (1–3, para el topic del SB).
- **Resumen** de una línea (qué es y por qué te interesa).
- *(Opcional)* **Extractos clave** o **qué compilar** — si el usuario los tiene a mano.

Si el origen es una **carpeta** (fuente-carpeta), preguntar además:
- **¿Recursivo?** (incluir subcarpetas: sí/no).
- **¿Filtro de formatos?** (p. ej. `.pdf,.docx`; por defecto, todos los documentos legibles).

Si falta lo obligatorio (título + origen), volver a preguntar. No inventar datos.

## Crear la ficha
Escribir `L1 - Sources/src-<kebab-del-título>.md` desde `_template-source.md`, con:
- Frontmatter: `title`, `type: source`, `tags`, `created: <hoy>`, `author` (si se sabe), `url` **o** `path` (el que aplique), `format`, **`location: out`**, `status: captured`, `origin_hash:` (vacío — lo rellena `/SBcompiler`), `compiled_at:` (vacío), `compiled_into: []`.
- **Si el origen es una carpeta**: añadir `kind: folder`, `path: <carpeta>`, `recursive: true|false` y `glob:` (filtro de formatos, vacío = todos los legibles). Dejar en el cuerpo la sección `## Files (manifest)` vacía (la rellena `/SBcompiler`). Para ficheros/URL sueltos, `kind: file` (o omitirlo).
- Cuerpo: el resumen de una línea, los extractos si los dio (como `> cita`), y una lista `## To compile` con las ideas candidatas.
- Si el fichero ya existe, avisar y proponer editarlo en vez de duplicar.

## Entrega
En español y breve:
1. **📎 Ficha creada** — ruta del `src-*.md` y su origen (`url`/`path`).
2. **▶️ Siguiente paso** — recordar que para compilarla se ejecuta **`/SBcompiler out`** (o `/SBcompiler <url|ruta>`).

Este comando **no compila** — solo registra la referencia externa. La compilación la hace `/SBcompiler`.
