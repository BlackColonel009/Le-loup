import 'english_gameplay_test.dart' show FixtureStore;
import 'package:mordeviel/content/game_language.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/profile/prestige.dart';

void main() {
  const root = String.fromEnvironment('PRESTIGE_PREVIEW');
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
  testWidgets('Render actual level 100 ceremony', (tester) async {
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      MaterialApp(
        debugShowCheckedModeBanner: false,
        theme: ThemeData.dark().copyWith(
          textTheme: ThemeData.dark().textTheme.apply(
            fontFamily: 'VillageSans',
          ),
        ),
        home: const RepaintBoundary(
          key: ValueKey('scene'),
          child: PrestigeCeremony(
            before: {
              'level': 99,
              'floor': 53000,
              'xp': 53900,
              'next_xp': 54000,
              'tier': 90,
            },
            after: {
              'level': 100,
              'floor': 54000,
              'xp': 54000,
              'next_xp': null,
              'tier': 100,
            },
          ),
        ),
      ),
    );
    await tester.runAsync(() async {
      await precacheImage(
        const AssetImage('assets/branding/prestige.png'),
        tester.element(find.byType(PrestigeCeremony)),
      );
    });
    await tester.pump();
    for (int i = 0; i <= 130; i++) {
      if (i != 0) await tester.pump(const Duration(milliseconds: 50));
      final boundary = tester.renderObject<RenderRepaintBoundary>(
        find.byKey(const ValueKey('scene')),
      );
      await tester.runAsync(() async {
        final image = await boundary.toImage(pixelRatio: 1.5);
        final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
        await File('$root/$i.png').writeAsBytes(bytes!.buffer.asUint8List());
        image.dispose();
      });
    }
  });
}
