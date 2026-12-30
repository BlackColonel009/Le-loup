"""Bilingual chronicles with private revisions and explicit publication."""
import json
from html import escape

from fastapi import HTTPException
from fastapi.responses import HTMLResponse

import re
import time
import unicodedata
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import announcement_mail
from .administration import audit
from .community import Store, administrator, store, ContentImageUpload
from .gallery import save_image, upload_directory
from .role_catalog import ROLES

BASE = ("/chroniques", "/en/chronicles")
NAME = ("Les Chroniques de Mordeviel", "The Mordeviel Chronicles")

# Each translation has a slug, headline, introduction and three short lessons.
GUIDES = (
    ("loup-garou", (
        ("reconnaitre-un-loup-garou", "Comment reconnaître un loup-garou ?",
         "Lina accuse Tom au réveil. Une minute plus tard, elle vote contre Inès. Avant de la suivre, cherchez ce qui a changé.",
         ("Reconstituez le premier soupçon", "Demandez à Lina ce que Tom a fait. Si elle répond « Tout le monde le trouve louche », cherchez qui a lancé cette idée. Trois personnes qui répètent la même accusation ne font qu’une seule source."),
         ("Laissez une place au doute", "« Qu’est-ce qui t’a fait changer d’avis sur Tom ? » Une réponse précise vous donne un point à vérifier. Peut-être qu’Inès vient de contredire ce qu’elle disait hier. Demandez-lui sa version avant de voter."),
         ("Gardez une question pour demain", "Retenez le nom de la personne qui a profité du changement de cible. Si le conseil s’éloigne de Tom deux matins de suite dès que Lina intervient, demandez aux deux joueurs d’expliquer leurs votes séparément. Le silence seul ne suffit jamais à condamner quelqu’un.")),
        ("spot-a-werewolf", "How can you spot a werewolf?",
         "Lina accuses Tom at dawn. A minute later she votes for Inès. Before you follow her lead, find out what changed.",
         ("Trace the first suspicion", "Ask Lina what Tom did. If she says everyone finds him suspicious, find out who said it first. Three players repeating the same accusation still give you just one source."),
         ("Give her room to explain", "“What changed your mind about Tom?” A specific answer gives you something to check. Maybe Inès just contradicted her story from yesterday. Hear her side before you vote."),
         ("Save a question for tomorrow", "Remember who benefited from the switch. If the council drops its case against Tom two mornings in a row whenever Lina speaks up, ask them to explain their votes separately. Silence alone is a poor reason to convict someone.")),
    )),
    ("villageois", (
        ("gagner-comme-villageois", "Comment gagner en tant que villageois ?",
         "Votre carte ne vous réveille jamais la nuit. Au conseil, une seule question bien choisie peut pourtant sauver la Voyante.",
         ("Parlez avant que le vote se dessine", "Proposez un premier tour de table. Chacun nomme une personne dont il aimerait entendre la défense et explique pourquoi. Commencez vous-même pour que le joueur le plus discret ne se sente pas visé."),
         ("Protégez les informations utiles", "Si deux joueurs exigent de connaître le rôle de Zoé, demandez plutôt quel vote ils lui reprochent. Zoé peut défendre son choix sans expliquer ce qu’elle a appris la nuit. Si elle possède un pouvoir, la meute aura moins d’indices pour la prochaine chasse."),
         ("Faites le compte avant de voter", "En Classique, avec trois villageois et deux loups sans autre camp, éliminer un innocent laisse deux loups face à deux villageois. La meute atteint la parité et gagne. À cinq, prenez le temps d’entendre les deux suspects avant de trancher.")),
        ("win-as-a-villager", "How to win as a Villager",
         "Your card never wakes you at night. At the council, one well-timed question could still save the Seer.",
         ("Speak before a majority forms", "Try a quick round. Each player names someone they would like to hear from and gives a reason. Go first so the quietest person at the table doesn't feel singled out."),
         ("Protect useful information", "If two players demand to know Zoé’s role, ask which vote they object to. Zoé can defend that vote without explaining what she learned overnight. If she has a power, the pack gets fewer clues for its next hunt."),
         ("Count before you vote", "In a Classic game with three villagers, two wolves and no other factions, eliminating an innocent leaves two wolves against two villagers. At parity the pack wins. With five players left, hear both suspects out before committing.")),
    )),
    ("loup-blanc", (
        ("strategie-loup-blanc", "Comment gagner seul avec le Loup Blanc ?",
         "Vous chassez avec la meute, mais elle doit disparaître elle aussi. En Classique, tout se joue dans le choix du moment.",
         ("La première nuit, écoutez", "Dans le chat des loups, repérez qui propose une cible et qui attend les avis des autres. Au matin, comparez leurs interventions au conseil. Le loup qui sait convaincre le village peut vous protéger aujourd’hui et vous faire éliminer demain."),
         ("Les nuits paires, comptez vos alliés", "Les nuits 2, 4, 6 et suivantes, vous pouvez viser personnellement un autre loup. Imaginez le conseil sans lui. S’il est le seul à contester les accusations contre vous, le garder encore une journée peut être plus utile que de frapper."),
         ("Préparez le dernier conseil", "Tant que vous vivez, la meute ne gagne pas par simple majorité. Si vous restez avec un loup et un villageois, quel joueur accepterait de voter avec vous ? Préparez votre argument avec des faits entendus en public. Pour gagner, vous devez finir seul.")),
        ("white-wolf-strategy", "How to win alone as the White Wolf",
         "You hunt with the pack, but eventually every other wolf must go. In Classic, timing your betrayal matters.",
         ("Listen on the first night", "In wolf chat, notice who suggests a target and who waits for the others. Compare that with their behaviour at dawn. The wolf who can sway the village might protect you today and turn the council against you tomorrow."),
         ("Count your allies on even nights", "On nights 2, 4, 6 and so on, you may personally target another wolf. Picture the next council without them. If they are the only player challenging accusations against you, keeping them around for another day may be worth more than a kill."),
         ("Plan for the last vote", "While you live, a majority alone cannot give the pack victory. If you are left with a wolf and a villager, which one could you persuade to vote with you? Build your case from public clues. To win, you must be the sole survivor.")),
    )),
    ("ancien", (
        ("jouer-sans-maitre-du-jeu", "Comment jouer au loup-garou sans maître du jeu ?",
         "Personne ne veut raconter la nuit ? Dans les salons quotidiens de Mordeviel, un maître du jeu automatique dirige la partie. Vous pouvez même venir seul.",
         ("Choisissez un salon en ligne", "Pour une première partie, choisissez Classique. Intense et Horreur ont leurs propres variantes de cartes. Si l’application demande un pack, terminez le téléchargement avant de vous déclarer prêt."),
         ("Lancez le décompte", "Appuyez sur « Prêt » et restez connecté. Le premier joueur prêt déclenche deux minutes d’attente. Si toutes les places sont occupées par des joueurs prêts, la partie commence plus tôt. Sinon, le maître du jeu complète le groupe avec des bots."),
         ("Suivez les appels de nuit", "Consultez votre carte en privé et attendez que votre rôle soit appelé. Au conseil, demandez à un suspect de justifier son vote. Chaque compte peut jouer une partie quotidienne par thème. Après le Classique, vous pouvez encore essayer les deux autres salons.")),
        ("play-without-a-game-master", "How to play Werewolf without a game master",
         "Everyone wants a role tonight? An automatic host runs Mordeviel’s daily rooms. You can even join on your own.",
         ("Pick an online room", "Try Classic for your first game. Intense and Horror have their own card variants. If the app asks for a pack, finish the download before marking yourself ready."),
         ("Start the countdown", "Tap “Ready” and stay connected. The first ready player starts a two-minute countdown. If every seat fills with a ready player, the game starts early. Otherwise, the host fills the empty seats with bots when time runs out."),
         ("Follow the night calls", "Check your card privately and wait for your role to be called. At the council, ask a suspect to explain their vote. Each account gets one daily game per theme. After Classic, you can still try both other rooms.")),
    )),
    ("chasseur", (
        ("organiser-une-soiree-loup-garou", "Comment organiser une soirée loup-garou entre amis ?",
         "Pour le premier tour, donnez à chacun le temps de découvrir sa carte et gardez les règles spéciales pour la revanche.",
         ("Préparez les téléphones", "Autour de la table, rejoignez le même réseau local que le maître du jeu. Entrez le code du salon ou scannez son QR code. À distance, créez plutôt un salon en ligne et envoyez le code au groupe en privé."),
         ("Faites une répétition", "Choisissez le Classique. Avant de distribuer les rôles, montrez dans le grimoire ce que font un Villageois, un Loup-Garou et la Voyante. Faites ensuite baisser les écrans au moment de consulter les cartes secrètes."),
         ("Ouvrez le premier conseil", "Demandez à chacun de poser une question à son voisin avant de lancer le vote. Si les habitués monopolisent le débat, donnez la première parole aux nouveaux. À la fin, laissez les loups raconter comment ils ont choisi leur première victime.")),
        ("host-a-werewolf-game-night", "How to host a Werewolf game night with friends",
         "Give everyone time to discover their card in the first round. Save special rules for the rematch.",
         ("Get everyone connected", "At the table, join the game master’s local network. Enter the room code or scan its QR code. Playing from different places? Create an online room and share the code privately with your group."),
         ("Do a practice run", "Start with Classic. Before dealing, use the card guide to explain the Villager, Werewolf and Seer. Then ask everyone to tilt their phone away from their neighbours when checking their secret card."),
         ("Open the first council", "Invite everyone to ask their neighbour a question before voting. If experienced players dominate the debate, let newcomers speak first. After the game, ask the wolves to tell the story of their first hunt.")),
    )),
)



router = APIRouter()
DB = Annotated[Store, Depends(store)]
Admin = Annotated[dict, Depends(administrator)]
ROOT = "/community/admin/chronicles"
CATEGORIES = (
    ("Stratégies et astuces", "Strategy and tips"),
    ("Secrets des personnages", "Character secrets"),
    ("Histoires et légendes", "Stories and legends"),
    ("Guides pour débutants", "Beginner guides"),
    ("La Soirée de Mère-grand", "Grandmother’s Night"),
    ("Coulisses du développement", "Behind the scenes"),
)
UPLOAD = re.compile(r"/chronicle-images/([a-f0-9]{32}\.webp)")
INLINE = re.compile(r"!\[([^\]\n]{0,160})\]\((/chronicle-images/[a-f0-9]{32}\.webp)\)")
FIELDS = ("fr", "en")


class Translation(BaseModel):
    title: str = Field(default="", max_length=150)
    intro: str = Field(default="", max_length=500)
    text: str = Field(default="", max_length=40000)


class Article(BaseModel):
    fr: Translation
    en: Translation
    category: int = Field(ge=0, lt=len(CATEGORIES))
    cover: str = Field(default="", max_length=160)


class Change(BaseModel):
    action: Literal["save", "publish", "schedule", "withdraw", "cancel", "delete"]
    version: int = 0
    article: Article | None = None
    at: float | None = Field(default=None, allow_inf_nan=False)
    chat: bool = False
    email: bool = False


def initialize(db):
    with db.db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS chronicles(
            id INTEGER PRIMARY KEY AUTOINCREMENT, fr TEXT UNIQUE, en TEXT UNIQUE,
            role TEXT, draft TEXT NOT NULL, live TEXT, published REAL, updated REAL NOT NULL,
            version INTEGER NOT NULL DEFAULT 1, due REAL, actor INTEGER,
            chat INTEGER DEFAULT 0, email INTEGER DEFAULT 0, error TEXT, message_id INTEGER)""")
        c.execute("CREATE TABLE IF NOT EXISTS chronicle_uploads(name TEXT PRIMARY KEY)")
        if not c.execute("INSERT OR IGNORE INTO settings VALUES('chronicles_v1','1')").rowcount:
            return
        for i, (role, pair) in enumerate(GUIDES):
            data = {"category": (0, 0, 1, 3, 3)[i], "cover": f"/site-assets/role-{role}.webp"}
            for key, (_, title, intro, *parts) in zip(FIELDS, pair):
                data[key] = dict(title=title, intro=intro,
                                 text="\n\n".join(f"## {h}\n\n{p}" for h,p in parts))
            encoded = json.dumps(data, ensure_ascii=False)
            c.execute("""INSERT INTO chronicles(fr,en,role,draft,live,published,updated)
                         VALUES(?,?,?,?,?,?,?)""",
                      (pair[0][0], pair[1][0], role if i < 3 else None, encoded, encoded, -i, -i))


def live(db):
    with db.db() as c:
        return [dict(row) | {"data": json.loads(row["live"])} for row in c.execute(
            "SELECT id,fr,en,role,live FROM chronicles WHERE live IS NOT NULL ORDER BY published DESC,id")]


def path(lang, item):
    return BASE[lang] + "/" + item[FIELDS[lang]]


def paths(db):
    yield from BASE
    for item in live(db):
        for lang in (0, 1):
            yield path(lang, item)


def images(item, lang):
    data = item["data"]
    return [data["cover"] or "/site-assets/logo.png",
            *(url for _,url in INLINE.findall(data[FIELDS[lang]]["text"]))]


def slugify(title, ident):
    clean = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    return (re.sub("[^a-z0-9]+", "-", clean)[:75].strip("-") or "article") + f"-{ident}"


def check(c, data, db):
    for lang in FIELDS:
        if not all(v.strip() for v in data[lang].values()):
            raise HTTPException(422, "Complète le titre, le résumé et le texte en français et en anglais.")
    for lang in (0, 1):
        for url in images({"data":data}, lang):
            if url == "/site-assets/logo.png" or url in {f"/site-assets/role-{role}.webp" for role in ROLES}:
                continue
            valid = UPLOAD.fullmatch(url)
            if not valid or not c.execute("SELECT 1 FROM chronicle_uploads WHERE name=?", (valid[1],)).fetchone() or not (upload_directory(db) / valid[1]).is_file():
                raise HTTPException(422, "Illustration indisponible. Réimporte le fichier.")


def mail_content(c, ident):
    row = c.execute("SELECT live,fr,en FROM chronicles WHERE id=? AND live IS NOT NULL", (ident,)).fetchone()
    if not row:
        return None, None
    data = json.loads(row["live"])
    return dict(title=data["fr"]["title"], body=data["fr"]["intro"], images="[]",
                visible=True, kind="announcement"), path(0, row)


def publish(c, row, db):
    data = json.loads(row["draft"])
    check(c, data, db)
    ident = row["id"]
    admin = {"id": row["actor"]}
    now = time.time()
    if row["due"] and admin["id"] and not c.execute(
        "SELECT 1 FROM users WHERE id=? AND role='admin' AND banned=0", (admin["id"],)
    ).fetchone():
        raise HTTPException(403, "Le compte qui a programmé cette publication n’est plus administrateur.")
    c.execute("""UPDATE chronicles SET live=draft,published=?,due=NULL,error=NULL,
                 version=version+1,chat=0,email=0 WHERE id=?""", (now,ident))
    content, link = mail_content(c, ident)
    if row["chat"]:
        if not c.execute("SELECT 1 FROM users WHERE id=? AND role='admin' AND banned=0", (admin["id"],)).fetchone():
            raise HTTPException(403, "Un compte administrateur actif est requis pour le chat.")
        from .website import PUBLIC_ORIGIN
        text = f"📖 {content['title']}\n{PUBLIC_ORIGIN}{link}"
        c.execute("UPDATE messages SET hidden=1 WHERE id=?", (row["message_id"],))
        mid = c.execute("INSERT INTO messages(user_id,text,created) VALUES(?,?,?)",
                        (admin["id"], text, now)).lastrowid
        c.execute("UPDATE chronicles SET message_id=? WHERE id=?", (mid,ident))
    result = announcement_mail.enqueue(c, -ident, content, admin) if row["email"] else None
    audit(c, admin, "chronicle_publish", ident)
    return result


def tick(db):
    with db.db() as c:
        ids = [r[0] for r in c.execute("SELECT id FROM chronicles WHERE due<=? AND error IS NULL", (time.time(),))]
    for ident in ids:
        with db.db() as c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT * FROM chronicles WHERE id=? AND due<=? AND error IS NULL",
                            (ident,time.time())).fetchone()
            if not row:
                continue
            c.execute("SAVEPOINT publishing")
            try:
                publish(c, row, db)
            except HTTPException as exc:
                c.execute("ROLLBACK TO publishing")
                c.execute("UPDATE chronicles SET error=? WHERE id=?", (str(exc.detail), ident))


@router.post(ROOT + "/images")
def upload(data: ContentImageUpload, db: DB, admin: Admin):
    db.limit(("chronicle-image", admin["id"]), 30, 300)
    name = save_image(db, data.image_base64)
    with db.db() as c:
        c.execute("INSERT INTO chronicle_uploads VALUES(?)", (name,))
    return {"url": "/chronicle-images/" + name}


def file(db, name):
    target = upload_directory(db) / name
    if not UPLOAD.fullmatch("/chronicle-images/"+name) or not target.is_file():
        raise HTTPException(404)
    return FileResponse(target, media_type="image/webp", headers={"Cache-Control":"no-store"})


@router.get(ROOT + "/images/{name}")
def admin_image(name: str, db: DB, admin: Admin):
    with db.db() as c:
        if not c.execute("SELECT 1 FROM chronicle_uploads WHERE name=?", (name,)).fetchone():
            raise HTTPException(404)
    return file(db, name)


@router.get("/chronicle-images/{name}")
def public_image(name: str, db: DB):
    if any("/chronicle-images/"+name in images(item,lang) for item in live(db) for lang in (0,1)):
        return file(db, name)
    raise HTTPException(404)


def serialize(r):
    article = json.loads(r["draft"])
    return dict(id=r["id"], version=r["version"], article=article,
                published=r["live"] is not None, dirty=not r["live"] or json.loads(r["live"]) != article,
                due=r["due"], error=r["error"], chat=bool(r["chat"]), email=bool(r["email"]),
                paths=[path(i,r) for i in (0,1)] if r["fr"] else [])


@router.get(ROOT)
def listing(db: DB, admin: Admin):
    with db.db() as c:
        return {"categories":[pair[0] for pair in CATEGORIES],
                "items":[serialize(r) for r in c.execute("SELECT * FROM chronicles ORDER BY updated DESC,id")]}


@router.post(ROOT + "/{ident}")
def change(ident: int, request: Change, db: DB, admin: Admin):
    action = request.action
    now = time.time()
    with db.db() as c:
        c.execute("BEGIN IMMEDIATE")
        def current():
            return c.execute("SELECT * FROM chronicles WHERE id=?", (ident,)).fetchone()
        if ident == 0 and action == "save" and request.version == 0:
            ident = c.execute("INSERT INTO chronicles(draft,updated,version) VALUES('{}',?,0)", (now,)).lastrowid
        row = current()
        if not row or request.version != row["version"]:
            raise HTTPException(409, "Cette chronique a changé. Copie tes modifications puis recharge la liste.")
        if action == "save":
            if row["due"]:
                raise HTTPException(409, "Annule la programmation avant modification.")
            if not request.article:
                raise HTTPException(422)
            c.execute("UPDATE chronicles SET draft=?,version=version+1,updated=? WHERE id=?",
                      (request.article.model_dump_json(),now,ident))
        elif action in ("publish","schedule"):
            if row["due"]:
                raise HTTPException(409, "Annule d’abord la programmation.")
            data = json.loads(row["draft"])
            check(c, data, db)
            if action == "schedule" and (not request.at or not now < request.at < now+315360000):
                raise HTTPException(422, "Choisis une date future dans les dix prochaines années.")
            if request.chat and not admin["id"]:
                raise HTTPException(403, "Connecte-toi avec un compte administrateur pour écrire dans le chat.")
            if request.email:
                announcement_mail.require_mailer()
            c.execute("""UPDATE chronicles SET fr=coalesce(fr,?),en=coalesce(en,?),
                      due=?,actor=?,chat=?,email=?,updated=?,error=NULL,version=version+1 WHERE id=?""",
                      (slugify(data["fr"]["title"],ident),slugify(data["en"]["title"],ident),
                       request.at if action=="schedule" else None,admin["id"],request.chat,request.email,now,ident))
            if action == "publish":
                result = publish(c, current(), db)
                return {"item":serialize(current()),"mail":result}
        elif action == "cancel":
            if not row["due"]:
                raise HTTPException(409)
            c.execute("UPDATE chronicles SET due=NULL,chat=0,email=0,error=NULL,version=version+1 WHERE id=?", (ident,))
        else:
            c.execute("UPDATE messages SET hidden=1 WHERE id=?", (row["message_id"],))
            if action == "delete":
                c.execute("DELETE FROM chronicles WHERE id=?", (ident,))
            else:
                c.execute("""UPDATE chronicles SET live=NULL,due=NULL,error=NULL,chat=0,email=0,
                           version=version+1 WHERE id=?""",(ident,))
        if action != "save":
            audit(c, admin, "chronicle_"+action, ident)
        return {"item": None if action=="delete" else serialize(current())}



def rich(text):
    blocks = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        image = INLINE.fullmatch(line)
        if image:
            caption, src = escape(image[1]), image[2]
            blocks.append(f'<figure><img loading="lazy" src="{src}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
            continue
        tag = "p"
        for mark, element in [("## ", "h2"), ("> ", "blockquote")]:
            if line.startswith(mark):
                tag, line = element, line[len(mark):]
                break
        safe = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escape(line))
        blocks.append(f"<{tag}>{safe}</{tag}>")
    return "".join(blocks)


@router.post(ROOT + "/preview/{lang}")
def preview(lang: Literal["fr","en"], data: Article, admin: Admin):
    # No user HTML is accepted, including in the preview.
    copy = getattr(data, lang)
    return {"html": f'<h1>{escape(copy.title)}</h1><p class="intro">{escape(copy.intro)}</p>' + rich(copy.text)}


def render(db, origin, headers, lang, slug=None):
    def tr(fr, en):
        return (fr, en)[lang]

    def teaser(row):
        data = row["data"]
        copy = data[FIELDS[lang]]
        return f"""<a class="entry" href="{path(lang,row)}">
        <img src="{images(row,lang)[0]}" alt="" loading="lazy"><div><small>{CATEGORIES[data['category']][lang]}</small>
        <h2>{escape(copy['title'])}</h2><p>{escape(copy['intro'])}</p></div></a>"""

    home = tr("/", "/en")
    rules = tr("/regles", "/en/rules")
    title = NAME[lang]
    desc = tr("Guides, stratégies et récits du village de Mordeviel.",
              "Guides, strategies and stories from the village of Mordeviel.")
    schema = ""
    image = "/site-assets/logo.png"
    rows = live(db)
    item = None

    def current(language):
        return path(language,item) if item else BASE[language]

    if slug is None:
        body = f'<h1>{title}</h1><p>{desc}</p>' + "".join(teaser(r) for r in rows)
    else:
        item = next((r for r in rows if r[FIELDS[lang]] == slug), None)
        if not item:
            raise HTTPException(404)
        copy = item["data"][FIELDS[lang]]
        title, desc = copy["title"], copy["intro"]
        image = images(item,lang)[0]
        category = CATEGORIES[item["data"]["category"]][lang]
        data = {"@context": "https://schema.org", "@type": "Article",
                "headline": title, "description": desc, "image": origin + image,
                "articleSection": category, "inLanguage": tr("fr","en"),
                "mainEntityOfPage": origin + current(lang),
                "isPartOf": {"@type": "CollectionPage", "url": origin + BASE[lang]}}
        schema = '<script type="application/ld+json">' + json.dumps(data).replace("<", r"\u003c") + '</script>'
        role = item["role"]
        reference = tr("/roles/", "/en/roles/") + role if role else rules
        ref_text = tr("Voir la carte", "View card") if role else tr("Règles du jeu", "Game rules")
        body = f"""<article><small><a href="{BASE[lang]}">{NAME[lang]}</a> · {category}</small>
        <h1>{escape(title)}</h1><p class="intro">{escape(desc)}</p>
        <img class="art" src="{image}" alt="{escape(title)}">
        {rich(copy["text"])}<footer><a href="{reference}">{ref_text}</a>
        <a href="{home}#jouer">{tr('Jouer à Mordeviel','Play Mordeviel')} →</a></footer></article>"""
        if len(rows) > 1:
            body += f"<small>{tr('À lire ensuite','Read next')}</small>" + teaser(rows[(rows.index(item)+1)%len(rows)])

    url = origin + current(lang)
    headline = escape(title + (" | Mordeviel" if item is not None else ""))
    return HTMLResponse(f"""<!doctype html><html lang="{tr('fr','en')}"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{headline}</title><meta name="description" content="{escape(desc)}">
    <link rel="canonical" href="{url}">
    <link rel="alternate" hreflang="fr" href="{origin}{current(0)}">
    <link rel="alternate" hreflang="en" href="{origin}{current(1)}">
    <meta property="og:type" content="{'article' if item is not None else 'website'}">
    <meta property="og:title" content="{headline}"><meta property="og:description" content="{escape(desc)}">
    <meta property="og:url" content="{url}"><meta property="og:image" content="{origin}{image}">
    {schema}<link rel="stylesheet" href="/site-assets/site.css">
    <link rel="stylesheet" href="/site-assets/grimoire.css"><link rel="stylesheet" href="/site-assets/chronicles.css">
    </head><body class="book journal"><main><nav><a href="{home}">← Mordeviel</a>
    <a href="{tr('/roles','/en/roles')}">{tr('Grimoire','Cards')}</a>
    <a href="{current(1-lang)}">{tr('EN','FR')}</a></nav>{body}</main></body></html>""", headers=headers)
