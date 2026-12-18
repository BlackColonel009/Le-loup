import 'package:mordeviel/cards/classic_role.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/village/village_map.dart';
import 'package:mordeviel/village/spirit_world.dart';
import 'package:mordeviel/content/game_language.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'english_gameplay_test.dart' show FixtureStore;
import 'village_test.dart' as fixtures;

void main() {
  test('Distinct seals for all roles and the mayor', () {
    final ids = collectionCards.map((card) => card.id).toSet();
    expect(SpiritSeal.symbols.keys.toSet(), ids);
    expect(SpiritSeal.symbols.values.toSet().length, ids.length);
  });
  const pack = String.fromEnvironment('EN_PACK_TEST');
  for (final en in [false, if (pack.isNotEmpty) true]) {
    testWidgets('Spirit chat, prediction and role · $en', (tester) async {
      SharedPreferences.setMockInitialValues({});
      if (en) {
        addTearDown(() => GameLanguage.instance.select(false));
        await tester.runAsync(
          () => GameLanguage.instance.select(
            true,
            installedStore: FixtureStore(pack),
          ),
        );
      }
      final room = fixtures.room();
      final data = {
        'roles': {'p0': 'werewolf'},
        'editions': {},
        'messages': [
          {'id': 'p0', 'cue': 'hello', 'variant': '0'},
        ],
        'positions': {},
        'picks': {},
      };
      final events = <String>[];
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: SingleChildScrollView(
              child: SpiritPanel(
                data: data,
                players: (room['players'] as List).cast<Map<String, dynamic>>(),
                game: {'phase': 'day', 'night': 2},
                online: true,
                send: (k, v) => events.add('$k=$v'),
              ),
            ),
          ),
        ),
      );
      await tester.tap(find.byType(ExpansionTile));
      await tester.pumpAndSettle();
      expect(
        find.textContaining(en ? 'Welcome beyond' : 'Bienvenue de'),
        findsOneWidget,
      );
      await tester.enterText(find.byType(TextField), 'Hello');
      await tester.tap(find.byIcon(Icons.send));
      await tester.pump();
      await tester.tap(find.text(en ? 'Winner' : 'Vainqueur'));
      await tester.pumpAndSettle();
      await tester.tap(find.text(en ? 'Wolves' : 'Loups'));
      await tester.pumpAndSettle();
      expect(events, ['chat=Hello', 'winner=wolves']);
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: VillageMap(
              room: room,
              spirits: data,
              onHouse: (_) {},
              onChat: () {},
              animateGhosts: false,
              displayHeight: 400,
            ),
          ),
        ),
      );
      await tester.pump();
      expect(find.byType(SpiritBadge), findsOneWidget);
      expect(
        tester.widget<SpiritSeal>(find.byType(SpiritSeal)).role,
        'werewolf',
      );
      await tester.pumpWidget(const SizedBox());
    });
  }
}
