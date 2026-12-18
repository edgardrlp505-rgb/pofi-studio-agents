"""pofi-mix-doctor - compact Agentverse Hosted. No API keys. English only.
Test: genre=dubstep, problems=muddy low end kick and bass clash vocal buried, bpm=140
By Cyclone / DJ LOPZY."""
import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec
def _norm(s):
    s=unicodedata.normalize("NFKD",str(s).lower()); return "".join(c for c in s if not unicodedata.combining(c)).strip()
def kv(t): return {k.strip().lower():v.strip() for k,v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)",t)}

# ---------- Mix Doctor ----------
class MixRequest(Model):
    genre: str = Field(default="dubstep")
    problems: str = Field(default="muddy low end, kick and bass clash")
    bpm: float = Field(default=140, gt=40, lt=260)
    reference: str = Field(default="")


class MixResponse(Model):
    diagnosis: list[str]
    eq_steps: list[str]
    compression_steps: list[str]
    sidechain_steps: list[str]
    checklist: list[str]
    note: str

# ---------------------------------------------------------------- Mix Doctor
def mix_doctor(req: MixRequest) -> MixResponse:
    p = _norm(req.problems)
    diagnosis, eq, comp, side = [], [], [], []
    if any(w in p for w in ("mud", "muddy", "boxy", "low end", "bass")):
        diagnosis.append("Low-mid buildup is masking kick, bass and vocal clarity")
        eq += ["High-pass non-bass tracks at 80-120 Hz, 18 dB/oct",
               "Cut 250-400 Hz by 2-4 dB, Q 1.0, on pads/synths before boosting anything",
               "Keep sub below 80 Hz mono; check phase against the kick"]
    if any(w in p for w in ("kick", "bass", "clash", "pump")):
        diagnosis.append("Kick and bass compete for the same transient and sustain")
        side += [f"Sidechain bass from kick: threshold for 3-5 dB gain reduction, attack 0.1-1 ms, release {round(60000/req.bpm/4)} ms (16th-note at {req.bpm:g} BPM), lookahead on if available",
                 "Choose one owner below 60 Hz: kick OR sub, not both at full level",
                 "Shorten kick decay or bass note length before adding more compression"]
    if any(w in p for w in ("harsh", "bright", "sibil", "piercing")):
        diagnosis.append("Upper-mid harshness is likely stacking across synths/vocals")
        eq += ["Dynamic EQ cut 3-6 kHz, 2-3 dB, only when it spikes",
               "De-ess vocals 5-8 kHz before brightening the mix bus"]
    if any(w in p for w in ("vocal", "buried", "quiet")):
        diagnosis.append("Vocal lacks a clear pocket, not just volume")
        eq += ["Cut competing synths 2-4 kHz by 1.5-3 dB during vocal phrases",
               "Automate vocal +1 to +2 dB into choruses instead of one static level"]
        comp.append("Vocal bus: 3:1, attack 5-10 ms, release 80-120 ms, 3-5 dB reduction, then a fast limiter catching 1-2 dB peaks")
    if any(w in p for w in ("flat", "weak", "small", "thin")):
        diagnosis.append("Contrast is missing: everything is loud, so nothing feels big")
        comp += ["Parallel drum bus: 4:1, attack 10 ms, release 100 ms, blend 20-30% under dry drums",
                 "Leave 3-6 dB headroom before mastering; loudness comes last"]
    if not diagnosis:
        diagnosis.append(f"No single fault named for {req.genre}; start with gain staging and reference matching")
        eq += ["Gain-stage every track to peak near -12 dBFS before plugins",
               "Reference A/B at equal loudness every 15 minutes"]
    comp.append("Mix bus glue only: 2:1, attack 30 ms, release auto/200 ms, 1-2 dB reduction maximum")
    if not side:
        side.append("Sidechain pads/bass lightly from kick: 2-3 dB reduction, fast attack, release timed to groove")
    return MixResponse(
        diagnosis=diagnosis, eq_steps=eq, compression_steps=comp,
        sidechain_steps=side,
        checklist=["Mono check: kick, sub, snare and lead vocal stay centered",
                   "Low-volume check: vocal, kick and snare still read at conversation level",
                   "Reference check at matched loudness, not matched peak",
                   "Export a 24-bit WAV premaster peaking near -6 dBFS"],
        note="Audition-style assistant plan with exact starting values; it does not edit your audio file. Trust ears over numbers.")

def desde_texto(texto):
    texto=(texto or "").strip(); k=kv(texto)
    req=MixRequest(**json.loads(texto)) if texto.startswith("{") else MixRequest(genre=k.get("genre","dubstep"),problems=k.get("problems",k.get("problem",texto)),bpm=float(k.get("bpm",140)),reference=k.get("reference",""))
    r=mix_doctor(req); sec=lambda t,x:"\n"+t+":\n"+"\n".join("• "+i for i in x)
    return "Mix Doctor"+sec("Diagnosis",r.diagnosis)+sec("EQ steps",r.eq_steps)+sec("Compression",r.compression_steps)+sec("Sidechain",r.sidechain_steps)+sec("Checklist",r.checklist)+"\n\n"+r.note
NAME="pofi-mix-doctor"; EXAMPLE="genre=dubstep, problems=muddy low end kick and bass clash vocal buried, bpm=140"; REQ=MixRequest; RESP=MixResponse; HANDLER=mix_doctor
agent=Agent(name=NAME,description="Audition-style mix assistant for DJs and producers: diagnosis by genre/problem with exact EQ, compression and sidechain starting values. Gives a plan, does not edit audio. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":["mixing","eq","compression","sidechain","dj","producer","adobe audition alternative","pofi"]})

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
