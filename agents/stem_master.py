"""pofi-stem-master - compact Agentverse Hosted. No API keys. English only.
Test: genre=dubstep, stems=drums+bass+vocals+synths+fx, platform=spotify, current_lufs=-11
By Cyclone / DJ LOPZY."""
import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

class StemRequest(Model):
    genre: str = Field(default="dubstep")
    stems: str = Field(default="drums, bass, vocals, synths, fx")
    platform: str = Field(default="spotify")
    current_lufs: float = Field(default=-11.0, ge=-40, le=0)

class StemResponse(Model):
    stem_balance: list[str]
    bus_processing: list[str]
    loudness_target: str
    checklist: list[str]
    warnings: list[str]
    note: str

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()

PLATFORMS = {
    "spotify": ("-14 LUFS integrated (normalization target)", "-1.0 dBTP"),
    "youtube": ("-14 LUFS integrated", "-1.0 dBTP"),
    "apple": ("-16 LUFS integrated", "-1.0 dBTP"),
    "apple music": ("-16 LUFS integrated", "-1.0 dBTP"),
    "tidal": ("-14 LUFS integrated", "-1.0 dBTP"),
    "soundcloud": ("-14 to -10 LUFS integrated", "-1.0 dBTP"),
    "club": ("-8 to -6 LUFS integrated for DJ/club version", "-0.3 dBTP"),
    "dj": ("-8 to -6 LUFS integrated for DJ/club version", "-0.3 dBTP"),
    "podcast": ("-16 LUFS stereo / -19 LUFS mono", "-1.0 dBTP"),
}

def stem_master(req: StemRequest) -> StemResponse:
    stems = [s.strip().lower() for s in re.split(r"[,+|/]", req.stems) if s.strip()] or ["drums", "bass", "vocals", "synths", "fx"]
    target, ceiling = PLATFORMS.get(_norm(req.platform), ("-14 LUFS integrated", "-1.0 dBTP"))
    balance = []
    rules = {
        "drums": "Drums stem: peak -8 to -6 dBFS, glue comp 2:1 attack 30 ms release 150 ms, 1-2 dB reduction; keep kick/snare mono",
        "kick": "Kick stem: mono, no stereo widener; check phase with sub before any limiter",
        "bass": "Bass/sub stem: mono below 80-100 Hz, sidechain from kick 3-5 dB, peak -8 to -6 dBFS",
        "sub": "Sub stem: mono, sine-clean, -10 to -8 dBFS peak, no reverb",
        "vocals": "Vocal stem: peak -6 to -3 dBFS, de-ess 5-8 kHz, ride phrases +1.5 dB into choruses",
        "vocal": "Vocal stem: peak -6 to -3 dBFS, de-ess 5-8 kHz, ride phrases +1.5 dB into choruses",
        "synths": "Synth/music stem: cut 250-400 Hz 2 dB if muddy, width above 200 Hz only",
        "music": "Music stem: cut 250-400 Hz 2 dB if muddy, width above 200 Hz only",
        "fx": "FX stem: reverb/delay returns high-passed 250-300 Hz, tucked 3-6 dB under dry signal",
        "guitars": "Guitar stem: high-pass 80-100 Hz, pan doubles L/R, leave center for vocal/kick",
        "piano": "Piano stem: high-pass 60-80 Hz, gentle 300 Hz cut if it masks vocal",
    }
    for s in stems:
        balance.append(rules.get(s, f"{s.title()} stem: gain-stage peak near -10 dBFS, clean mud before adding loudness"))
    warnings = []
    if req.current_lufs > -8:
        warnings.append("Stems already very loud: lower stem gains 2-3 dB before bus limiting or transients will flatten")
    if req.current_lufs < -18:
        warnings.append("Stems quiet: raise balance first, then limiter input in 1 dB steps; do not normalize each stem")
    return StemResponse(stem_balance=balance,
        bus_processing=["Sum stems with master fader at 0, premaster peak near -6 dBFS before mastering chain",
                        "Bus comp 1.5:1-2:1, attack 30 ms, release 150-250 ms, 0.5-1.5 dB reduction",
                        "Stereo: mono below 80-100 Hz; widen only synths/FX above 200 Hz",
                        f"Limiter true-peak ON, ceiling {ceiling}; match {target} without pumping"],
        loudness_target=f"{target}, ceiling {ceiling} ({req.platform})",
        checklist=[f"Genre: {req.genre} | Stems: {', '.join(stems)}",
                   "All stems same start point, same sample rate, WAV 24-bit, normalize OFF",
                   "Null check: stems summed should match premaster balance; no missing FX tails",
                   "Keep instrumental, clean and acapella stem exports beside the master"],
        warnings=warnings or ["No loudness red flags from the number provided; verify with true-peak meter"],
        note="Stem mastering plan with exact values; it does not process or master your audio files.")

ALIASES = {"genre": "genero", "city": "ciudad", "minutes": "minutos",
           "context": "contexto", "energy": "energia",
           "surprise_artist": "artista_sorpresa",
           "surprise_track": "tema_sorpresa", "name": "nombre",
           "key": "clave", "duration_sec": "duracion_seg",
           "starting_energy": "energia_inicial", "peak_energy": "energia_pico"}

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

def desde_texto(texto: str) -> str:
    if texto.strip().startswith("{"):
        req = _json_req(texto, StemRequest)
    else:
        kv = _kv(texto)
        req = StemRequest(genre=kv.get("genre", "dubstep"),
                          stems=kv.get("stems", "drums, bass, vocals, synths, fx"),
                          platform=kv.get("platform", "spotify"),
                          current_lufs=float(kv.get("current_lufs", kv.get("lufs", -11))))
    r = stem_master(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return ("🎚️ Stem Master" + sec("Stem balance", r.stem_balance)
            + sec("Bus processing", r.bus_processing)
            + f"\nLoudness target: {r.loudness_target}"
            + sec("Checklist", r.checklist) + sec("Warnings", r.warnings) + f"\n\n{r.note}")

NAME="pofi-stem-master"; EXAMPLE="genre=dubstep, stems=drums+bass+vocals+synths+fx, platform=spotify, current_lufs=-11"; REQ=StemRequest; RESP=StemResponse; HANDLER=stem_master
agent=Agent(name=NAME,description="Stem mastering assistant for DJs, artists and producers: stem balance, bus processing, loudness target and checklist. Gives a plan, does not process audio. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['stems', 'stem mastering', 'mastering', 'lufs', 'loudness', 'dj', 'producer', 'pofi']})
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
