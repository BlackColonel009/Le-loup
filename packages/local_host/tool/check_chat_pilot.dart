import 'dart:convert';
import 'dart:io';
import '../lib/src/bot_dialogue.dart';
import '../lib/src/bot_language_model.dart';

void check(bool ok, String label) {
  if (!ok) throw StateError(label);
  stdout.writeln('OK $label');
}

Future<void> main() async {
  final memory = BotDialogueMemory();
  final bot = BotConversation(BotPersona.forIndex(1), memory: memory);
  final now = DateTime.now();
  final own = {'alive': true, 'phase_revision': 1};
  Map game(int night, String text, {String channel = 'council'}) => {
    'night': night,
    'phase': 'voting',
    'phase_revision': 1,
    'chat_open': true,
    'chat_epoch': night,
    'chat_context': channel,
    'alive_ids': ['h', 'a'],
    'players': [
      {'id': 'h', 'nickname': 'Alex'},
      {'id': 'a', 'nickname': 'Bot Léa 1', 'is_bot': true},
    ],
    'day_messages': [
      {'author': 'h', 'id': 'm$night', 'context': channel, 'text': text},
    ],
  };
  final first = game(1, "@Bot Léa 1 c’est toi le loup !");
  memory.observeChat(first);
  memory.observeChat(first);
  bot.next('a', first, own, now);
  final next = game(3, '@Bot Léa 1 je te fais confiance');
  memory.observeChat(next);
  final reply = bot.next('a', next, own, now.add(const Duration(seconds: 10)));
  check(
    reply?['quick'] == true && reply!['text'].contains('soupçonnais'),
    'souvenir après deux nuits',
  );
  final quotes = memory.recall('council', 'h', 'a', {'m3'});
  check(
    quotes.length == 1 && quotes.first['nuit'] == '1',
    'citations sans doublons',
  );
  check(
    memory.recall('free', 'h', 'a', {}).isEmpty &&
        BotDialogueMemory().accusationNight('h', 'a') == null,
    'isolation des canaux et parties',
  );
  check(
    quickBotIntent('@Bot Léa 1 cc ça va ?', 'Bot Léa 1') == 'wellbeing' &&
        quickBotIntent('Salut, pourquoi ton vote ?', 'Bot Léa 1') == null,
    'tri des messages',
  );
  final styles = <String>{};
  for (var i = 1; i <= 4; i++) {
    final result = BotConversation(
      BotPersona.forIndex(i),
    ).next('a', game(4, 'ça va ?', channel: 'free'), own, now);
    if (result?['quick'] == true) styles.add(result!['text']);
  }
  check(styles.length == 4, 'quatre tempéraments');
  final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
  final model = BotLanguageModel.fromEnvironment(
    environment: {
      'MORDEVIEL_BOT_AI_URL': 'http://127.0.0.1:${server.port}/api/chat',
      'MORDEVIEL_BOT_AI_MODEL': 'mock',
      'MORDEVIEL_BOT_AI_TIMEOUT_MS': '1500',
    },
  )!;
  var calls = 0;
  server.listen((req) async {
    final payload = jsonDecode(await utf8.decoder.bind(req).join());
    if (++calls == 1) {
      check(
        payload['messages'][1]['content'].contains('souvenirs'),
        'contexte transmis',
      );
      req.response.write(
        jsonEncode({
          'message': {'content': 'Quel indice ?'},
        }),
      );
      await req.response.close();
    }
  });
  Future<String?> ask() => model.phraseReply(
    persona: 'Léa',
    gender: 'féminin',
    temperament: 'prudente',
    mode: 'réponds',
    channel: 'libre',
    phase: 'jour',
    targetName: 'Alex',
    targetMessage: 'Pourquoi ?',
    recentMessages: [],
    memories: quotes,
  );
  try {
    check(
      model.isAllowedRoom({'theme': 'classic'}) &&
          !model.isAllowedRoom({'theme': 'horror'}),
      'pilote classique',
    );
    check(await ask() == 'Quel indice ?', 'réponse du serveur simulé');
    final timer = Stopwatch()..start();
    final slow = ask();
    check(await ask() == null, 'pas de seconde requête concurrente');
    check(
      await slow == null && timer.elapsedMilliseconds < 2500 && calls == 2,
      'repli sur délai dépassé',
    );
  } finally {
    model.close();
    await server.close(force: true);
  }
}
