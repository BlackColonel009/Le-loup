"""Règles classiques issues du Codex Flutter."""
ROLES = {
    "villageois": [
        "Villageois",
        "Village",
        "Jour",
        "Sans pouvoir nocturne, débattez et votez pour démasquer les loups.",
        "Votre force repose sur l’observation, les échanges et le vote. En règles classiques, aucun pouvoir ne bloque spécialement votre parole."
    ],
    "loup-garou": [
        "Loup-Garou",
        "Loups-Garous",
        "Nuit",
        "Chaque nuit, choisissez une victime avec la meute. Sans accord unanime, personne n’est dévoré.",
        "Tous les loups vivants doivent confirmer la même cible avant la fin du temps imparti. Un désaccord ou une réponse manquante annule l’attaque. Le MDJ peut suspendre le temps en cas de coupure."
    ],
    "voyante": [
        "Voyante",
        "Village",
        "Nuit",
        "Chaque nuit, découvrez le rôle exact d’un autre joueur.",
        "Le MDJ choisit l’ordre des appels nocturnes. Le résultat est connu uniquement de vous et du MDJ. Le réglage « camp uniquement », s’il est choisi, doit être annoncé au Codex avant la partie."
    ],
    "sorciere": [
        "Sorcière",
        "Village",
        "Nuit",
        "Vous possédez deux potions, chacune utilisable une fois : Vie — sauvez la victime des loups, même vous-même. Mort — éliminez un joueur. Vous pouvez utiliser les deux la même nuit.",
        "Vous agissez après la résolution de la chasse et ne voyez la victime principale que tant que votre potion de vie est disponible. Chaque potion est utilisable une seule fois dans la partie. La potion de vie empêche la mort : elle ne ressuscite pas un joueur déjà éliminé. Vous pouvez vous sauver et utiliser les deux potions la même nuit. La potion de vie annule aussi une infection visant cette victime."
    ],
    "chasseur": [
        "Chasseur",
        "Village",
        "À votre mort",
        "À votre mort, quelle qu’en soit la cause, éliminez un autre joueur encore vivant.",
        "Si vous mourez la nuit, le tir est résolu au réveil, après l’annonce des morts. Au vote du jour, vous tirez avant la nuit suivante. La victoire est vérifiée après les réactions. Votre cible doit être encore vivante. Vous ne tirez pas si votre pouvoir a été perdu à cause de l’Ancien."
    ],
    "petite-fille": [
        "Petite Fille",
        "Village",
        "Pendant l’éveil des loups",
        "Une fois par nuit, pendant l’éveil de la meute, tentez de capter un murmure anonyme.",
        "Un message déjà écrit par la meute est révélé sans son auteur. Une tentative sur trois vous fait repérer : votre identité est alors communiquée uniquement aux loups. Si la meute n’a encore rien écrit, vous ne captez rien ; la tentative reste consommée. Ce mécanisme fonctionne aussi en local."
    ],
    "voleur-metamorphe": [
        "Voleur / Métamorphe",
        "Village",
        "Début de partie",
        "Une fois, avant les autres appels de la première nuit, échangez les rôles de deux joueurs.",
        "Une fois au début de la première nuit, échangez deux cartes, éventuellement la vôtre. Les deux joueurs reçoivent une notification privée et suivent leur nouvelle carte. Cet appel précède Cupidon et les autres pouvoirs. Il s’agit de la variante Métamorphe de Mordeviel ; aucune réserve de cartes n’est utilisée."
    ],
    "cupidon": [
        "Cupidon",
        "Village",
        "Première nuit",
        "La première nuit, désignez deux amoureux dont les destins seront liés.",
        "Les amoureux se reconnaissent discrètement. Chaque mort entraîne celle du partenaire, puis les réactions éventuelles du Chasseur. Si leurs camps actuels sont opposés, ils gagnent ensemble en restant les deux derniers survivants. Sinon, ils conservent leur objectif de camp. Cupidon peut se choisir lui-même."
    ],
    "salvateur": [
        "Salvateur / Gardien",
        "Village",
        "Nuit",
        "Chaque nuit, protégez un joueur contre l’attaque de la meute, sans viser la même personne deux nuits de suite.",
        "Vous pouvez vous protéger vous-même, sans reprendre la cible de la nuit précédente. La protection doit être choisie avant la chasse. Elle bloque la victime commune et l’attaque supplémentaire de l’Alpha, mais pas le poison ni l’attaque personnelle du Loup Blanc."
    ],
    "ancien": [
        "Ancien",
        "Village",
        "Protection passive",
        "Vous survivez à la première attaque de la meute. Votre élimination par le village fait perdre leurs pouvoirs aux rôles villageois.",
        "Votre première attaque mortelle de la meute est absorbée. Une élimination directe par le vote, le poison ou le Chasseur supprime les pouvoirs des rôles encore dans le camp Village. Une mort de chagrin n’entraîne pas cette sanction. Les rôles solitaires et les joueurs infectés conservent leurs pouvoirs."
    ],
    "bouc-emissaire": [
        "Bouc émissaire",
        "Village",
        "Égalité au vote",
        "Si plusieurs choix arrivent à égalité en tête du vote, vous êtes éliminé à leur place.",
        "Exemple : Alice et Bob reçoivent chacun 3 voix, sans autre choix au-dessus. C'est vous qui êtes éliminé, même si personne n'a voté contre vous. Une égalité en tête entre un joueur et le vote blanc déclenche aussi ce pouvoir. Si personne ne vote, vous ne mourez pas. Après toute élimination par le vote, choisissez parmi les survivants ceux qui pourront voter le jour suivant : eux seuls voteront, les autres pourront toujours discuter. Confirmer une liste vide signifie que personne ne votera ce jour-là. Passer conserve les droits de vote habituels. Cette restriction dure un seul jour. Si l'Ancien a déjà fait perdre les pouvoirs du Village, ce pouvoir ne s'applique plus."
    ],
    "grand-mechant-loup": [
        "Grand Méchant Loup / Alpha",
        "Loups-Garous",
        "Nuit",
        "Vous chassez avec la meute et pouvez désigner une seconde victime tant qu’aucun membre de la meute n’est mort.",
        "Vous votez et discutez avec la meute. Après sa chasse, désignez une seconde cible distincte et extérieure à la meute. Aucune attaque commune ne permet aucune attaque supplémentaire. La première mort d’un membre de la meute supprime ce bonus pour le reste de la partie."
    ],
    "loup-blanc": [
        "Loup Blanc / Solitaire",
        "Solitaire",
        "Nuit",
        "Vous rejoignez les loups pendant leur chasse, mais votre objectif est de rester le dernier survivant.",
        "Vous participez à la chasse et au chat des loups. Pendant les nuits 2, 4, 6… vous pouvez choisir un autre membre de la meute comme victime personnelle. Vous gagnez uniquement comme dernier survivant. Votre présence empêche une victoire de la meute par simple majorité."
    ],
    "pere-des-loups": [
        "Père des Loups",
        "Loups-Garous",
        "Après la chasse de la meute",
        "Une fois par partie, remplacez la mort de la victime de la meute par une infection.",
        "Une fois par partie, remplacez la mort de la victime commune par une infection. La cible rejoint la meute au début de la nuit suivante, si elle vit encore. Elle conserve sa carte et ses pouvoirs, mais suit désormais l’objectif de la meute. La potion de vie annule cette infection ; la charge reste consommée. Une cible protégée par le Salvateur ne peut pas être infectée."
    ],
    "idiot-du-village": [
        "Idiot du Village",
        "Village",
        "Vote du jour",
        "Si le vote du village vous condamne, votre rôle est révélé et vous êtes gracié, mais vous perdez le droit de voter.",
        "Votre première condamnation par le vote révèle votre rôle et vous laisse en vie, mais vous retire définitivement le droit de vote. Vous pouvez encore discuter et être éliminé ensuite. Cette grâce ne protège ni des morts nocturnes ni des autres pouvoirs, et disparaît si l’Ancien a privé le Village de ses pouvoirs."
    ],
    "joueur-de-flute": [
        "Joueur de Flûte",
        "Solitaire",
        "Nuit",
        "Chaque nuit, charmez jusqu’à deux autres joueurs encore vivants et non charmés.",
        "Choisissez deux autres survivants non charmés, ou un seul s’il n’en reste qu’un. Les joueurs charmés se reconnaissent discrètement. Vous gagnez immédiatement lorsque tous les autres survivants sont charmés. Vous ne vous charmez jamais vous-même. Si vous êtes infecté, votre objectif devient celui de la meute."
    ],
    "ange": [
        "Ange",
        "Solitaire",
        "Premier vote du village",
        "Votre objectif est d’être éliminé par le premier vote du village pour gagner immédiatement.",
        "Être condamné directement au premier vote vous fait gagner, après résolution des réactions à cette élimination. Mourir de nuit ou de chagrin ne remplit pas cet objectif. Si vous survivez au premier scrutin sans gagner, vous devenez Simple Villageois. Aucun rôle puissant ne remplace cette transformation dans cette édition."
    ],
    "deux-soeurs": [
        "Deux Sœurs",
        "Village",
        "Première nuit",
        "Vous connaissez votre sœur, une alliée du Village au début de la partie.",
        "Les deux cartes sont ajoutées ensemble. À leur appel pendant la première nuit, les Sœurs se reconnaissent discrètement. Elles débattent et votent normalement, sans chat privé permanent. La mort de l’une ne tue pas l’autre. Si une Sœur est infectée, l’autre ne reçoit aucune notification : leur confiance peut être trompée."
    ],
    "sulfuron-le-fourbe": [
        "Sulfuron · Le Fourbe",
        "Solitaire",
        "Nuit",
        "Choisissez un Bluff une nuit sur deux ou révélez une carte pour voler une vie si les loups ou le prochain vote éliminent sa cible.",
        "Vous gagnez seul si vous êtes vivant et qu’il ne reste avec vous que des membres du camp Village. À chaque appel nocturne, choisissez un seul pouvoir, ou passez. Le Bluff : choisissez un autre joueur vivant. Sa carte annoncée au village est fausse dans 90 % des cas et vraie dans 10 % des cas. Vous devez attendre deux nuits entre deux Bluffs. Le Bluff ne change jamais les véritables rôles. La Révélation-piège : le jeu tire au hasard un autre survivant et montre sa vraie carte à tous, sans vous identifier. Si les loups tuent la cible avant le prochain scrutin ou si ce scrutin l’élimine, sa carte brûle et vous gagnez une vie. Le piège expire à la fin de ce scrutin. Les vies se cumulent. Une vie est automatiquement consommée pour ressusciter après une attaque de la meute. En Classique, elles ne protègent jamais du vote, du poison, du tir du Chasseur ou de la mort des amoureux. En partie mixte, seule l’édition de votre propre carte détermine vos protections supplémentaires."
    ]
}
