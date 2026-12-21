import 'package:mordeviel/content/game_language.dart';
import 'package:flutter/material.dart';
import 'require_packs.dart';

Future<bool> prepareRoomContent(
  BuildContext context,
  Map<String, dynamic> room, {
  required bool playsAudio,
}) async {
  final profile = room['narration_profile'] as String? ?? 'classic_male';
  final styles = room['card_styles'] as Map? ?? {};
  final deck = room['deck'] as Map?;
  bool uses(String edition) {
    if (deck == null) return styles.values.contains(edition);
    if (styles['mayor'] == edition) return true;
    for (final role in deck.keys) {
      for (var i = 0; i < (deck[role] as int); i++) {
        if ((styles['$role#$i'] ?? styles[role]) == edition) return true;
      }
    }
    return false;
  }
  final required = <String>[
    if (room['visual_pack'] == 'intense' ||
        uses('intense'))
      'intense-cards',
    if (room['visual_pack'] != 'horror' &&
        uses('horror'))
      'horror-cards',
    if (room['visual_pack'] == 'horror') ...[
      'horror-cards',
      'horror-village',
      if (playsAudio) 'horror-ambience',
    ],
    if (playsAudio &&
        room['automatic_narration'] != false &&
        !profile.startsWith('classic_'))
      'voice-${profile.replaceAll('_', '-')}',
  ];
  return ensurePacksAvailable(
    context,
    required,
    reason:
        tr('Le décor, les cartes ou la voix choisis par le MDJ nécessitent ces packs avant de poursuivre.'),
  );
}
