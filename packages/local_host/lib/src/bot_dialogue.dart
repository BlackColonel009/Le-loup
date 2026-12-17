import 'dart:math';
import 'chat_stickers.g.dart';
import 'player_mentions.dart';

enum BotTemperament { prudent, theatrical, playful, direct }

class BotPersona {
  const BotPersona(
    this.name,
    this.gender, {
    this.temperament = BotTemperament.prudent,
  });
  final String name, gender;
  final BotTemperament temperament;
  bool get feminine => gender == 'female';
  static BotPersona forIndex(int index) {
    const names = [
      'Léa',
      'Hugo',
      'Nora',
      'Malik',
      'Inès',
      'Oscar',
      'Jade',
      'Émile',
      'Awa',
      'Noé',
      'Maya',
      'Adam',
      'Rose',
      'Léo',
      'Sara',
      'Jules',
      'Emma',
      'Yanis',
      'Lina',
      'Louis',
    ];
    return BotPersona(
      'Bot ${names[(index - 1) % names.length]} $index',
      index.isOdd ? 'female' : 'male',
      temperament:
          BotTemperament.values[(index - 1) % BotTemperament.values.length],
    );
  }
}

/// Editable first dialogue catalogue. No string claims knowledge of secret roles.
const botReplies = <String, List<String>>{
  'accuse': [
    'Je pense que tu pourrais être le loup. Tu nous expliques ton raisonnement ?',
    'Ton attitude m’intrigue. Pourquoi devrais-je te faire confiance ?',
    'Je garde un œil sur toi pour ce vote. Tu suspectes qui ?',
  ],
  'silent': [
    'Tu es resté discret aujourd’hui. Tu as une piste à partager ?',
    'On ne t’a pas encore beaucoup entendu. Que penses-tu du vote ?',
  ],
  'me': [
    'Oui, toi ! Tu es louche. 😏',
    'Oui, je te parle ! Convaincs-moi que je me trompe.',
    'Toi, oui. Mais je t’écoute avant de décider.',
  ],
  'why': [
    'C’est un soupçon, pas une preuve. Tu peux défendre ton choix ?',
    'Je compare les prises de parole et les votes. Et toi, quel est ton argument ?',
    'Je préfère poser la question que suivre le village les yeux fermés.',
  ],
  'counter': [
    'Si j’étais un loup, je choisirais peut-être mieux mes accusations… 😏',
    'Qu’est-ce qui te fait dire cela ?',
    'Ah bon ? Explique ton accusation, je t’écoute.',
    'Je suis {sure} de mon raisonnement, mais je peux encore changer d’avis.',
  ],
  'deny': [
    'Je note ta défense. Donne-nous plutôt un argument concret.',
    'Tout le monde peut dire ça ! Qui te semble suspect ?',
    'Je ne suis pas encore {convaincu}. Explique-moi ton vote.',
  ],
  'greeting': [
    'Salut ! Je suis {pret} pour le conseil. Tu suspectes qui ?',
    'Je t’écoute. On essaie de démêler les pistes ensemble ?',
  ],
  'thanks': ['Avec plaisir ! Gardons les yeux ouverts. 🐺'],
  'insult': [
    '🤣 Toi, tu ne passeras sûrement pas la nuit ! Je te réserve aux loups parmi nous… je plaisante !',
    '😂 Quelle répartie ! Garde cette énergie pour convaincre le village.',
  ],
  'fallback': [
    'Je t’écoute, mais précise ton idée : tu accuses qui et pourquoi ?',
    'Intéressant… tu peux expliquer ce qui te fait penser ça ?',
    'Je suis {curieux} de connaître ton raisonnement.',
  ],
};

const _freeReplies = <String, List<String>>{
  'greeting_again': [
    'Toujours là 😄 Quoi de neuf depuis tout à l’heure ?',
    'Je t’écoute ! Tu as une histoire à raconter au village ?',
    'On se retrouve 😄 Alors, comment se passe ta partie ?',
  ],
  'preference': [
    'J’aime le suspense des votes : un seul argument peut tout changer. Et toi ?',
    'Ce que je préfère, c’est entendre les théories du village 😄 Tu aimes enquêter ou bluffer ?',
    'Les retournements de situation ! Ici, je me méfie même des soirées tranquilles 🐺',
    'J’aime comparer les votes et les explications. Tu as déjà eu une belle surprise en partie ?',
    'Le mélange entre pouvoirs et discussions me plaît. Tu préfères quelle édition ?',
  ],
  'favorite_role': [
    'La Voyante est intéressante : trouver un indice sans trop se dévoiler, quel défi ! Et toi ?',
    'Le Salvateur me plaît : choisir qui protéger peut changer une nuit entière.',
    'Le Loup Blanc a un objectif redoutable. Je parle de mes goûts, pas de ma carte actuelle 😄',
    'La Sorcière donne des choix difficiles. Toi, tu préfères quel rôle ?',
  ],
  'opinion': [
    'Le meilleur moment, pour moi, c’est quand une discussion retourne le vote. Ton avis ?',
    'Les rôles donnent des pistes, mais les échanges font vivre le village 😄',
    'J’aime quand chacun défend ses idées. Même une petite partie peut être pleine de surprises.',
  ],
  'game_tip': [
    'Compare les votes et les explications, puis demande ce qui a changé. Un soupçon reste un soupçon !',
    'Garde ton objectif de rôle en tête et prends le temps de lire les appels du MDJ.',
    'Pose une question précise au conseil. Parfois, une réponse apprend plus qu’une accusation.',
  ],
  'why_preference': [
    'Parce que les discussions peuvent renverser la partie, même sans nouveau pouvoir 😄',
    'J’aime ce mélange de doute et de stratégie. On doit écouter avant de se décider.',
    'Les choix des joueurs rendent chaque partie différente. Et toi, qu’est-ce qui te plaît ?',
  ],
  'greeting': [
    'Salut ! Ça fait plaisir de te voir au village 😄 Comment tu vas ?',
    'Coucou ! Je suis {pret} pour l’aventure. Et toi, la forme ?',
    'Bonsoir ! Installe-toi, on peut discuter en attendant nos appels.',
    'Bienvenue au village 😄 Tu joues souvent ici ?',
    'Hello ! Une nouvelle tête près du feu. Comment se passe ta soirée ?',
  ],
  'wellbeing': [
    'Ça va bien, merci ! Un peu de suspense, mais je tiens le coup 😄 Et toi ?',
    'Je suis {pret} pour la suite ! Tu passes une bonne soirée ?',
  ],
  'positive': [
    'Tant mieux 😄 Qu’est-ce que tu préfères dans cette partie ?',
    'Ça fait plaisir ! Profitons du calme tant qu’il dure 🐺',
  ],
  'negative': [
    'Ah mince ! J’espère que la suite de la partie te changera les idées.',
    'On reste ensemble au village 😄 Tu veux en parler ?',
  ],
  'laugh': ['😂 Ton rire est contagieux !', '🤣 On ne s’ennuie pas avec toi !'],
  'thanks': ['Avec plaisir 😄', 'Pas de souci !'],
  'why': [
    'Je réagissais à ton message 😄 Dis-moi ce que tu aimerais que je précise.',
    'Je cherche simplement à faire connaissance. Tu joues souvent ici ?',
  ],
  'why_teasing': [
    'Je te taquine 😄 Aucun pouvoir de prédiction ici, les loups gardent leurs secrets.',
    'C’était une plaisanterie ! Je suis {curieux} de savoir ce que tu en penses.',
  ],
  'counter': [
    'Moi, un loup ? 😂 Tu me feras ta défense au conseil !',
    'Tu commences déjà l’enquête ? Gardons les accusations pour le vote 😏',
  ],
  'me': ['Oui, toi 😄 Je te parlais !', 'Toi, bien sûr ! Comment tu vas ?'],
  'deny': ['D’accord 😄 Je te taquinais seulement !'],
  'insult': [
    '🤣 Toi, tu ne passeras sûrement pas la nuit ! Je te réserve aux loups parmi nous… je te taquine !',
    '😂 Tu me cherches ! Je vais demander aux loups de garder une place pour toi… pour le dîner du village, évidemment !',
    '🤣 Quelle douceur ! Tu devrais garder un peu de cette énergie pour le conseil.',
    '😂 Avec cette répartie, tu vas faire fuir les loups avant le lever du jour !',
    '😂 Je ris, mais je retiens la taquinerie ! On verra qui convaincra le village !',
  ],
  'fallback': [
    'Je suis {curieux} : tu peux m’en dire un peu plus ?',
    'Raconte 😄 Qu’est-ce que tu veux dire par là ?',
  ],
};

const _freeTemperamentReplies = <BotTemperament, Map<String, List<String>>>{
  BotTemperament.prudent: {
    'wellbeing': [
      'Ça va, je prends mes marques. Et toi ?',
      'Plutôt bien. Tu fais confiance à quelqu’un ici ?',
    ],
    'thanks': [
      'Avec plaisir. On garde les yeux ouverts ?',
      'De rien, on se serre les coudes.',
    ],
    'greeting': ['Bonsoir ! Je préfère écouter avant de me faire une idée.'],
    'icebreaker': [
      'Tu préfères observer les votes ou poser des questions au conseil ?',
      'Quel détail te mettrait en confiance dans cette partie ?',
    ],
  },
  BotTemperament.theatrical: {
    'wellbeing': [
      'Le cœur bat un peu vite… et le tien ?',
      'Ça ira tant que le feu reste allumé. Et toi ?',
    ],
    'thanks': [
      'À charge de revanche, au prochain clair de lune !',
      'Que la nuit te soit douce !',
    ],
    'greeting': [
      'Bonsoir… la forêt semble bien calme ce soir. Pour combien de temps ?',
    ],
    'icebreaker': [
      'À ton avis, qui autour du feu garde le mieux ses secrets ?',
      'Si la nuit pouvait révéler un indice, lequel aimerais-tu découvrir ?',
    ],
  },
  BotTemperament.playful: {
    'wellbeing': [
      'En pleine forme, même mes soupçons ont la pêche 😂 Et toi ?',
      'Je tiens le coup avec une soupe et zéro certitude 😄 Et toi ?',
    ],
    'thanks': [
      'Je prends les pourboires en Lunes 😂',
      'Avec plaisir, ça fera deux patates 😄',
    ],
    'greeting': ['Coucou ! J’espère que tu as apporté ta meilleure théorie 😄'],
    'icebreaker': [
      'Question très sérieuse : qui survivrait le mieux sans la Voyante ?',
      'Tu préfères démasquer un loup ou réussir un bluff mémorable ?',
    ],
  },
  BotTemperament.direct: {
    'wellbeing': ['Ça roule. Et toi ?', 'En forme. On fait équipe ?'],
    'thanks': ['De rien. À toi de jouer !', 'Pas de souci, on avance.'],
    'greeting': [
      'Salut. Tu as déjà un suspect ou tu attends les premiers indices ?',
    ],
    'icebreaker': [
      'Quel rôle peut le plus changer l’issue de cette partie, selon toi ?',
      'Tu as une piste à défendre au conseil ?',
    ],
  },
};

const _temperamentReplies = <BotTemperament, Map<String, List<String>>>{
  BotTemperament.prudent: {
    'accuse': [
      'Je préfère rester prudente, mais tes votes m’interpellent.',
      'J’ai un doute sur toi, sans preuve formelle. Tu peux nous éclairer ?',
      'Je compare les prises de parole avant de me décider.',
    ],
    'silent': [
      'Tu es resté discret aujourd’hui. As-tu une piste à partager ?',
      'Je ne veux pas tirer de conclusion trop vite, mais on t’a peu entendu.',
    ],
    'why': [
      'C’est une impression, pas une certitude. Qu’en penses-tu ?',
      'Je peux me tromper. Quel élément te semble le plus important ?',
    ],
    'counter': [
      'Je prends note de ta défense. Qu’est-ce qui t’a fait penser cela ?',
      'Tu as peut-être raison de me questionner. Regardons les faits.',
    ],
    'deny': [
      'Je t’entends. Essayons de comparer nos arguments calmement.',
      'D’accord, je garde ça en tête. Qui te paraît le plus suspect ?',
    ],
    'fallback': [
      'Je reste {curieux} : quel détail te fait penser cela ?',
      'Je préfère vérifier avant de voter. Tu peux préciser ?',
    ],
  },
  BotTemperament.theatrical: {
    'accuse': [
      'Un étrange pressentiment plane autour de tes votes… que nous caches-tu ?',
      'Le village retient son souffle : ton attitude mérite des explications.',
      'Les ombres s’allongent, et tes silences aussi. Qu’as-tu à dire ?',
    ],
    'silent': [
      'Le silence pèse lourd au conseil… veux-tu enfin livrer ta piste ?',
      'Même les hiboux t’ont davantage entendu que nous aujourd’hui !',
    ],
    'why': [
      'Le doute est une brume, pas une preuve. Aide-nous à y voir clair.',
      'Chaque vote laisse une trace. Quelle est la tienne ?',
    ],
    'counter': [
      'Belle accusation ! Mais le conseil n’a pas encore rendu son verdict.',
      'Tu retournes la scène contre moi ? Défends donc ton intuition !',
    ],
    'deny': [
      'Ta défense est entendue. Le village attend maintenant des indices.',
      'Les mots sont posés. Qui désignes-tu à ton tour ?',
    ],
    'greeting': [
      'Le conseil est ouvert ! Qui fera trembler le village ce soir ?',
      'Habitants, les langues se délient… quelle est ta piste ?',
    ],
    'fallback': [
      'Une nouvelle piste se dessine… peux-tu nous en dire davantage ?',
      'Le village t’écoute. Quel mystère veux-tu éclaircir ?',
    ],
  },
  BotTemperament.playful: {
    'accuse': [
      'Je ne t’accuse pas… je pose juste une question très insistante 😏',
      'Tes votes ont un petit goût de mystère. Tu nous racontes ?',
      'Je garde un œil sur toi — enfin, deux, par précaution !',
    ],
    'silent': [
      'Tu joues à cache-cache avec le conseil ? On t’écoute !',
      'Même mon chat a donné son avis avant toi. Alors, ta piste ?',
    ],
    'why': [
      'Bonne question ! Mon indice tient dans tes votes… tu en penses quoi ?',
      'Parce que mon instinct de village s’agite. Et le tien ?',
    ],
    'counter': [
      'Moi, un loup ? Voilà une drôle de chasse aux suspects !',
      'Tu me soupçonnes ? Je vais devoir soigner ma défense alors 😄',
    ],
    'deny': [
      'Noté ! Mais il va falloir plus qu’un « c’est pas moi » 😉',
      'Je te crois… à moitié. Qui d’autre a l’air louche ?',
    ],
    'greeting': [
      'Salut ! On démêle les soupçons avant que le village s’endorme ?',
      'Coucou ! Alors, qui a les oreilles qui frémissent aujourd’hui ?',
    ],
    'thanks': ['Avec plaisir ! Gardons l’œil ouvert 😄'],
    'fallback': [
      'Je t’écoute ! Donne-moi un nom et un indice, et on enquête.',
      'Hmm… développe, détective. Qu’est-ce qui t’a mis la puce à l’oreille ?',
    ],
  },
  BotTemperament.direct: {
    'accuse': [
      'Je pense que tu pourrais être un loup. Explique tes votes.',
      'Tu es mon principal suspect pour l’instant. Que réponds-tu ?',
      'Je voterais contre toi. Quel est ton argument ?',
    ],
    'silent': [
      'Tu as peu parlé. Donne-nous ta piste avant le vote.',
      'Tu n’as pas encore défendu ton choix. Pourquoi ?',
    ],
    'why': [
      'Tes votes ne sont pas cohérents avec tes explications. Tu réponds ?',
      'Je n’ai pas de preuve. Dis-moi pourquoi tu as voté ainsi.',
    ],
    'counter': [
      'Tu peux me soupçonner. Quel fait te fait conclure ça ?',
      'D’accord, défends ton accusation avec un élément concret.',
    ],
    'deny': [
      'Dire que tu es innocent ne suffit pas. Qui suspectes-tu ?',
      'J’ai entendu. Maintenant, donne un argument vérifiable.',
    ],
    'greeting': [
      'Le conseil commence. Qui est ton suspect et pourquoi ?',
      'Allons droit au but : que révèlent les votes ?',
    ],
    'fallback': [
      'Précise ta pensée : qui suspectes-tu, et sur quel indice ?',
      'Je t’écoute. Donne un nom et explique ton raisonnement.',
    ],
  },
};

String normalizeBotText(String text) {
  var value = text.toLowerCase().replaceAll('’', "'");
  const accents = {
    'à': 'a',
    'â': 'a',
    'ä': 'a',
    'é': 'e',
    'è': 'e',
    'ê': 'e',
    'ë': 'e',
    'î': 'i',
    'ï': 'i',
    'ô': 'o',
    'ö': 'o',
    'ù': 'u',
    'û': 'u',
    'ü': 'u',
    'ç': 'c',
  };
  accents.forEach((from, to) {
    value = value.replaceAll(from, to);
  });
  return value;
}

String botIntent(String text) {
  final t = normalizeBotText(text);
  bool has(String pattern) => RegExp(pattern).hasMatch(t);
  if (has(
    r'\b(con|conne|connard|connasse|idiot|idiote|imbecile|debile|nul|nulle|salaud|salope|stupide|abruti|abrutie|tg|ta gueule|ferme la)\b',
  )) {
    return 'insult';
  }
  if (has(r'\b(role|carte|personnage)\b') && has(r'aim|prefer|favori'))
    return 'favorite_role';
  if (has(r'\b(aim\w*|prefer\w*|kiff\w*)\b') &&
      has(r'\b(jeu|mordeviel|partie|quoi|ici)\b'))
    return 'preference';
  if (has(r'\b(avis|penses?|opinion)\b') && has(r'\b(jeu|mordeviel|partie)\b'))
    return 'opinion';
  if (has(r'\b(conseil|astuce|comment jouer)\b') && !has(r'\b(vote|village)\b'))
    return 'game_tip';
  if (has(r'\b(toi|tu|t.es)\b.{0,35}\bloup\b|\bloup\b.{0,20}\b(toi|tu)\b')) {
    return 'counter';
  }
  if (has(r'\b(pas bien|pas la forme|ca va pas|triste|fatigue|fatiguee|non)\b'))
    return 'negative';
  if (has(r'\b(ca va|comment vas|comment tu vas|la forme|et toi)\b'))
    return 'wellbeing';
  if (has(r'\b(oui|bien|super|nickel|tranquille|ca roule)\b'))
    return 'positive';
  if (has(r'\b(mdr|ptdr|lol|haha|hahaha)\b|😂|🤣')) return 'laugh';
  if (has(r'\b(pourquoi|preuve|preuves|explique|comment)\b')) return 'why';
  if (has(r'\b(pas moi|innocent|innocente|pas le loup)\b')) return 'deny';
  if (has(r'\bmoi\b')) return 'me';
  if (has(r'\b(salut|bonjour|bonsoir|coucou|cc|hello|hey)\b'))
    return 'greeting';
  if (has(r'\bmerci\b')) return 'thanks';
  return 'fallback';
}

// Only whole, simple turns bypass inference. "Salut, pourquoi tu votes ?"
// must never be treated as a greeting alone.
String? quickBotIntent(String text, String botName) {
  final body = normalizeBotText(text)
      .replaceAll('@' + normalizeBotText(botName), '')
      .replaceAll(RegExp(r'[.,!?…\s]+'), ' ')
      .trim();
  if (RegExp(
    r'^(salut|bonjour|bonsoir|coucou|cc|hello|hey|yo)( tout le monde| a tous| le village| les amis)?$',
  ).hasMatch(body))
    return 'greeting';
  if (RegExp(
    r'^((salut|cc|hey|bonjour|coucou) )?(ca va( bien)?|comment (tu vas|vas tu)|la forme|et toi|cv)$',
  ).hasMatch(body))
    return 'wellbeing';
  if (RegExp(r'^(merci( beaucoup)?|mercii+|thx)$').hasMatch(body))
    return 'thanks';
  if (RegExp(r'^(mdr+|ptdr+|lol|(?:ha){2,}|[🤣😂 ]+)$').hasMatch(body))
    return 'laugh';
  return null;
}

/// Public conversation memory shared by a table, kept across council resets.
class BotDialogueMemory {
  // Public quotes only. No private state, persistence or cross-channel history.
  final _quotes =
      <(String, String), List<({String id, String text, int night})>>{};
  final _observed = <String>{};
  final _accusations = <(String, String), int>{};
  String? _latest;

  void observeChat(Map game) {
    final rows = game['day_messages'] as List? ?? [];
    if (rows.isEmpty || rows.last is! Map || rows.last['id'] == _latest) return;
    _latest = rows.last['id'] as String?;
    final messages = rows.whereType<Map>();

    for (final row in messages) {
      final id = row['id'], author = row['author'], body = row['text'];
      if (id is! String ||
          author is! String ||
          body is! String ||
          !_observed.add(id))
        continue;
      if (_observed.length > 300) _observed.remove(_observed.first);
      if (body.startsWith('[[sticker:')) continue;
      final channel = row['context'] ?? game['chat_context'] ?? 'council';
      if (channel != 'free' && channel != 'council') continue;
      if (channel == 'council' && game['night'] is int) {
        final players = (game['players'] as List? ?? []).whereType<Map>();
        final targets = mentionedPlayers(body, players);
        if (targets.isEmpty && row['reply_author'] is String) {
          targets.add(row['reply_author'] as String);
        }
        if (targets.length == 1 &&
            players.any((p) => p['id'] == author && p['is_bot'] != true)) {
          final nick = players
              .where((p) => p['id'] == targets.single)
              .firstOrNull?['nickname'];
          final plain = normalizeBotText(
            body,
          ).replaceAll('@' + normalizeBotText('$nick'), '').trim();
          if (RegExp(
            r"^(c'est toi (le loup|la louve)|tu es (le loup|la louve)|je t'accuse|je te suspecte)[.! ]*$",
          ).hasMatch(plain)) {
            _accusations[(author, targets.single)] = game['night'] as int;
          }
        }
      }
      final history = _quotes.putIfAbsent(('$channel', author), () => []);
      history.add((
        id: id,
        text: String.fromCharCodes(body.runes.take(110)),
        night: game['night'] as int? ?? 0,
      ));
      if (history.length > 12) history.removeAt(0);
    }
  }

  int? accusationNight(String author, String bot) =>
      _accusations[(author, bot)];

  List<Map<String, String>> recall(
    String channel,
    String human,
    String bot,
    Set<String> exclude,
  ) {
    final result = <Map<String, String>>[];
    for (final speaker in [human, bot]) {
      final history = _quotes[(channel, speaker)];
      if (history == null) continue;
      final older = history.reversed
          .where((q) => !exclude.contains(q.id))
          .toList();
      if (older.isEmpty) continue;
      final relevant = older
          .skip(1)
          .where(
            (q) => RegExp(
              r'\b(loup|suspecte?|accuse|vote|defends|innocent)\b',
            ).hasMatch(normalizeBotText(q.text)),
          )
          .firstOrNull;
      for (final item in [
        older.first,
        if (speaker == human && older.length > 1) relevant ?? older[1],
      ]) {
        result.add({
          'pseudo': speaker == human ? 'joueur' : 'toi',
          'message': item.text,
          'nuit': '${item.night}',
        });
      }
    }
    return result;
  }

  final welcomedHumans = <String>{};
  final answeredMessages = <String>{};
  final claimedReplies = <String>{};
  final lastSpeaker = <String, String>{};
  final lastReply = <String, DateTime>{};
  final _seenHumanMessages = <String>{};
  final _lastHumanActivity = <String, DateTime>{};
  final _initiatedChats = <String>{};

  void observeHumanMessage(String scope, String messageId, DateTime now) {
    if (!_seenHumanMessages.add('$scope:$messageId')) return;
    _lastHumanActivity[scope] = now;
    if (_seenHumanMessages.length > 1000) {
      _seenHumanMessages.remove(_seenHumanMessages.first);
    }
  }

  void noteHumanPresent(String scope, DateTime now) {
    _lastHumanActivity.putIfAbsent(scope, () => now);
  }

  DateTime? idleSince(String scope) => _lastHumanActivity[scope];

  bool claimInitiative(String scope) {
    if (!_initiatedChats.add(scope)) return false;
    if (_initiatedChats.length > 500) {
      _initiatedChats.remove(_initiatedChats.first);
    }
    return true;
  }

  bool claimReply(String messageId) {
    if (!claimedReplies.add(messageId)) return false;
    if (claimedReplies.length > 500) {
      claimedReplies.remove(claimedReplies.first);
    }
    return true;
  }

  void replied(String human, String bot, String message, DateTime now) {
    welcomedHumans.add(human);
    answeredMessages.add(message);
    if (answeredMessages.length > 500)
      answeredMessages.remove(answeredMessages.first);
    lastSpeaker[human] = bot;
    lastReply[human] = now;
  }
}

class BotConversation {
  BotConversation(this.persona, {Random? random, BotDialogueMemory? memory}) {
    final shared = memory ?? BotDialogueMemory();
    _council = _BotDialogueSession(persona, memory: shared, random: random);
    _free = _BotDialogueSession(
      persona,
      memory: shared,
      random: random,
      free: true,
    );
  }
  final BotPersona persona;
  late final _BotDialogueSession _council, _free;
  String line(String intent) => _council.line(intent);
  Map<String, dynamic>? next(
    String id,
    Map game,
    Map own,
    DateTime now, {
    String? voteTarget,
  }) {
    final free = game['chat_context'] == 'free';
    return (free ? _free : _council).next(
      id,
      game,
      own,
      now,
      voteTarget: free ? null : voteTarget,
    );
  }
}

class _BotDialogueSession {
  _BotDialogueSession(
    this.persona, {
    required this.memory,
    Random? random,
    this.free = false,
  }) : _random = random ?? Random();
  final BotDialogueMemory memory;
  final bool free;
  final BotPersona persona;
  final Random _random;
  final _seen = <String>{}, _announced = <String>{};
  final _lastLines = <String, String>{};
  final _turns = <String, int>{};
  final _lastIntentByAuthor = <String, String>{};
  DateTime? _last;
  int _night = -1, _messages = 0;
  String line(String intent) {
    final options = free
        ? (_freeTemperamentReplies[persona.temperament]?[intent] ??
              _freeReplies[intent] ??
              _freeReplies['fallback']!)
        : _temperamentReplies[persona.temperament]?[intent] ??
              botReplies[intent] ??
              botReplies['fallback']!;
    final choices = options.where((s) => s != _lastLines[intent]).toList();
    final text =
        (choices.isEmpty ? options : choices)[_random.nextInt(
          (choices.isEmpty ? options : choices).length,
        )];
    _lastLines[intent] = text;
    return text
        .replaceAll('{sure}', persona.feminine ? 'sûre' : 'sûr')
        .replaceAll(
          '{convaincu}',
          persona.feminine ? 'convaincue' : 'convaincu',
        )
        .replaceAll('{pret}', persona.feminine ? 'prête' : 'prêt')
        .replaceAll('{curieux}', persona.feminine ? 'curieuse' : 'curieux');
  }

  bool _announce(String key) {
    if (!_announced.add(key)) return false;
    if (_announced.length > 300) _announced.remove(_announced.first);
    return true;
  }

  int _stableIndex(String value, int length) {
    var hash = 0;
    for (final unit in value.codeUnits) {
      hash = (hash * 31 + unit) & 0x7fffffff;
    }
    return hash % length;
  }

  String _reaction() {
    const ids = [
      'classic_villager_joy',
      'classic_idiot_confused',
      'classic_scapegoat_scared',
    ];
    final id = ids[_random.nextInt(ids.length)];
    final sticker = chatStickerById(id);
    if (sticker == null) {
      throw StateError('Sticker de réaction introuvable : $id.');
    }
    return stickerMessage(sticker);
  }

  Map<String, dynamic>? next(
    String id,
    Map game,
    Map own,
    DateTime now, {
    String? voteTarget,
  }) {
    if (game['paused'] == true ||
        game['chat_open'] != true ||
        own['alive'] != true ||
        own['phase_revision'] != game['phase_revision'] ||
        game['phase'] == 'ended' ||
        (!free &&
            ![
              'day',
              'mayor_election',
              'voting',
              'mediation',
              'vote_result',
            ].contains(game['phase'])))
      return null;
    final messages = (game['day_messages'] as List? ?? [])
        .whereType<Map>()
        .where(
          (m) =>
              m['context'] == null ||
              m['context'] == (free ? 'free' : 'council'),
        )
        .toList();
    final epoch = game['chat_epoch'] as int? ?? game['night'] as int? ?? 0;
    final scope = '${free ? 'free' : 'council'}:$epoch';
    if (_night != epoch) {
      _night = epoch;
      _messages = 0;
      _turns.clear();
      _lastIntentByAuthor.clear();
    }
    if (_messages >= (free ? 30 : 12) ||
        (_last != null && now.difference(_last!).inMilliseconds < 3000))
      return null;
    final players = (game['players'] as List? ?? []).whereType<Map>().toList();
    final bots = players
        .where((p) => p['is_bot'] == true)
        .map((p) => p['id'])
        .toSet();
    final alive = (game['alive_ids'] as List? ?? []).toSet();
    final burst = messages.reversed
        .takeWhile((m) => bots.contains(m['author']))
        .length;
    String name(dynamic who) =>
        players.where((p) => p['id'] == who).firstOrNull?['nickname']
            as String? ??
        'Joueur';
    Map<String, dynamic> say(
      String text, {
      String? replyTo,
      String? askTarget,
      bool quick = false,
    }) {
      _last = now;
      _messages++;
      return {
        'action': 'day.chat',
        'phase_revision': game['phase_revision'],
        'text': text.length > 300 ? text.substring(0, 300) : text,
        if (replyTo != null) 'reply_to': replyTo,
        if (quick) 'quick': true,
        if (askTarget != null) 'ai_target': askTarget,
        if (askTarget != null) 'ai_mode': 'ask',
      };
    }

    for (final m in messages) {
      final key = '${m['id']}';
      if (_seen.contains(key)) continue;
      _seen.add(key);
      if (_seen.length > 300) _seen.remove(_seen.first);
      final author = m['author'];
      if (!bots.contains(author) && alive.contains(author)) {
        memory.observeHumanMessage(scope, key, now);
      }
      if (author == id || !alive.contains(author)) continue;
      final text = m['text'] as String? ?? '';
      final tagged =
          mentionedPlayers(text, players).contains(id) ||
          m['reply_author'] == id;
      final greeters =
          players
              .where(
                (p) =>
                    p['is_bot'] == true &&
                    p['connected'] != false &&
                    alive.contains(p['id']),
              )
              .map((p) => '${p['id']}')
              .toList()
            ..sort();
      final quick = free ? quickBotIntent(text, persona.name) : null;
      final intent = quick ?? botIntent(text);
      final recent = memory.lastReply['$author'];
      final previousSpeaker =
          recent != null && now.difference(recent).inSeconds <= 45
          ? memory.lastSpeaker['$author']
          : null;
      final responder = greeters.contains(previousSpeaker)
          ? previousSpeaker
          : greeters.isEmpty
          ? null
          : greeters[_stableIndex(key, greeters.length)];
      final general =
          free &&
          !text.contains('@') &&
          m['reply_author'] == null &&
          !memory.answeredMessages.contains(key) &&
          text.trim().isNotEmpty &&
          responder == id;
      if (!bots.contains(author) &&
          (tagged || general) &&
          (_turns['$author'] ?? 0) < (free ? 10 : 5) &&
          !text.startsWith('[[sticker:')) {
        _turns['$author'] = (_turns['$author'] ?? 0) + 1;
        final repeatedHello = memory.welcomedHumans.contains('$author');
        final replyIntent =
            free &&
                intent == 'why' &&
                _lastIntentByAuthor['$author'] == 'insult'
            ? 'why_teasing'
            : free &&
                  intent == 'why' &&
                  const {
                    'preference',
                    'favorite_role',
                    'opinion',
                    'why_preference',
                  }.contains(_lastIntentByAuthor['$author'])
            ? 'why_preference'
            : free && intent == 'greeting' && repeatedHello
            ? 'greeting_again'
            : intent;
        _lastIntentByAuthor['$author'] = intent;
        if (free) memory.replied('$author', id, key, now);
        final previous = memory.accusationNight('$author', id);
        final defense = normalizeBotText(
          text,
        ).replaceAll('@' + normalizeBotText(persona.name), '').trim();
        if (!free &&
            previous != null &&
            previous < (game['night'] as int? ?? 0) &&
            RegExp(
              r"^(je te defends|je te crois|je te fais confiance|tu es innocent[e]?)[.! ]*$",
            ).hasMatch(defense) &&
            _announce('recall:$author:$previous')) {
          final question = switch (persona.temperament) {
            BotTemperament.prudent =>
              'Tu me soupçonnais pourtant… quel indice t’a fait changer d’avis ?',
            BotTemperament.theatrical =>
              'De suspect à allié, quel retournement ! Qu’est-ce qui t’a convaincu ?',
            BotTemperament.playful =>
              'Tu me voyais déjà avec des crocs et maintenant tu me défends ? 😂',
            BotTemperament.direct => 'Tu m’accusais. Pourquoi ce revirement ?',
          };
          return say(
            '@${name(author)} $question',
            replyTo: m['id'] as String?,
            quick: true,
          );
        }
        return say(
          '@${name(author)} ${line(replyIntent)}',
          replyTo: m['id'] as String?,
          quick: quick != null,
        );
      }
      // One rotating peer reacts to addressed bot messages; stickers cannot
      // trigger another reaction.
      if (!free &&
          burst < 3 &&
          bots.contains(author) &&
          text.contains('@') &&
          !text.startsWith('[[sticker:')) {
        final reactors =
            bots
                .where((bot) => bot != author && alive.contains(bot))
                .map((bot) => '$bot')
                .toList()
              ..sort();
        final messageId = m['id'] as String? ?? key;
        if (reactors.isNotEmpty &&
            reactors[_stableIndex(messageId, reactors.length)] == id &&
            _announce('react:$messageId')) {
          return say(_reaction(), replyTo: messageId);
        }
      }
    }
    if (free &&
        burst < 3 &&
        !messages.any((m) => !bots.contains(m['author']))) {
      final humans = players
          .where(
            (p) =>
                !bots.contains(p['id']) &&
                p['connected'] != false &&
                alive.contains(p['id']) &&
                !memory.welcomedHumans.contains('${p['id']}'),
          )
          .toList();
      final greeters =
          players
              .where(
                (p) =>
                    p['is_bot'] == true &&
                    p['connected'] != false &&
                    alive.contains(p['id']),
              )
              .map((p) => '${p['id']}')
              .toList()
            ..sort();
      for (final human in humans) {
        if (greeters.isNotEmpty &&
            greeters[_stableIndex('${human['id']}', greeters.length)] == id) {
          memory.welcomedHumans.add('${human['id']}');
          memory.noteHumanPresent(scope, now);
          return say('@${name(human['id'])} ${line('greeting')}');
        }
      }
    }
    final idleSince = memory.idleSince(scope);
    final humans =
        players
            .where(
              (p) =>
                  !bots.contains(p['id']) &&
                  p['connected'] != false &&
                  alive.contains(p['id']),
            )
            .toList()
          ..sort((a, b) => '${a['id']}'.compareTo('${b['id']}'));
    final greeters =
        players
            .where(
              (p) =>
                  p['is_bot'] == true &&
                  p['connected'] != false &&
                  alive.contains(p['id']),
            )
            .map((p) => '${p['id']}')
            .toList()
          ..sort();
    if (burst < 3 &&
        humans.isNotEmpty &&
        idleSince != null &&
        now.difference(idleSince).inSeconds >= 20 &&
        greeters.isNotEmpty &&
        greeters[_stableIndex('idle-bot:$scope', greeters.length)] == id &&
        memory.claimInitiative(scope)) {
      final target = humans[_stableIndex('idle-human:$scope', humans.length)];
      return say(
        '@${name(target['id'])} ${line('icebreaker')}',
        askTarget: '${target['id']}',
      );
    }
    if (burst < 3 &&
        game['phase'] == 'voting' &&
        voteTarget != null &&
        !bots.contains(voteTarget) &&
        alive.contains(voteTarget) &&
        _announce('vote:$_night')) {
      final silent = !messages.any((m) => m['author'] == voteTarget);
      // A silence allegation is only used when no public message exists.
      return say('@${name(voteTarget)} ${line(silent ? 'silent' : 'accuse')}');
    }
    return null;
  }
}
