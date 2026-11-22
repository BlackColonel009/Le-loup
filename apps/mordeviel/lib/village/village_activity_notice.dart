/// Mirrors only the effects already authorized for this participant's map.
/// Never consumes assignments or another participant's private state.
Set<String> visibleMapActivities(
  Map room,
  Map? own, {
  required bool isHost,
  String? selfId,
}) {
  final game = room['game'] as Map? ?? {};
  if (game['paused'] == true || room['phase'] == 'ended') return {};
  final host = isHost ? room['game_host'] as Map? : null;
  final current = own?['phase_revision'] == game['phase_revision'];
  final keys = <String>{};
  if (game['is_night'] == true) {
    final protected = isHost
        ? (host?['protected'])
        : current
        ? (own?['guardian_protected_id'])
        : null;
    if (protected is String) keys.add('guard:${game['night']}:$protected');
  }
  if (room['phase'] == 'wolves') {
    final spotted = isHost
        ? (host?['spotted_girls'])
        : current
        ? (own?['spotted_girls'])
        : null;
    for (final id in (spotted as List? ?? []).whereType<String>()) {
      keys.add('peek:${game['night']}:$id');
    }
    if (!isHost &&
        current &&
        own?['role'] == 'little_girl' &&
        own?['alive'] == true &&
        own?['is_pack'] != true &&
        selfId != null) {
      keys.add('peek:${game['night']}:$selfId');
    }
  }
  final day = [
    'day',
    'mayor_election',
    'voting',
    'vote_result',
  ].contains(room['phase']);
  final pack =
      room['phase'] == 'wolves' &&
      (isHost ||
          current &&
              own?['alive'] == true &&
              (own?['is_pack'] == true || own?['role'] == 'werewolf'));
  final reactions = day
      ? game['reactions']
      : pack
      ? (isHost ? (host?['wolf_reactions']) : (own?['reactions']))
      : null;
  for (final reaction in (reactions as List? ?? []).whereType<Map>()) {
    if (reaction['id'] is String) keys.add('reaction:${reaction['id']}');
  }
  return keys;
}
