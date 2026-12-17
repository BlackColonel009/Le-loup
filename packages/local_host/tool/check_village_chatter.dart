import 'dart:math';
import '../lib/src/village_chatter.dart';

void main() {
  var total = 0;
  final variants = <String>{};
  final topics = <String>{
    'quiet',
    'one',
    'many',
    'tie',
    'blank',
    'out',
    'noBallot',
    'night',
    'rain',
    'storm',
  };
  for (final topic in topics) {
    for (var seed = 0; seed < 80; seed++) {
      final chatter = VillageChatter(random: Random(seed));
      final rows = <Map>[];
      final vote = ['tie', 'blank', 'out', 'noBallot'].contains(topic);
      final night = ['night', 'rain', 'storm'].contains(topic);
      final game = <String, dynamic>{
        'auto_mdj': {'theme': 'classic'},
        'phase_revision': 2,
        'night': 1,
        'chat_open': true,
        'chat_context': 'free',
        'is_night': night,
        'phase': vote
            ? 'vote_result'
            : night
            ? 'sleep'
            : 'day',
        'death_batch': vote ? 'vote-1' : 'night-1',
        'deaths': topic == 'one'
            ? ['x']
            : topic == 'many'
            ? ['x', 'y']
            : [],
        'weather': {'kind': topic},
        'vote_result': {
          'reason': topic == 'out'
              ? 'elimination'
              : topic == 'noBallot'
              ? 'abstention'
              : topic,
          'cast': topic == 'noBallot' ? 0 : 3,
          'eliminated': topic == 'out' ? 'x' : null,
        },
        'alive_ids': ['h', 'a', 'b'],
        'players': [
          for (final id in ['h', 'a', 'b', 'dead'])
            {'id': id, 'is_bot': id != 'h'},
        ],
        'day_messages': rows,
      };
      final start = DateTime(2026);
      final interrupt = seed % 5;
      var stopped = false;
      for (var tick = 0; tick < 40; tick++) {
        final now = start.add(Duration(seconds: tick));
        chatter.observe(game, now);
        for (final id in ['a', 'b', 'dead']) {
          final result = chatter.next(id, game, now);
          if (result == null) continue;
          if (stopped ||
              id == 'dead' ||
              rows.length >= 3 ||
              (rows.isNotEmpty &&
                  (rows.last['author'] == id ||
                      result['reply_to'] != rows.last['id'])))
            throw StateError('tour invalide $topic $seed');
          rows.add({...result, 'author': id, 'id': 'm${rows.length}'});
          if (rows.length == 1) {
            variants.add(result['text']);
            total++;
            if (interrupt == 1) {
              rows.add({'author': 'h', 'id': 'human', 'text': 'Et moi ?'});
              chatter.observe(game, now);
            }
            if (interrupt == 2) game['alive_ids'] = ['h', id];
            if (interrupt == 3) game['phase'] = 'ended';
            if (interrupt == 4) game['paused'] = true;
            stopped = interrupt != 0;
          }
        }
      }
      if (!stopped && rows.length == 1)
        throw StateError('incomplet $topic $seed');
    }
  }
  if (variants.length != 32) throw StateError('Variantes ${variants.length}');
  print(
    'OK ${variants.length} variantes, $total échanges déclenchés, 800 simulations.',
  );
}
