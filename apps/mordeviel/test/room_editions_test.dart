import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/content/prepare_room_content.dart';
import 'package:mordeviel/cards/lineup_thumbnail.dart';
import 'package:mordeviel/cards/card_gallery.dart';
import 'package:mordeviel/content/content_image.dart';
import 'package:mordeviel/cards/classic_role.dart';

void main() {
  test('Daily packs before joining', () {
    expect(
      roomPackIds({
        'auto_mdj': {'theme': 'classic'},
      }, playsAudio: true),
      isEmpty,
    );
    expect(
      roomPackIds({
        'auto_mdj': {'theme': 'intense'},
      }, playsAudio: true),
      {'intense-cards', 'voice-intense-male'},
    );
    expect(
      roomPackIds({
        'auto_mdj': {'theme': 'horror'},
      }, playsAudio: true),
      {'horror-cards', 'horror-village', 'horror-ambience', 'voice-old-wizard'},
    );
    expect(roomPackIds({'visual_pack': 'horror'}, playsAudio: false), {
      'horror-cards',
      'horror-village',
    });
  });
  test('Mixed active copies and mayor', () {
    final room = <String, dynamic>{
      'visual_pack': 'classic',
      'deck': {'villager': 2, 'seer': 0},
      'card_styles': {
        'villager#0': 'classic',
        'villager#1': 'intense',
        'seer': 'horror',
      },
    };
    expect(roomPackIds(room, playsAudio: true), {'intense-cards'});
    expect(lineupEditions(room, 'villager', 2), ['classic', 'intense']);
    expect(lineupEditions(room, 'seer', 0), ['horror']);
    room['card_styles']['mayor'] = 'horror';
    expect(roomPackIds(room, playsAudio: true), {
      'intense-cards',
      'horror-cards',
    });
  });
  testWidgets('Lineup follows the selected edition', (tester) async {
    for (final mode in CardAmbience.values) {
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: Center(
              child: LineupThumbnail(
                room: {'visual_pack': mode.asset},
                role: configuredRole('seer'),
                count: 1,
              ),
            ),
          ),
        ),
      );
      if (mode == CardAmbience.classic) {
        expect(find.byType(ContentImage), findsNothing);
      } else {
        expect(
          tester.widget<ContentImage>(find.byType(ContentImage)).asset,
          mode == CardAmbience.horror
              ? 'assets/cards/horror/seer.png'
              : 'assets/cards/intense/seer_intense.jpg',
        );
      }
    }
  });
}
