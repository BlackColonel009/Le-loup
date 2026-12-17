import 'english_gameplay_test.dart' show FixtureStore;
import 'package:mordeviel/content/game_language.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/main.dart';
import 'package:mordeviel/design/game_theme.dart';
import 'package:mordeviel/design/home_village.dart';
import 'package:mordeviel/social/social_service.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

void main() {
  const root = String.fromEnvironment('HOME_PREVIEW');
  test('Public notices in both languages', () {
    expect(
      villageNotice({'kind': 'seats', 'theme': 'classic', 'seats': 1}, false),
      'Classique · 1 place libre',
    );
    expect(villageNotice({'kind': 'wolves'}, true), contains('pack'));
    expect(villageNotice({'kind': 'unknown'}, true), isEmpty);
  });
  test('Prestige bulletin uses both language catalogues', () {
    const event = {'kind': 'title', 'level': 100};
    expect(villageNotice(event, false), contains('Immortel de Mordeviel'));
    expect(villageNotice(event, true), contains('Immortal of Mordeviel'));
  });
  if (root.isEmpty) return;
  setUpAll(() async {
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

  const englishPack = String.fromEnvironment('EN_PACK_TEST');
  if (englishPack.isNotEmpty) {
    setUp(() async {
      SharedPreferences.setMockInitialValues({});
      await GameLanguage.instance.select(
        true,
        installedStore: FixtureStore(englishPack),
      );
    });
  }

  testWidgets('Actual home with sample progress', (tester) async {
    FlutterSecureStorage.setMockInitialValues({});
    SharedPreferences.setMockInitialValues({});
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      MaterialApp(
        debugShowCheckedModeBanner: false,
        theme: GameTheme.classic,
        home: RepaintBoundary(
          key: const ValueKey('scene'),
          child: WelcomeScreen(homeClock: () => DateTime(2026, 12, 17, 21)),
        ),
      ),
    );
    await tester.pump();
    final service = SocialService.instance;
    service.signedIn = true;
    service.userId = 42;
    service.nickname = 'Aline';
    service.prestige = {
      'level': 32,
      'tier': 30,
      'floor': 6400,
      'xp': 6700,
      'next_xp': 6800,
      'automatic': true,
    };
    service.villageNews = [
      {
        'kind': 'seats',
        'theme': 'classic',
        'seats': 3,
        'room_id': 'demo',
        'host': 'Jonas',
      },
    ];
    service.updateCoinBalance(1800);
    await tester.pump();
    await tester.runAsync(() async {
      for (final asset in [
        'assets/branding/logo.png',
        'assets/branding/prestige.png',
      ]) {
        await precacheImage(
          AssetImage(asset),
          tester.element(find.byType(WelcomeScreen)),
        );
      }
    });
    await tester.pump(const Duration(seconds: 2));
    await tester.pump();
    expect(find.textContaining('32 ·'), findsOneWidget);
    expect(
      find
          .text(englishPack.isEmpty ? 'Jouer en ligne' : 'Play online')
          .hitTestable(),
      findsOneWidget,
    );
    final boundary = tester.renderObject<RenderRepaintBoundary>(
      find.byKey(const ValueKey('scene')),
    );
    await tester.runAsync(() async {
      final image = await boundary.toImage(pixelRatio: 1.5);
      final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
      await File(
        '$root/home-${englishPack.isEmpty ? "fr" : "en"}.png',
      ).writeAsBytes(bytes!.buffer.asUint8List());
      image.dispose();
    });
    await tester.pumpWidget(const SizedBox());
    await tester.pump(const Duration(seconds: 2));
  });
}
