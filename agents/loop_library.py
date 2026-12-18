"""pofi-loop-library - compact Agentverse Hosted. FREE gift. No API keys. English only.
Test: genre=dubstep, bpm=140, key=F minor / 4A, vibe=acid, bars=4
By Cyclone / DJ LOPZY."""

import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()

# ---------- Loop Library (free gift) ----------
class LoopRequest(Model):
    genre: str = Field(default="dubstep")
    bpm: float = Field(default=140, gt=40, lt=260)
    key: str = Field(default="F minor / 4A")
    vibe: str = Field(default="acid")
    instrument: str = Field(default="drums, bass, synth, fx")
    bars: int = Field(default=4, ge=1, le=16)

class LoopResponse(Model):
    recipes: list[str]
    usage: list[str]
    naming: list[str]
    licensing: list[str]
    note: str

# --------------------------------------------------------------- Loop Library (free)
def loop_library(req: LoopRequest) -> LoopResponse:
    genre = _norm(req.genre) or "electronic"; bpm = round(req.bpm)
    swing = "0-8% swing" if bpm >= 130 else "12-18% swing"
    recipes = [
        f"Drums {req.bars} bars: kick on 1 and the 'and' before 3, snare/clap on 2 and 4, closed hats 16ths at {swing}, open hat offbeat, ghost snare at -18 dB",
        f"Bass {req.bars} bars in {req.key}: root notes locked to kick, octave jump on bar {max(1, req.bars-1)}, filter cutoff 300 Hz -> 2.5 kHz, sidechain release {round(60000/bpm/4)} ms",
        f"Synth {req.bars} bars in {req.key}: two-note motif, answer phrase in the last bar, detune +7 cents, delay dotted 1/8 at {round(60000/bpm*0.75)} ms, feedback 28%",
        f"FX {req.bars} bars: reverse cymbal into bar 1, noise riser last 2 bars, impact on the drop, silence for 1 beat before the drop",
        f"Percussion top loop: shaker 16ths high-passed at 6 kHz, tambourine on offbeats, volume -16 dB under the kick",
    ]
    return LoopResponse(recipes=recipes,
        usage=[f"Set project to {bpm} BPM and {req.key}; record or program each recipe as your own original loop",
               "Print dry and wet versions; keep one empty bar version for transitions",
               "Chop bar 4 differently for intro, drop and outro so the loop never feels static",
               "Layer only one sub-bass loop at a time; check mono compatibility below 120 Hz"],
        naming=[f"{genre}_{bpm}bpm_{req.key.replace(' ', '').replace('/', '-')}_drums_{req.bars}bar.wav",
                f"{genre}_{bpm}bpm_bass_{req.bars}bar.wav", f"{genre}_{bpm}bpm_synth_{req.bars}bar.wav"],
        licensing=["These are original recipes you perform/program yourself: no copyrighted audio is delivered",
                   "If you sample anyone else, clear the sample or replace it before release",
                   "Keep project files and MIDI so you can prove how the loop was made"],
        note="Free gift: loop recipes and usage plan only. It does not deliver audio files or copyrighted loops.")

ALIASES = {"genre": "genero", "city": "ciudad", "minutes": "minutos",
           "context": "contexto", "energy": "energia",
           "surprise_artist": "artista_sorpresa",
           "surprise_track": "tema_sorpresa", "name": "nombre",
           "key": "clave", "duration_sec": "duracion_seg",
           "starting_energy": "energia_inicial", "peak_energy": "energia_pico"}
ASKS_TO_REVEAL = ("reveal", "who is next", "who's next", "what song",
                  "what track", "name the artist", "tell me the artist",
                  "spoiler", "revela", "quien viene", "que tema",
                  "que cancion", "nombre del artista")


def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


def _kv(texto: str) -> dict[str, str]:
    kv = {k.strip().lower(): v.strip()
          for k, v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)", texto)}
    for en, es in ALIASES.items():
        if en in kv and es not in kv:
            kv[es] = kv[en]
    return kv


def _json_req(texto: str, modelo):
    data = json.loads(texto)
    if isinstance(data, dict):
        for en, es in ALIASES.items():
            if en in data and es not in data:
                data[es] = data.pop(en)
        for track in data.get("tracks", []) or []:
            if isinstance(track, dict):
                for en, es in ALIASES.items():
                    if en in track and es not in track:
                        track[es] = track.pop(en)
    return modelo(**data)
def loop_desde_texto(texto: str) -> str:
    if texto.strip().startswith("{"):
        req = _json_req(texto, LoopRequest)
    else:
        kv = _kv(texto)
        req = LoopRequest(genre=kv.get("genre", "dubstep"), bpm=float(kv.get("bpm", 140)),
                          key=kv.get("key", "F minor / 4A"), vibe=kv.get("vibe", "acid"),
                          instrument=kv.get("instrument", "drums, bass, synth, fx"),
                          bars=int(kv.get("bars", 4)))
    r = loop_library(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return ("🔁 POFI Loop Library — FREE" + sec("Loop recipes", r.recipes) + sec("How to use", r.usage)
            + sec("File names", r.naming) + sec("Licensing", r.licensing) + f"\n\n{r.note}")

desde_texto=loop_desde_texto
NAME="pofi-loop-library"; EXAMPLE="genre=dubstep, bpm=140, key=F minor / 4A, vibe=acid, bars=4"; REQ=LoopRequest; RESP=LoopResponse; HANDLER=loop_library
agent=Agent(name=NAME,description="Free gift loop library recipes by genre, BPM and key: original drum, bass, synth and FX loop recipes, usage, naming and licensing. No audio files or copyrighted loops delivered. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['free loops', 'loop recipes', 'dj', 'producer', 'bpm', 'pofi']})
chat=Protocol(spec=chat_protocol_spec)
@chat.on_message(ChatMessage)
async def on_chat(ctx:Context,sender:str,msg:ChatMessage):
    await ctx.send(sender,ChatAcknowledgement(timestamp=datetime.now(timezone.utc),acknowledged_msg_id=msg.msg_id))
    try: respuesta=desde_texto(msg.text() or "")
    except Exception as e: respuesta=f"I could not process that ({e}). Try: {EXAMPLE}"
    await ctx.send(sender,ChatMessage(timestamp=datetime.now(timezone.utc),msg_id=uuid4(),content=[TextContent(type="text",text=respuesta)]))
@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx:Context,sender:str,msg:ChatAcknowledgement): pass
agent.include(chat,publish_manifest=True)
structured=Protocol(name=NAME+"-structured",version="1.0.0")
@structured.on_message(REQ,replies={RESP})
async def on_structured(ctx:Context,sender:str,msg): await ctx.send(sender,HANDLER(msg))
agent.include(structured,publish_manifest=True)
if __name__=="__main__": agent.run()
