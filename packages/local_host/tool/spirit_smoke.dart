import '../lib/src/night_game.dart';

void check(bool value) {
  if (!value) throw StateError('Spirit test failed');
}

void refused(void Function() f) {
  try {
    f();
  } on StateError {
    return;
  }
  throw StateError('Expected refusal');
}

void main() {
  for (final mode in [false, true]) {
    final g = NightGame(
      {
        'w': 'werewolf',
        'a': 'villager',
        'b': 'villager',
        'c': 'villager',
        'd': 'hunter',
      },
      spiritMode: mode,
      spiritBots: {'b'},
    );
    void kill(String id) {
      if (g.phase == 'day') {
        g.startVote();
        g.advance();
      }
      g.startNight();
      g.callNight('wolves');
      g.act('w', {
        'action': 'wolves.choose',
        'phase_revision': g.revision,
        'target': id,
      });
      g.advance();
      g.finishNight();
      g.advance();
    }

    kill('a');
    void send(String id, String op, String target) => g.act(id, {
      'action': 'spirit.$op',
      'phase_revision': g.revision,
      'target': target,
      'text': target,
    });
    check(!g.privateState('w').containsKey('spirits'));
    refused(() => send('w', 'chat', 'hello'));
    if (!mode) {
      refused(() => send('a', 'chat', 'hi'));
      continue;
    }
    check(g.privateState('a')['spirits']['roles']['w'] == 'werewolf');
    send('a', 'winner', 'wolves');
    send('a', 'night', '3');
    refused(() => send('a', 'winner', 'village'));
    refused(() => send('a', 'move', 'NaN,1'));
    send('a', 'move', '0.4,0.7');
    kill('b');
    send('a', 'chat', 'salut');
    final view = g.privateState('b')['spirits'];
    check(
      view['messages'].length == 2 &&
          view['positions']['a'][0] == .4 &&
          view['picks'].isEmpty,
    );
    check(!g.publicState.toString().contains('salut'));
    kill('d');
    check(!g.isSpirit('d'));
    g.advance();
    check(g.phase == 'ended' && g.hostState['spirit_bonus']['a'] == 10);
    check(!g.publicState.toString().contains('salut'));
  }
}
