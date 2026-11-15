import 'package:flutter_test/flutter_test.dart';
import 'card_variants_test.dart' show make, act, wolves, nextNight;

void main() {
  for (final edition in ['classic', 'intense', 'horror']) {
    for (final target in ['a', 'g']) {
      test('Normal protection blocks the pack: $edition / $target', () {
        final g = make(roles: {'g': 'guardian'}, editions: {'g': edition});
        g.startNight();
        g.callNight('guardian');
        act(g, 'g', 'guardian.protect', targets: [target]);
        expect(g.privateState(target)['guardian_protected_id'], target);
        expect(
          g.privateState('w').containsKey('guardian_protected_id'),
          isFalse,
        );
        g.advance();
        wolves(g, target);
        g.finishNight();
        expect(g.alive, contains(target));
        expect(g.publicState['deaths'], isEmpty);
        nextNight(g);
        g.callNight('guardian');
        expect(
          () => act(g, 'g', 'guardian.protect', targets: [target]),
          throwsArgumentError,
        );
        g.advance();
        wolves(g, target);
        g.finishNight();
        expect(g.alive, isNot(contains(target)));
      });
    }
  }
  test(
    'Protection stops the Alpha extra attack as well as the primary attack',
    () {
      final g = make(roles: {'g': 'guardian', 'z': 'alpha_wolf'});
      g.startNight();
      g.callNight('guardian');
      act(g, 'g', 'guardian.protect', targets: ['a']);
      g.advance();
      wolves(g, 'b');
      g.callNight('alpha');
      act(g, 'z', 'alpha.choose', targets: ['a']);
      g.advance();
      g.finishNight();
      expect(g.alive, contains('a'));
      expect(g.alive, isNot(contains('b')));
    },
  );
}
