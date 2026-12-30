"""Public French guide to classic roles."""
import json
from html import escape, unescape
from fastapi.responses import HTMLResponse
from .role_catalog import ROLES
from .role_editions import VARIANTS
from .gallery import public_cards
from .role_english import ENGLISH

TIPS = {
    "villageois": "Demandez à un joueur pourquoi il a changé son vote. Comparez sa réponse à ses accusations de la veille.",
    "loup-garou": "Accordez-vous sur une cible assez tôt pour que chaque loup puisse confirmer son choix.",
    "voyante": "Notez vos découvertes dans l’ordre des nuits. Posez une question dont vous connaissez déjà la réponse.",
    "sorciere": "Une accusation isolée suffit rarement à justifier le poison. Attendez un second indice.",
    "chasseur": "Préparez une cible avant le coucher du village. Au réveil, vérifiez qu’elle a survécu.",
    "petite-fille": "Laissez à la meute le temps d’échanger avant de tenter une écoute.",
    "voleur-metamorphe": "Si vous échangez votre propre carte, relisez votre nouveau rôle avant le prochain appel.",
    "cupidon": "Imaginez ce qui arriverait au conseil si l’un des deux amoureux était accusé.",
    "salvateur": "Gardez en mémoire votre dernière protection pour prévoir une autre cible dès le prochain débat.",
    "ancien": "Si le village vous soupçonne, demandez à chacun de préciser ses indices avant de voter.",
    "bouc-emissaire": "Si deux suspects divisent le conseil, invitez les indécis à départager leurs arguments.",
    "grand-mechant-loup": "Surveillez les pertes de la meute. Une seule peut vous priver de votre seconde chasse.",
    "loup-blanc": "Comptez séparément les loups et les villageois encore en vie avant de trahir la meute.",
    "pere-des-loups": "Une personne écoutée au conseil peut devenir un allié précieux après l’infection.",
    "idiot-du-village": "Après votre grâce, utilisez votre voix au débat pour convaincre ceux qui peuvent encore voter.",
    "joueur-de-flute": "Repérez les joueurs déjà charmés avant de choisir vos deux prochaines cibles.",
    "ange": "Une petite contradiction peut attirer les soupçons au premier conseil. Une provocation trop évidente risque de vous trahir.",
    "deux-soeurs": "Interrogez chacune un suspect différent, puis confrontez vos observations au conseil.",
    "sulfuron-le-fourbe": "Avant de tendre un piège, estimez les chances que le conseil suive une révélation publique.",
}


EDITIONS = ("classic", "intense", "horror")


def illustration(key):
    return f"/site-assets/role-{key}.webp"


def previews(db):
    result = {key: {"classic": illustration(key)} for key in ROLES}
    published = {(item["edition"], item["image_url"]) for item in public_cards(db=db)["cards"]}
    for key, asset in (("loup-garou", "werewolf"), ("voyante", "seer"), ("sorciere", "witch")):
        for edition, extension in (("intense", "jpg"), ("horror", "png")):
            path = f"/site-assets/{asset}-{edition}.{extension}"
            if (edition, path) in published:
                result[key][edition] = path
    return result


def render_book(origin, headers, slug=None, english=False, artwork_by_edition=None):
    base = "/en/roles" if english else "/roles"
    url = origin + base
    def label(fr, en):
        return en if english else fr
    def display(k):
        return escape((ENGLISH if english else ROLES)[k][0])
    camps = {"Village": "Village", "Loups-Garous": "Werewolves", "Solitaire": "Solo"}

    title = "Grimoire des 19 rôles du loup-garou"
    desc = "Explorez les 19 cartes Classiques de Mordeviel et trois aperçus par édition Intense et Horreur."
    if english:
        title = "Werewolf cards · All 19 roles"
        desc = "Explore all 19 Classic Mordeviel cards and three previews each for Intense and Horror."
    image = "/site-assets/logo.png"
    images = []
    if slug:
        name, camp, phase, desc, rules = map(escape, ROLES[slug])
        tip = escape(TIPS[slug])
        if english:
            name, phase, desc, rules, tip = map(escape, ENGLISH[slug])
            camp = camps[camp]
        title = name + label(" – Rôle, pouvoirs et stratégie", " – Role, powers and strategy")
        url += "/" + slug
        image = illustration(slug)
        keys = list(ROLES)
        i = keys.index(slug)
        prev, nxt = keys[i-1], keys[(i+1) % len(keys)]
        selectors = []
        panels = []
        for edition, caption in zip(EDITIONS, label(("Classique", "Intense", "Horreur"), ("Classic", "Intense", "Horror"))):
            artwork = (artwork_by_edition or {"classic": image}).get(edition)
            if not artwork:
                continue
            variant, power = name, desc
            if edition != "classic":
                fields = VARIANTS[slug][edition]
                variant, power = map(escape, fields[2:] if english else fields[:2])
            alt = label(f"Carte {name} de Mordeviel, édition {caption}",
                        f"{name} card from Mordeviel, {caption} edition")
            if edition != "classic":
                alt += f" — {variant}"
            images.append({
                "@type": "ImageObject", "contentUrl": origin + artwork,
                "name": unescape(alt), "caption": unescape(power),
                "url": url + "#" + edition,
            })
            priority = 'fetchpriority="high"' if edition == "classic" else 'loading="lazy"'

            selectors.append(f'<a href="#{edition}">{caption}</a>')
            panels.append(f"""<section class="edition" id="{edition}">
            <a href="{artwork}" class="zoom-card" aria-label="{label('Agrandir','Enlarge')} · {alt}">
            <img src="{artwork}" alt="{alt}" {priority}><span aria-hidden="true">⤢</span></a>
            <div><small>{caption}</small><h2>{variant}</h2><p>{power}</p></div></section>""")
        picker = (f'<div class="edition-picker">{"".join(selectors)}</div>' if len(selectors)>1
                  else '<p class="locked">'+label("Éditions Intense et Horreur en boutique dans le jeu.", "Intense and Horror editions are available in the in-game shop.")+'</p>')
        body = f"""
        <article class="collection"><div class="identity"><small>{label('Carte','Card')} {i+1:02} / {len(keys)} · {camp}</small><h1>{name}</h1></div>
        <div class="portrait">{picker}{''.join(panels)}</div>
        <div class="strategy"><h2>{label('Règles classiques','Classic rules')}</h2><p class="phase">{phase}</p><p>{rules}</p>
        <aside><h2>{label('Conseil de jeu','Playing tip')}</h2>{tip}</aside>
        <a class="button" href="{label('/#jouer','/en#jouer')}">{label('Télécharger Mordeviel','Download Mordeviel')} ↗</a></div></article>
        <dialog class="card-view"><button type="button">{label('Fermer','Close')} ×</button><img alt=""></dialog>
        <nav aria-label="{label('Autres cartes','More cards')}"><a href="{base}/{prev}">← {display(prev)}</a>
        <a href="{base}/{nxt}">{display(nxt)} →</a></nav>"""
    else:
        body = f'<small>{label("Trois éditions","Three editions")}</small><h1>{title}</h1><p>{desc}</p>'
        for camp in ("Village", "Loups-Garous", "Solitaire"):
            cards = [k for k,r in ROLES.items() if r[1] == camp]
            heading = label("Solitaires" if camp == "Solitaire" else camp, camps[camp])
            body += f'<section><h2>{heading} · {len(cards)}</h2><div class="shelf">'
            for k in cards:
                body += (f'<a href="{base}/{k}"><img src="{illustration(k)}" alt="{display(k)} · {label("Carte Classique de Mordeviel","Classic Mordeviel card")}" loading="lazy">'
                         f'<span>{display(k)}</span></a>')
            body += '</div></section>'
    path = "/roles" + ("/"+slug if slug else "")
    metadata = ""
    if images:
        page = {
            "@context": "https://schema.org", "@type": "WebPage",
            "url": url, "name": unescape(title), "inLanguage": label("fr", "en"),
            "primaryImageOfPage": images[0], "image": images,
        }
        payload = json.dumps(page, ensure_ascii=False).replace("<", r"\u003c")
        metadata = f'<script type="application/ld+json">{payload}</script>'
    return HTMLResponse(f"""<!doctype html><html lang="{label('fr','en')}"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{title} | Mordeviel</title><meta name="description" content="{desc}">
    <link rel="alternate" hreflang="fr" href="{origin}{path}">
    <link rel="alternate" hreflang="en" href="{origin}/en{path}">
    <link rel="canonical" href="{url}"><meta property="og:url" content="{url}">
    <meta property="og:title" content="{title} | Mordeviel"><meta property="og:description" content="{desc}">
    <meta property="og:image" content="{origin}{image}">
    <meta property="og:image:alt" content="{escape(images[0]['name']) if images else 'Mordeviel'}">
    {metadata}
    <link rel="stylesheet" href="/site-assets/site.css"><link rel="stylesheet" href="/site-assets/grimoire.css?v=editions">
    <script defer src="/site-assets/editions.js"></script>
    <script defer src="/site-assets/card-motion.js?v=2"></script>
    </head><body class="book"><main><nav aria-label="{label('Navigation principale','Main navigation')}">
    <a href="{label('/', '/en')}">← Mordeviel</a>
    <a href="{base}">{label('Le grimoire','Cards')}</a>
    <a href="{label('/en','')}{path}">{label('EN','FR')}</a></nav>{body}
    <footer><a href="{label('/regles','/en/rules')}">{label('Règles du jeu','How to play')} →</a>
    <a href="{label('/chroniques','/en/chronicles')}">{label('Chroniques','Chronicles')}</a></footer>
    </main></body></html>""", headers=headers)
