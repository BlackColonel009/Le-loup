import 'dart:math';
import 'bot_dialogue.dart';

// Each pair is a complete exchange. A third line, when present, belongs
// to the same topic. No player text or private game view enters the script.
const _lines = <String, List<List<String>>>{
  'quiet': [
    [
      'J’ai compté deux fois. On est tous là ce matin !',
      'Moi aussi. Ça fait du bien de respirer un peu.',
      'Profitons-en pour réfléchir avant de voter.',
    ],
    [
      'Pas une victime cette nuit… vous êtes soulagés aussi ?',
      'Oui, mais ça ne me donne pas de piste pour le conseil.',
    ],
    [
      'Personne ne manque à l’appel. On souffle ?',
      'Deux secondes, oui 😂 Après, il va falloir se décider.',
    ],
    [
      'Tout le monde a passé la nuit. Je prends !',
      'Moi aussi. Reste à savoir à qui faire confiance.',
    ],
  ],
  'one': [
    [
      'Une personne de moins au réveil… ça me serre le cœur.',
      'Moi, ça me donne surtout envie de réécouter les autres.',
    ],
    [
      'Une victime cette nuit. Vous avez une piste ?',
      'Rien de solide pour moi. Je préfère écouter avant de voter.',
      'Pareil. Un doute, ça ne suffit pas.',
    ],
    [
      'On a perdu quelqu’un cette nuit. Je déteste ce moment.',
      'Oui… le réveil, c’est toujours ce qui me fait le plus peur.',
    ],
    [
      'Une place vide ce matin… je me demande ce qu’on a raté.',
      'Je me pose la même question. Qui veut partager une piste ?',
    ],
  ],
  'many': [
    [
      'Plusieurs victimes en une nuit… j’ai du mal à suivre.',
      'Moi aussi. Reprenons les choses dans l’ordre.',
    ],
    [
      'Ça fait beaucoup de places vides d’un coup.',
      'Et ça me fait hésiter encore plus pour le vote.',
      'Alors prenons le temps de discuter.',
    ],
    [
      'On a perdu plusieurs personnes. On fait le point ensemble ?',
      'Oui. Qui a remarqué quelque chose avant la nuit ?',
    ],
    [
      'Quel réveil… je ne pensais pas qu’on perdrait autant de monde.',
      'J’ai peur qu’on se précipite au conseil après ça.',
    ],
  ],
  'tie': [
    [
      'Égalité… on est vraiment partagés.',
      'Ça me donne envie de réexaminer ma piste.',
    ],
    [
      'Un vote à égalité, ça vous rassure ?',
      'Pas moi. J’aurais préféré qu’on arrive à se décider.',
    ],
    [
      'On n’a pas réussi à trancher.',
      'Au prochain débat, je veux entendre les arguments des deux côtés.',
    ],
  ],
  'blank': [
    [
      'Le vote blanc l’emporte. Vous en pensez quoi ?',
      'Je préfère ça à une décision au hasard.',
    ],
    [
      'Le blanc est passé devant… on remet ça demain ?',
      'Si on passe la nuit, oui 😅',
    ],
    [
      'Pas d’élimination avec ce vote blanc. Je souffle un peu.',
      'Moi, c’est la prochaine nuit qui m’inquiète.',
    ],
  ],
  'out': [
    [
      'Le verdict est tombé. Vous aviez le cœur qui battait aussi ?',
      'Oui. Et maintenant je me demande si on a bien fait.',
    ],
    [
      'Le vote a fait partir quelqu’un… j’espère qu’on ne se trompe pas.',
      'J’ai un doute aussi. On verra au prochain réveil.',
    ],
    [
      'Ça y est, une personne éliminée au vote.',
      'Je pensais que le résultat me rassurerait. Même pas.',
    ],
    [
      'Ça fait drôle quand le conseil tranche pour de bon.',
      'Oui… d’un coup, on ne peut plus changer d’avis.',
    ],
  ],
  'noBallot': [
    [
      'Aucun bulletin… on hésite tous à ce point ?',
      'Je ne sais pas pour les autres. Moi, j’hésite encore.',
    ],
    [
      'Un conseil sans un seul vote, ça me laisse perplexe.',
      'La prochaine fois, on compare nos pistes plus tôt ?',
    ],
  ],
  'night': [
    [
      'Vous aussi, vous guettez déjà le lever du jour ?',
      'Je compte les secondes. C’est long quand on doute de tout.',
    ],
    [
      'Qui arrive à dormir avec cette tension ?',
      'Dormir ? Moi je prépare déjà ma défense 😂',
    ],
    [
      'La nuit, je me méfie même de mon ombre.',
      'Attends le matin, elle sera encore là 😄',
    ],
    [
      'J’ai hâte de savoir combien on sera au réveil.',
      'Moi, j’ai presque peur de le savoir.',
    ],
  ],
  'rain': [
    [
      'Avec cette pluie, j’ai l’impression que la nuit dure deux fois plus longtemps.',
      'Moi, le bruit de la pluie me calme un peu.',
    ],
    [
      'Vous arrivez à vous détendre sous cette pluie ?',
      'Pas vraiment. Je pense déjà au réveil.',
    ],
  ],
  'storm': [
    [
      'Il manquait plus que cet orage pour me faire sursauter 😅',
      'Je crois que je préfère encore le silence de la nuit.',
    ],
    [
      'Entre l’orage et l’attente du matin, mes nerfs vont lâcher.',
      'Vivement le jour. On fera le point ensemble.',
    ],
  ],
};

/// One coordinator per table. Only continue after the server echoes the
/// preceding line. Any intervening message cancels the rest of the scene.
class VillageChatter {
  VillageChatter({Random? random}) : _random = random ?? Random();
  final Random _random;
  final _used = <String, List<int>>{};
  final styles = <String, BotTemperament>{};
  DateTime? _humanAt;
  String? _observedId;
  void observe(Map game, DateTime now) {
    final rows = game['day_messages'] as List? ?? [];
    if (rows.isEmpty || rows.last['id'] == _observedId) return;
    final players = (game['players'] as List? ?? []).whereType<Map>();
    for (final row in rows.reversed) {
      if (row['id'] == _observedId) break;
      if (players.any((p) => p['id'] == row['author'] && p['is_bot'] != true)) {
        _humanAt = now;
        _due = null;
        break;
      }
    }
    _observedId = rows.last['id'] as String?;
  }

  final _seen = <String>{};
  final _affinity = <String, String>{};
  String? _event, _topic, _tail, _pending, _speaker;
  List<String> _script = const [];
  List<String> _cast = const [];
  int _turn = 0;
  DateTime? _due, _last;
  bool get active => _due != null;
  bool suppressInitiative(DateTime now) =>
      active || (_last != null && now.difference(_last!).inSeconds < 20);

  String? _subject(Map game) {
    final night = game['night'];
    if (night is! int || night < 1) return null;
    if (game['phase'] == 'day' && game['death_batch'] == 'night-$night') {
      final deaths = game['deaths'];
      if (deaths is! List) return null;
      return deaths.isEmpty
          ? 'quiet'
          : deaths.length == 1
          ? 'one'
          : 'many';
    }
    if (game['phase'] == 'vote_result' &&
        game['death_batch'] == 'vote-$night') {
      final result = game['vote_result'];
      if (result is! Map) return null;
      return switch (result['reason']) {
        'tie' when result['eliminated'] == null => 'tie',
        'blank' when result['eliminated'] == null => 'blank',
        'abstention' when result['cast'] == 0 => 'noBallot',
        'elimination' when result['eliminated'] != null => 'out',
        _ => null,
      };
    }
    if (game['is_night'] == true) {
      final weather = game['weather'];
      final kind = weather is Map ? weather['kind'] : null;
      return kind == 'storm'
          ? 'storm'
          : kind == 'rain'
          ? 'rain'
          : 'night';
    }
    return null;
  }

  Map<String, dynamic>? next(
    String id,
    Map game,
    DateTime now, {
    bool humanPending = false,
  }) {
    final auto = game['auto_mdj'];
    if (auto is! Map || auto['theme'] != 'classic' || game['closed'] == true) {
      _due = null;
      return null;
    }
    final topic = _subject(game);
    if (topic == null ||
        game['paused'] == true ||
        game['chat_open'] != true ||
        game['chat_context'] != 'free' ||
        game['phase'] == 'ended') {
      _due = null;
      return null;
    }
    final event =
        '${game['night']}:${game['is_night'] == true ? 'night' : game['phase']}';
    final messages = game['day_messages'] as List? ?? [];
    final last = messages.isEmpty ? null : messages.last as Map;
    final tail = last?['id'] as String?;
    final newEvent = event != _event;
    if (newEvent && _seen.contains(event)) return null;
    if (!newEvent && !active) return null;
    final alive = (game['alive_ids'] as List? ?? []).toSet();
    final players = (game['players'] as List? ?? [])
        .whereType<Map>()
        .where((p) => p['connected'] != false && alive.contains(p['id']))
        .toList();
    final bots = players
        .where((p) => p['is_bot'] == true)
        .map((p) => p['id'] as String)
        .toList();
    if (newEvent) {
      _event = event;
      _seen.add(event);
      _due = null;
      if (bots.length < 2 ||
          players.length == bots.length ||
          humanPending ||
          (_humanAt != null && now.difference(_humanAt!).inSeconds < 10) ||
          (_last != null && now.difference(_last!).inSeconds < 40))
        return null;
      final vote = game['phase'] == 'vote_result';
      if (_random.nextInt(100) >=
          (vote
              ? 45
              : game['is_night'] == true
              ? 30
              : 80))
        return null;
      bots.shuffle(_random);
      final friend = _affinity[bots.first];
      if (friend != null && bots.contains(friend) && _random.nextBool()) {
        bots.remove(friend);
        bots.insert(1, friend);
      }
      _cast = bots.take(2).toList();
      _topic = topic;
      final options = _lines[topic]!;
      final bag = _used.putIfAbsent(topic, () => []);
      if (bag.isEmpty) {
        bag.addAll(List.generate(options.length, (i) => i)..shuffle(_random));
        if (identical(_script, options[bag.last]))
          bag.insert(0, bag.removeLast());
      }
      _script = options[bag.removeLast()];
      // Match the speaker to the line, without changing the event described.
      final mood = _script.first.contains('😂') || _script.first.contains('😅')
          ? BotTemperament.playful
          : _script.first.contains('…')
          ? BotTemperament.theatrical
          : _script.first.contains('?')
          ? BotTemperament.direct
          : BotTemperament.prudent;
      if (styles[_cast.last] == mood && styles[_cast.first] != mood) {
        _cast = _cast.reversed.toList();
      }
      _tail = tail;
      _pending = null;
      _turn = 0;
      _due = now.add(Duration(seconds: vote ? 2 : 5 + _random.nextInt(4)));
    }
    if (humanPending ||
        topic != _topic ||
        !_cast.every(bots.contains) ||
        players.length == bots.length) {
      _due = null;
      return null;
    }
    if (_pending != null) {
      if (tail == _tail) {
        if (now.difference(_last!).inSeconds >= 3) _due = null;
        return null;
      }
      if (last?['author'] != _speaker ||
          last?['text'] != _pending ||
          (messages.length > 1 &&
              messages[messages.length - 2]['id'] != _tail)) {
        _due = null;
        return null;
      }
      _pending = null;
      _tail = tail;
      if (_turn >= _script.length) {
        _affinity[_cast.first] = _cast.last;
        _due = null;
        return null;
      }
    }
    if (tail != _tail) {
      _due = null;
      return null;
    }
    if (now.isBefore(_due!) || id != _cast[_turn % 2]) return null;
    _speaker = id;
    _pending = _script[_turn++];
    _last = now;
    _due = now.add(Duration(milliseconds: 2100 + _random.nextInt(1100)));
    return {
      'action': 'day.chat',
      'phase_revision': game['phase_revision'],
      'text': _pending,
      if (_turn > 1) 'reply_to': _tail,
    };
  }
}
