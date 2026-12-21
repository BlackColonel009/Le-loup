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
  testWidgets('Ghost invitation, collapse, message preview and read badge', (
    t,
  ) async {
    final inbox = SpiritInbox();
    Future<void> render(int? count) async {
      await t.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: SpiritDock(
              inbox: inbox,
              enabled: true,
              panel: count == null
                  ? null
                  : SpiritPanel(
                      expanded: true,
                      selfId: 'me',
                      online: true,
                      players: const [
                        {'id': 'b', 'nickname': 'Lina'},
                      ],
                      send: (_, _) {},
                      game: const {'phase': 'day', 'night': 2},
                      data: {
                        'roles': {},
                        'picks': {},
                        'sequence': count,
                        'messages': [
                          if (count > 0) {'id': 'b', 'text': 'Coucou'},
                        ],
                      },
                    ),
              child: const Text('Village'),
            ),
          ),
        ),
      );
    }

    await render(null);
    expect(find.byKey(const ValueKey('ghost-open')), findsNothing);
    await render(0);
    expect(find.textContaining('Rejoins le salon'), findsOneWidget);
    await t.tap(find.byKey(const ValueKey('ghost-open')));
    await t.pump();
    expect(find.byIcon(Icons.add_reaction_outlined), findsOneWidget);
    await t.tap(find.byKey(const ValueKey('ghost-close')));
    await t.pump();
    await render(1);
    expect(find.text('Lina · Coucou'), findsOneWidget);
    await t.pump(const Duration(seconds: 6));
    expect(find.text('Lina · Coucou'), findsNothing);
    expect(inbox.unread, 1);
    await render(null);
  });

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
