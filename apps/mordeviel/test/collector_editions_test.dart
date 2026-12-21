import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:local_host/card_variants.dart';
import 'package:mordeviel/cards/card_gallery.dart';
import 'package:mordeviel/cards/classic_role.dart';
import 'package:mordeviel/content/game_language.dart';
import 'package:mordeviel/store/card_offer.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'english_gameplay_test.dart' show FixtureStore;

void main() {
  const root = String.fromEnvironment('EN_PACK_TEST');
  test('No classic card in paid offers', () {
    expect(validOffer({'kind': 'card', 'theme': 'classic'}), isFalse);
    expect(validOffer({'kind': 'card'}), isFalse);
  });

  testWidgets('Missing edition artwork uses matching icons and badges', (
    tester,
  ) async {
    for (final edition in ['intense', 'horror']) {
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: SizedBox(
              width: 95,
              height: 140,
              child: CardOffer({
                'theme': edition,
                'role_id': 'seer',
                'kind': 'card',
              }),
            ),
          ),
        ),
      );
      expect(
        tester.widget<EditionIcon>(find.byType(EditionIcon)).horror,
        edition == 'horror',
      );
      expect(
        find.text(edition == 'horror' ? 'HORREUR' : 'INTENSE'),
        findsOneWidget,
      );
      expect(tester.widget<RoleCardFront>(find.byType(RoleCardFront)).ambience.asset,edition);
    }
  });

  if (root.isEmpty) return;
  test('English pack covers names, phases, summaries and rules', () async {
    SharedPreferences.setMockInitialValues({});
    final texts = <String>{'Villageoise', 'Horreur'};
    for (final role in collectionCards) {
      texts.addAll([role.name, role.phase, role.summary, role.details]);
      for (final edition in ['intense', 'horror']) {
        final variant = cardVariant(role.id, edition)!;
        texts.addAll([
          variant['name']!,
          variant['summary']!,
          variant['rules']!,
        ]);
      }
    }
    await GameLanguage.instance.select(
      true,
      installedStore: FixtureStore(root),
    );
    addTearDown(() => GameLanguage.instance.select(false));
    expect(texts.where((s) => tr(s).isEmpty || tr(s) == s), isEmpty);
    expect(
      offerTitle({'kind': 'card', 'theme': 'horror', 'title': 'Voyante'}),
      'Seer · Horror',
    );
    expect(temporaryAccess, 'Temporary access');
    expect(permanentPurchase, 'Permanent purchase');
  });
}
