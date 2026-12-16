import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:mordeviel/design/game_theme.dart';
import 'package:mordeviel/events/mere_grand_teaser_button.dart';
import 'package:mordeviel/main.dart';
import 'package:mordeviel/social/daily_room_info.dart';
import 'package:mordeviel/village/village_chat.dart';
import 'package:mordeviel/village/village_navigation.dart';

void main() {
  setUp(() {
    FlutterSecureStorage.setMockInitialValues({});
    SharedPreferences.setMockInitialValues({});
  });
  setUpAll(() async {
    if (!const bool.fromEnvironment('CAPTURE_UPDATE')) return;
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
    testWidgets('Home shortcut stays fixed while scrolling at $size', (
      tester,
    ) async {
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
                disableAnimations: true,
                padding: const EdgeInsets.only(top: 24, bottom: 24),
              ),
              child: const WelcomeScreen(),
            ),
          ),
        ),
      );
      await tester.pump(const Duration(milliseconds: 200));
      final shortcut = find.byKey(const ValueKey('home-challenges'));
      final before = tester.getTopLeft(shortcut);
      await tester.ensureVisible(
        find.byKey(const ValueKey('mere-grand-teaser')),
      );
      await tester.pump(const Duration(milliseconds: 200));
      expect(tester.getTopLeft(shortcut), before);
      expect(shortcut.hitTestable(), findsOneWidget);
      expect(
        find.byKey(const ValueKey('mere-grand-teaser')).hitTestable(),
        findsOneWidget,
      );
      expect(tester.takeException(), isNull);
      if (const bool.fromEnvironment('CAPTURE_UPDATE') && size.width == 390) {
        await tester.runAsync(() async {
          final context = tester.element(find.byType(WelcomeScreen));
          for (final path in [
            'assets/backgrounds/portrait.jpg',
            'assets/store/gold_lock.png',
          ]) {
            if (context.mounted) await precacheImage(AssetImage(path), context);
          }
        });
        await tester.pump();
        await tester.runAsync(() async {
          final image =
              await (boundary.currentContext!.findRenderObject()
                      as RenderRepaintBoundary)
                  .toImage();
          final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
          await Directory('build/previews').create(recursive: true);
          await File(
            'build/previews/home_daily_update.png',
          ).writeAsBytes(bytes!.buffer.asUint8List());
          image.dispose();
        });
      }
      await tester.pumpWidget(const SizedBox());
    });
  }
  testWidgets(
    'First tap breaks chains, second opens the event with reduced motion',
    (tester) async {
      var tapped = 0;
      SharedPreferences.setMockInitialValues({});
      await tester.pumpWidget(
        MaterialApp(
          home: MediaQuery(
            data: const MediaQueryData(disableAnimations: true),
            child: Scaffold(
              body: Center(
                child: SizedBox(
                  width: 320,
                  child: MereGrandTeaserButton(onPressed: () => tapped++),
                ),
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const ValueKey('mere-grand-teaser')));
      await tester.pumpAndSettle();
      expect(tapped, 0);
      await tester.tap(find.byKey(const ValueKey('mere-grand-teaser')));
      await tester.pumpAndSettle();
      expect(tapped, 1);
      expect(tester.binding.transientCallbackCount, 0);
      expect(tester.takeException(), isNull);
    },
  );
  testWidgets(
    'Council stays public at night while the pack channel remains private',
    (tester) async {
      final room = <String, dynamic>{
        'phase': 'wolves',
        'players': [
          {'id': 'a', 'nickname': 'Luna'},
          {'id': 'b', 'nickname': 'Noé'},
        ],
        'game': {
          'phase_revision': 2,
          'night': 1,
          'chat_open': true,
          'day_messages': [
            {'id': 'public', 'author': 'b', 'text': 'Bonsoir le village'},
          ],
        },
      };
      final own = <String, dynamic>{
        'id': 'a',
        'alive': true,
        'is_pack': true,
        'can_act': true,
        'messages': [
          {'id': 'secret', 'author': 'a', 'text': 'Secret de meute'},
        ],
      };
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: VillageNavigation(
              destination: VillageDestination.council,
              phase: 'wolves',
              isHost: false,
              code: '123456',
              room: room,
              privateState: own,
              onSelect: (_) {},
              onCodex: () {},
              village: const SizedBox(),
              actions: const Text('Pouvoirs'),
              preparation: const SizedBox(),
              chat: const Text('Canal privé'),
              councilChat: VillageChat(
                room: room,
                privateState: own,
                publicOnly: true,
                isHost: false,
                connected: true,
                onSend: (_, _, _, {replyTo}) {},
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Bonsoir le village'), findsOneWidget);
      expect(find.text('Secret de meute'), findsNothing);
      expect(find.byKey(const ValueKey('village-chat-input')), findsOneWidget);
    },
  );
  testWidgets('Daily room availability and target are visible before joining', (
    tester,
  ) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: DailyRoomInfo(
            data: {
              'target': 12,
              'humans': 1,
              'ready_humans': 1,
              'available_today': false,
            },
          ),
        ),
      ),
    );
    expect(find.textContaining('12 places'), findsOneWidget);
    expect(find.textContaining('minuit, heure de Lomé'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
  });
}
