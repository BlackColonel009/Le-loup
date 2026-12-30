"""Public card catalogue and a small administrator-only publishing API."""

import base64
import binascii
import io
import re
import uuid
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError
from pydantic import BaseModel, Field

from .community import Store, administrator, store

router = APIRouter(tags=["website gallery"])
DB = Annotated[Store, Depends(store)]
Admin = Annotated[dict, Depends(administrator)]


def initialize(db):
    with db.db() as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS site_cards (
            id TEXT PRIMARY KEY,title TEXT NOT NULL,role_name TEXT NOT NULL,
            edition TEXT NOT NULL,description TEXT NOT NULL,image TEXT NOT NULL,
            published INTEGER NOT NULL DEFAULT 1,position INTEGER NOT NULL DEFAULT 0)""")
        if not connection.execute(
            "SELECT value FROM settings WHERE key='site_horror_gallery_seeded'"
        ).fetchone():
            for position, (key, title, description) in enumerate([
                ('werewolf', 'Le Loup-Garou', 'La meute prend un visage terrifiant dans l’édition Horreur.'),
                ('seer', 'La Voyante', 'Un regard inquiétant sur les secrets du village.'),
                ('witch', 'La Sorcière', 'Potions et sombres présages dans l’édition Horreur.'),
            ]):
                # Keep existing administrator-published cards and their visibility.
                if not connection.execute(
                    "SELECT 1 FROM site_cards WHERE edition='horror' AND role_name=?",
                    (title,),
                ).fetchone():
                    connection.execute(
                        "INSERT INTO site_cards VALUES(?,?,?,?,?,?,1,?)",
                        (uuid.uuid4().hex, title, title, 'horror', description,
                         f'asset:{key}-horror.png', position),
                    )
            connection.execute("INSERT INTO settings VALUES('site_horror_gallery_seeded','1')")
        if connection.execute(
            "SELECT value FROM settings WHERE key='site_gallery_seeded'"
        ).fetchone():
            return
        for edition in ("classic", "intense"):
            for position, (key, title, description) in enumerate(
                [
                    (
                        "werewolf",
                        "Le Loup-Garou",
                        "La nuit, il rejoint la meute pour choisir une victime.",
                    ),
                    (
                        "seer",
                        "La Voyante",
                        "Chaque nuit, elle découvre une information secrète sur un joueur.",
                    ),
                    (
                        "witch",
                        "La Sorcière",
                        "Une potion pour sauver, une potion pour éliminer. Chaque potion ne sert qu’une fois.",
                    ),
                ]
            ):
                filename = (
                    f"{key}.jpg" if edition == "classic" else f"{key}-intense.jpg"
                )
                connection.execute(
                    "INSERT INTO site_cards VALUES(?,?,?,?,?,?,1,?)",
                    (
                        uuid.uuid4().hex,
                        title,
                        title,
                        edition,
                        description,
                        "asset:" + filename,
                        position,
                    ),
                )
        connection.execute("INSERT INTO settings VALUES('site_gallery_seeded','1')")


def serialize(row):
    item = dict(row)
    item.pop("slot", None)
    image = item.pop("image")
    item["image_url"] = (
        "/site-assets/" + image[6:]
        if image.startswith("asset:")
        else "/gallery/images/" + image
    )
    item["published"] = bool(item["published"])
    return item


@router.get("/gallery/cards")
def public_cards(*, db: DB):
    with db.db() as connection:
        rows = connection.execute(
            """SELECT * FROM (SELECT *, row_number() OVER (
                PARTITION BY edition ORDER BY position,title,id) AS slot
                FROM site_cards WHERE published=1)
                WHERE edition='classic' OR slot<=3 ORDER BY position,title,id"""
        ).fetchall()
    return {"cards": [serialize(row) for row in rows]}


def upload_directory(db):
    return Path(db.path).resolve().parent / "site-uploads"


@router.get("/gallery/images/{filename}")
def image(*, filename: str, db: DB):
    if not re.fullmatch(r"[a-f0-9]{32}\.(png|jpg|webp)", filename):
        raise HTTPException(404, "Image introuvable.")
    published = any(c["image_url"] == "/gallery/images/" + filename
                    for c in public_cards(db=db)["cards"])
    path = upload_directory(db) / filename
    if not published or not path.is_file():
        raise HTTPException(404, "Image introuvable.")
    return signed_preview(path)


@lru_cache(maxsize=36)
def _preview(path, modified):
    with Image.open(path) as original:
        fmt = original.format
        original.thumbnail((960, 1440), Image.Resampling.LANCZOS)
        art = original.convert("RGBA")
    w, h = art.size
    overlay = Image.new("RGBA", art.size)
    pen = ImageDraw.Draw(overlay)
    font = ImageFont.load_default(size=max(1, round(w * .039)))
    pen.text((w // 2, round(h * .54)), "Mordeviel ~ Legendary",
             font=font, anchor="mm", fill=(255, 238, 197, 147),
             stroke_width=max(1, w // 600), stroke_fill=(22, 13, 6, 88))
    result = Image.alpha_composite(art, overlay)
    output = io.BytesIO()
    if fmt == "JPEG":
        result = result.convert("RGB")
    result.save(output, format=fmt, quality=93)
    return output.getvalue(), Image.MIME[fmt]


def signed_preview(path):
    data, mime = _preview(path, path.stat().st_mtime_ns)
    return Response(data, media_type=mime, headers={
        "X-Content-Type-Options": "nosniff", "Cache-Control": "no-cache",
    })


def check_slot(connection, data, card_id):
    if not data.published or data.edition == "classic":
        return
    if not connection.in_transaction:
        connection.execute("BEGIN IMMEDIATE")
    count = connection.execute(
        "SELECT count(*) FROM site_cards WHERE edition=? AND published=1 AND id<>?",
        (data.edition, card_id),
    ).fetchone()[0]
    if count >= 3:
        raise HTTPException(409, "Trois aperçus déjà publiés pour cette édition. Masque une carte ou conserve le brouillon.")


class Card(BaseModel):
    title: str = Field(min_length=1, max_length=100, pattern=r"\S")
    role_name: str = Field(min_length=1, max_length=100, pattern=r"\S")
    edition: Literal["classic", "intense", "horror"]
    description: str = Field(min_length=1, max_length=1500, pattern=r"\S")
    published: bool = True
    position: int = Field(default=0, ge=0, le=10000)
    image_base64: str | None = Field(default=None, max_length=5_600_000)


def save_image(db, value):
    try:
        raw = base64.b64decode(value, validate=True)
        if len(raw) > 4 * 1024 * 1024:
            raise ValueError
        with Image.open(io.BytesIO(raw)) as original:
            if original.format not in {"PNG", "JPEG", "WEBP"}:
                raise ValueError
            if (
                max(original.size) > 4096
                or original.width * original.height > 16_000_000
            ):
                raise ValueError
            original.load()
            # Re-encode pixels only, discarding EXIF, scripts and other metadata.
            pixels = original.convert("RGBA" if "A" in original.getbands() else "RGB")
            output = io.BytesIO()
            pixels.save(output, format="WEBP", quality=90, method=4)
    except (
        ValueError,
        binascii.Error,
        OSError,
        UnidentifiedImageError,
        Image.DecompressionBombError,
    ):
        raise HTTPException(
            422,
            "Image PNG, JPEG ou WebP requise : 4 Mo et 4096 pixels de côté maximum.",
        ) from None
    directory = upload_directory(db)
    directory.mkdir(parents=True, exist_ok=True)
    filename = uuid.uuid4().hex + ".webp"
    (directory / filename).write_bytes(output.getvalue())
    return filename


@router.get("/community/admin/site/cards")
def all_cards(*, admin: Admin, db: DB):
    with db.db() as connection:
        rows = connection.execute(
            "SELECT * FROM site_cards ORDER BY edition,position,title"
        ).fetchall()
    return {"cards": [serialize(row) for row in rows]}


@router.post("/community/admin/site/cards", status_code=201)
def create(*, data: Card, admin: Admin, db: DB):
    db.limit(("site_upload", admin["id"]), 30, 300)
    if not data.image_base64:
        raise HTTPException(422, "Ajoute une image à la carte.")
    filename = save_image(db, data.image_base64)
    card_id = uuid.uuid4().hex
    try:
        with db.db() as connection:
            check_slot(connection, data, card_id)
            connection.execute(
                "INSERT INTO site_cards VALUES(?,?,?,?,?,?,?,?)",
                (
                    card_id,
                    data.title.strip(),
                    data.role_name.strip(),
                    data.edition,
                    data.description.strip(),
                    filename,
                    int(data.published),
                    data.position,
                ),
            )
    except Exception:
        (upload_directory(db) / filename).unlink(missing_ok=True)
        raise
    return {"id": card_id}


@router.put("/community/admin/site/cards/{card_id}")
def update(*, card_id: str, data: Card, admin: Admin, db: DB):
    db.limit(("site_upload", admin["id"]), 30, 300)
    with db.db() as connection:
        row = connection.execute(
            "SELECT image FROM site_cards WHERE id=?", (card_id,)
        ).fetchone()
        if not row:
            raise HTTPException(404, "Carte introuvable.")
        check_slot(connection, data, card_id)
        filename = (
            save_image(db, data.image_base64) if data.image_base64 else row["image"]
        )
        try:
            connection.execute(
                "UPDATE site_cards SET title=?,role_name=?,edition=?,description=?,image=?,published=?,position=? WHERE id=?",
                (
                    data.title.strip(),
                    data.role_name.strip(),
                    data.edition,
                    data.description.strip(),
                    filename,
                    int(data.published),
                    data.position,
                    card_id,
                ),
            )
        except Exception:
            if filename != row["image"]:
                (upload_directory(db) / filename).unlink(missing_ok=True)
            raise
    if filename != row["image"] and not row["image"].startswith("asset:"):
        (upload_directory(db) / row["image"]).unlink(missing_ok=True)
    return {"ok": True}


@router.delete("/community/admin/site/cards/{card_id}")
def delete(*, card_id: str, admin: Admin, db: DB):
    with db.db() as connection:
        row = connection.execute(
            "SELECT image FROM site_cards WHERE id=?", (card_id,)
        ).fetchone()
        if not row:
            raise HTTPException(404, "Carte introuvable.")
        connection.execute("DELETE FROM site_cards WHERE id=?", (card_id,))
    if not row["image"].startswith("asset:"):
        (upload_directory(db) / row["image"]).unlink(missing_ok=True)
    return {"ok": True}
