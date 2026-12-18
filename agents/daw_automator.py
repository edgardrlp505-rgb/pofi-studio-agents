"""pofi-daw-automator - compact Agentverse Hosted. No API keys. English only.
Test: daw=ableton, goal=vocal recording template with sidechain and export stems, genre=dubstep
By Cyclone / DJ LOPZY."""
import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

class DawRequest(Model):
    daw: str = Field(default="ableton", description="fl studio, ableton or logic pro")
    goal: str = Field(default="vocal recording template with sidechain and export stems")
    genre: str = Field(default="dubstep")
    level: str = Field(default="intermediate")

class DawResponse(Model):
    daw: str
    template: list[str]
    routing_steps: list[str]
    macros_shortcuts: list[str]
    automation_steps: list[str]
    checklist: list[str]
    note: str

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()

DAW_PLANS = {
    "fl": ("FL Studio",
        ["Template channels: KICK, SNARE/CLAP, HATS, BASS/SUB, SYNTHS, VOCALS, FX, MASTER; color-code drums red, bass purple, vocals cyan",
         "Mixer inserts: 1 Drums bus, 2 Bass bus, 3 Music bus, 4 Vocal bus, 5 FX returns, Master last with limiter only at export stage",
         "Save as template: File > Save as template after setting tempo, time signature and sample rate 48 kHz"],
        ["Route kick to its own mixer track, then sidechain bass track to kick: Fruity Limiter > Sidechain input = kick, threshold for 3-5 dB reduction, attack 1 ms, release 80-150 ms",
         "Route vocals to Vocal bus; sends: reverb 15-25%, delay 10-20%, parallel compression 20% blend",
         "Playlist markers: Intro, Build, Drop, Break, Drop 2, Outro; name patterns by section, not Pattern 1/2/3"],
        ["Ctrl+B duplicate pattern/clip, Ctrl+L link channel to mixer track, Alt+click solo, F9 mixer, F5 playlist, Ctrl+Shift+H humanize",
         "Macro: Patcher preset 'POFI Vocal' = EQ > de-esser > comp > saturation; Patcher 'POFI Sidechain' mapped to one knob 0-100%"],
        ["Automate filter cutoff and vocal delay throws with automation clips; name them AUTO_cutoff, AUTO_delay_throw",
         "Use Edison/NewTone only on copies; keep dry vocal clips muted on a BACKUP track"]),
    "ableton": ("Ableton Live",
        ["Template tracks/groups: DRUMS, BASS, MUSIC, VOCALS, FX returns A Reverb / B Delay, MASTER; save as default Live Set template",
         "Session defaults: 48 kHz, buffer 128 samples recording / 512 mixing, warp long samples to Complex Pro",
         "Racks: 'POFI Vocal Rack', 'POFI Drum Bus', 'POFI Sidechain' with macros mapped before saving template"],
        ["Sidechain: Compressor on bass, Sidechain ON, Audio From = Kick (Post FX), ratio 4:1, attack 0.1-1 ms, release 80-150 ms, 3-5 dB reduction",
         "Returns: A Reverb high-passed 250 Hz, B Delay dotted 1/8 high-passed 300 Hz; sends from vocal/music only",
         "Freeze/flatten heavy synth tracks before mixing; keep MIDI originals disabled in a BACKUP group"],
        ["Cmd/Ctrl+D duplicate, Cmd/Ctrl+E split, Cmd/Ctrl+L loop selection, Tab Session/Arrangement, 0 deactivate clip, A automation mode",
         "Macro map: Rack Macro 1 = sidechain amount, 2 = vocal air, 3 = delay throw, 4 = master drive; name macros, never leave Macro 1"],
        ["Draw automation in Arrangement for filter, send throws and vocal rides; use clip envelopes for per-clip repeats",
         "Export stems: File > Export Audio/Video > Rendered Track = All Individual Tracks, WAV 24-bit, normalize OFF"]),
    "logic": ("Logic Pro",
        ["Template tracks/stacks: DRUMS, BASS, MUSIC, VOCALS, FX auxes; save Project Template with screenset 1 Arrange, 2 Mixer, 3 Piano Roll",
         "Project settings: 48 kHz, 24-bit recording, low-latency mode for tracking, buffer 128 recording / 512 mixing",
         "Channel strip settings: 'POFI Vocal', 'POFI Drum Bus', 'POFI Master' saved in template"],
        ["Sidechain: Compressor on bass, Side Chain input = Kick bus, ratio 4:1, attack 1 ms, release 80-150 ms, 3-5 dB reduction",
         "Aux sends: Bus 10 Reverb, Bus 11 Delay, Bus 12 Parallel Comp; pre-fader only for delay throws",
         "Track stacks for drums/vocals; bounce in place heavy software instruments, keep MIDI muted backup"],
        ["Cmd+D duplicate, Cmd+T split at playhead, L loop, A automation, X mixer, E editor, Cmd+B bounce",
         "Smart Controls map: knob 1 sidechain, 2 vocal presence, 3 reverb send, 4 delay throw; save as patch"],
        ["Track automation for vocal rides and filter moves; region automation for clip-level repeats",
         "Export stems: File > Export > All Tracks as Audio Files, WAV 24-bit, normalize OFF, include volume/pan only if intended"]),
}

def daw_automator(req: DawRequest) -> DawResponse:
    key = _norm(req.daw)
    plan_key = "fl" if "fl" in key or "fruity" in key else "logic" if "logic" in key else "ableton"
    name, template, routing, macros, automation = DAW_PLANS[plan_key]
    goal = _norm(req.goal)
    extra = []
    if "vocal" in goal or "record" in goal:
        extra.append("Vocal session: record dry takes on separate lanes, comp first, then tune timing before pitch; keep one clean backup take muted")
    if "stem" in goal or "export" in goal:
        extra.append("Stem export: render drums, bass, music, vocals, FX and full mix; normalize OFF, same start point for every stem")
    if "sidechain" in goal:
        extra.append("Sidechain check: solo kick+bass, aim 3-5 dB pumping on bass only; if whole mix pumps, move sidechain off the master")
    return DawResponse(daw=name, template=template + [f"Goal: {req.goal} | Genre: {req.genre} | Level: {req.level}"],
        routing_steps=routing, macros_shortcuts=macros,
        automation_steps=automation + extra,
        checklist=["Save template before recording; version projects Song_v01, Song_v02, never overwrite the only copy",
                   "Name tracks, buses, automation and exports by function, not by plugin",
                   "Backup project + stems in two places before mastering"],
        note="Exact DAW workflow plan; it does not control FL Studio, Ableton or Logic Pro for you.")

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
        req = _json_req(texto, DawRequest)
    else:
        kv = _kv(texto)
        req = DawRequest(daw=kv.get("daw", texto), goal=kv.get("goal", "vocal recording template with sidechain and export stems"),
                         genre=kv.get("genre", "dubstep"), level=kv.get("level", "intermediate"))
    r = daw_automator(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return (f"🎛️ DAW Automator — {r.daw}" + sec("Template", r.template)
            + sec("Routing", r.routing_steps) + sec("Macros & shortcuts", r.macros_shortcuts)
            + sec("Automation", r.automation_steps) + sec("Checklist", r.checklist) + f"\n\n{r.note}")

NAME="pofi-daw-automator"; EXAMPLE="daw=ableton, goal=vocal recording template with sidechain and export stems, genre=dubstep"; REQ=DawRequest; RESP=DawResponse; HANDLER=daw_automator
agent=Agent(name=NAME,description="DAW automation assistant for FL Studio, Ableton Live and Logic Pro: templates, routing, sidechain, macros, shortcuts and automation steps. Gives an exact plan, does not control your DAW. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['daw', 'fl studio', 'ableton', 'logic pro', 'automation', 'template', 'sidechain', 'producer', 'pofi']})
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
