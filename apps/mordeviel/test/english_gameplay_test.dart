import 'dart:convert';
import 'package:flutter/services.dart';
import 'package:mordeviel/design/game_theme.dart';
import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/rendering.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/content/game_language.dart';
import 'package:mordeviel/content/pack_store_native.dart';
import 'package:mordeviel/village/game_history.dart';
import 'package:mordeviel/social/daily_room_info.dart';
import 'package:mordeviel/cards/classic_role.dart';
import 'package:mordeviel/cards/game_codex.dart';
import 'package:mordeviel/village/ending_data.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'night_panel_test.dart' as panel;

class FixtureStore extends PackStore {
  FixtureStore(this.root);
  final String root;
  @override
  bool installed(String id) => id == GameLanguage.pack;
  @override
  String? pathFor(String asset) {
    final pack = jsonDecode(
      File('$root/catalog.json').readAsStringSync(),
    )['packs'][0];
    final file = (pack['files'] as List).firstWhere((e) => e['asset'] == asset);
    return '$root/language-en/${pack["version"]}/${file["sha256"]}';
  }
}

Future<void> capture(WidgetTester tester, String name) async {
  const root = String.fromEnvironment('EN_PREVIEW');
  if (root.isEmpty) return;
  final boundary = tester.renderObject<RenderRepaintBoundary>(
    find.byKey(const ValueKey('english-preview')),
  );
  await tester.runAsync(() async {
    final image = await boundary.toImage(pixelRatio: 2);
    final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
    await File('$root/$name.png').writeAsBytes(bytes!.buffer.asUint8List());
    image.dispose();
  });
}

void main() {
  const path = String.fromEnvironment('EN_PACK_TEST');
  if (path.isEmpty) return;
  const doCapture = String.fromEnvironment('EN_PREVIEW') != '';
  setUpAll(() async {
    if (!doCapture) return;
    for (final entry in {
      'Cormorant': 'assets/fonts/CormorantGaramond[wght].ttf',
      'VillageSans': 'assets/fonts/SourceSans3[wght].ttf',
      'MaterialIcons':
          'C:/bibliotheque/flutter/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf',
    }.entries) {
      final bytes = await File(entry.value).readAsBytes();
      await (FontLoader(
        entry.key,
      )..addFont(Future.value(ByteData.sublistView(bytes)))).load();
    }
  });
  final language = GameLanguage.instance;
  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    await language.select(true, installedStore: FixtureStore(path));
  });
  tearDown(() async {
    await language.select(false);
  });
  test('English voice paths, endings and mixed-edition rules', () {
    for (final id in [
      'classic_male',
      'intense_female',
      'old_wizard',
      'ghost',
    ]) {
      expect(
        File(language.path('neural/$id/mdj_wolves.wav')!).lengthSync(),
        greaterThan(44),
      );
    }
    expect(tr('Appeler le Salvateur'), 'Call Guardian');
    expect(tr('Les Loups-Garous remportent la partie.'), 'The Werewolves win!');
    for (final ending in gameEndings.values) {
      expect(tr(ending.title), isNot(ending.title));
      expect(tr(ending.subtitle), isNot(ending.subtitle));
    }
    final chapters = codexChapters({
      'deck': {'seer': 1, 'villager': 2, 'werewolf': 1},
      'visual_pack': 'horror',
    });
    for (final chapter in chapters) {
      expect(
        tr(chapter.text),
        isNot(matches(RegExp('[éèçàù]|Le village|Les tirs|Le MDJ'))),
        reason: chapter.title,
      );
    }
  });
  test(
    'Real pack, team history, unmodified handles and French fallback',
    () async {
      const history = GameHistoryScreen(
        game: {},
        players: [
          {'id': 'a', 'nickname': 'Chasseur'},
          {'id': 'b', 'nickname': 'Alice {1}'},
        ],
      );
      expect(
        history.describe({
          'kind': 'effect',
          'effect': 'protected',
          'target': 'a',
        }),
        'The Guardian blocks the attack on Chasseur.',
      );
      expect(
        history.describe({
          'kind': 'death',
          'target': 'b',
          'cause': 'night',
          'role': 'seer',
        }),
        'Alice {1} (Seer) is eliminated: pack attack.',
      );
      expect(trf('{0} secondes restantes', [1]), '1 second left');
      expect(trf('{0} secondes restantes', [8]), '8 seconds left');
      expect(configuredRole('werewolf').name, 'Werewolf');
      for (final card in collectionCards) {
        for (final edition in ['classic', 'intense', 'horror']) {
          final role = configuredRole(card.id, edition: edition);
          expect(role.details, isNot(contains('Repères classiques')));
          expect(
            role.details,
            isNot(matches(RegExp('[éèçàù]'))),
            reason: '${card.id} $edition',
          );
        }
      }
      await language.select(false);
      expect(configuredRole('werewolf').name, 'Loup-Garou');
      expect(trf('{0} secondes restantes', [1]), '1 seconde restante');
    },
  );
  testWidgets('English player can vote on a phone', (tester) async {
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final state = panel.room('voting');
    state['game']['announcement'] =
        'Le village vote. Désignez un joueur ou choisissez le vote blanc.';
    final screen =
        panel.screen(
              state: state,
              private: {
                'phase_revision': 2,
                'id': 's',
                'alive': true,
                'can_vote': true,
                'role': 'seer',
              },
            )
            as MaterialApp;
    await tester.pumpWidget(
      RepaintBoundary(
        key: const ValueKey('english-preview'),
        child: MaterialApp(
          debugShowCheckedModeBanner: false,
          theme: GameTheme.classic,
          home: screen.home,
        ),
      ),
    );
    await tester.pump(const Duration(milliseconds: 300));
    expect(find.textContaining('0 / 2 ballots received'), findsOneWidget);
    expect(find.text('Confirm my vote'), findsOneWidget);
    await capture(tester, 'english-vote');
    expect(tester.takeException(), isNull);
    await tester.pumpWidget(const SizedBox());
  });
  testWidgets('Daily room and council on a narrow screen', (tester) async {
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: DailyRoomInfo(
            data: {'humans': 3, 'target': 12, 'ready_humans': 2},
          ),
        ),
      ),
    );
    expect(find.text('Automatic Game Master · 12 seats'), findsOneWidget);
    expect(find.text('Humans present: 3 · 2 ready'), findsOneWidget);
    for (final phase in ['seer', 'wolves', 'voting']) {
      final state = panel.room(phase);
      state['game']['is_night'] = phase != 'voting';
      state['game']['announcement'] = 'Voyante, ouvre les yeux.';
      await tester.pumpWidget(panel.screen(state: state, host: true));
      await tester.pump();
      expect(find.text('Seer, open your eyes.'), findsOneWidget);
      final labels = tester
          .widgetList<Text>(find.byType(Text))
          .map((t) => t.data ?? '')
          .join(' | ');
      expect(
        labels,
        isNot(
          matches(
            RegExp('[éèçàù]|village dort|secondes|joueurs|Appeler|vote blanc'),
          ),
        ),
        reason: labels,
      );
      expect(tester.takeException(), isNull);
    }
    await tester.pumpWidget(const SizedBox());
  });
}
