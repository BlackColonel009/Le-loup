import 'english_gameplay_test.dart' show FixtureStore;
import 'package:mordeviel/content/game_language.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/coins/welcome_chest.dart';

void main() {
  const root = String.fromEnvironment('CHEST_PREVIEW');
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

  testWidgets('Sage welcome at phone size', (tester) async {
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
          child: Scaffold(
            backgroundColor: Color(0xff0c0a14),
            body: WelcomeChest(gift: {'user_id': 42, 'nickname': 'Aline', 'months': 2, 'loyalty': bool.fromEnvironment('LOYALTY')}),
          ),
        ),
      ),
    );
    await tester.runAsync(() async {
      await precacheImage(
        const AssetImage('assets/rewards/blessing.png'),
        tester.element(find.byType(WelcomeChest)),
      );
      await precacheImage(
        const AssetImage('assets/events/sage.png'),
        tester.element(find.byType(WelcomeChest)),
      );
    });
    await tester.pump();
    final boundary = tester.renderObject<RenderRepaintBoundary>(
      find.byKey(const ValueKey('scene')),
    );
    await tester.runAsync(() async {
      final image = await boundary.toImage(pixelRatio: 1.5);
      final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
      await File(
        '$root/chest-${englishPack.isEmpty ? "fr" : "en"}.png',
      ).writeAsBytes(bytes!.buffer.asUint8List());
      image.dispose();
    });
  });
}
