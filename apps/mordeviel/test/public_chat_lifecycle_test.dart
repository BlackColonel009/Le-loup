import 'package:flutter_test/flutter_test.dart';
import 'package:local_host/local_host.dart';
import 'card_variants_test.dart' show make, act, wolves;

void main() {
  test(
    'Public chat stays available through night, closed calls and dawn; resets at vote',
    () {
      var time = DateTime.utc(2026, 11, 15);
      final g = NightGame({
        'w': 'werewolf',
        'a': 'villager',
        'b': 'villager',
        'c': 'villager',
      }, clock: () => time);
      void chat(String text, {String? reply}) {
        time = time.add(const Duration(seconds: 2));
        g.act('a', {
          'action': 'day.chat',
          'phase_revision': g.revision,
          'text': text,
          'reply_to': ?reply,
        });
      }

      chat('Bonjour');
      g.startNight();
      chat('Bonne soirée');
      g.callNight('wolves');
      chat('Toujours là');
      g.closed = true;
      chat('Même entre deux appels');
      g.advance();
      g.finishNight();
      g.advance();
      expect(g.publicState['day_messages'], hasLength(4));
      final old = (g.publicState['day_messages'] as List).first['id'];
      g.startVote();
      expect(g.publicState['day_messages'], isEmpty);
      expect(g.publicState['chat_context'], 'council');
      expect(() => chat('Ancienne réponse', reply: old), throwsArgumentError);
      chat('Au conseil');
      for (final id in g.alive) {
        act(g, id, 'vote.cast');
      }
      g.advance();
      expect(g.publicState['chat_context'], 'free');
      expect(g.publicState['day_messages'], hasLength(1));
      chat('Après le vote');
      g.startNight();
      expect(g.publicState['day_messages'], hasLength(2));
      expect(
        () => g.act('w', {
          'action': 'wolves.chat',
          'phase_revision': g.revision,
          'text': 'secret',
        }),
        throwsStateError,
      );
    },
  );

  test('Eliminated players and stale revisions cannot publish', () {
    final g = make();
    g.startNight();
    wolves(g, 'b');
    g.finishNight();
    expect(
      () => g.act('b', {
        'action': 'day.chat',
        'phase_revision': g.revision,
        'text': 'Secret',
      }),
      throwsStateError,
    );
    expect(
      () => g.act('a', {
        'action': 'day.chat',
        'phase_revision': g.revision - 1,
        'text': 'Périmé',
      }),
      throwsStateError,
    );
  });
}
