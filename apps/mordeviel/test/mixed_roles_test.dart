import 'package:flutter_test/flutter_test.dart';
import 'package:local_host/local_host.dart';
import 'package:local_host/card_variants.dart';
import 'package:mordeviel/cards/classic_role.dart';
import 'card_variants_test.dart' show make, act;

void main() {
  for (final edition in ['classic', 'intense', 'horror']) {
    test('all roles: $edition', () {
      final roles = {
        for (final r in classicRoles) r.id: r.id,
        'second': 'sisters',
      };
      final g = NightGame(
        roles,
        editions: {for (final id in roles.keys) id: edition},
        mayorEdition: edition,
      );
      for (final entry in roles.entries) {
        final s = g.privateState(entry.key);
        expect(s['role'], entry.value);
        expect(s['edition'], edition);
        expect(s['variant'], cardVariant(entry.value, edition));
      }
      expect(g.publicState['mayor_edition'], edition);
    });
  }
  test('single Intense seer, all other cards stay classic', () {
    final g = make(
      roles: {'s': 'seer', 'g': 'guardian'},
      editions: {'s': 'intense'},
    );
    g.startNight();
    g.callNight('guardian');
    expect(g.privateState('g')['variant_abilities'], isEmpty);
    act(g, 'g', 'guardian.protect', targets: ['a']);
    g.advance();
    g.callNight('seer');
    expect(
      () => act(g, 's', 'seer.double', targets: ['a', 'w']),
      throwsStateError,
    );
    act(g, 's', 'seer.compare', targets: ['a', 'w']);
    expect(g.privateState('s')['variant_result']['same_camp'], false);
  });
  test('classic seer blocks both extra powers', () {
    final g = make(roles: {'s': 'seer'});
    g.startNight();
    g.callNight('seer');
    for (final action in ['seer.compare', 'seer.double']) {
      expect(() => act(g, 's', action, targets: ['a', 'w']), throwsStateError);
    }
    act(g, 's', 'seer.inspect', target: 'w');
    expect(g.privateState('s')['vision']['value'], 'werewolf');
  });
  test('explicit classic re-selection with classic decor clears override', () {
    final h = LocalHost();
    h.configure(h.deck, campOnly: false, cardStyles: {'villager#1': 'intense'});
    h.configure(h.deck, campOnly: false, pack: 'classic');
    expect(h.publicSnapshot['pack_label'], 'classic');
    expect(h.publicSnapshot['card_styles'], isEmpty);
  });

  test('mixed template survives adding roles and isolates copy overrides', () {
    final h = LocalHost();
    h.configure(
      h.deck,
      campOnly: false,
      pack: 'mixed',
      cardStyles: {'seer': 'intense', 'mayor': 'horror'},
    );
    h.configure({...h.deck, 'villager': 2, 'seer': 1}, campOnly: false);
    expect(h.publicSnapshot['pack_label'], 'mixed');
    expect(h.publicSnapshot['card_styles']['seer'], 'intense');
    for (final pack in ['classic', 'intense', 'horror']) {
      h.configure(h.deck, campOnly: false, pack: pack);
      expect(h.publicSnapshot['pack_label'], pack);
      expect(h.publicSnapshot['card_styles'], isEmpty);
    }
  });
}
