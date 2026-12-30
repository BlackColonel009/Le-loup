"""Public French guide to classic roles."""
from html import escape
from fastapi.responses import HTMLResponse
from .role_catalog import ROLES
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


def illustration(key):
    return f"/site-assets/role-{key}.webp"


def render_book(origin, headers, slug=None, english=False):
    base = "/en/roles" if english else "/roles"
    url = origin + base
    def label(fr, en):
        return en if english else fr
    def display(k):
        return escape((ENGLISH if english else ROLES)[k][0])
    camps = {"Village": "Village", "Loups-Garous": "Werewolves", "Solitaire": "Solo"}

    title = "Grimoire des 19 rôles du loup-garou"
    desc = "Découvrez les cartes classiques de Mordeviel, leurs camps et leurs pouvoirs. Choisissez une carte pour apprendre à la jouer."
    if english:
        title = "Werewolf cards · All 19 roles"
        desc = "Choose a Classic card to explore your team, powers and strategy in Mordeviel."
    image = "/site-assets/logo.png"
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
        body = f"""
        <article><div class="portrait"><img src="{image}" alt="{label('Carte classique de','Classic card for')} {name}"></div>
        <div><small>{label('Carte','Card')} {i+1:02} / {len(keys)} · {camp}</small><h1>{name}</h1>
        <p class="phase">{phase}</p><p class="lead">{desc}</p>
        <h2>{label('Règles classiques','Classic rules')}</h2><p>{rules}</p>
        <aside><h2>{label('Conseil de jeu','Playing tip')}</h2>{tip}</aside>
        <p>{label('Pour les variantes Intense et Horreur, consultez le Codex dans le jeu.', 'Check the in-game Codex for Intense and Horror variants.')}</p></div></article>
        <nav aria-label="{label('Autres cartes','More cards')}"><a href="{base}/{prev}">← {display(prev)}</a>
        <a href="{base}/{nxt}">{display(nxt)} →</a></nav>"""
    else:
        body = f'<small>{label("Édition classique","Classic edition")}</small><h1>{title}</h1><p>{desc}</p>'
        for camp in ("Village", "Loups-Garous", "Solitaire"):
            cards = [k for k,r in ROLES.items() if r[1] == camp]
            heading = label("Solitaires" if camp == "Solitaire" else camp, camps[camp])
            body += f'<section><h2>{heading} · {len(cards)}</h2><div class="shelf">'
            for k in cards:
                body += (f'<a href="{base}/{k}"><img src="{illustration(k)}" alt="" loading="lazy">'
                         f'<span>{display(k)}</span></a>')
            body += '</div></section>'
    path = "/roles" + ("/"+slug if slug else "")
    return HTMLResponse(f"""<!doctype html><html lang="{label('fr','en')}"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{title} | Mordeviel</title><meta name="description" content="{desc}">
    <link rel="alternate" hreflang="fr" href="{origin}{path}">
    <link rel="alternate" hreflang="en" href="{origin}/en{path}">
    <link rel="canonical" href="{url}"><meta property="og:url" content="{url}">
    <meta property="og:title" content="{title} | Mordeviel"><meta property="og:description" content="{desc}">
    <meta property="og:image" content="{origin}{image}">
    <link rel="stylesheet" href="/site-assets/site.css"><link rel="stylesheet" href="/site-assets/grimoire.css">
    <script defer src="/site-assets/card-motion.js?v=2"></script>
    </head><body class="book"><main><nav aria-label="{label('Navigation principale','Main navigation')}">
    <a href="{label('/', '/en')}">← Mordeviel</a>
    <a href="{base}">{label('Le grimoire','Cards')}</a>
    <a href="{label('/en','')}{path}">{label('EN','FR')}</a></nav>{body}
    <footer><a href="{label('/regles','/en/rules')}">{label('Règles du jeu','How to play')} →</a></footer>
    </main></body></html>""", headers=headers)
