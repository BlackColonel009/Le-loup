"""Buildless public website, shipped with the API package."""

import hashlib
import os
import re
import json
from xml.etree import ElementTree as ET
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator

from .administration import audit
from .grimoire import ROLES, render_book, previews
from . import chronicles
from .news import news_paths, render_news
from .gallery import upload_directory, public_cards, signed_preview
from starlette.concurrency import run_in_threadpool
from .community import Store, administrator, store
from .email_security import support_email

WEB = Path(__file__).with_name("web")
router = APIRouter(include_in_schema=False)
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
}


PUBLIC_ORIGIN = "https://mordeviel.newtechnologiestg.com"
PUBLIC_PAGES = ("/", "/soiree-de-mere-grand", "/support", "/confidentialite", "/suppression-compte")
PUBLIC_PAGES += ("/en", "/regles", "/roles", "/actualites", *(f"/roles/{slug}" for slug in ROLES))


PUBLIC_PAGES += ("/en/roles", *(f"/en/roles/{slug}" for slug in ROLES))


PUBLIC_PAGES += ('/en/rules', '/en/grandmothers-night', '/en/support', '/en/privacy', '/en/delete-account', '/en/news')


@router.get("/chroniques")
@router.get("/chroniques/{slug}")
def french_chronicles(db: Annotated[Store, Depends(store)], slug: str | None = None):
    return chronicles.render(db, PUBLIC_ORIGIN, HEADERS, 0, slug)


@router.get("/en/chronicles")
@router.get("/en/chronicles/{slug}")
def english_chronicles(db: Annotated[Store, Depends(store)], slug: str | None = None):
    return chronicles.render(db, PUBLIC_ORIGIN, HEADERS, 1, slug)


@router.get("/en/rules")
def en_rules():
    return FileResponse(WEB / "regles-en.html", headers=HEADERS)


@router.get("/en/grandmothers-night")
def en_grandmothers_night():
    return FileResponse(WEB / "mere-grand-en.html", headers=HEADERS)


@router.get("/en/support")
def en_support():
    return FileResponse(WEB / "support-en.html", headers=HEADERS)


@router.get("/en/privacy")
def en_privacy():
    return FileResponse(WEB / "confidentialite-en.html", headers=HEADERS)


@router.get("/en/delete-account")
def en_delete_account():
    return FileResponse(WEB / "suppression-compte-en.html", headers=HEADERS)


@router.get("/en/news")
def en_news(db: Annotated[Store, Depends(store)]):
    return render_news(db, PUBLIC_ORIGIN, HEADERS, english=True)


@router.get("/en/roles")
def english_roles():
    return render_book(PUBLIC_ORIGIN, HEADERS, english=True)


@router.get("/en/roles/{slug}")
def english_role(slug: str, db: Annotated[Store, Depends(store)]):
    if slug not in ROLES:
        raise HTTPException(404, "Unknown role")
    return render_book(PUBLIC_ORIGIN, HEADERS, slug, english=True, artwork_by_edition=previews(db)[slug])


@router.get("/en")
def english_home():
    return FileResponse(WEB / "english.html", headers=HEADERS)


@router.get("/actualites")
def news_index(db: Annotated[Store, Depends(store)]):
    return render_news(db, PUBLIC_ORIGIN, HEADERS)


@router.get("/actualites/{number:int}")
def news_item(number: int, db: Annotated[Store, Depends(store)]):
    return render_news(db, PUBLIC_ORIGIN, HEADERS, number)


@router.get("/regles")
def rules_page():
    return FileResponse(WEB / "regles.html", headers=HEADERS)


@router.get("/roles")
def role_index():
    return render_book(PUBLIC_ORIGIN, HEADERS)


@router.get("/roles/{slug}")
def role_detail(slug: str, db: Annotated[Store, Depends(store)]):
    if slug not in ROLES:
        raise HTTPException(404, "Rôle inconnu")
    return render_book(PUBLIC_ORIGIN, HEADERS, slug, artwork_by_edition=previews(db)[slug])


@router.api_route("/robots.txt", methods=["GET", "HEAD"])
def robots():
    return PlainTextResponse(
        "User-agent: *\nAllow: /\nDisallow: /community/admin/\n"
        "Disallow: /content/packs\nDisallow: /app-update\n\n"
        f"Sitemap: {PUBLIC_ORIGIN}/sitemap.xml\n"
        f"Sitemap: {PUBLIC_ORIGIN}/sitemap-images.xml\n"
    )


@router.api_route("/sitemap-images.xml", methods=["GET", "HEAD"])
def image_sitemap(db: Annotated[Store, Depends(store)]):
    root = ET.Element("urlset", {
        "xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9",
        "xmlns:image": "http://www.google.com/schemas/sitemap-image/1.1",
    })

    def add(page, images):
        paths = list(dict.fromkeys(images))
        if not paths:
            return
        node = ET.SubElement(root, "url")
        ET.SubElement(node, "loc").text = PUBLIC_ORIGIN + page
        for path in paths:
            img = ET.SubElement(node, "image:image")
            ET.SubElement(img, "image:loc").text = PUBLIC_ORIGIN + path

    for lang in (0, 1):
        for item in chronicles.live(db):
            add(chronicles.path(lang, item), chronicles.images(item, lang))
    for slug, editions in previews(db).items():
        for prefix in ("", "/en"):
            add(prefix + "/roles/" + slug, editions.values())
    for page, file in [("/", "index"), ("/en", "english"),
                       ("/soiree-de-mere-grand", "mere-grand"),
                       ("/en/grandmothers-night", "mere-grand-en")]:
        html = (WEB / (file + ".html")).read_text(encoding="utf8")
        add(page, re.findall(r'<img\b[^>]* src="(/site-assets/[^"]+)"', html))
    visible = {c["image_url"].split("/")[-1] for c in public_cards(db=db)["cards"]}
    with db.db() as con:
        for number, raw in con.execute(
            "SELECT id,images FROM official_content WHERE visible=1 AND kind='announcement' ORDER BY id"
        ):
            paths = []
            for path in json.loads(raw):
                filename = path.rsplit("/", 1)[-1]
                if re.fullmatch(r"/site-assets/[a-zA-Z0-9_.-]+\.(jpg|jpeg|webp|png)", path):
                    if (WEB / "assets" / filename).is_file() and (not PREMIUM.fullmatch(filename) or filename in visible):
                        paths.append(path)
                elif (re.fullmatch(r"/community/content-images/[a-f0-9]{32}\.webp", path)
                      or (re.fullmatch(r"/gallery/images/[a-f0-9]{32}\.(png|jpg|webp)", path)
                          and filename in visible)):
                    if (upload_directory(db) / filename).is_file():
                        paths.append(path)
            add(f"/actualites/{number}", paths)
    return Response(ET.tostring(root, encoding="utf-8", xml_declaration=True),
                    media_type="application/xml", headers=HEADERS)


@router.api_route("/sitemap.xml", methods=["GET", "HEAD"])
def sitemap(db: Annotated[Store, Depends(store)]):
    paths = (*PUBLIC_PAGES, *news_paths(db), *chronicles.paths(db))
    urls = "".join(f"  <url><loc>{PUBLIC_ORIGIN}{path}</loc></url>\n" for path in paths)
    return Response(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "</urlset>\n",
        media_type="application/xml",
        headers=HEADERS,
    )


@router.get("/")
def home():
    return FileResponse(WEB / "index.html", headers=HEADERS)


@router.get("/soiree-de-mere-grand")
def meregrand_page():
    return FileResponse(WEB / "mere-grand.html", headers=HEADERS)


@router.get("/confidentialite")
def privacy():
    return FileResponse(WEB / "confidentialite.html", headers=HEADERS)


@router.get("/suppression-compte")
def deletion():
    return FileResponse(WEB / "suppression-compte.html", headers=HEADERS)


@router.get("/support")
def support():
    return FileResponse(WEB / "support.html", headers=HEADERS)


@router.get("/administration")
def administration():
    headers = dict(HEADERS)
    headers["Content-Security-Policy"] = headers["Content-Security-Policy"].replace(
        "img-src 'self'", "img-src 'self' blob:"
    )
    return FileResponse(WEB / "administration.html", headers=headers)


@router.get("/site-config")
def site_config(*, db: Annotated[Store, Depends(store)]):
    # Explicitly public contact only; SMTP credentials are never exposed.
    download = download_settings(db)
    return JSONResponse(
        {
            "support_email": support_email(),
            "download_url": download["download_url"]
            if download["download_enabled"]
            else "",
            "download_version": download["download_version"]
            if download["download_enabled"]
            else "",
        },
        headers=HEADERS,
    )


RELEASES = Path(os.getenv('MORDEVIEL_APK_DIR', '/var/www/Le-loup/backend/releases'))


def hosted_url(digest):
    if not re.fullmatch('[a-f0-9]{64}', digest):
        return ''
    name = f'mordeviel-{digest}.apk'
    if not (RELEASES / name).is_file():
        return ''
    return f'https://mordeviel.newtechnologiestg.com/app-update/{name}?sha256={digest}'


@router.get('/app-update/mordeviel-{digest}.apk')
def download_android(digest: str, *, db: Annotated[Store, Depends(store)]):
    data = download_settings(db)
    if (not data['download_enabled'] or data['download_mode'] != 'hosted'
            or data['download_apk'] != digest or not data['download_url']):
        raise HTTPException(404, 'Version indisponible.')
    return FileResponse(RELEASES / f'mordeviel-{digest}.apk', filename='Mordeviel.apk',
                        media_type='application/vnd.android.package-archive', headers=HEADERS)


def download_settings(db, *, admin=False):
    with db.db() as connection:
        values = dict(
            connection.execute(
                "SELECT key,value FROM settings WHERE key GLOB 'site_download_*'"
            ).fetchall()
        )
    mode = values.get('site_download_mode', 'external')
    digest = values.get('site_download_apk', '')
    url = values.get('site_download_url', '')
    if not admin and mode == 'hosted':
        url = hosted_url(digest)
    return {
        "download_mode": mode,
        "download_apk": digest,
        "download_url": url,
        "download_enabled": values.get("site_download_enabled", "0") == "1",
        "download_version": values.get("site_download_version", ""),
    }


@router.get('/app-update')
def app_update(*, db: Annotated[Store, Depends(store)]):
    data = download_settings(db)
    version, url = data['download_version'], data['download_url']
    enabled = data['download_enabled'] and bool(re.fullmatch(r'\d+\.\d+\.\d+(?:\+\d+)?', version)) and bool(url)
    return JSONResponse({
        'enabled': enabled, 'platform': 'android', 'required': True,
        'download_mode': data['download_mode'],
        'version': version if enabled else '', 'download_url': url if enabled else '',
        'release_id': hashlib.sha256(f'{version}\n{url}'.encode()).hexdigest() if enabled else '',
    }, headers={**HEADERS, 'Cache-Control': 'no-store'})


class DownloadSettings(BaseModel):
    download_mode: Literal['hosted', 'external'] = 'external'
    download_apk: str = Field(default='', pattern='^([a-f0-9]{64})?$')
    download_url: str = Field(default="", max_length=2048)
    download_enabled: bool = False
    download_version: str = Field(default="", max_length=40)

    @model_validator(mode="after")
    def validate_download(self):
        self.download_url = self.download_url.strip()
        self.download_version = self.download_version.strip()
        if self.download_url:
            url = urlsplit(self.download_url)
            if (
                url.scheme != "https"
                or not url.hostname
                or url.username
                or url.password
                or any(char.isspace() or ord(char) < 32 for char in self.download_url)
            ):
                raise ValueError(
                    "Utilise un lien de partage HTTPS complet, sans identifiants."
                )
            # Validate malformed ports too, without contacting the destination.
            _ = url.port
        if self.download_enabled and self.download_mode == 'external' and not self.download_url:
            raise ValueError("Ajoute le lien avant d’activer le téléchargement.")
        if self.download_enabled and not re.fullmatch(r'\d+\.\d+\.\d+(?:\+\d+)?', self.download_version):
            raise ValueError('Indique la version réelle de l’APK, par exemple 0.3.4. Augmente ce numéro à chaque mise à jour.')
        return self


@router.get("/community/admin/site/download")
def admin_download(
    *,
    admin: Annotated[dict, Depends(administrator)],
    db: Annotated[Store, Depends(store)],
):
    data = download_settings(db, admin=True)
    data['apks'] = [
        dict(hash=digest, size=p.stat().st_size, date=p.stat().st_mtime)
        for p in RELEASES.glob('mordeviel-*.apk')
        if hosted_url(digest := p.stem.removeprefix('mordeviel-'))
    ]
    return data


@router.put("/community/admin/site/download")
def save_download(
    *,
    data: DownloadSettings,
    admin: Annotated[dict, Depends(administrator)],
    db: Annotated[Store, Depends(store)],
):
    if data.download_mode == 'hosted' and data.download_enabled and not hosted_url(data.download_apk):
        raise HTTPException(409, 'Transfère puis sélectionne un APK disponible.')
    with db.db() as connection:
        for key, value in (
            ('site_download_mode', data.download_mode),
            ('site_download_apk', data.download_apk),
            ("site_download_url", data.download_url),
            ("site_download_enabled", "1" if data.download_enabled else "0"),
            ("site_download_version", data.download_version),
        ):
            connection.execute(
                "INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, value),
            )
        audit(connection, admin, "website_download", "public_download")
    return data.model_dump()


PREMIUM = re.compile(r"(?:seer|witch|werewolf)-(?:intense\.jpg|horror\.png)")


class SiteAssets(StaticFiles):
    async def get_response(self, path, scope):
        name = Path(path).name.lower()
        if name.startswith("role-") or PREMIUM.fullmatch(name) or name in {
            "seer.jpg", "witch.jpg", "werewolf.jpg"
        }:
            if path != name or (name.startswith("role-") and name[5:-5] not in ROLES):
                raise HTTPException(404)
            if PREMIUM.fullmatch(name):
                cards = await run_in_threadpool(public_cards, db=scope["app"].state.community)
                if not any(c["image_url"] == "/site-assets/" + name for c in cards["cards"]):
                    raise HTTPException(404)
            source = WEB / "assets" / name
            if not source.is_file():
                raise HTTPException(404)
            return await run_in_threadpool(signed_preview, source)
        return await super().get_response(path, scope)


def install(app):
    app.include_router(router)
    app.include_router(chronicles.router)
    app.mount("/site-assets", SiteAssets(directory=WEB / "assets"), name="site-assets")
