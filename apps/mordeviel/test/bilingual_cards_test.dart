import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/services.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/cards/card_gallery.dart';
import 'package:mordeviel/cards/classic_role.dart';
import 'package:mordeviel/content/game_language.dart';
import 'package:mordeviel/content/pack_store_native.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'english_gameplay_test.dart' show FixtureStore;

void main() {
  const out = String.fromEnvironment('CARDS_PREVIEW');
  if (out.isEmpty) return;
  testWidgets('63 bilingual card fronts', (tester) async {
    SharedPreferences.setMockInitialValues({});
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
      const MethodChannel('plugins.flutter.io/path_provider'),
      (call) async => out,
    );
    await tester.runAsync(() async {
      await PackStore.instance.initialize();
    });
    for (final f in {
      'Cormorant': 'CormorantGaramond',
      'VillageSans': 'SourceSans3',
    }.entries) {
      final bytes = File('assets/fonts/${f.value}[wght].ttf').readAsBytesSync();
      await (FontLoader(
        f.key,
      )..addFont(Future.value(ByteData.sublistView(bytes)))).load();
    }
    tester.view.physicalSize = const Size(7 * 210, 3 * 300);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    for (final en in [false, true]) {
      if (en)
        await tester.runAsync(() async {
          await GameLanguage.instance.select(
            true,
            installedStore: FixtureStore(
              const String.fromEnvironment('EN_PACK_TEST'),
            ),
          );
        });
      for (final mode in CardAmbience.values) {
        final cards = [
          for (final r in collectionCards)
            configuredRole(r.id, edition: mode.asset),
          configuredRole('villager', feminine: true, edition: mode.asset),
        ];
        if (mode != CardAmbience.classic) {
          final context = tester.element(find.byType(Wrap).first);
          await tester.runAsync(() async {
            for (final role in cards) {
              final asset = editionArt(role, mode == CardAmbience.horror);
              final path = PackStore.instance.pathFor(asset)!;
              await precacheImage(
                ResizeImage.resizeIfNeeded(864, null, FileImage(File(path))),
                context,
              );
            }
          });
        }
        await tester.pumpWidget(
          MaterialApp(
            debugShowCheckedModeBanner: false,
            home: Scaffold(
              body: RepaintBoundary(
                key: const ValueKey('sheet'),
                child: Wrap(
                  children: [
                    for (final role in cards)
                      SizedBox(
                        width: 210,
                        height: 300,
                        child: RoleCardFront(role: role, ambience: mode),
                      ),
                  ],
                ),
              ),
            ),
          ),
        );
        await tester.pump();
        final context = tester.element(find.byType(Wrap).first);
        await tester.runAsync(() async {
          for (final im
              in tester.widgetList<Image>(find.byType(Image)).toList()) {
            await precacheImage(im.image, context);
          }
        });
        await tester.pump();
        expect(find.byType(EditionIcon), findsNothing);
        expect(find.byType(RoleCardFront), findsNWidgets(21));
        expect(find.text(en ? 'THE SEER' : 'LA VOYANTE'), findsOneWidget);
        final b = tester.renderObject<RenderRepaintBoundary>(
          find.byKey(const ValueKey('sheet')),
        );
        await tester.runAsync(() async {
          final image = await b.toImage(pixelRatio: 1.6);
          final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
          await File(
            '$out/${mode.asset}-${en ? "en" : "fr"}.png',
          ).writeAsBytes(bytes!.buffer.asUint8List());
          image.dispose();
        });
      }
    }
  }, timeout: const Timeout(Duration(minutes: 3)));
}
