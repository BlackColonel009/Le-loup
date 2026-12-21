import 'package:flutter/material.dart';
import 'package:mordeviel/cards/card_captions.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/cards/card_gallery.dart';
import 'package:mordeviel/cards/classic_role.dart';

void main() {
  test(
    'Intense propose une illustration pour chaque rôle, y compris Sulfuron',
    () {
      expect(
        classicRoles.where((r) => RoleCardFront.hasIntense(r.id)).length,
        classicRoles.length,
      );
      expect(RoleCardFront.hasIntense('metamorph'), isTrue);
      expect(RoleCardFront.hasIntense('scapegoat'), isTrue);
      expect(RoleCardFront.hasIntense('sulfuron'), isTrue);
    },
  );
  testWidgets('Les camps et pouvoirs Intense viennent des fiches communes', (
    tester,
  ) async {
    for (final id in [
      'metamorph',
      'angel',
      'white_wolf',
      'wolf_father',
      'alpha_wolf',
      'witch',
    ]) {
      final role = configuredRole(id, edition: 'intense');
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: SizedBox(
              width: 320,
              height: 460,
              child: RoleCardFront(role: role, ambience: CardAmbience.intense),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Camp : ${role.camp}'), findsOneWidget);
      expect(find.text(cardCaption(id, 'intense', false)!), findsOneWidget);
      expect(find.text(role.name.split(' · ').last), findsOneWidget);
      expect(tester.takeException(), isNull);
    }
  });
}
