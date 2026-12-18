"""pofi-preset-pack - compact Agentverse Hosted. FREE gift. No API keys. English only.
Test: daw=ableton, genre=dubstep, preset_type=synth mix vocal, vibe=acid
By Cyclone / DJ LOPZY."""

import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()

# ---------- Preset Pack (free gift) ----------
class PresetRequest(Model):
    daw: str = Field(default="ableton")
    genre: str = Field(default="dubstep")
    preset_type: str = Field(default="synth, mix and vocal")
    vibe: str = Field(default="acid")

class PresetResponse(Model):
    presets: list[str]
    routing: list[str]
    tweaks: list[str]
    note: str

# --------------------------------------------------------------- Preset Pack (free)
def preset_pack(req: PresetRequest) -> PresetResponse:
    daw = {"ableton": "Ableton Live", "fl studio": "FL Studio", "fl": "FL Studio", "logic": "Logic Pro", "logic pro": "Logic Pro"}.get(_norm(req.daw), req.daw.title())
    presets = [
        "Acid Bass preset: saw oscillator, filter cutoff 450 Hz, resonance 65%, env amount 55%, decay 220 ms, drive 18%, mono below 120 Hz",
        "Reese Bass preset: two saws detuned +/-18 cents, low-pass 900 Hz, chorus rate 0.4 Hz depth 12%, sidechain release 110 ms at 140 BPM",
        "Lead preset: square + saw, unison 5 voices detune 14 cents, delay dotted 1/8 feedback 30%, reverb decay 1.8 s pre-delay 25 ms",
        "Vocal preset: high-pass 80 Hz, de-esser 6.5 kHz -4 dB, comp 3:1 attack 8 ms release 90 ms, presence +2 dB at 4 kHz, delay throw 1/4",
        "Mix bus preset: glue comp 2:1 attack 30 ms release auto 1-2 dB reduction, saturation 8%, limiter ceiling -1 dBTP for streaming",
        "DJ FX preset: filter sweep 200 Hz -> 12 kHz over 4 bars, echo freeze 1/8, noise riser -18 dB, impact at drop",
    ]
    return PresetResponse(presets=presets,
        routing=[f"In {daw}: save each preset in a user folder named POFI Free Presets / {req.genre}",
                 "Route bass and kick to a LOW bus, vocals to VOX bus, FX returns to FX bus",
                 "Put sidechain after EQ on bass; put limiter last on master only"],
        tweaks=["Tune filter cutoff to the key: lower key, lower cutoff; higher key, open the filter",
                "If it sounds harsh, cut 3-5 kHz by 2 dB before adding more reverb",
                "Save a dry version of every preset so you can re-mix later"],
        note="Free gift: preset recipes and exact starting values only. It does not download preset files.")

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
def preset_desde_texto(texto: str) -> str:
    if texto.strip().startswith("{"):
        req = _json_req(texto, PresetRequest)
    else:
        kv = _kv(texto)
        req = PresetRequest(daw=kv.get("daw", "ableton"), genre=kv.get("genre", "dubstep"),
                            preset_type=kv.get("preset_type", kv.get("type", "synth, mix and vocal")),
                            vibe=kv.get("vibe", "acid"))
    r = preset_pack(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return ("🎛️ POFI Preset Pack — FREE" + sec("Presets", r.presets) + sec("Routing", r.routing)
            + sec("Tweaks", r.tweaks) + f"\n\n{r.note}")

desde_texto=preset_desde_texto
NAME="pofi-preset-pack"; EXAMPLE="daw=ableton, genre=dubstep, preset_type=synth mix vocal, vibe=acid"; REQ=PresetRequest; RESP=PresetResponse; HANDLER=preset_pack
agent=Agent(name=NAME,description="Free gift preset recipes for synth, mix and vocal chains by DAW and genre with exact starting values, routing and tweaks. No preset files downloaded. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['free presets', 'synth preset', 'vocal preset', 'ableton', 'producer', 'pofi']})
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
