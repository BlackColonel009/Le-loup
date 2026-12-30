"""Public pages for announcements published from the game or website."""
import json
from datetime import datetime, timezone
from html import escape

from fastapi import HTTPException
from fastapi.responses import HTMLResponse

from .community import validate_content_images

PUBLIC = " FROM official_content WHERE visible=1 AND kind='announcement'"


def news_paths(db):
    with db.db() as con:
        return [f"/actualites/{row[0]}" for row in con.execute("SELECT id" + PUBLIC)]


def date_label(row, english=False):
    date = datetime.fromtimestamp(row["published"], timezone.utc)
    months = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
    if english:
        months = "January February March April May June July August September October November December".split()
    return (f'<time datetime="{date.isoformat()}">'
            f'{date.day} {months[date.month-1]} {date.year}</time>')


def excerpt(body):
    text = " ".join(body.split())
    return text if len(text) <= 160 else text[:157].rsplit(" ", 1)[0] + "…"


def render_news(db, origin, headers, number=None, english=False):
    url = origin + ("/en/news" if english else "/actualites")
    title = "Actualités du village"
    desc = "Retrouvez les mises à jour de Mordeviel, les événements à venir et les annonces du créateur."
    cover = origin + "/site-assets/logo.png"
    metadata = ""
    if english:
        title = "Village news"
        desc = "Updates and events for Mordeviel. Announcements appear in their original language."
    if number is None:
        with db.db() as con:
            rows = con.execute("SELECT id,title,body,published" + PUBLIC +
                               " ORDER BY published DESC,id DESC").fetchall()
        cards = "".join(
            f'<article>{date_label(r, english)}<h2><a href="/actualites/{r["id"]}">{escape(r["title"])}</a></h2>'
            f'<p>{escape(excerpt(r["body"]))}</p><a href="/actualites/{r["id"]}">{"Read more" if english else "Lire la suite"} →</a></article>'
            for r in rows
        )
        body = (f'<h1>Actualités <em>du village</em></h1><p>{desc}</p>'
                f'<div class="stories">{cards or "<p>Aucune annonce pour le moment.</p>"}</div>')
        if english:
            body = (f'<h1>Village <em>news</em></h1><p>{desc}</p>'
                    f'<div class="stories">{cards or "<p>No announcements yet.</p>"}</div>')
    else:
        if not 0 < number < 2**63:
            raise HTTPException(404, "Annonce introuvable")
        with db.db() as con:
            row = con.execute("SELECT title,body,published,images" + PUBLIC +
                              " AND id=?", (number,)).fetchone()
        if row is None:
            raise HTTPException(404, "Annonce introuvable")
        url += f"/{number}"
        title = row["title"]
        desc = excerpt(row["body"])
        images = json.loads(row["images"])
        validate_content_images(images)
        if images:
            cover = origin + images[0]
        photos = "".join(f'<a href="{src}"><img src="{src}" alt="Illustration {i} de l’annonce" loading="lazy"></a>'
                         for i, src in enumerate(images, 1))
        body = (f'<article>{date_label(row)}<h1>{escape(title)}</h1>'
                f'<div class="photos">{photos}</div><p class="copy">{escape(row["body"])}</p></article>')
        data = {
            "@context": "https://schema.org", "@type": "Article",
            "headline": title, "description": desc, "mainEntityOfPage": url,
            "datePublished": datetime.fromtimestamp(row["published"], timezone.utc).isoformat(),
            "publisher": {"@type": "Organization", "name": "Mordeviel", "url": origin + "/"},
        }
        if images:
            data["image"] = [origin + src for src in images]
        metadata = '<script type="application/ld+json">' + json.dumps(data).replace("<", "\\u003c") + "</script>"
    home = "/en" if english else "/"
    alternates = (f'<link rel="alternate" hreflang="fr" href="{origin}/actualites">'
                  f'<link rel="alternate" hreflang="en" href="{origin}/en/news">') if number is None else ""
    switch = '<a href="/actualites">FR</a>' if english else '<a href="/en/news">EN</a>'
    return HTMLResponse(f"""<!doctype html><html lang="{'en' if english else 'fr'}"><head><meta charset="utf-8">
    {alternates}
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{escape(title)} | Mordeviel</title><meta name="description" content="{escape(desc)}">
    <link rel="canonical" href="{url}"><meta property="og:url" content="{url}">
    <meta property="og:type" content="{'article' if number is not None else 'website'}">
    <meta property="og:title" content="{escape(title)} | Mordeviel">
    <meta property="og:description" content="{escape(desc)}"><meta property="og:image" content="{cover}">
    {metadata}<link rel="stylesheet" href="/site-assets/site.css">
    <link rel="stylesheet" href="/site-assets/news.css"></head>
    <body class="news"><main><nav><a href="{home}">← Mordeviel</a>
    <a href="{'/en/roles' if english else '/roles'}">{'Cards' if english else 'Grimoire'}</a>
    <a href="{'/en/rules' if english else '/regles'}">{'Rules' if english else 'Règles'}</a>{switch if number is None else ''}</nav>{body}
    <footer><a href="{'/actualites' if number is not None else home}">← {'Back to the village' if english else 'Toutes les actualités' if number is not None else 'Retour au village'}</a></footer>
    </main></body></html>""", headers=headers)
