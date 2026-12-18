"""pofi-plugin-rack - compact Agentverse Hosted. FREE gift. No API keys. English only.
Test: budget=free, use=mixing mastering vocals, daw=ableton, level=producer
By Cyclone / DJ LOPZY."""

import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()

# ---------- Plugin Rack (free gift) ----------
class PluginRequest(Model):
    budget: str = Field(default="free")
    use: str = Field(default="mixing, mastering, vocals and DJ production")
    daw: str = Field(default="ableton")
    level: str = Field(default="producer")

class PluginResponse(Model):
    recommendations: list[str]
    free_alternatives: list[str]
    accessories: list[str]
    buying_order: list[str]
    note: str

# --------------------------------------------------------------- Plugin Rack (free)
def plugin_rack(req: PluginRequest) -> PluginResponse:
    budget = _norm(req.budget)
    paid = budget not in ("free", "0", "no budget", "gratis")
    recommendations = [
        "EQ: stock DAW EQ first; upgrade only when you need dynamic EQ or linear phase",
        "Compressor: stock compressor + one character comp for vocals and bus glue",
        "Limiter/metering: true-peak limiter and LUFS meter are the highest-value mastering tools",
        "Reverb/delay: one plate, one hall, one dotted delay; learn three spaces deeply",
        "Saturation: gentle tape/console saturation on buses, 5-12% mix",
        "Synth: one wavetable synth you know deeply beats ten synths you barely open",
    ]
    if paid:
        recommendations.append(f"With budget '{req.budget}': buy in this order only after free tools are mastered")
    return PluginResponse(recommendations=recommendations,
        free_alternatives=["Free EQ/comp/limiter: your DAW stock plugins are enough to release music",
                           "Free synth: Vital or Surge XT class wavetable synth",
                           "Free saturation/reverb/delay: stock devices plus free community plugins from trusted sources only",
                           "Free metering: DAW loudness meter or a free LUFS meter; verify true peak before export"],
        accessories=["Closed-back headphones for tracking, open-back or monitors for mixing if the room allows",
                     "Audio interface with clean preamp and direct monitoring; MIDI keyboard 25-49 keys",
                     "Pop filter, shock mount, balanced cables, backup drive and labeled cable kit",
                     "DJ controller or mixer with recording output for live sets and radio"],
        buying_order=["1. Headphones/monitors you trust", "2. Interface + microphone chain",
                      "3. LUFS/true-peak metering and limiter", "4. One synth + one vocal chain",
                      "5. Only then: color plugins, sample packs and expansions"],
        note="Free gift: plugin and accessory recommendations with free alternatives. It does not download plugins or files; buy only from official sources.")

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
def plugin_desde_texto(texto: str) -> str:
    if texto.strip().startswith("{"):
        req = _json_req(texto, PluginRequest)
    else:
        kv = _kv(texto)
        req = PluginRequest(budget=kv.get("budget", "free"), use=kv.get("use", "mixing, mastering, vocals and DJ production"),
                            daw=kv.get("daw", "ableton"), level=kv.get("level", "producer"))
    r = plugin_rack(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return ("🧩 POFI Plugin Rack — FREE" + sec("Recommendations", r.recommendations)
            + sec("Free alternatives", r.free_alternatives) + sec("Accessories", r.accessories)
            + sec("Buying order", r.buying_order) + f"\n\n{r.note}")

desde_texto=plugin_desde_texto
NAME="pofi-plugin-rack"; EXAMPLE="budget=free, use=mixing mastering vocals, daw=ableton, level=producer"; REQ=PluginRequest; RESP=PluginResponse; HANDLER=plugin_rack
agent=Agent(name=NAME,description="Free gift plugin and accessory recommendations by budget and use, with free alternatives and buying order for DJs, artists, singers and producers. No plugins or files downloaded. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['free plugins', 'plugin rack', 'accessories', 'mixing', 'mastering', 'pofi']})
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
