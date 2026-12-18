"""pofi-mastering-coach - compact Agentverse Hosted. No API keys. English only.
Test: genre=dubstep, platform=spotify, current_lufs=-10, true_peak_db=-0.2
By Cyclone / DJ LOPZY."""
import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec
def _norm(s):
    s=unicodedata.normalize("NFKD",str(s).lower()); return "".join(c for c in s if not unicodedata.combining(c)).strip()
def kv(t): return {k.strip().lower():v.strip() for k,v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)",t)}

# ---------- Mastering Coach ----------
class MasterRequest(Model):
    genre: str = Field(default="dubstep")
    platform: str = Field(default="spotify")
    current_lufs: float = Field(default=-10.0, ge=-40, le=0)
    true_peak_db: float = Field(default=-0.2, ge=-12, le=3)


class MasterResponse(Model):
    target_lufs: str
    true_peak_ceiling: str
    chain: list[str]
    export_checklist: list[str]
    warnings: list[str]
    note: str

# ------------------------------------------------------------ Mastering Coach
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

def mastering_coach(req: MasterRequest) -> MasterResponse:
    target, ceiling = PLATFORMS.get(_norm(req.platform), ("-14 LUFS integrated", "-1.0 dBTP"))
    warnings = []
    if req.true_peak_db > -1.0:
        warnings.append(f"True peak {req.true_peak_db:g} dBTP is above the safe ceiling; set limiter ceiling to {ceiling} with true-peak detection on")
    if req.current_lufs > -8:
        warnings.append("Very loud master: streaming normalization will turn it down; check punch and low-end distortion after limiting")
    if req.current_lufs < -18:
        warnings.append("Quiet master: raise limiter input in 1 dB steps and re-check transients; do not just normalize peaks")
    chain = [
        "1. Corrective EQ: high-pass 20-25 Hz only if rumble exists; fix mix problems in the mix first",
        "2. Stereo control: mono below 80-100 Hz; check side channel for phasey bass",
        "3. Bus compression: 1.5:1 to 2:1, attack 30 ms, release 150-250 ms, 0.5-1.5 dB reduction",
        "4. Saturation/clipping (optional, electronic genres): clip 1-2 dB of drum peaks before limiter",
        "5. Limiter: true-peak on, ceiling " + ceiling + ", increase input until short-term loudness matches target without pumping",
        "6. Dither only when reducing bit depth for final 16-bit export; keep 24-bit WAV master undithered",
    ]
    return MasterResponse(target_lufs=target, true_peak_ceiling=ceiling, chain=chain,
        export_checklist=[f"Platform: {req.platform} | Genre: {req.genre}",
                          "Export WAV 24-bit/48 kHz (or session sample rate), no MP3 as master",
                          "Check intro/outro tails, fades 5-10 ms minimum to avoid clicks",
                          "Listen start-to-finish on phone speaker, earbuds and car/club system",
                          "Keep an instrumental and a clean version beside the master"],
        warnings=warnings or ["No loudness red flags from the numbers provided; still verify with a true-peak meter"],
        note="Mastering plan with exact targets; it does not master your audio file. Platform targets change, verify before release.")

def desde_texto(texto):
    texto=(texto or "").strip(); k=kv(texto)
    req=MasterRequest(**json.loads(texto)) if texto.startswith("{") else MasterRequest(genre=k.get("genre","dubstep"),platform=k.get("platform","spotify"),current_lufs=float(k.get("current_lufs",k.get("lufs",-10))),true_peak_db=float(k.get("true_peak_db",k.get("true_peak",-0.2))))
    r=mastering_coach(req)
    return f"Mastering Coach\nTarget: {r.target_lufs}\nTrue-peak ceiling: {r.true_peak_ceiling}\n\n"+"\n".join(r.chain)+"\n\nExport checklist:\n"+"\n".join("• "+x for x in r.export_checklist)+"\n\nWarnings:\n"+"\n".join("• "+x for x in r.warnings)+"\n\n"+r.note
NAME="pofi-mastering-coach"; EXAMPLE="genre=dubstep, platform=spotify, current_lufs=-10, true_peak_db=-0.2"; REQ=MasterRequest; RESP=MasterResponse; HANDLER=mastering_coach
agent=Agent(name=NAME,description="Mastering coach for DJs, artists and producers: LUFS and true-peak targets by platform, mastering chain and export checklist. Gives a plan, does not master audio. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":["mastering","lufs","true peak","spotify","loudness","dj","producer","pofi"]})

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
