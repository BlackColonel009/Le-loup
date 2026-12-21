import 'package:flutter/material.dart';
import '../cards/card_gallery.dart';
import '../cards/classic_role.dart';
import '../content/game_language.dart';

bool validOffer(Map p) =>
    p['kind'] != 'card' || const ['intense', 'horror'].contains(p['theme']);

String get temporaryAccess =>
    GameLanguage.instance.english ? 'Temporary access' : 'Accès temporaire';
String get permanentPurchase => GameLanguage.instance.english
    ? 'Permanent purchase'
    : 'Acquisition permanente';

String offerTitle(Map p) {
  final name = tr(p['title'] as String);
  if (p['kind'] != 'card') return name;
  final edition = p['theme'] == 'horror' ? tr('Horreur') : tr('Intense');
  return '$name · $edition';
}

class CardOffer extends StatelessWidget {
  const CardOffer(this.product, {super.key});
  final Map product;

  @override
  Widget build(BuildContext context) {
    final horror = product['theme'] == 'horror';
    final id = product['role_id'] as String;
    final female = id == 'villager_female';
    final role = configuredRole(
      female ? 'villager' : id,
      feminine: female,
      edition: product['theme'] as String,
    );
    final tint = horror ? const Color(0xffffd579) : const Color(0xff72ebff);
    return Column(
      children: [
        Expanded(
          child: RoleCardFront(role: role, offer: true,
            ambience: horror ? CardAmbience.horror : CardAmbience.intense),
        ),
        Container(
          margin: const EdgeInsets.only(top: 3),
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: tint),
            gradient: LinearGradient(
              colors: horror
                  ? const [Color(0xff36154e), Color(0xff692d7e)]
                  : const [Color(0xff073955), Color(0xff101f44)],
            ),
          ),
          child: FittedBox(
            fit: BoxFit.scaleDown,
            child: Text(
              horror ? tr('Horreur').toUpperCase() : 'INTENSE',
              style: TextStyle(
                color: tint,
                fontSize: 10,
                letterSpacing: 1.3,
                fontWeight: FontWeight.w900,
              ),
            ),
          ),
        ),
      ],
    );
  }
}
