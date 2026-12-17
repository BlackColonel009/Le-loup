import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:mordeviel/design/game_theme.dart';
import 'package:mordeviel/design/home_top_bar.dart';
import 'package:mordeviel/design/living_village.dart';
import 'package:mordeviel/design/village_guide.dart';
import 'package:mordeviel/main.dart';

void main() {
  testWidgets('Replay action on a narrow phone', (tester) async {
    FlutterSecureStorage.setMockInitialValues({});
    SharedPreferences.setMockInitialValues({});
    tester.view.devicePixelRatio = 1;
    tester.view.physicalSize = const Size(320, 640);
    addTearDown(tester.view.reset);
    var taps = 0;
    await tester.pumpWidget(MaterialApp(
      home: Scaffold(appBar: HomeTopBar(onReplay: () => taps++)),
    ));
    await tester.pump();
    await tester.tap(find.byTooltip('Revoir la légende de Mordeviel'));
    expect(taps, 1);
    await tester.pumpWidget(const SizedBox());
  });

  testWidgets('Skip once and replay the guide manually', (tester) async {
    FlutterSecureStorage.setMockInitialValues({});
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(
      MaterialApp(
        home: Builder(
          builder: (context) => Scaffold(
            body: Column(
              children: [
                TextButton(
                  onPressed: () => openVillageGuide(context, automatic: true),
                  child: const Text('Lancement'),
                ),
                TextButton(
                  onPressed: () => openVillageGuide(context),
                  child: const Text('Revoir'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
    Future<void> tap(String label) async {
      await tester.tap(find.text(label));
      await tester.pumpAndSettle();
    }

    await tap('Lancement');
    await tap('Passer');
    await tap('Lancement');
    expect(find.byType(VillageTour), findsNothing);
    await tap('Revoir');
    await tap('Je t’écoute');
    await tester.tap(find.byTooltip('Retour'));
    await tester.pumpAndSettle();
    expect(find.text('Je t’écoute'), findsOneWidget);
    await tap('Passer');
  });
  test('local light and tavern crossfades', () {
    for (final (hour, value) in [
      (4, 0.0),
      (6, .5),
      (12, 1.0),
      (18, .5),
      (22, 0.0),
    ]) {
      expect(daylight(DateTime(2026, 12, 16, hour)), closeTo(value, .01));
    }
    expect(tavernOpacity(0), 0);
    expect(tavernOpacity(48), inExclusiveRange(0, 1));
    expect(tavernOpacity(52), 1);
    expect(tavernOpacity(72), 0);
  });
  const capture = bool.fromEnvironment('CAPTURE_HOME');
  setUpAll(() async {
    if (!capture) return;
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
  for (final size in [const Size(390, 844), const Size(844, 390)]) {
    testWidgets('Visit with the Sage $size', (tester) async {
      tester.view.physicalSize = size;
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final boundary = GlobalKey();
      await tester.pumpWidget(
        RepaintBoundary(
          key: boundary,
          child: MaterialApp(
            debugShowCheckedModeBanner: false,
            theme: GameTheme.classic,
            home: MediaQuery(
              data: MediaQueryData(
                size: size,
                padding: const EdgeInsets.only(top: 28, bottom: 20),
              ),
              child: const VillageTour(nickname: 'Logan'),
            ),
          ),
        ),
      );
      final context = tester.element(find.byType(VillageTour));
      if (capture) {
        await tester.runAsync(() async {
          for (final path in [
            'assets/backgrounds/village.png',
            currentGuide.sheet,
          ]) {
            if (context.mounted) await precacheImage(AssetImage(path), context);
          }
        });
      }
      expect(find.textContaining('Logan'), findsOneWidget);
      for (final (i, label) in [
        'Je t’écoute',
        'Et au réveil ?',
        'Je suis prêt',
        'Explorer librement',
      ].indexed) {
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
        if (capture) {
          await tester.runAsync(() async {
            final image =
                await (boundary.currentContext!.findRenderObject()!
                        as RenderRepaintBoundary)
                    .toImage();
            final bytes = await image.toByteData(
              format: ui.ImageByteFormat.png,
            );
            await File(
              'build/sage-${size.width.toInt()}-$i.png',
            ).writeAsBytes(bytes!.buffer.asUint8List());
            image.dispose();
          });
        }
        await tester.ensureVisible(find.text(label));
        if (i < 3) await tester.tap(find.text(label));
      }
    });
    testWidgets('Home cycle $size', (tester) async {
      FlutterSecureStorage.setMockInitialValues({});
      SharedPreferences.setMockInitialValues({});
      tester.view.physicalSize = size;
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final boundary = GlobalKey();
      var hour = 12;
      await tester.pumpWidget(
        RepaintBoundary(
          key: boundary,
          child: MaterialApp(
            debugShowCheckedModeBanner: false,
            theme: GameTheme.classic,
            home: MediaQuery(
              data: MediaQueryData(
                size: size,
                padding: const EdgeInsets.only(top: 28, bottom: 20),
              ),
              child: WelcomeScreen(
                homeClock: () => DateTime(2026, 12, 16, hour),
              ),
            ),
          ),
        ),
      );
      final context = tester.element(find.byType(LivingVillage));
      if (capture) {
        await tester.runAsync(() async {
          for (final path in [
            'assets/branding/logo.png',
            'assets/backgrounds/village.png',
            'assets/backgrounds/${size.width > size.height ? 'landscape' : 'portrait'}.jpg',
          ]) {
            if (context.mounted) await precacheImage(AssetImage(path), context);
          }
        });
      }
      const film = bool.fromEnvironment('FILM_HOME');
      final frames = film && size.width == 390;
      var previous = 0;
      for (final (name, ms) in [
        ('jour', 1000),
        if (frames)
          for (var i = 0; i < 180; i++) ('frame$i', 44000 + i * 50),
        ('taverne', 53000),
        if (frames)
          for (var i = 180; i < 360; i++) ('frame$i', 64500 + (i - 180) * 50),
        ('nuit', 75000),
      ]) {
        if (ms > 53000) hour = 23;
        await tester.pump(Duration(milliseconds: ms - previous));
        previous = ms;
        await tester.pump();
        expect(tester.takeException(), isNull);
        expect(
          find.byKey(const ValueKey('home-challenges')).hitTestable(),
          findsOneWidget,
        );
        if (capture) {
          await tester.runAsync(() async {
            final image =
                await (boundary.currentContext!.findRenderObject()!
                        as RenderRepaintBoundary)
                    .toImage();
            final bytes = await image.toByteData(
              format: ui.ImageByteFormat.png,
            );
            await File(
              'build/${size.width.toInt()}-$name.png',
            ).writeAsBytes(bytes!.buffer.asUint8List());
            image.dispose();
          });
        }
      }
      await tester.pumpWidget(const SizedBox());
    });
  }
}
