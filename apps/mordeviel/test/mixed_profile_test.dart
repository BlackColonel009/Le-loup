import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/community/mixed_cards.dart';

void main() {
  testWidgets('Guide, locks, saving and reset', (tester) async {
    var saved = 'classic';
    await tester.pumpWidget(
      MaterialApp(
        home: MixedCardsScreen(
          request: (path, {method = 'GET', body}) async {
            expect(path, 'mixed-cards');
            if (method == 'PUT') saved = body!['styles']['villager'];
            return {
              'options': {
                'villager': ['classic', 'intense'],
              },
              'styles': {'villager': saved},
              'expired': [],
            };
          },
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Le conseil du Sage'), findsOneWidget);
    await tester.tap(find.text('Voir le guide'));
    await tester.pumpAndSettle();
    expect(find.text('Masquer le guide'), findsOneWidget);
    await tester.tap(find.text('Masquer le guide'));
    await tester.pumpAndSettle();
    final chip = find.widgetWithText(ChoiceChip, 'Intense').first;
    await tester.ensureVisible(chip);
    await tester.pumpAndSettle();
    await tester.tap(chip);
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.byIcon(Icons.info_outline).first);
    await tester.pumpAndSettle();
    await tester.tap(find.byIcon(Icons.info_outline).first);
    await tester.pumpAndSettle();
    expect(find.text('Fermer'), findsOneWidget);
    await tester.tap(find.text('Fermer'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Enregistrer ma composition'));
    await tester.pumpAndSettle();
    expect(saved, 'intense');
    expect(
      tester
          .widget<ChoiceChip>(find.widgetWithText(ChoiceChip, 'Horreur').first)
          .onSelected,
      isNull,
    );
    await tester.drag(find.byType(ListView), const Offset(0, 700));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Tout remettre en Classique'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Enregistrer ma composition'));
    await tester.pumpAndSettle();
    expect(saved, 'classic');
  });
}
