import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/profile/prestige.dart';

void main() {
  testWidgets('Prestige gallery at max level on narrow screen', (tester) async {
    tester.view.physicalSize = const Size(320, 680);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      MaterialApp(
        theme: ThemeData.dark(),
        home: const Scaffold(
          body: PrestigeCard({
            'tier': 100,
            'level': 100,
            'floor': 54000,
            'xp': 54000,
            'automatic': true,
          }),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Immortel de Mordeviel'), findsOneWidget);
    expect(find.text('54000 XP · MAX'), findsOneWidget);
    await tester.tap(find.byType(PrestigeCard));
    await tester.pumpAndSettle();
    expect(find.text('Nouveau villageois'), findsOneWidget);
    await tester.drag(find.byType(ListView), const Offset(0, -800));
    await tester.pumpAndSettle();
    expect(find.text('Niveau 100 · Saphir'), findsWidgets);
    expect(tester.takeException(), isNull);
  });

  for (final n in [2, 5, 100, 101]) {
    testWidgets('Prestige ceremony $n', (tester) async {
      tester.view.physicalSize = const Size(320, 640);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      final maxed = n == 101;
      await tester.pumpWidget(
        MaterialApp(
          home: PrestigeCeremony(
            before: {
              'level': n - 1,
              'floor': 0,
              'xp': (n - 2) * 100,
              'next_xp': maxed ? null : (n - 1) * 100,
              'tier': n < 100
                  ? 1
                  : maxed
                  ? 100
                  : 90,
            },
            after: {
              'level': maxed ? 100 : n,
              'floor': 0,
              'xp': (n - 1) * 100,
              'next_xp': n >= 100 ? null : n * 100,
              'tier': n == 2
                  ? 1
                  : maxed
                  ? 100
                  : n,
            },
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(seconds: 7));
      expect(
        find.text('PLEINE LUNE'),
        n == 100 ? findsOneWidget : findsNothing,
      );
      expect(
        find.text('NOUVEAU TITRE'),
        n == 5 ? findsOneWidget : findsNothing,
      );
      expect(
        find.text('NIVEAU SUPÉRIEUR'),
        n == 2 ? findsOneWidget : findsNothing,
      );
      expect(find.text('EXPÉRIENCE'), maxed ? findsOneWidget : findsNothing);
      expect(tester.takeException(), isNull);
    });
  }
}
