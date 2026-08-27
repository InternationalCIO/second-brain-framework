"""SBAgent — server de prueba (FastAPI + Anthropic Haiku).

Sirve la web tonta (`../public/index.html`) y expone `/chat`. El system prompt es
`persona.md + Corpus Core` (leídos en caliente, así que se pueden editar sin tocar
este código). El corpus vive en `corpus/CorpusCore-*.md` (copiado desde el SB con
/SBrender). La clave va en `.env` (gitignoreado).

Arrancar:
    cd Test/server
    pip install -r requirements.txt
    python main.py            # o: uvicorn main:app --reload --port 8787
    -> abre http://127.0.0.1:8787
"""
import os
import re
import pathlib

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from anthropic import Anthropic

BASE = pathlib.Path(__file__).parent
load_dotenv(BASE / ".env")

MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5").strip()
PORT = int(os.environ.get("PORT", "8787"))

def _extract_welcome(persona_text: str) -> str:
    """Saca el saludo canónico de la persona: el blockquote (`> "..."`) que sigue
    a la línea `**Presentación:**`. Así el mensaje de bienvenida no se hardcodea en
    la web y se adapta a cada cerebro. Si no lo encuentra, devuelve un genérico."""
    lines = persona_text.splitlines()
    for i, ln in enumerate(lines):
        if "Presentación" in ln:
            for nxt in lines[i + 1:]:
                s = nxt.strip()
                if s.startswith(">"):
                    return s.lstrip("> ").strip().strip('"').strip("“”")
                if s:
                    break
    return "Hola, soy el asistente de este Segundo Cerebro. ¿En qué puedo ayudarte?"


def _extract_between(text: str, start: str, end: str) -> str:
    """Devuelve el primer trozo entre `start` y `end` (o '' si no aparece)."""
    i = text.find(start)
    if i == -1:
        return ""
    i += len(start)
    j = text.find(end, i)
    # colapsa saltos de línea/espacios (la persona parte el texto entre líneas)
    return " ".join(text[i:j].split()) if j != -1 else ""


def _build_stats(corpus_files: list) -> dict:
    """Stats del cerebro para la cabecera, sacadas de lo que el server SÍ tiene sin
    el vault: el(los) CorpusCore copiado(s) en corpus/. De la cabecera del render
    parseo nº de notas, tokens y fecha; el nombre sale del fichero; las fuentes se
    aproximan contando los `src-*` distintos citados (referenciadas, no totales)."""
    if not corpus_files:
        return {}
    latest = corpus_files[-1]           # el más reciente (orden por nombre = por fecha)
    text = latest.read_text(encoding="utf-8")
    head = text[:1500]                  # la cabecera del render va en las primeras líneas
    notes = re.search(r"(\d+)\s+notas", head)
    tokens = re.search(r"~?([\d.,]+)\s+tokens", head)
    date = re.search(r"(\d{4}-\d{2}-\d{2})(?:\s+\d{2}:\d{2})?", head)
    sources = len(set(re.findall(r"src-[a-z0-9-]+", text)))
    return {
        "corpus": latest.stem,          # nombre del fichero sin .md
        "notes": int(notes.group(1)) if notes else None,
        "tokens": tokens.group(1) if tokens else None,
        "date": date.group(1) if date else None,
        "sources": sources or None,
    }


# --- Estado recargable en caliente ---------------------------------------------
# Todo lo que depende de persona.md / corpus/ / .env vive en STATE y se (re)calcula
# en load_state(). Así el botón "recargar" de la web (endpoint /reload) puede tras
# un /SBPublish releer persona y corpus SIN reiniciar el proceso.
STATE = {}


def load_state() -> dict:
    """(Re)lee .env, persona.md y corpus/, recalcula el system prompt, las stats y
    el saludo, y lo guarda en STATE. Tolerante a SB sin inicializar (no revienta)."""
    load_dotenv(BASE / ".env", override=True)
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    key_ok = bool(api_key) and api_key != "PEGA-AQUI-TU-CLAVE"

    persona_file = BASE / "persona.md"
    persona = persona_file.read_text(encoding="utf-8") if persona_file.exists() else ""
    corpus_files = sorted((BASE / "corpus").glob("*.md"))
    corpus = "\n\n".join(p.read_text(encoding="utf-8") for p in corpus_files)
    initialized = bool(persona) and bool(corpus_files)

    STATE.update({
        "key_ok": key_ok,
        "client": Anthropic(api_key=api_key) if key_ok else None,
        "persona": persona,
        "corpus_files": corpus_files,
        "initialized": initialized,
        "sb_name": _extract_between(persona, "«Asistente del ", "»") or "Second Brain",
        "sb_alias": _extract_between(persona, "alias de cara al usuario: **", "**") or "Asistente SB",
        "stats": _build_stats(corpus_files) if initialized else {},
        "welcome": _extract_welcome(persona) if initialized else (
            "🟡 Este Segundo Cerebro aún no está inicializado (falta la persona y/o el Corpus Core). "
            "Añade fuentes y ejecuta el pipeline de compilación para construirlo."),
        "system": [
            {"type": "text", "text": persona},
            {"type": "text",
             "text": "# CORPUS CORE — base de conocimiento del Second Brain (responde SOLO con esto)\n\n" + corpus,
             "cache_control": {"type": "ephemeral"}},  # cachea el corpus grande entre llamadas
        ] if initialized else None,
    })
    return STATE


load_state()

app = FastAPI(title="SBAgent")


class ChatIn(BaseModel):
    messages: list  # [{"role": "user"|"assistant", "content": "..."}]


@app.get("/")
def index():
    return FileResponse(str(BASE.parent / "public" / "index.html"))


def _health() -> dict:
    return {
        "key": STATE["key_ok"],
        "model": MODEL,
        "initialized": STATE["initialized"],
        "persona": bool(STATE["persona"]),
        "corpus_files": [p.name for p in STATE["corpus_files"]],
        "welcome": STATE["welcome"],
        "sb_name": STATE["sb_name"],
        "sb_alias": STATE["sb_alias"],
        "stats": STATE["stats"],
    }


@app.get("/health")
def health():
    return _health()


@app.post("/reload")
def reload():
    """Recarga en caliente persona.md, corpus/ y .env (sin reiniciar el proceso).
    Lo llama el botón de recarga de la web tras un /SBPublish."""
    load_state()
    return _health()


@app.post("/chat")
def chat(inp: ChatIn):
    if not STATE["initialized"]:
        falta = []
        if not STATE["persona"]:
            falta.append("la persona (`Test/server/persona.md`)")
        if not STATE["corpus_files"]:
            falta.append("el Corpus Core (`Test/server/corpus/CorpusCore-*.md`)")
        return {"reply": "🟡 El Second Brain aún no está inicializado: falta " + " y ".join(falta) +
                ". Añade fuentes y ejecuta `/SBfullWF` (o `/SBcompiler` → `/SBrender` → `/SBCreatePersona` → `/SBPublish`) para construir el cerebro. Luego pulsa el botón de recarga."}
    if not STATE["key_ok"]:
        return {"reply": "⚠️ Falta tu clave: edita Test/server/.env y pon ANTHROPIC_API_KEY."}
    # ventana de historial: solo los últimos 3 mensajes (debe empezar por uno de "user")
    msgs = inp.messages[-3:]
    while msgs and msgs[0].get("role") != "user":
        msgs = msgs[1:]
    resp = STATE["client"].messages.create(
        model=MODEL,
        max_tokens=4096,  # techo de seguridad alto: NO corta; la longitud la decide el modelo vía persona.md
        system=STATE["system"],
        messages=msgs,
    )
    text = "".join(b.text for b in resp.content if b.type == "text")
    return {"reply": text}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=PORT)
