"""pofi-cover-director - compact Agentverse Hosted. No API keys. English only.
Test: artist=DJ LOPZY, title=Lemon Juice, genre=dubstep, vibe=acid
By Cyclone / DJ LOPZY."""

import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()


class CoverRequest(Model):
    artist: str = Field(default="DJ LOPZY")
    title: str = Field(default="Lemon Juice")
    genre: str = Field(default="dubstep")
    vibe: str = Field(default="acid")
    audience: str = Field(default="rave and streaming listeners")
    colors: str = Field(default="black, ultraviolet, cyan")

class CoverResponse(Model):
    concept: str
    image_prompt: str
    typography: list[str]
    color_palette: list[str]
    formats: list[str]
    checklist: list[str]
    note: str

def cover_director(req: CoverRequest) -> CoverResponse:
    vibe = _norm(req.vibe)
    genre = _norm(req.genre)
    if "acid" in vibe or "dubstep" in genre:
        scene = "a giant glowing lemon sliced open like a speaker cone, ultraviolet light leaking from the bass waves"
        palette = ["Void black #0A0A0F", "Ultraviolet #7C4DFF", "Acid cyan #00D2FF", "Lemon highlight #E8FF47"]
        typeface = "condensed extra-bold sans, tight tracking, slight italic for motion"
    elif "dark" in vibe or "techno" in genre:
        scene = "a lone chrome monolith in fog, one red signal light, brutal warehouse geometry"
        palette = ["Charcoal #111116", "Signal red #FF2A2A", "Concrete gray #8A8A92", "Bone white #F2EFE6"]
        typeface = "industrial grotesk, all caps, wide letter spacing"
    elif "melodic" in vibe or "pop" in genre:
        scene = "the artist silhouette inside a sunrise gradient, soft glass shapes and floating particles"
        palette = ["Deep violet #2B1055", "Coral #FF7A59", "Sky cyan #59D7FF", "Warm white #FFF6E9"]
        typeface = "clean geometric sans, sentence case title, generous breathing room"
    else:
        scene = f"one bold symbolic object that visualizes {req.title}, dramatic rim light, uncluttered background"
        palette = [c.strip() for c in req.colors.split(",") if c.strip()] or ["black", "violet", "cyan"]
        typeface = "bold display sans, readable at thumbnail size"
    return CoverResponse(
        concept=f"{req.artist} — {req.title}: {scene}. One hero object, no collage, instant read for {req.audience}.",
        image_prompt=(f"Album cover art direction, square 1:1, {scene}, {req.genre} energy, {req.vibe} mood, "
                      f"palette {', '.join(palette)}, cinematic contrast, ultra clean composition, "
                      "no text, no letters, no watermark, leave negative space at top for artist name and bottom for title"),
        typography=[f"Artist: {typeface}; top third, largest text after the hero object",
                    "Title: same family, 55-65% of artist size, bottom third",
                    "Thumbnail test: artist + title readable at 80x80 px; if not, remove words or enlarge",
                    "Keep 8% safe margin on every edge; no URLs or social handles for streaming stores"],
        color_palette=palette,
        formats=["Streaming cover: 3000x3000 px, JPG or PNG, sRGB",
                 "Social vertical: 1080x1920 px story/reel cover, hero object centered above title",
                 "Social square/post: 1080x1080 px and 1080x1350 px crops",
                 "Video thumbnail: 1280x720 px, title max 4 words, face/object on one side"],
        checklist=["Export text and no-text versions", "Check grayscale contrast and small-size readability",
                   "Confirm image rights/license and font license before commercial release",
                   "Archive layered source file plus final exports with version names"],
        note="Art direction, image prompt, typography and format plan only; it does not generate the image or clear rights.")

ALIASES = {"genre": "genero", "city": "ciudad", "minutes": "minutos", "context": "contexto", "energy": "energia"}
def _kv(texto: str) -> dict[str, str]:
    kv = {k.strip().lower(): v.strip() for k, v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)", texto)}
    for en, es in ALIASES.items():
        if en in kv and es not in kv: kv[es] = kv[en]
    return kv
def _json_req(texto: str, modelo): return modelo(**json.loads(texto))

def cover_desde_texto(texto: str) -> str:
    # compact: logic included above
    # from .logic import cover_director
        # from .models import CoverRequest
    if texto.strip().startswith("{"):
        req = _json_req(texto, CoverRequest)
    else:
        kv = _kv(texto)
        req = CoverRequest(artist=kv.get("artist", "DJ LOPZY"), title=kv.get("title", "Lemon Juice"),
                           genre=kv.get("genre", "dubstep"), vibe=kv.get("vibe", "acid"),
                           audience=kv.get("audience", "rave and streaming listeners"),
                           colors=kv.get("colors", "black, ultraviolet, cyan"))
    r = cover_director(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return (f"🎨 Cover Director\nConcept: {r.concept}\n\nImage prompt:\n{r.image_prompt}"
            + sec("Typography", r.typography) + sec("Color palette", r.color_palette)
            + sec("Formats", r.formats) + sec("Checklist", r.checklist) + f"\n\n{r.note}")

desde_texto=cover_desde_texto
NAME="pofi-cover-director"; EXAMPLE="artist=DJ LOPZY, title=Lemon Juice, genre=dubstep, vibe=acid"; REQ=CoverRequest; RESP=CoverResponse; HANDLER=cover_director
agent=Agent(name=NAME,description="Cover art director for DJs, singers and producers: concept, image prompt, typography, palette, formats and checklist. Direction only, does not generate images. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['cover art','album cover','art direction','typography','dj','artist','pofi']})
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
