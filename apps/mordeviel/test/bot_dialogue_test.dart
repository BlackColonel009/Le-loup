import 'dart:math';
import 'package:flutter_test/flutter_test.dart';
import 'package:local_host/local_host.dart';

void main() {
  final players = <Map>[
    {'id': 'h', 'nickname': 'Alice', 'is_bot': false},
    {'id': 'a', 'nickname': 'Bot Léa 1', 'is_bot': true},
    {'id': 'b', 'nickname': 'Bot Hugo 2', 'is_bot': true},
  ];
  Map<String, dynamic> game(List<Map> messages, {String phase = 'voting'}) => {
    'phase': phase,
    'phase_revision': 7,
    'night': 1,
    'chat_open': true,
    'alive_ids': ['h', 'a', 'b'],
    'players': players,
    'day_messages': messages,
  };
  final own = {'phase_revision': 7, 'alive': true};
  final now = DateTime(2026, 11, 5);
  test(
    'Free chat has one responder, follows an untagged discussion and never greets again after council',
    () {
      final memory = BotDialogueMemory();
      final brains = [
        BotConversation(
          BotPersona.forIndex(1),
          memory: memory,
          random: Random(4),
        ),
        BotConversation(
          BotPersona.forIndex(2),
          memory: memory,
          random: Random(2),
        ),
      ];
      List<Map<String, dynamic>> ask(
        String key,
        String text,
        int seconds, {
        String? replyAuthor,
        int epoch = 1,
      }) => [
        for (var i = 0; i < brains.length; i++)
          if (brains[i].next(
                ['a', 'b'][i],
                {
                  ...game([
                    {
                      'id': key,
                      'author': 'h',
                      'text': text,
                      'context': 'free',
                      'reply_author': ?replyAuthor,
                    },
                  ], phase: 'sleep'),
                  'chat_context': 'free',
                  'chat_epoch': epoch,
                },
                own,
                now.add(Duration(seconds: seconds)),
              )
              case final Map<String, dynamic> reply)
            reply,
      ];
      final hello = ask('hi', 'Bonjour tout le monde', 0);
      expect(hello, hasLength(1));
      final speaker = memory.lastSpeaker['h'];
      final preference = ask('likes', 'Tu aimes quoi dans ce jeu ?', 4);
      expect(preference, hasLength(1));
      expect(preference.single['reply_to'], 'likes');
      expect(preference.single['text'], startsWith('@Alice '));
      expect(memory.lastSpeaker['h'], speaker);
      expect(
        ask('reason', 'Pourquoi ?', 8).single['text'],
        matches(RegExp('Parce que|mélange|choix')),
      );
      final other = speaker == 'a' ? 'b' : 'a';
      expect(
        ask('direct', 'Ton rôle préféré ?', 12, replyAuthor: other),
        hasLength(1),
      );
      expect(memory.lastSpeaker['h'], other);
      final again = ask('hi-again', 'Salut !', 16, epoch: 3);
      expect(again, hasLength(1));
      expect(
        again.single['text'],
        isNot(matches(RegExp('Salut|Coucou|Bonsoir'))),
      );
      for (var i = 0; i < brains.length; i++) {
        expect(
          brains[i].next(
            ['a', 'b'][i],
            {
              ...game([], phase: 'sleep'),
              'chat_context': 'free',
              'chat_epoch': 4,
            },
            own,
            now.add(const Duration(seconds: 25)),
          ),
          isNull,
        );
        expect(
          brains[i].next(
            ['a', 'b'][i],
            {
              ...game([
                {
                  'id': 'bot-msg',
                  'author': other,
                  'text': '@Alice bienvenue !',
                  'context': 'free',
                },
              ], phase: 'sleep'),
              'chat_context': 'free',
              'chat_epoch': 4,
            },
            own,
            now.add(const Duration(seconds: 30)),
          ),
          isNull,
        );
      }
    },
  );
  BotConversation bot() =>
      BotConversation(BotPersona.forIndex(1), random: Random(4));
  test(
    'Free chat greets, tags and follows replies without council accusations',
    () {
      final brain = bot();
      Map<String, dynamic> free(List<Map> messages) => {
        ...game(messages, phase: 'wolves'),
        'chat_context': 'free',
        'chat_epoch': 1,
      };
      final hello = brain.next(
        'a',
        free([
          {
            'id': 'hi',
            'author': 'h',
            'text': '@Bot Léa 1 salut !',
            'context': 'free',
          },
        ]),
        own,
        now,
      )!;
      expect(hello['text'], startsWith('@Alice '));
      expect(hello['text'], isNot(contains('suspect')));
      expect(hello['reply_to'], 'hi');
      final reply = brain.next(
        'a',
        free([
          {
            'id': 'r',
            'author': 'h',
            'text': 'Comment tu vas ?',
            'reply_author': 'a',
            'context': 'free',
          },
        ]),
        own,
        now.add(const Duration(seconds: 4)),
      )!;
      expect(reply['text'], startsWith('@Alice '));
      expect(reply['text'], matches(RegExp('Et toi|bonne soirée')));
      final insult = brain.next(
        'a',
        free([
          {
            'id': 'i',
            'author': 'h',
            'text': '@Bot Léa 1 tu es débile',
            'context': 'free',
          },
        ]),
        own,
        now.add(const Duration(seconds: 8)),
      )!;
      expect(insult['text'], matches(RegExp('😂|🤣')));
      expect(insult['text'], contains('loups'));
      expect(insult['reply_to'], 'i');
      final why = brain.next(
        'a',
        free([
          {
            'id': 'why',
            'author': 'h',
            'text': 'Pourquoi ?',
            'reply_author': 'a',
            'context': 'free',
          },
        ]),
        own,
        now.add(const Duration(seconds: 12)),
      )!;
      expect(why['text'], matches(RegExp('taquine|plaisanterie')));
      expect(botIntent('ça va pas'), 'negative');
      // Council replies must not be emitted later as free-chat answers.
      final after = bot().next(
        'a',
        free([
          {
            'id': 'old',
            'author': 'h',
            'text': '@Bot Léa 1 pourquoi ?',
            'context': 'council',
          },
        ]),
        own,
        now,
      );
      expect(after?['reply_to'], isNull);
    },
  );
  test('A general greeting gets one answer; bots never form reply loops', () {
    final state = {
      ...game([
        {
          'id': 'greet',
          'author': 'h',
          'text': 'Bonjour tout le monde',
          'context': 'free',
        },
      ], phase: 'sleep'),
      'chat_context': 'free',
    };
    final replies = [
      bot().next('a', state, own, now),
      BotConversation(
        BotPersona.forIndex(2),
        random: Random(2),
      ).next('b', state, own, now),
    ];
    expect(replies.where((m) => m?['reply_to'] == 'greet'), hasLength(1));
    expect(botIntent('tu es un imbécile'), 'insult');
    expect(botIntent('ce concours est sympa'), 'fallback');
  });
  test(
    'mentions accept spaces and punctuation, never a partial nickname or email',
    () {
      expect(mentionedPlayers('@Bot Léa 1, pourquoi ? @Alice !', players), {
        'a',
        'h',
      });
      expect(
        mentionedPlayers('@Bot Léa 10 moi ? email@Alice', players),
        isEmpty,
      );
    },
  );
  test(
    'intent recognition handles accents, counter-accusations and whole words',
    () {
      expect(botIntent('Moi ?'), 'me');
      expect(botIntent('Pourquoi ?'), 'why');
      expect(botIntent("C’est toi-même le loup !"), 'counter');
      expect(botIntent("Ce n'est pas moi"), 'deny');
      expect(botIntent('Je suis innocent'), 'deny');
      expect(botIntent('Il y en a moins'), 'fallback');
    },
  );
  test('gender agreements and non-repeating lines', () {
    final female = bot(),
        male = BotConversation(
          const BotPersona('Bot Hugo 2', 'male'),
          random: Random(4),
        );
    expect(female.line('thanks'), isNotEmpty);
    final lines = [for (var i = 0; i < 6; i++) female.line('fallback')];
    expect(lines.any((s) => s.contains('curieuse')), isTrue);
    expect(
      [
        for (var i = 0; i < 6; i++) male.line('fallback'),
      ].any((s) => s.contains('curieux')),
      isTrue,
    );
    for (var i = 1; i < lines.length; i++) {
      expect(lines[i], isNot(lines[i - 1]));
    }
  });
  test('the four temperaments are distributed across bot personas', () {
    expect([
      for (var index = 1; index <= 4; index++)
        BotPersona.forIndex(index).temperament,
    ], BotTemperament.values);
    expect(BotPersona.forIndex(1).feminine, isTrue);
    expect(BotPersona.forIndex(2).feminine, isFalse);
    expect(
      BotConversation(
        BotPersona.forIndex(2),
        random: Random(2),
      ).line('counter'),
      matches(RegExp(r'conseil|scène')),
    );
  });
  test(
    'human mention replies quote the correct message and are processed once',
    () {
      final brain = bot();
      final state = game([
        {'id': '1', 'author': 'h', 'text': '@Bot Léa 1 moi ?'},
      ]);
      final response = brain.next('a', state, own, now)!;
      expect(response['reply_to'], '1');
      expect(response['text'], startsWith('@Alice '));
      expect(
        brain.next('a', state, own, now.add(const Duration(seconds: 4))),
        isNull,
      );
    },
  );
  test(
    'reply arrow works without an explicit mention; closed and dead bots stay silent',
    () {
      final state = game([
        {'id': '1', 'author': 'h', 'text': 'Pourquoi ?', 'reply_author': 'a'},
      ]);
      expect(bot().next('a', state, own, now), isNotNull);
      expect(bot().next('a', {...state, 'chat_open': false}, own, now), isNull);
      expect(bot().next('a', {...state, 'paused': true}, own, now), isNull);
      expect(bot().next('a', state, {...own, 'alive': false}, now), isNull);
      expect(
        bot().next('a', game(state['day_messages'], phase: 'wolves'), own, now),
        isNull,
      );
      expect(
        bot().next('a', state, {...own, 'phase_revision': 6}, now),
        isNull,
      );
    },
  );
  test(
    'a vote tags humans, never falsely alleges silence after a public message',
    () {
      final response = bot().next(
        'a',
        game([
          {'id': '1', 'author': 'h', 'text': 'Bonjour'},
        ]),
        own,
        now,
        voteTarget: 'h',
      )!;
      expect(response['text'], startsWith('@Alice '));
      expect(response['text'], isNot(contains('silence')));
      expect(bot().next('a', game([]), own, now, voteTarget: 'b'), isNull);
      expect(
        bot().next(
          'a',
          game([], phase: 'mayor_election'),
          own,
          now,
          voteTarget: 'h',
        ),
        isNull,
      );
    },
  );
  test(
    'a tagged bot message gets one sticker response, without sticker loops',
    () {
      final state = {
        ...game([
          {'id': 'message-1', 'author': 'b', 'text': '@Alice je te suspecte'},
        ]),
        'alive_ids': ['h', 'a', 'b', 'c'],
        'players': [
          ...players,
          {'id': 'c', 'nickname': 'Bot Nora 3', 'is_bot': true},
        ],
      };
      final fromA = bot().next('a', state, own, now);
      final fromC = BotConversation(
        BotPersona.forIndex(3),
        random: Random(3),
      ).next('c', state, own, now);
      expect((fromA == null) != (fromC == null), isTrue);
      final reaction = fromA ?? fromC!;
      expect(stickerFromMessage(reaction['text'] as String), isNotNull);
      expect(reaction['reply_to'], 'message-1');

      final stickerOnly = game([
        {
          'id': 'message-2',
          'author': 'b',
          'text': reaction['text'],
          'reply_author': 'a',
        },
      ]);
      expect(bot().next('a', stickerOnly, own, now), isNull);
    },
  );
  test('human replies stay selective, avoid loops and respect cooldowns', () {
    final brain = bot();
    final state = game([
      {'id': 'message-2', 'author': 'h', 'text': '@Bot Léa 1 pourquoi ?'},
    ]);
    expect(brain.next('a', state, own, now), isNotNull);
    expect(
      brain.next('a', state, own, now.add(const Duration(seconds: 1))),
      isNull,
    );
    expect(
      brain.next('a', state, own, now.add(const Duration(seconds: 4))),
      isNull,
    );
    expect(
      bot().next(
        'a',
        game([
          {'id': 'message-3', 'author': 'h', 'text': 'Bonjour tout le monde'},
        ]),
        own,
        now,
      ),
      isNull,
    );
    expect(
      brain.next(
        'a',
        game([
          {
            'id': 'message-4',
            'author': 'h',
            'text': 'Merci',
            'reply_author': 'a',
          },
        ]),
        own,
        now.add(const Duration(seconds: 8)),
      ),
      isNotNull,
    );
  });
}
