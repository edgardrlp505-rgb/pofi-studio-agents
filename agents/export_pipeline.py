"""pofi-export-pipeline - compact Agentverse Hosted. No API keys. English only.
Test: artist=DJ LOPZY, title=Lemon Juice, version=v1, genre=dubstep
By Cyclone / DJ LOPZY."""
import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

class ExportRequest(Model):
    artist: str = Field(default="DJ LOPZY")
    title: str = Field(default="Lemon Juice")
    version: str = Field(default="v1")
    platforms: str = Field(default="spotify, youtube, soundcloud, dj pool")
    genre: str = Field(default="dubstep")

class ExportResponse(Model):
    file_names: list[str]
    formats: list[str]
    metadata: list[str]
    release_checklist: list[str]
    folder_structure: list[str]
    note: str

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()

def export_pipeline(req: ExportRequest) -> ExportResponse:
    slug = lambda s: re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    base = f"{slug(req.artist)}_-_{slug(req.title)}"
    platforms = [p.strip().lower() for p in req.platforms.split(",") if p.strip()]
    names = [f"{base}_{req.version}_MASTER_24bit_48k.wav",
             f"{base}_{req.version}_INSTRUMENTAL_24bit_48k.wav",
             f"{base}_{req.version}_CLEAN_24bit_48k.wav",
             f"{base}_{req.version}_ACAPELLA_24bit_48k.wav",
             f"{base}_{req.version}_DJ_EXTENDED_24bit_48k.wav",
             f"{base}_{req.version}_PREVIEW_320kbps.mp3"]
    formats = ["Master: WAV 24-bit/48 kHz, true-peak -1.0 dBTP streaming / -0.3 dBTP DJ version",
               "Preview/social: MP3 320 kbps or AAC 256 kbps, never as the only master",
               "Video/social audio: WAV 48 kHz for editors; loudness -14 LUFS YouTube/TikTok-safe",
               "Stems: WAV 24-bit, same start, normalize OFF, folder STEMS_v01"]
    if any("spotify" in p or "apple" in p or "tidal" in p for p in platforms):
        formats.append("Streaming delivery: WAV 24-bit via distributor, -14 LUFS Spotify/Tidal, -16 LUFS Apple Music target")
    if any("dj" in p or "pool" in p or "beatport" in p for p in platforms):
        formats.append("DJ pool/club: extended intro/outro 16-32 bars, WAV or AIFF, key/BPM in filename metadata")
    return ExportResponse(file_names=names, formats=formats,
        metadata=[f"Artist: {req.artist} | Title: {req.title} | Version: {req.version} | Genre: {req.genre}",
                  "Embed: title, artist, album/single, year, genre, ISRC if assigned, explicit flag if needed",
                  "Cover art: 3000x3000 JPG/PNG, sRGB, no URLs/social handles for streaming stores",
                  "Credits file: writers, producers, featured artists, splits, sample clearances"],
        release_checklist=["Listen full exports start-to-finish; check tails, clicks, silence at head/tail",
                           "Upload private/unlisted preview first; verify loudness after platform processing",
                           "Pitch playlists 7+ days before release when distributor allows",
                           "Archive project, stems, masters and artwork in two places with version folder"],
        folder_structure=[f"{base}/01_PROJECT", f"{base}/02_STEMS", f"{base}/03_MASTERS",
                          f"{base}/04_ARTWORK", f"{base}/05_PROMO", f"{base}/06_CREDITS_METADATA"],
        note="Export and release plan with exact names/formats; it does not export from your DAW or upload for you.")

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
        req = _json_req(texto, ExportRequest)
    else:
        kv = _kv(texto)
        req = ExportRequest(artist=kv.get("artist", "DJ LOPZY"), title=kv.get("title", "Lemon Juice"),
                            version=kv.get("version", "v1"),
                            platforms=kv.get("platforms", "spotify, youtube, soundcloud, dj pool"),
                            genre=kv.get("genre", "dubstep"))
    r = export_pipeline(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return ("🚀 Export Pipeline" + sec("File names", r.file_names) + sec("Formats", r.formats)
            + sec("Metadata", r.metadata) + sec("Folders", r.folder_structure)
            + sec("Release checklist", r.release_checklist) + f"\n\n{r.note}")

NAME="pofi-export-pipeline"; EXAMPLE="artist=DJ LOPZY, title=Lemon Juice, version=v1, genre=dubstep"; REQ=ExportRequest; RESP=ExportResponse; HANDLER=export_pipeline
agent=Agent(name=NAME,description="Export and release pipeline assistant: file naming, versions, formats, metadata, folders and release checklist for streaming and DJ pools. Gives a plan, does not export or upload. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['export', 'release', 'metadata', 'spotify', 'dj pool', 'wav', 'versioning', 'producer', 'pofi']})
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
