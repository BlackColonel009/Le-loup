part of 'night_game.dart';

class _Spirits {
  final messages = <Map<String, String>>[];
  final positions = <String, List<double>>{};
  final picks = <String, Map<String, String>>{};
  final last = <String, DateTime>{};
  int replies = 0;
}

extension _SpiritGame on NightGame {
  Map<String, dynamic> _spiritView(String id) => {
    'roles': Map.of(roles),
    'camps': {for (final player in roles.keys)
      player: _extra.lovers.containsKey(player) ? 'lovers' : _camp(player)},
    'editions': Map.of(_editions),
    'positions': Map.of(_spirits.positions),
    'messages': List.of(_spirits.messages),
    'picks': Map<String, String>.of(_spirits.picks[id] ?? {}),
  };

  Map<String, int> _spiritBonus() => {
    for (final entry in _spirits.picks.entries)
      if (!alive.contains(entry.key) && !spiritBots.contains(entry.key))
        entry.key:
            (entry.value['winner'] == winner && winner != null ? 5 : 0) +
            (entry.value['night'] == '$night' ? 5 : 0),
  };

  void _spiritAction(String id, Map<String, dynamic> a) {
    Never reject() => throw StateError('Action indisponible.');
    if (!isSpirit(id) || paused || closed || a['phase_revision'] != revision)
      reject();
    final now = _clock();
    final op = a['action'];
    final key = '$id/$op';
    final last = _spirits.last[key];
    if (last != null &&
        now.difference(last).inMilliseconds <
            (op == 'spirit.chat' ? 1200 : 300))
      reject();
    final target = a['target'];
    switch (op) {
      case 'spirit.move':
        if (target is! String || target.length > 30) reject();
        final xy = target
            .split(',')
            .map(double.tryParse)
            .whereType<double>()
            .toList();
        if (target.split(',').length != 2 ||
            xy.length != 2 ||
            xy.any((v) => !v.isFinite || v < 0 || v > 1))
          reject();
        _spirits.positions[id] = xy;
      case 'spirit.chat':
        final text = a['text'];
        if (text is! String || text.trim().isEmpty || text.length > 240)
          reject();
        final log = _spirits.messages;
        log.add({'id': id, 'text': text.trim()});
        final bots = spiritBots.where(isSpirit).toList();
        if (bots.isNotEmpty &&
            !spiritBots.contains(id) &&
            (_spirits.last['bot'] == null ||
                now.difference(_spirits.last['bot']!).inSeconds >= 18)) {
          final n = _spirits.replies++;
          final kind =
              RegExp(
                r'(salut|hello|hey|hi|bonjour|coucou)',
                caseSensitive: false,
              ).hasMatch(text)
              ? 'hello'
              : _atNight
              ? 'night'
              : 'day';
          log.add({
            'id': bots[n % bots.length],
            'cue': kind,
            'variant': '${n % 3}',
          });
          _spirits.last['bot'] = now;
        }
        if (log.length > 40) log.removeRange(0, log.length - 40);
      case 'spirit.winner':
      case 'spirit.night':
        if (target is! String ||
            winner != null ||
            !['day', 'sleep'].contains(phase))
          reject();
        final field = op == 'spirit.winner' ? 'winner' : 'night';
        if (field == 'winner'
            ? !const {
                'village',
                'wolves',
                'white_wolf',
                'lovers',
                'angel',
                'sulfuron',
                'piper',
                'draw',
              }.contains(target)
            : ![for (int i = 0; i <= 5; i++) '${night + i}'].contains(target))
          reject();
        final picks = _spirits.picks.putIfAbsent(id, () => {});
        if (picks.containsKey(field)) reject();
        picks[field] = target;
      default:
        reject();
    }
    _spirits.last[key] = now;
  }
}
