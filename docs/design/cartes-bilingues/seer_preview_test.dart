import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/cards/classic_role.dart';
import 'package:mordeviel/content/game_language.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'english_gameplay_test.dart' show FixtureStore;

class SeerPreview extends StatelessWidget {
  const SeerPreview({super.key});
  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: GameLanguage.instance,
    builder: (_, _) {
      final role = configuredRole('seer');
      final en = GameLanguage.instance.english;
      return AspectRatio(
        aspectRatio: 1049 / 1500,
        child: FittedBox(
          child: SizedBox(
            width: 420,
            height: 600,
            child: Stack(
              fit: StackFit.expand,
              children: [
                Image.asset('assets/cards/seer_blank.png', fit: BoxFit.fill),
                Positioned(
                  top: 363,
                  height: 49,
                  left: 40,
                  right: 40,
                  child: Center(
                    child: Text(
                      (en ? 'The ${role.name}' : 'La ${role.name}')
                          .toUpperCase(),
                      style: const TextStyle(
                        fontFamily: 'Cormorant',
                        fontWeight: FontWeight.w700,
                        fontSize: 34,
                        letterSpacing: 1.6,
                        color: Color(0xffffdf9a),
                        shadows: [
                          Shadow(
                            offset: Offset(0, 2),
                            blurRadius: 4,
                            color: Colors.black,
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
                Positioned(
                  top: 416,
                  left: 46,
                  right: 46,
                  height: 96,
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text(
                        '${en ? "TEAM" : "CAMP"} • ${tr(role.camp).toUpperCase()}',
                        style: const TextStyle(
                          fontFamily: 'VillageSans',
                          fontSize: 16,
                          fontWeight: FontWeight.w700,
                          letterSpacing: 2,
                          color: Color(0xff65351b),
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        role.summary,
                        textAlign: TextAlign.center,
                        style: const TextStyle(
                          fontFamily: 'VillageSans',
                          fontSize: 22,
                          height: 1.1,
                          fontWeight: FontWeight.w600,
                          color: Color(0xff2b160e),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    },
  );
}

void main() {
  testWidgets('One illustration, two languages', (tester) async {
    const root = String.fromEnvironment('EN_PACK_TEST');
    SharedPreferences.setMockInitialValues({});
    tester.view.physicalSize = const Size(420, 600);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    for (final f in {
      'Cormorant': 'CormorantGaramond',
      'VillageSans': 'SourceSans3',
    }.entries) {
      final bytes = File(
        'assets/fonts/${f.value}[wght].ttf',
      ).readAsBytesSync();
      await (FontLoader(
        f.key,
      )..addFont(Future.value(ByteData.sublistView(bytes)))).load();
    }
    await tester.pumpWidget(
      const MaterialApp(
        debugShowCheckedModeBanner: false,
        home: Scaffold(
          body: RepaintBoundary(key: ValueKey('card'), child: SeerPreview()),
        ),
      ),
    );
    await tester.runAsync(() async {
      await precacheImage(
        const AssetImage('assets/cards/seer_blank.png'),
        tester.element(find.byType(SeerPreview)),
      );
    });
    for (final lang in ['fr', 'en']) {
      if (lang == 'en')
        await tester.runAsync(() async {
          await GameLanguage.instance.select(
            true,
            installedStore: FixtureStore(root),
          );
        });
      await tester.pump();
      expect(
        find.text(lang == 'fr' ? 'LA VOYANTE' : 'THE SEER'),
        findsOneWidget,
      );
      final b = tester.renderObject<RenderRepaintBoundary>(
        find.byKey(const ValueKey('card')),
      );
      await tester.runAsync(() async {
        final image = await b.toImage(pixelRatio: 1.25);
        final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
        await File(
          '$root/../seer-$lang.png',
        ).writeAsBytes(bytes!.buffer.asUint8List());
        image.dispose();
      });
    }
  });
}

