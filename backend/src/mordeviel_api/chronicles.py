"""Bilingual strategy guides. Artwork is restricted to public Classic cards."""
import json
from html import escape

from fastapi import HTTPException
from fastapi.responses import HTMLResponse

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


def path(lang, index=None):
    return BASE[lang] + ("" if index is None else "/" + GUIDES[index][1][lang][0])


def art(index):
    return "/site-assets/role-" + GUIDES[index][0] + ".webp"


def render(origin, headers, lang, slug=None):
    def tr(fr, en):
        return (fr, en)[lang]

    def teaser(i):
        _, headline, intro, *_ = GUIDES[i][1][lang]
        return f"""<a class="entry" href="{path(lang,i)}">
        <img src="{art(i)}" alt="" loading="lazy"><div><small>0{i+1} / 05</small>
        <h2>{escape(headline)}</h2><p>{escape(intro)}</p></div></a>"""

    home = tr("/", "/en")
    rules = tr("/regles", "/en/rules")
    idx = None
    title = NAME[lang]
    desc = tr("Cinq guides pour organiser une partie, mener le conseil et survivre à la nuit.",
              "Five guides to hosting a game, leading the council and surviving the night.")
    schema = ""
    image = "/site-assets/logo.png"
    if slug is None:
        body = f'<h1>{title}</h1><p>{desc}</p>' + "".join(teaser(i) for i in range(len(GUIDES)))
    else:
        idx = next((i for i, (_, pair) in enumerate(GUIDES) if pair[lang][0] == slug), None)
        if idx is None:
            raise HTTPException(404)
        role, pair = GUIDES[idx]
        _, title, desc, *sections = pair[lang]
        image = art(idx)
        data = {"@context": "https://schema.org", "@type": "Article",
                "headline": title, "description": desc, "image": origin + image,
                "inLanguage": tr("fr", "en"), "mainEntityOfPage": origin + path(lang, idx),
                "isPartOf": {"@type": "CollectionPage", "url": origin + BASE[lang]}}
        schema = '<script type="application/ld+json">' + json.dumps(data).replace("<", r"\u003c") + '</script>'
        lessons = "".join(f"<h2>{escape(h)}</h2><p>{escape(p)}</p>" for h,p in sections)
        reference = tr("/roles/", "/en/roles/") + role if idx < 3 else rules
        ref_text = tr("Voir la carte", "View card") if idx < 3 else tr("Règles du jeu", "Game rules")
        body = f"""<article><small><a href="{BASE[lang]}">{NAME[lang]}</a> · 0{idx+1}</small>
        <h1>{escape(title)}</h1><p class="intro">{escape(desc)}</p>
        <img class="art" src="{image}" alt="{escape(tr('Carte Classique de Mordeviel','Classic Mordeviel card'))}">
        {lessons}<footer><a href="{reference}">{ref_text}</a>
        <a href="{home}#jouer">{tr('Jouer à Mordeviel','Play Mordeviel')} →</a></footer></article>
        <small>{tr('À lire ensuite','Read next')}</small>{teaser((idx+1) % len(GUIDES))}"""
    url = origin + path(lang, idx)
    headline = escape(title + (" | Mordeviel" if idx is not None else ""))
    return HTMLResponse(f"""<!doctype html><html lang="{tr('fr','en')}"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{headline}</title><meta name="description" content="{escape(desc)}">
    <link rel="canonical" href="{url}">
    <link rel="alternate" hreflang="fr" href="{origin}{path(0,idx)}">
    <link rel="alternate" hreflang="en" href="{origin}{path(1,idx)}">
    <meta property="og:type" content="{'article' if idx is not None else 'website'}">
    <meta property="og:title" content="{headline}"><meta property="og:description" content="{escape(desc)}">
    <meta property="og:url" content="{url}"><meta property="og:image" content="{origin}{image}">
    {schema}<link rel="stylesheet" href="/site-assets/site.css">
    <link rel="stylesheet" href="/site-assets/grimoire.css"><link rel="stylesheet" href="/site-assets/chronicles.css">
    </head><body class="book journal"><main><nav><a href="{home}">← Mordeviel</a>
    <a href="{tr('/roles','/en/roles')}">{tr('Grimoire','Cards')}</a>
    <a href="{path(1-lang,idx)}">{tr('EN','FR')}</a></nav>{body}</main></body></html>""", headers=headers)
