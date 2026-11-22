import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/design/game_theme.dart';
import 'package:mordeviel/social/daily_room_status_bar.dart';
import 'package:mordeviel/village/village_activity_notice.dart';
import 'package:mordeviel/village/village_navigation.dart';
import 'package:mordeviel/village/village_map.dart';

Map<String, dynamic> dailyRoom(String phase) => {
  'phase': phase,
  'players': [
    {'id': 'h', 'nickname': 'Alice', 'connected': true},
  ],
  'game': {
    'phase': phase,
    'phase_revision': 9,
    'night': 2,
    'alive_ids': ['h'],
    'chat_open': true,
  },
  'auto_mdj': {
    'server_time': 1000,
    'starts_at': 1083,
    'phase_ends_at': 1042,
    'target': 8,
    'ready_humans': 1,
    'continue_ready': 0,
    'continue_total': 1,
    'continued_player_ids': [],
  },
};

void main() {
  test('Activity notices use only authorized current map effects', () {
    final room = dailyRoom('wolves');
    (room['game'] as Map)['is_night'] = true;
    room['game_host'] = {
      'protected': 'h',
      'spotted_girls': ['secret'],
    };
    expect(
      visibleMapActivities(room, {
        'role': 'villager',
        'phase_revision': 9,
      }, isHost: false),
      isEmpty,
    );
    expect(
      visibleMapActivities(room, {
        'guardian_protected_id': 'h',
        'phase_revision': 8,
      }, isHost: false),
      isEmpty,
    );
    expect(
      visibleMapActivities(room, {
        'guardian_protected_id': 'h',
        'phase_revision': 9,
      }, isHost: false),
      {'guard:2:h'},
    );
    expect(
      visibleMapActivities(room, {
        'spotted_girls': ['girl'],
        'phase_revision': 9,
      }, isHost: false),
      {'peek:2:girl'},
    );
    expect(visibleMapActivities(room, null, isHost: true), {
      'guard:2:h',
      'peek:2:secret',
    });
    (room['game'] as Map)['paused'] = true;
    expect(visibleMapActivities(room, null, isHost: true), isEmpty);
  });

  testWidgets(
    'Countdown syncs to server; Continue waits for confirmation and is disabled offline',
    (tester) async {
      var taps = 0;
      Future<void> show(Map room, {bool connected = true}) => tester.pumpWidget(
        MaterialApp(
          theme: GameTheme.classic,
          home: Scaffold(
            body: DailyRoomStatusBar(
              room: room,
              connected: connected,
              selfId: 'h',
              alive: true,
              onContinue: () => taps++,
            ),
          ),
        ),
      );
      await show(dailyRoom('lobby'));
      expect(find.text('1:23'), findsOneWidget);
      final room = dailyRoom('day');
      await show(room);
      expect(find.text('0:42'), findsOneWidget);
      await tester.tap(find.text('Continuer'));
      await tester.pump();
      expect(taps, 1);
      expect(find.text('Envoi…'), findsOneWidget);
      final confirmed = {
        ...room,
        'auto_mdj': {
          ...room['auto_mdj'] as Map,
          'server_time': 1002,
          'continued_player_ids': ['h'],
          'continue_ready': 1,
        },
      };
      await show(confirmed);
      expect(find.text('0:40'), findsOneWidget);
      expect(find.text('Confirmé'), findsOneWidget);
      await tester.tap(find.text('Confirmé'));
      expect(taps, 1);
      await show(room, connected: false);
      expect(find.text('Reconnexion au MDJ…'), findsOneWidget);
      expect(find.text('—'), findsOneWidget);
      await tester.pumpWidget(const SizedBox());
    },
  );

  for (final size in [
    const Size(390, 844),
    const Size(320, 568),
    const Size(844, 390),
  ]) {
    testWidgets('Fixed clock and temporary map notice at $size', (
      tester,
    ) async {
      tester.view.physicalSize = size;
      tester.view.devicePixelRatio = 1;
      tester.view.padding = const FakeViewPadding(top: 24, bottom: 24);
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      addTearDown(tester.view.resetPadding);
      final room = dailyRoom('day');
      final boundary = GlobalKey();
      VillageDestination? selected;
      var destination = VillageDestination.actions;
      Widget village = const Center(child: Text('Carte du village'));
      Future<void> show() => tester.pumpWidget(
        RepaintBoundary(
          key: boundary,
          child: MaterialApp(
            debugShowCheckedModeBanner: false,
            theme: GameTheme.classic,
            home: Scaffold(
              body: VillageNavigation(
                key: ValueKey('navigation-${room['phase']}'),
                destination: destination,
                phase: room['phase'] as String,
                isHost: false,
                code: '483921',
                room: Map.of(room),
                selfId: 'h',
                privateState: const {'alive': true, 'phase_revision': 9},
                onSelect: (value) => selected = value,
                onCodex: () {},
                onContinueCouncil: () {},
                village: village,
                chat: const SizedBox(),
                preparation: const SizedBox(),
                actions: ListView(
                  children: List.generate(
                    30,
                    (i) => ListTile(title: Text('Action $i')),
                  ),
                ),
              ),
            ),
          ),
        ),
      );
      await show();
      await tester.pump(const Duration(milliseconds: 600));
      final before = tester.getTopLeft(
        find.byKey(const ValueKey('daily-room-status-bar')),
      );
      await tester.drag(find.byType(ListView).last, const Offset(0, -250));
      await tester.pump();
      expect(
        tester.getTopLeft(find.byKey(const ValueKey('daily-room-status-bar'))),
        before,
      );
      expect(tester.takeException(), isNull);
      (room['game'] as Map)['reactions'] = [
        {'id': 'animation-1'},
      ];
      await show();
      await tester.pump();
      if (size.height > size.width) {
        expect(
          find.byKey(const ValueKey('village-activity-notice')),
          findsOneWidget,
        );
        await tester.tap(find.byKey(const ValueKey('village-activity-notice')));
        expect(selected, VillageDestination.village);
        expect(
          find.byKey(const ValueKey('village-activity-notice')),
          findsOneWidget,
        );
        await tester.pump();
        expect(
          find.byKey(const ValueKey('village-activity-notice')),
          findsNothing,
        );
        (room['game'] as Map)['reactions'] = [
          {'id': 'animation-2'},
        ];
        await show();
        await tester.pump();
        expect(
          find.byKey(const ValueKey('village-activity-notice')),
          findsOneWidget,
        );
        await tester.pump(const Duration(seconds: 6));
        expect(
          find.byKey(const ValueKey('village-activity-notice')),
          findsNothing,
        );
        await show();
        await tester.pump();
        expect(
          find.byKey(const ValueKey('village-activity-notice')),
          findsNothing,
        );
      }
      if (const bool.fromEnvironment('CAPTURE_DAILY') && size.width == 390) {
        for (final entry in {
          'Cormorant': 'assets/fonts/CormorantGaramond[wght].ttf',
          'VillageSans': 'assets/fonts/SourceSans3[wght].ttf',
          'MaterialIcons':
              'C:/bibliotheque/flutter/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf',
        }.entries) {
          final bytes = await tester.runAsync(
            () => File(entry.value).readAsBytes(),
          );
          await (FontLoader(
            entry.key,
          )..addFont(Future.value(ByteData.sublistView(bytes!)))).load();
        }
        room['players'] = [
          {'id': 'h', 'nickname': 'Alice', 'house_slot': 0, 'connected': true},
          for (var i = 1; i < 8; i++)
            {
              'id': 'b$i',
              'nickname': [
                'Léa',
                'Hugo',
                'Nora',
                'Malik',
                'Inès',
                'Oscar',
                'Jade',
              ][i - 1],
              'house_slot': i,
              'connected': true,
              'is_bot': true,
            },
        ];
        destination = VillageDestination.village;
        (room['game'] as Map)['alive_ids'] = [
          'h',
          for (var i = 1; i < 8; i++) 'b$i',
        ];
        for (final phase in ['day', 'lobby']) {
          room['phase'] = phase;
          (room['game'] as Map)['phase'] = phase;
          (room['game'] as Map)['reactions'] = [
            {'id': 'preview-$phase'},
          ];
          village = ListView(
            key: ValueKey('preview-map-$phase'),
            padding: const EdgeInsets.all(12),
            children: [
              VillageMap(
                room: room,
                selfId: 'h',
                onHouse: (_) {},
                onChat: () {},
                displayHeight: 420,
                animateGhosts: false,
              ),
            ],
          );
          await show();
          await tester.runAsync(() async {
            final context = tester.element(find.byType(VillageNavigation));
            for (final asset in [
              'map.jpg',
              'house_day.png',
              'house_night.png',
              'house_eliminated.png',
            ]) {
              if (context.mounted) {
                await precacheImage(
                  AssetImage('assets/village/$asset'),
                  context,
                );
              }
            }
          });
          await tester.pump(const Duration(milliseconds: 600));
          await tester.runAsync(() async {
            final rendered =
                await (boundary.currentContext!.findRenderObject()
                        as RenderRepaintBoundary)
                    .toImage();
            final bytes = await rendered.toByteData(
              format: ui.ImageByteFormat.png,
            );
            final file = await File(
              'build/previews/daily-room-$phase-phone.png',
            ).create(recursive: true);
            await file.writeAsBytes(bytes!.buffer.asUint8List());
            rendered.dispose();
          });
        }
      }
      await tester.pumpWidget(const SizedBox());
      expect(tester.takeException(), isNull);
    });
  }
}
