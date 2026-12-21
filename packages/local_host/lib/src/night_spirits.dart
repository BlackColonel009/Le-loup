part of 'night_game.dart';

class _Spirits {
  final messages = <Map<String, String>>[];
  final positions = <String, List<double>>{};
  final picks = <String, Map<String, String>>{};
  final last = <String, DateTime>{};
  final revealed = <String, String>{};
  int sequence = 0;
  int replies = 0;
}

extension _SpiritGame on NightGame {
  void _revealCall(String call) {
    if (!spiritMode) return;
    final role = _nightCalls[call]?.$1;
    for (final id in alive) {
      // A pack meeting must not identify the White Wolf or the Father early.
      if ((role == 'pack' && roles[id] == 'werewolf') ||
          (roles[id] == role &&
              (call != 'village_watch' || editionOf(id) != 'classic') &&
              (call != 'elder_watch' || editionOf(id) != 'classic'))) {
        _spirits.revealed[id] = _cardTokens[id]!;
      }
    }
    if (call == 'hunter' && _hunter != null) {
      _spirits.revealed[_hunter!] = _cardTokens[_hunter!]!;
    }
  }

  Map<String, dynamic> _spiritView(String id) {
    final visible = <String>{
      for (final p in _spirits.revealed.keys)
        if (_spirits.revealed[p] == _cardTokens[p]) p,
      for (final p in roles.keys)
        if (p == id || (revealOnDeath && !alive.contains(p))) p,
    };
    return {
      'roles': {for (final p in visible) p: roles[p]},
      'camps': {
        for (final p in visible)
          p: _extra.lovers.containsKey(p) ? 'lovers' : _camp(p),
      },
      'editions': {for (final p in visible) p: editionOf(p)},
      'sequence': _spirits.sequence,
      'positions': Map.of(_spirits.positions),
      'messages': List.of(_spirits.messages),
      'picks': Map<String, String>.of(_spirits.picks[id] ?? {}),
    };
  }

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
        validateStickerMessage(text);
        final log = _spirits.messages;
        _spirits.sequence++;
        log.add({'id': id, 'text': text.trim()});
        final bots = spiritBots.where(isSpirit).toList();
        if (bots.isNotEmpty &&
            !spiritBots.contains(id) &&
            (_spirits.last['bot'] == null ||
                now.difference(_spirits.last['bot']!).inSeconds >= 18)) {
          final n = _spirits.replies++;
          final kind =
              RegExp(
                r'\b(salut|hello|hey|hi|bonjour|coucou)\b',
                caseSensitive: false,
              ).hasMatch(text)
              ? 'hello'
              : _atNight
              ? 'night'
              : 'day';
          _spirits.sequence++;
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
