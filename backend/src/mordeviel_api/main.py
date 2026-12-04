"""HTTP/WebSocket gateway for the authoritative Dart game engine."""

import asyncio
import contextlib
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI

from . import (
    challenges,
    coins,
    collection,
    community_mail,
    presence,
    private_chat,
    social,
    social_scheduler,
)
from .account_deletion import router as deletion_router
from .administration import router as admin_router
from .announcement_mail import router as announcement_mail_router
from .avatars import router as avatar_router
from .community import Store
from .community import router as community_router
from .content_packs import initialize as initialize_content
from .content_packs import router as content_router
from .gallery import initialize as initialize_gallery
from .gallery import router as gallery_router
from .meregrand_rooms import router as meregrand_router
from .online import Rooms, router
from .profile import router as profile_router
from .shop import router as shop_router
from .voice import VoiceHub
from .voice import router as voice_router
from .website import install as install_website


@asynccontextmanager
async def lifespan(app):
    load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)
    initialize_content()
    app.state.rooms = Rooms()
    app.state.voice = VoiceHub()
    app.state.rooms.voice = app.state.voice
    voice_task = asyncio.create_task(app.state.voice.run(app.state.rooms))
    app.state.community = Store(
        os.getenv(
            "MORDEVIEL_COMMUNITY_DB",
            str(Path(__file__).resolve().parents[2] / "data/community.sqlite3"),
        )
    )
    initialize_gallery(app.state.community)
    social.initialize(app.state.community)
    presence.initialize(app.state.community)
    private_chat.initialize(app.state.community)
    collection.initialize(app.state.community)
    challenges.initialize(app.state.community)
    coins.initialize(app.state.community)
    app.state.rooms.db = app.state.community
    from . import daily_rooms
    daily_rooms.initialize(app.state.community)
    daily_mdj = daily_rooms.DailyRooms(app.state.rooms)
    app.state.rooms.daily = daily_mdj
    daily_task = asyncio.create_task(daily_mdj.run())
    social_task = asyncio.create_task(social_scheduler.run(app.state.community, app.state.rooms))
    community_mail.initialize(app.state.community)
    mailer = asyncio.create_task(community_mail.run(app.state.community))
    reaper = asyncio.create_task(app.state.rooms.reap())
    try:
        yield
    finally:
        daily_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await daily_task
        voice_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await voice_task
        social_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await social_task
        mailer.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await mailer
        reaper.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await reaper
        await app.state.rooms.close()
        await app.state.voice.close()


app = FastAPI(title="Mordeviel API", version="0.2.0", lifespan=lifespan)
app.include_router(router)
app.include_router(meregrand_router)
app.include_router(voice_router)
app.include_router(community_router)
app.include_router(community_mail.router)
app.include_router(announcement_mail_router)
app.include_router(presence.router)
app.include_router(content_router)
app.include_router(social.router)
app.include_router(private_chat.router)
app.include_router(collection.router)
app.include_router(challenges.router)
app.include_router(coins.router)
app.include_router(social_scheduler.router)
app.include_router(shop_router)
app.include_router(admin_router)
app.include_router(profile_router)
app.include_router(avatar_router)
app.include_router(deletion_router)
app.include_router(gallery_router)
install_website(app)


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "mordeviel-api", "protocol": "1"}
