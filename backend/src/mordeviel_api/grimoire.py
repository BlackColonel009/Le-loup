"""Public French guide to classic roles."""
from html import escape
from fastapi.responses import HTMLResponse
from .role_catalog import ROLES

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


def render_book(origin, headers, slug=None):
    url = origin + "/roles"
    title = "Grimoire des 19 rôles du loup-garou"
    desc = "Découvrez les cartes classiques de Mordeviel, leurs camps et leurs pouvoirs. Choisissez une carte pour apprendre à la jouer."
    image = "/site-assets/logo.png"
    if slug:
        name, camp, phase, desc, rules = map(escape, ROLES[slug])
        title = name + " – Rôle, pouvoirs et stratégie"
        url += "/" + slug
        image = illustration(slug)
        keys = list(ROLES)
        i = keys.index(slug)
        prev, nxt = keys[i-1], keys[(i+1) % len(keys)]
        body = f"""
        <article><div class="portrait"><img src="{image}" alt="Carte classique de {name}"></div>
        <div><small>Carte {i+1:02} / {len(keys)} · {camp}</small><h1>{name}</h1>
        <p class="phase">{phase}</p><p class="lead">{desc}</p>
        <h2>Règles classiques</h2><p>{rules}</p>
        <aside><h2>Conseil de jeu</h2>{escape(TIPS[slug])}</aside>
        <p>Pour les variantes Intense et Horreur, consultez le Codex dans le jeu.</p></div></article>
        <nav aria-label="Autres cartes"><a href="/roles/{prev}">← {escape(ROLES[prev][0])}</a>
        <a href="/roles/{nxt}">{escape(ROLES[nxt][0])} →</a></nav>"""
    else:
        body = f'<small>Édition classique</small><h1>{title}</h1><p>{desc}</p>'
        for camp in ("Village", "Loups-Garous", "Solitaire"):
            cards = [k for k,r in ROLES.items() if r[1] == camp]
            label = "Solitaires" if camp == "Solitaire" else camp
            body += f'<section><h2>{label} · {len(cards)}</h2><div class="shelf">'
            for k in cards:
                body += (f'<a href="/roles/{k}"><img src="{illustration(k)}" alt="" loading="lazy">'
                         f'<span>{escape(ROLES[k][0])}</span></a>')
            body += '</div></section>'
    return HTMLResponse(f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{title} | Mordeviel</title><meta name="description" content="{desc}">
    <link rel="canonical" href="{url}"><meta property="og:url" content="{url}">
    <meta property="og:title" content="{title} | Mordeviel"><meta property="og:description" content="{desc}">
    <meta property="og:image" content="{origin}{image}">
    <link rel="stylesheet" href="/site-assets/site.css"><link rel="stylesheet" href="/site-assets/grimoire.css">
    <script defer src="/site-assets/card-motion.js?v=2"></script>
    </head><body class="book"><main><nav aria-label="Navigation principale"><a href="/">← Mordeviel</a>
    <a href="/regles">Règles</a>
    <a href="/roles">Le grimoire</a></nav>{body}<footer><a href="/#editions">Découvrir les trois éditions →</a></footer>
    </main></body></html>""", headers=headers)
