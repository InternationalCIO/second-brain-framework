---
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebFetch
description: Compila el Second Brain de forma incremental. Modo in|out|all (in=fichas locales, out=referencias externas por hash del original, all=ambas), una fuente concreta, o lint (health-check). Crea notas atómicas (Capa 2) y actualiza el índice de la wiki (L2 - Compiled/_index.md); registra en log.md. claude.md es el schema. Sin Obsidian; .md para modelos.
---

# /SBcompiler — Compilador incremental del Second Brain (SB)

Comando **del Second Brain** (vive dentro de la propia carpeta, en `.claude/commands/`; se ejecuta con `Second Brain` como proyecto). Motor del SB. **Genera los `.md` a partir de las fuentes**, procesando **solo las fuentes nuevas o que hayan cambiado**. Sigue la arquitectura de **tres capas del patrón LLM-Wiki (Karpathy)**:

- **Capa 1 — `L1 - Sources/`**: material bruto (verdad de referencia), 1 fichero por fuente. **Inmutable**.
- **Capa 2 — la wiki (`L2 - Compiled/*.md`)**: notas atómicas (una idea por fichero), en palabras del usuario, **más el índice/MOC `L2 - Compiled/_index.md`** que las mapea. El índice vive **dentro** de la wiki.
- **Capa 3 — el schema (`claude.md`)**: describe la estructura y **apunta a las reglas** (este comando) y a las convenciones de nota (`README.md`). **No** es un volcado de conocimiento y **no se reescribe al compilar**.
- **`log.md`**: journal append-only con la provenance de cada pasada.

La Capa 2 es un **vault de Obsidian**: legible por un humano en Obsidian **y** consumible por un LLM. Los enlaces entre notas son **wikilinks de Obsidian** — `[[nombre-nota]]` o `[[nombre-nota|texto visible]]` — para que el **grafo** y los **backlinks** funcionen. Obsidian resuelve por nombre de fichero, así que el mismo formato enlaza entre carpetas (una nota a su fuente: `[[src-...]]`). Nada de enlaces relativos `[](<...>)` entre notas. Objetivo: `.md` atómicos, con `TL;DR` y frontmatter, **fieles a la fuente** (sin resumir con pérdida) y que se lean bien como prosa.

### INVARIANTE CORE — el compilado NUNCA pierde semántica ni información
**Innegociable** (ver `claude.md` → *Core invariant*). Compilar L1 → L2 puede **optimizar, compactar, limpiar y estructurar**, pero **NUNCA** perder semántica ni información. Lo logra destilando **y referenciando**: toda información de la fuente acaba, sin excepción, en uno de dos estados —
- **Destilada** en una nota L2 (voz del autor; citas literales donde la palabra exacta es el contenido), **o**
- **Referenciada** con un **puntero resoluble** (URL exacta / ruta / ancla) para que la fidelidad total esté siempre a un salto.

Solo se descarta **ruido sin información** (logos, ficheros vacíos, assets de maquetado). **Destilar ≠ descartar**: un duplicado, una versión o un catálogo con enlaces NO se tira — se **colapsa/refiere con su puntero**. Al marcar `SKIP` en el manifiesto, distinguir **"skip: ruido sin conocimiento"** (descartable) de **"referenciado en <nota>"** (información conservada). Capturar el **enlace/ruta canónica del artefacto** en la nota (no solo el wikilink a la ficha-carpeta) cuando el usuario pueda pedirlo.

---

## Uso
Ejecutar con `Second Brain/` como proyecto:
- `/SBcompiler` — compila todo lo nuevo/cambiado (equivale a `all`).
- `/SBcompiler in` — solo fuentes locales (`location: in`).
- `/SBcompiler out` — solo referencias externas (accede a red/disco).
- `/SBcompiler lint` — health-check de la wiki, no ingiere nada.
- `/SBcompiler https://ejemplo.com/articulo` — captura esa URL y la compila.
- `/SBcompiler ./informe.pdf` — captura ese fichero y lo compila.
- `/SBcompiler "C:/ruta/a/una/carpeta"` — compila **todos los documentos** de esa carpeta (fuente-carpeta, `kind: folder`), sin moverla al SB.
- `/SBcompiler in --force` — reprocesa aunque el hash coincida.

---

## Entrada (`$ARGUMENTS`)

El primer token puede ser un **modo** (`in` | `out` | `all` | `lint`) o una **fuente concreta** (URL/ruta):

- **`in`** → procesar solo las fichas de `L1 - Sources/` con `location: in` (contenido guardado en la propia ficha). Detección de cambios por el **hash del cuerpo** de la ficha.
- **`out`** → procesar solo las fichas con `location: out` (referencias externas). Detección por el **hash del original** (web/fichero): hacer `WebFetch`/`Read`, hashear y comparar con `origin_hash`.
- **`all`** → in + out.
- **(vacío)** → equivale a **`all`**. (Aviso: `out`/`all` acceden a la red / al disco externo).
- **`lint`** → **no ingiere nada**; ejecuta el **health-check** de la wiki (ver sección *Lint*).
- **Una URL** → capturarla con `WebFetch`, crear la ficha en `L1 - Sources/` (marcarla `location: out`, guardar `url` y `origin_hash`) y compilarla.
- **Una ruta de fichero** (pdf, md, txt…) → capturarla (para PDF `Read` con `pages`); si el original queda fuera del SB, `location: out` + `path` + `origin_hash`; si copias los extractos a la ficha, `location: in`.
- **Una ruta de carpeta** (un directorio externo, p. ej. OneDrive) → crear/usar una ficha **fuente-carpeta** (`location: out`, `kind: folder`, `path: <carpeta>`) y compilar **todos sus documentos** sin mover la carpeta (ver *Fichas `location: out`, `kind: folder`* en Detección de cambios).
- **Texto/una referencia del chat** ("la oferta de Anthropic", "mi perfil") → crear la ficha desde el contexto (`location: in`) y compilarla.
- **Sufijo `--force`** → reprocesar aunque el hash coincida.

Si no está claro qué compilar, **preguntar** antes de escribir.

---

## Localizar el SB
Este comando vive **dentro** del propio Second Brain, así que normalmente el SB es el directorio actual.
1. Si el directorio actual **es** un Second Brain (contiene `L1 - Sources/`, `L2 - Compiled/` y `claude.md`), usar `.` como raíz del SB.
2. Si no, si existe `./Second Brain/`, usarlo.
3. Si no, usar por defecto: `C:/MSZ/OneDrive/Documentos/MSZ/PERSONAL BRANDING/Projects and CV/Second Brain`.
4. Verificar que existen `L1 - Sources/`, `L2 - Compiled/` (con `_index.md`), `claude.md`, `log.md` y las plantillas. Si falta algo, crearlo según `README.md`.

Leer `README.md`, `claude.md`, `log.md`, `L2 - Compiled/_index.md` y las dos plantillas **antes de escribir**, para respetar convenciones y no duplicar notas.

---

## Scripts que usa este comando
Viven en `.claude/scripts/` (se ejecutan con rutas relativas a la raíz del SB):
- **`sbhash.py`** — hash de contenido para la detección incremental. `--body` hashea solo el cuerpo bajo el frontmatter (fichas `location: in`); sin flag, hashea el fichero entero (originales `out`/ficheros crudos de texto).
- **`sbfolder.py`** — expande una **fuente-carpeta** (`kind: folder`): lista y hashea (por **bytes**, sirve para PDF/DOCX/…) cada documento de un directorio externo. `--recursive` baja a subcarpetas; `--ext .pdf,.docx` filtra formatos (`all` = todo lo legible; por defecto, allowlist de documentos); `--exclude a,b` omite ficheros cuya ruta relativa contenga esos textos (p. ej. `--exclude "workshop agentes"` para dejar fuera un subproyecto de código). Imprime `ruta_relativa<TAB>hash16` por fichero. Se usa para el manifiesto por fichero de las fuentes-carpeta.
- **`sbextract.py`** — extrae **texto plano** de ficheros que el `Read` no da limpio: Office (`.docx`/`.pptx`/`.xlsx`, ZIP+XML) y **`.html`/`.htm`** (quita `<style>`/`<script>`/etiquetas y deja el texto visible, con el `<title>` al frente). Solo librería estándar. `python ".claude/scripts/sbextract.py" "<fichero>"` imprime el texto (párrafos por líneas; diapositivas con `--- slide N ---`). Úsalo para compilar `.docx/.pptx/.xlsx/.html` igual que un PDF.
- **`sblint.py`** — chequeo mecánico del modo `lint`: `python ".claude/scripts/sblint.py" .` recorre el vault y reporta **wikilinks rotos**, **notas huérfanas**, **cobertura del índice** (notas fuera de `_index.md` y enlaces del índice a notas inexistentes) y **fuentes sin compilar** (`status: captured` o con `- [ ]` pendientes). No edita nada. Los checks semánticos (contradicciones, conceptos sin ficha) los hace el modelo.

Si un futuro paso necesita otro script, **crearlo en `.claude/scripts/`** y **declararlo aquí**.

---

## Detección de cambios (incremental)

Cada fuente `L1 - Sources/src-*.md` lleva en su frontmatter `source_hash:`. La "fuente" a hashear es **el cuerpo del fichero por debajo del frontmatter** (para que cambiar solo metadatos no dispare un reproceso).

Seleccionar las fichas según el **modo** (`in`/`out`/`all`) filtrando por su campo `location` (si falta, tratar como `in`). Excluir `_template-source.md`.

**Ficheros sueltos en `L1 - Sources/` (modo `in`)**: si el usuario ha dejado archivos crudos (`*.pdf`, `*.txt`, `*.md` que no empiecen por `src-` ni `_template`), tratarlos como fuentes **locales** (`location: in`). Para cada uno: crear (si no existe) su ficha `src-<kebab-del-nombre>.md` con `path: ./<fichero>`, `format` según extensión, `location: in`; extraer sus extractos clave (`Read` con `pages` para PDF); usar el **hash del contenido del fichero crudo** como `source_hash`. Luego compilar como cualquier ficha `in`.

**Fichas `location: in`** — hashear el **cuerpo de la ficha** (por debajo del frontmatter) con el script del framework:
`python ".claude/scripts/sbhash.py" --body "<ruta>"`
Comparar con `source_hash`.

**Fichas `location: out`, `kind: file`** (o sin `kind`) — obtener el **original** (`WebFetch` del `url`, o `Read` del `path`); hashear ese contenido (`python ".claude/scripts/sbhash.py" "<ruta-o-temporal>"`, sin `--body`) y comparar con `origin_hash`.

**Fichas `location: out`, `kind: folder`** (fuente-carpeta — apunta a un directorio externo, p. ej. una carpeta de OneDrive, que **no** se mueve al SB) — la unidad de compilación **no** es la ficha sino **cada documento de la carpeta**. Detección por fichero con `sbfolder.py`:
1. Ejecutar `python ".claude/scripts/sbfolder.py" [--recursive] [--ext <glob>] [--exclude <lista>] "<path>"` (usar `--recursive` si `recursive: true`; pasar `--ext` si el frontmatter trae `glob:`; pasar `--exclude` si trae `exclude:`, p. ej. para dejar fuera un subproyecto de código). Devuelve `ruta_relativa<TAB>hash16` por documento = **manifiesto actual**.
2. Leer el **manifiesto previo** guardado en el cuerpo de la ficha (tabla `## Files (manifest)`; si no existe, tratarlo como vacío).
3. Comparar por `ruta_relativa`:
   - **nuevo** (no estaba) → compilar ese documento.
   - **hash distinto** → re-compilar (actualizar sus notas, no duplicar).
   - **hash igual** → saltar (salvo `--force`).
   - **desaparecido** (estaba en el manifiesto, ya no en disco) → **no borrar** notas; **reportarlo** en la entrega y en `log.md`.
4. Para cada documento a compilar: leerlo desde `<path>/<ruta_relativa>` según su formato:
   - **PDF** → `Read` con `pages`.
   - **DOCX/PPTX/XLSX/HTML** → extraer el texto con `python ".claude/scripts/sbextract.py" "<ruta>"` y compilar ese texto (para HTML animado, el valor es el **texto de la diapositiva** y el **concepto que ilustra**, no el maquetado).
   - **MD/TXT** → `Read` directo.
   - Solo si `sbextract.py`/`Read` fallan o el fichero no tiene contenido útil (assets, ficheros vacíos) → avisar y saltar, anotándolo en el manifiesto.
   Luego seguir el **Flujo por fuente** normal (notas atómicas, back-link, índice). En las notas, `source:` apunta a esta ficha-carpeta.
   - **Redundancia entre documentos**: aplicar el `Grep` de deduplicación del *Flujo por fuente* (paso 2) **a través de toda la carpeta**. Si dos documentos expresan la misma idea, **no** crear dos notas: **ampliar la nota existente** y añadir el documento a su `source:` (puede listar varios orígenes). La info repetida colapsa en una sola nota atómica; las contradicciones se dejan para `lint`.
5. Tras la pasada: reescribir la tabla `## Files (manifest)` con el manifiesto actual (rellenando `compiled_into` de cada fila) y poner en el frontmatter `origin_hash:` = hash del propio manifiesto (un `sbhash.py` sobre el texto de la tabla, o el sha256 corto del volcado de `sbfolder.py`) para un chequeo rápido de "¿cambió algo?". Actualizar `compiled_at`, `status`, y el `compiled_into:` del frontmatter con la unión de todas las notas.

En todos los casos:
- hash **falta** o `status: captured` → **nueva** → compilar.
- hash **distinto** → **modificada** → re-compilar (actualizar notas existentes, no duplicar).
- hash **igual** → sin cambios → **saltar** (salvo `--force`).

Tras compilar: escribir el hash correspondiente (`source_hash` para `in`, `origin_hash` para `out`), `compiled_at: <hoy>`, `status: processed` y `compiled_into: [...]`.

---

## Flujo por fuente nueva/modificada

### 1. (Si viene de URL/fichero/chat) Capturar → `L1 - Sources/`
Crear `L1 - Sources/src-<kebab>.md` desde `_template-source.md`: frontmatter (`title, tags, created, author, url, format, status: captured`), resumen de una línea, **extractos literales** como `> cita`, y lista `## To compile`.

### 2. Compilar → notas atómicas en `L2 - Compiled/`
Por cada idea relevante, una nota `L2 - Compiled/<kebab>.md` desde `_template-note.md`:
- **Una idea por fichero.** Para el **corpus propio** del usuario (ensayos, libro) la unidad atómica puede ser el ensayo o un concepto mayor — **no trocear en exceso** su obra.
- **Idioma:** escribir la nota en el **idioma configurado en `claude.md`** (regla de nota nº5 "Language"; hoy: **español de España, es-ES**), sea cual sea el idioma de la fuente. Excepción: las **citas literales** se conservan en su **idioma original** (fidelidad). Nombres de fichero en `kebab-case`. **No** grabar el idioma aquí: la fuente de verdad es `claude.md`.
- Frontmatter: `title, type: note, tags, status: seed, created, updated, source: ["[[src-...]]"], related: [], visibility: public|private` (source/related como **wikilinks entre comillas**; `visibility` = ¿el artefacto subyacente es público?).
- **Estructura de nota** (ver `claude.md` → *Core invariant* y *Note rules*; plantilla en `_template-note.md`):
  - **`**Resumen:**`** — una frase que capture toda la idea (antes `TL;DR:`).
  - **`## Idea`** — **preservar la semántica, sin pérdida.** Se lee bien como prosa (humano en Obsidian) y es fiel a la fuente. Texto **propio**: conservar su **voz** y **citar literal** los pasajes donde la palabra exacta *es* el contenido. Fuentes **ajenas**: destilar en palabras propias pero conservar las citas clave. **Objetivo ~1000 palabras** (config en `config.md` → `note_length_words`), no tope duro; el **render** —no la nota— hace caber el corpus referenciando.
  - **`## Fuente — texto`** (OPCIONAL) — el **texto literal del artefacto** incrustado, **solo si ≤ el límite verbatim** de `config.md` (`verbatim_embed_limit_words`; hoy **1000 palabras**): un poema, una letra, un fragmento corto. Si el artefacto supera el límite → **omitir esta sección** (solo referencia). Nunca dejarla presente pero vacía.
  - **`## Fuente — referencia`** (SIEMPRE — mínimo del invariante) — puntero resoluble, una línea por fuente: `- [[src-...]] — público: <URL si es público> · visibilidad: pública|privada`. El **puntero interno** (`[[src-...]]`) va siempre; la **URL pública** solo si el artefacto es realmente público. **Nunca inventar un enlace**; si es privado, decirlo con honestidad. Sin esta sección = **fuga de información**.
  - **`## Why it matters / how I'd use it`** (OPCIONAL, secundario) — aplicación concreta (heurística útil para un modelo).
  - **`## Relacionadas`** — wikilinks a notas relacionadas (`[[nota]]` / `[[nota|texto]]`); enlazar denso para reconstruir el argumento que la atomización separa.
- Enlaces **wikilink de Obsidian** también dentro de la `Idea`/`Why` para el grafo.
- Antes de crear: **Grep en `L2 - Compiled/`** por título/tags. Si ya existe la idea → **ampliar** esa nota y actualizar su `updated`, en vez de duplicar.

### 3. Enlazar de vuelta
Actualizar en la fuente: `compiled_into`, `source_hash`, `compiled_at`, `status: processed`. Rellenar `related:` entre notas conectadas.

### 4. Actualizar el índice de la wiki → `L2 - Compiled/_index.md`
- Añadir/actualizar cada idea bajo su **topic** como línea: `**Resumen** — [[nota|título]]` (wikilink de Obsidian).
- Añadir la fuente al **Sources index** del propio índice: `[[src-...|título]] — resumen`.
- Mantener el índice **comprimido**: es el mapa + lo esencial, no un volcado. Si un topic crece, resumir. Actualizar `Updated:`.
- **No** tocar `claude.md`: es el **schema** (reglas/estructura), solo cambia si cambia la arquitectura del SB.

### 5. Registrar → `log.md` (append-only)
Añadir **al final** una entrada nueva (nunca editar las anteriores):
```
## <hoy> — <título corto>
- Source(s) new: <src-...md> (hash <corto>)
- Source(s) changed: <src-...md> (hash <viejo>→<nuevo>)
- Notes created: <L2 - Compiled/...md>
- Notes updated: <L2 - Compiled/...md>
- _index.md: <qué se añadió/comprimió en el índice de la wiki>
- Pending: <ideas en "To compile" sin convertir>
```
La fecha: usar la de hoy si se conoce del contexto; si no, dejar `YYYY-MM-DD` y avisar.

### 6. Ronda de lint (SIEMPRE, al cerrar)
Toda compilación (`in`/`out`/`all`/una fuente concreta) **termina con una ronda de `lint`** para dejar la wiki pulida — no es opcional. Ejecutar el health-check completo (ver *Lint*) **centrado en lo tocado esta pasada** pero recorriendo la wiki para detectar efectos colaterales:
- **Auto-arreglar sin preguntar** lo seguro y objetivo: enlaces relativos rotos que se resuelven solos, entradas del índice apuntando a notas movidas/renombradas esta pasada, `related:` que falten entre notas recién conectadas, y **duplicados de idea** creados en esta misma pasada (fusionar en la nota canónica).
- **Reportar y pedir confirmación** para lo que implique juicio o borrado: contradicciones entre notas, notas huérfanas, conceptos sin ficha, fuentes sin compilar.
- Registrar el resultado de la ronda dentro de la **misma entrada** de `log.md` (línea `- lint: <qué se auto-arregló / qué queda pendiente>`), sin crear una entrada `— lint` separada.

(El modo **`lint`** suelto sigue existiendo para health-checks bajo demanda sin ingerir nada; esta ronda es su ejecución automática al final de cada compilación.)

---

## Lint (health-check) — modo `lint`
No ingiere fuentes. Recorre toda la wiki y **reporta** (no borra ni edita nada por su cuenta). **Empezar ejecutando `python ".claude/scripts/sblint.py" .`** para los checks mecánicos (wikilinks rotos, huérfanas, cobertura del índice, fuentes sin compilar, **`[5a]` notas sin `## Fuente — referencia` = fuga**, **`[5b]` `## Fuente — texto` por encima del límite verbatim**); luego el modelo añade los checks semánticos (contradicciones, conceptos sin ficha). Comprueba:
- **Contradicciones**: notas cuyas afirmaciones chocan entre sí.
- **Conceptos sin ficha**: ideas citadas en `_index.md`, en notas o en fuentes que no tienen su propia nota en `L2 - Compiled/`.
- **Índice obsoleto**: entradas de `_index.md` que apuntan a notas inexistentes, o notas de `L2 - Compiled/` que faltan en el índice.
- **Notas huérfanas**: notas sin enlaces de/hacia otras ni referencia desde el índice.
- **Enlaces rotos**: wikilinks (`source:`, `related:`, enlaces del cuerpo, del índice) que no resuelven a una nota/fuente existente en el vault.
- **Fuentes sin compilar**: `src-*.md` con `status: captured` o con ideas pendientes en `## To compile`.
- **Fuga de información** (invariante core): documento/artefacto del manifiesto marcado como `SKIP` que **contenga información** pero **no** esté ni destilado en una nota ni **referenciado con un puntero resoluble**. Distinguir del `SKIP` legítimo (ruido sin conocimiento: logos, vacíos, assets). Es un check **semántico** (lo hace el modelo revisando las filas `SKIP` del manifiesto frente a lo que aportan).

Entrega un **informe por categorías**. Proponer arreglos y **pedir confirmación** antes de crear/editar/borrar nada. Registrar la pasada en `log.md` como entrada `— lint (health-check)`.

---

## Entrega (resumen final)
En español, breve y accionable:
1. **📥 Fuentes procesadas** — nuevas / modificadas / saltadas (sin cambios).
2. **🧪 Notas** — creadas y ampliadas en `L2 - Compiled/`, con su `Resumen`.
3. **🗺️ Índice de la wiki (`_index.md`)** — topics tocados y qué se comprimió.
4. **📓 log.md** — confirmación de la entrada añadida.
5. **🧹 Lint (ronda de cierre)** — qué se auto-arregló y qué queda por confirmar (ver paso 6 del flujo).
6. **📝 Pendiente** — ideas en `To compile` sin compilar o enlaces a notas aún inexistentes.

(Para el modo `lint` suelto: entregar solo el informe por categorías en lugar de los puntos 1–3.)

Reglas: no volcar el contenido íntegro de las fuentes en el chat (el valor está en las notas). Todo en `.md`, atómico, con frontmatter y **wikilinks de Obsidian**; notas fieles a la fuente (sin pérdida de semántica) y legibles por humano. **No** reescribir `claude.md` (schema) salvo cambio de arquitectura. Procesar varias fuentes una a una con el mismo flujo.
