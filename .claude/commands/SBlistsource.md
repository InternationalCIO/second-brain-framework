---
allowed-tools: Read, Grep, Glob, Bash
description: Lista las fuentes del Second Brain en una tabla enumerada. Acepta in|out|all (in=fichas locales, out=referencias externas, all=todas; por defecto all) — muestra título, ubicación, origen (url/ruta), estado y última compilación.
---

# /SBlistsource — Listar fuentes del Second Brain (SB)

Comando **del Second Brain** (vive dentro de la carpeta, en `.claude/commands/`), de solo lectura. Muestra las fuentes de `L1 - Sources/`, filtradas por modo.

## Uso
- `/SBlistsource` — todas las fuentes (equivale a `all`).
- `/SBlistsource in` — solo locales.
- `/SBlistsource out` — solo externas.

## Parámetro (`$ARGUMENTS`)
- **`in`** → solo fichas con `location: in` (fuentes locales).
- **`out`** → solo fichas con `location: out` (referencias externas).
- **`all`** o vacío → todas.

## Localizar el SB
Este comando vive **dentro** del propio Second Brain, así que normalmente el SB es el directorio actual.
1. Si el directorio actual **es** un Second Brain (contiene `L1 - Sources/`, `L2 - Compiled/` y `claude.md`), usar `.` como raíz.
2. Si no, si existe `./Second Brain/`, usarlo.
3. Si no, usar por defecto: `C:/MSZ/OneDrive/Documentos/MSZ/PERSONAL BRANDING/Projects and CV/Second Brain`.

## Flujo
1. Buscar en `L1 - Sources/` los `src-*.md` (excluir `_template-source.md`).
2. Filtrar por `location` según el modo (si una ficha no tiene `location`, tratarla como `in`).
3. Leer de cada una: `title`, `location`, `url` o `path`, `format`, `status`, `compiled_at`, y nº de notas en `compiled_into`.
4. Ordenar por título (o por `compiled_at` si el usuario lo pide).

## Entrega
Una **tabla enumerada** (el número sirve para `/SBdeletesourceout`). Incluir la columna `Loc` (in/out):

```
#  Loc  Título                     Origen                     Estado      Compilada
1  in   <title>                    <url|path|—>               processed   2026-08-25
2  out  ...
```

Al final, indicar el **total** por tipo (in / out) y global. Si no hay ninguna en el modo pedido, decirlo claramente. Este comando **no modifica** nada.
