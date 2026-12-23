import 'package:mordeviel/content/game_language.dart';
import 'package:flutter/material.dart';
import 'require_packs.dart';

Set<String> roomPackIds(Map<String, dynamic> room, {required bool playsAudio}) {
  final daily = room['auto_mdj'] as Map?;
  final theme =
      room['visual_pack'] ??
      room['environment'] ??
      daily?['theme'] ??
      room['theme'] ??
      'classic';
  final profile =
      room['narration_profile'] ??
      (daily == null
          ? 'classic_male'
          : switch (theme) {
              'intense' => 'intense_male',
              'horror' => 'old_wizard',
              _ => 'classic_male',
            });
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

  return <String>{
    if (theme == 'intense' || uses('intense')) 'intense-cards',
    if (theme != 'horror' && uses('horror')) 'horror-cards',
    if (theme == 'horror') ...[
      'horror-cards',
      'horror-village',
      if (playsAudio) 'horror-ambience',
    ],
    if (playsAudio &&
        room['automatic_narration'] != false &&
        !profile.startsWith('classic_'))
      'voice-${profile.replaceAll('_', '-')}',
  };
}

Future<bool> prepareRoomContent(
  BuildContext context,
  Map<String, dynamic> room, {
  required bool playsAudio,
}) {
  return ensurePacksAvailable(
    context,
    roomPackIds(room, playsAudio: playsAudio),
    reason: tr(
      'Le décor, les cartes ou la voix choisis par le MDJ nécessitent ces packs avant de poursuivre.',
    ),
  );
}
