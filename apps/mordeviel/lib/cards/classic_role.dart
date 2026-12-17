import '../content/game_language.dart';
import 'package:local_host/card_variants.dart' show cardVariant;
part 'classic_role_catalog.g.dart';

class ClassicRole {
  const ClassicRole(
    this.id,
    this._name,
    this.camp,
    this._phase,
    this._summary,
    this._details, {
    this.implemented = true,
    this.assetExtension = 'jpg',
    this.feminine = false,
  });

  final String id;
  final String _name;
  String get name => tr(_name);
  final String camp;
  final String _phase;
  String get phase => tr(_phase);
  final String _summary;
  String get summary => tr(_summary);
  final String _details;
  String get details => tr(_details);
  final bool implemented;
  final String assetExtension;
  final bool feminine;
  String get asset => id == 'villager' && feminine
      ? 'assets/cards/villager_female.png'
      : 'assets/cards/$id.$assetExtension';
}

const coreClassicRoles = [
  ClassicRole(
    'villager',
    'Villageois',
    'Village',
    'Jour',
    'Sans pouvoir nocturne, débattez et votez pour démasquer les loups.',
    'Votre force repose sur l’observation, les échanges et le vote. '
        'En règles classiques, aucun pouvoir ne bloque spécialement votre parole.',
  ),
  ClassicRole(
    'werewolf',
    'Loup-Garou',
    'Loups-Garous',
    'Nuit',
    'Chaque nuit, choisissez une victime avec la meute. Sans accord unanime, personne n’est dévoré.',
    'Tous les loups vivants doivent confirmer la même cible avant la fin du temps imparti. '
        'Un désaccord ou une réponse manquante annule l’attaque. Le MDJ peut suspendre le temps en cas de coupure.',
  ),
  ClassicRole(
    'seer',
    'Voyante',
    'Village',
    'Nuit',
    'Chaque nuit, découvrez le rôle exact d’un autre joueur.',
    'Le MDJ choisit l’ordre des appels nocturnes. Le résultat est connu uniquement de vous et du MDJ. '
        'Le réglage « camp uniquement », s’il est choisi, doit être annoncé au Codex avant la partie.',
  ),
  ClassicRole(
    'witch',
    'Sorcière',
    'Village',
    'Nuit',
    'Vous possédez deux potions, chacune utilisable une fois : Vie — sauvez la victime des loups, '
        'même vous-même. Mort — éliminez un joueur. Vous pouvez utiliser les deux la même nuit.',
    'Vous agissez après la résolution de la chasse et ne voyez la victime principale que tant que votre potion de vie est disponible. '
        'Chaque potion est utilisable une seule fois dans la partie. La potion de vie empêche la mort : elle ne ressuscite pas un joueur déjà éliminé. '
        'Vous pouvez vous sauver et utiliser les deux potions la même nuit. La potion de vie annule aussi une infection visant cette victime.',
  ),
  ClassicRole(
    'hunter',
    'Chasseur',
    'Village',
    'À votre mort',
    'À votre mort, quelle qu’en soit la cause, éliminez un autre joueur encore vivant.',
    'Si vous mourez la nuit, le tir est résolu au réveil, après l’annonce des morts. '
        'Au vote du jour, vous tirez avant la nuit suivante. La victoire est vérifiée après les réactions. '
        'Votre cible doit être encore vivante. Vous ne tirez pas si votre pouvoir a été perdu à cause de l’Ancien.',
  ),
];

const playableClassicRoles = [...coreClassicRoles, ...additionalClassicRoles];
const classicRoles = playableClassicRoles;
const mayorOffice = ClassicRole(
  'mayor',
  'Maire',
  'Selon le rôle secret',
  'Jour et succession',
  'Élu par le village, votre vote sur un suspect compte double. À votre mort, désignez votre successeur.',
  'Le titre est public et s’ajoute à votre rôle secret, quel que soit votre camp. L’élection utilise des bulletins simples et n’élimine personne. Une égalité laisse le poste vacant jusqu’à une prochaine élection. Votre vote blanc compte pour une voix. À votre mort, choisissez un joueur vivant avant la fin du délai. Sans choix, une nouvelle élection est proposée au prochain jour. La succession ne bloque jamais une victoire déjà acquise.',
  assetExtension: 'png',
);
const collectionCards = [...classicRoles, mayorOffice];

ClassicRole configuredRole(
  String id, {
  bool seerCampOnly = false,
  bool feminine = false,
  String edition = 'classic',
}) {
  final role = id == 'mayor'
      ? mayorOffice
      : classicRoles.firstWhere((role) => role.id == id);
  final variant = cardVariant(id, edition);
  if (variant != null) {
    return ClassicRole(
      role.id,
      id == 'sulfuron' ? variant['name']! : '${role.name} · ${tr(variant['name']!)}',
      role.camp,
      role.phase,
      variant['summary']!,
      trf("{0}\n\nRepères classiques (les exceptions de cette édition priment) : {1}{2}", [tr(variant['rules']!), role.details, id == 'seer' && seerCampOnly ? tr('\nRéglage : les visions révèlent uniquement le camp.') : '']),
      assetExtension: role.assetExtension,
      feminine: feminine,
    );
  }
  if (id == 'villager' && feminine) {
    return ClassicRole(
      role.id,
      'Villageoise',
      role.camp,
      role.phase,
      role.summary,
      role.details,
      feminine: true,
    );
  }
  if (id != 'seer' || !seerCampOnly) return role;
  return ClassicRole(
    role.id,
    role.name,
    role.camp,
    role.phase,
    'Chaque nuit, découvrez le camp d’un autre joueur.',
    'Variante choisie par le MDJ : seul le camp est révélé, pas le rôle exact. '
        'Le recto présente la règle classique ; ce réglage la remplace pour cette partie. '
        'Le MDJ choisit l’ordre des appels. Le résultat reste privé à vous et au MDJ.',
  );
}
