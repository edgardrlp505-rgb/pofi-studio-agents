"""pofi-release-planner - compact Agentverse Hosted. No API keys. English only.
Test: artist=DJ LOPZY, title=Lemon Juice, genre=dubstep, days=30
By Cyclone / DJ LOPZY."""

import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()


class ReleaseRequest(Model):
    artist: str = Field(default="DJ LOPZY")
    title: str = Field(default="Lemon Juice")
    genre: str = Field(default="dubstep")
    days: int = Field(default=30, ge=7, le=60)
    platforms: str = Field(default="spotify, youtube, tiktok, soundcloud")
    goal: str = Field(default="streams, saves and DJ support")

class ReleaseResponse(Model):
    timeline: list[str]
    content_plan: list[str]
    pitch: str
    checklist: list[str]
    metrics: list[str]
    note: str

def release_planner(req: ReleaseRequest) -> ReleaseResponse:
    days = 14 if req.days <= 21 else 30
    if days == 14:
        timeline = ["Day -14: lock master, cover, credits, ISRC/distributor upload",
                    "Day -10: pitch playlists and DJ pools; send private preview to 10 DJs",
                    "Day -7: teaser 1 hook video + cover reveal; open pre-save",
                    "Day -4: behind-the-scenes production clip; lyric/hook challenge post",
                    "Day -2: countdown story, email/message list, schedule release posts",
                    "Day 0: release live post, pin links, reply to every comment in first 2 hours",
                    "Day +2: performance clip with strongest 15 seconds",
                    "Day +5: DJ support repost, remix/stem teaser, pitch follow-ups",
                    "Day +9: lyric visual or live session", "Day +14: metrics review and next-single decision"]
    else:
        timeline = ["Day -30: lock master, cover, credits, splits, distributor upload",
                    "Day -25: audience warm-up: studio clip, story poll, cover options",
                    "Day -21: playlist/DJ pool pitch; private preview to DJs and creators",
                    "Day -14: pre-save live, teaser 1 hook, press/blog one-sheet sent",
                    "Day -10: production breakdown video and lyric snippet",
                    "Day -7: creator seeding, dance/challenge prompt, countdown series",
                    "Day -3: listening-party announcement, email/message list",
                    "Day 0: release live post, pin links, live Q&A, reply fast for 2 hours",
                    "Day +3: strongest hook clip with captions and comment prompt",
                    "Day +7: DJ support compilation, remix/stem teaser",
                    "Day +14: acoustic/live/visualizer version", "Day +21: fan content repost and playlist follow-up",
                    "Day +30: metrics review, retarget savers, announce next release"]
    return ReleaseResponse(
        timeline=timeline,
        content_plan=["Hook first: 3 short videos using the same 7-15 second title moment",
                      "Proof: studio session, mix/master before-after, cover design process",
                      "Participation: duet/stitch prompt, lyric fill-in, DJ transition challenge",
                      f"Platforms: {req.platforms}; native captions and cover frame for every post"],
        pitch=(f"{req.artist} releases '{req.title}', a {req.genre} single built for {req.goal}. "
               "Private preview, clean/extended versions, cover and credits are ready; "
               "early DJ support and playlist consideration are welcome."),
        checklist=["Master, clean, instrumental and extended versions exported",
                   "Cover 3000x3000, credits/splits, ISRC, explicit flag and lyrics checked",
                   "Pre-save, smart link, artist profiles and pinned posts updated",
                   "Pitch sent before distributor deadline; follow-up dates in calendar"],
        metrics=["Saves per listener and playlist adds, not streams alone",
                 "Completion rate on hook videos and shares per 1,000 views",
                 "DJ plays/downloads, comments naming the title hook, follower conversion"],
        note=f"{days}-day release plan and pitch text only; it does not distribute the song or guarantee playlist placement.")

ALIASES = {"genre": "genero", "city": "ciudad", "minutes": "minutos", "context": "contexto", "energy": "energia"}
def _kv(texto: str) -> dict[str, str]:
    kv = {k.strip().lower(): v.strip() for k, v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)", texto)}
    for en, es in ALIASES.items():
        if en in kv and es not in kv: kv[es] = kv[en]
    return kv
def _json_req(texto: str, modelo): return modelo(**json.loads(texto))

def release_desde_texto(texto: str) -> str:
    # compact: logic included above
    # from .logic import release_planner
        # from .models import ReleaseRequest
    if texto.strip().startswith("{"):
        req = _json_req(texto, ReleaseRequest)
    else:
        kv = _kv(texto)
        req = ReleaseRequest(artist=kv.get("artist", "DJ LOPZY"), title=kv.get("title", "Lemon Juice"),
                             genre=kv.get("genre", "dubstep"), days=int(kv.get("days", 30)),
                             platforms=kv.get("platforms", "spotify, youtube, tiktok, soundcloud"),
                             goal=kv.get("goal", "streams, saves and DJ support"))
    r = release_planner(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return ("📅 Release Planner" + sec("Timeline", r.timeline) + sec("Content plan", r.content_plan)
            + f"\n\nPitch:\n{r.pitch}" + sec("Checklist", r.checklist)
            + sec("Metrics", r.metrics) + f"\n\n{r.note}")

desde_texto=release_desde_texto
NAME="pofi-release-planner"; EXAMPLE="artist=DJ LOPZY, title=Lemon Juice, genre=dubstep, days=30"; REQ=ReleaseRequest; RESP=ReleaseResponse; HANDLER=release_planner
agent=Agent(name=NAME,description="Release planner for artists, DJs and producers: 14 or 30 day timeline, content plan, pitch, checklist and metrics. Plan only, does not distribute. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['release plan','music marketing','playlist pitch','artist','dj','producer','pofi']})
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
