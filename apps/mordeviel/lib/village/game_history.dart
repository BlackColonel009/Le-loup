import 'package:mordeviel/content/game_language.dart';
import 'package:flutter/material.dart';
import '../cards/classic_role.dart';
import 'narrative_journal.dart';
import '../profile/player_avatar.dart';

Future<void> showGameHistory(BuildContext context, Map game, List players) =>
    Navigator.of(context).push<void>(
      MaterialPageRoute(
        builder: (_) => GameHistoryScreen(game: game, players: players),
      ),
    );

class GameHistoryScreen extends StatelessWidget {
  const GameHistoryScreen({
    super.key,
    required this.game,
    required this.players,
  });
  final Map game;
  final List players;
  String name(dynamic id) =>
      players
          .where((p) => p['id'] == id)
          .map((p) => p['nickname'] as String)
          .firstOrNull ??
      tr('Personne');
  String names(dynamic ids) => (ids as List? ?? []).map(name).join(', ');
  String role(dynamic id) => id is String ? configuredRole(id).name : tr('Joueur');

  String describe(Map e) {
    final actor = e['kind'] == 'action' && e['role'] is String
        ? '${name(e['actor'])} (${configuredRole(e['role'] as String, edition: e['edition'] as String? ?? 'classic').name})'
        : name(e['actor']);
    final target = name(e['target']);
    final selected = names(e['targets']);
    switch (e['kind']) {
      case 'deal':
        return tr('Les rôles sont attribués secrètement aux joueurs.');
      case 'phase':
        return tr(e['label'] as String);
      case 'sentence':
        return trf("{0} : sentence « {1} ».", [target, tr((e['label']).toString())]);
      case 'death':
        return trf("{0} ({1}) est éliminé : {2}.", [target, role(e['role']), switch (e['cause']) {
          'night' => tr('attaque de la meute'),
          'poison' => tr('potion de mort'),
          'sacrifice' => tr('sacrifice du Gardien'),
          'hunter' => tr('tir du Chasseur'),
          'love' => tr('mort de chagrin'),
          'white_wolf' => tr('attaque du Loup Blanc'),
          _ => tr('vote du village'),
        }]);
      case 'effect':
        return switch (e['effect']) {
          'sulfuron_bluff' =>
            trf("{0} annonce {1} pour {2}. Vrai rôle : {3}.", [actor, role(e['announced_role']), target, role(e['true_role'])]),
          'sulfuron_reveal' =>
            trf("{0} révèle la carte de {1} : {2}.", [actor, target, role(e['true_role'])]),
          'sulfuron_revenge' =>
            trf("{0} révèle son accusateur {1} : {2}.", [actor, target, role(e['true_role'])]),
          'sulfuron_revived' =>
            trf("{0} ressuscite après {1}. Vies restantes : {2}.", [actor, e['cause'] == 'vote' ? tr('sa première sentence') : tr('l’attaque de la meute'), e['remaining_lives']]),
          'sulfuron_soul_gained' =>
            trf("{0} gagne une vie après la condamnation de {1}.", [actor, target]),
          'infection' => trf("{0} rejoint la meute.", [target]),
          'angel_becomes_villager' =>
            trf("{0} devient {1} après son épreuve.", [target, e['edition'] == 'intense' ? tr('Éclaireur Intense') : tr('Simple Villageois')]),
          'infection_pending' =>
            trf("{0} porte une infection en attente de conversion.", [target]),
          'watch_result' =>
            trf("{0} a observé {1} : {2}.", [actor, target, switch (e['count']) {
              0 => tr('aucune action'),
              1 => tr('une action'),
              _ => tr('plusieurs actions'),
            }]),
          'hunter_ward' =>
            trf("Le bouclier transmis par le Franc-tireur arrête une attaque sur {0}.", [target]),
          'curse_lifted' =>
            trf("L’exécution d’un loup lève la malédiction visant {0}.", [target]),
          'inherited_resistance' =>
            trf("La résistance transmise par l’Ancien sauve {0}.", [target]),
          'presage_saved' =>
            trf("Le présage de {0} sauve {1} et lui coûte sa résistance.", [actor, target]),
          'sister_redirect' =>
            trf("Le serment transfère l’attaque de {0} vers {1}.", [target, name(e['recipient'])]),
          'elder_curse' =>
            tr('La malédiction de l’Ancien désactive les pouvoirs du Village.'),
          'elder_resists' =>
            trf("{0} résiste à sa première attaque de la meute.", [target]),
          'protected' =>
            trf("La protection du Salvateur bloque l’attaque sur {0}.", [target]),
          'poison_blocked' =>
            trf("La protection renforcée bloque le poison visant {0}.", [target]),
          'guardian_sacrifice' => trf("{0} offre sa vie pour sauver {1}.", [actor, target]),
          'role_veiled' =>
            trf("Le rôle de {0} est voilé jusqu’au réveil suivant.", [target]),
          'saved' =>
            trf("La potion de vie sauve {0} et annule son éventuelle infection.", [target]),
          'no_pack_victim' =>
            tr('Sans accord unanime, la meute n’élimine personne.'),
          _ => trf("Un effet de jeu est résolu pour {0}.", [target]),
        };
      case 'mayor_election':
        return e['target'] == null
            ? tr('Élection du Maire : aucun candidat départagé.')
            : trf("{0} est élu Maire. Bulletins : {1}.", [name(e['target']), (e['ballots'] as Map).entries.map((b) => '${name(b.key)} → ${b.value == null ? 'blanc' : name(b.value)}').join(', ')]);
      case 'mayor_succession':
        return e['sealed'] == true && e['valid'] == false
            ? trf("Le successeur du testament de {0} est mort : une nouvelle élection est proposée.", [name(e['actor'])])
            : trf("{0} transmet le titre de Maire à {1}{2}.", [name(e['actor']), name(e['target']), e['sealed'] == true ? tr(' par testament scellé') : '']);
      case 'vote_round':
        return trf("Premier scrutin à égalité : {0}. Bulletins : {1}.", [e['reason'] == 'mayor_revote' ? tr('le Maire impose un second scrutin') : tr('le Médiateur doit choisir entre relancer le scrutin et son sacrifice'), (e['ballots'] as Map? ?? {}).entries.map((b) => '${name(b.key)} → ${b.value == null ? 'blanc' : name(b.value)}').join(', ')]);
      case 'vote_result':
        final details = <String>[
          for (final b in (e['ballots'] as Map? ?? {}).entries)
            '${name(b.key)} → ${b.value == null ? tr('vote blanc') : name(b.value)}',
          if ((e['abstained'] as List? ?? []).isNotEmpty)
            trf("Abstentions : {0}", [names(e['abstained'])]),
          trf("Résultat : {0}.", [switch (e['reason']) {
            'tie' => tr('égalité, aucune élimination'),
            'blank' => tr('le vote blanc l’emporte'),
            'abstention' => tr('aucun bulletin reçu'),
            'scapegoat' => tr('égalité : le Bouc émissaire est désigné'),
            'idiot_grace' => trf("{0} est gracié et perd son vote", [name(e['graced'])]),
            _ => trf("{0} est désigné", [name(e['eliminated'])]),
          }]),
          trf("{0} bulletin(s) / {1} votant(s) · {2} vote(s) blanc(s).", [e['cast'], e['eligible'], e['blank']]),
        ];
        return details.join('\n');
    }
    return switch (e['action']) {
      'vote.cast' =>
        trf("{0} → {1} (bulletin confirmé).", [actor, e['target'] == null ? tr('vote blanc') : target]),
      'wolves.choose' => trf("{0} propose {1} à la meute.", [actor, target]),
      'wolves.scent' =>
        trf("{0} flaire {1} : {2}.", [actor, selected, e['result']?['protected'] == true ? tr('protection détectée') : tr('aucune protection détectée')]),
      'wolves.veil' => trf("{0} demande de voiler la victime commune.", [actor]),
      'seer.compare' =>
        trf("{0} compare {1} : {2}.", [actor, selected, e['result']?['same_camp'] == true ? tr('même camp') : tr('camps différents')]),
      'seer.double' =>
        trf("{0} utilise ses deux visions interdites sur {1}.", [actor, selected]),
      'metamorph.peek' =>
        trf("{0} consulte les camps de {1} avant son échange.", [actor, selected]),
      'guardian.ward' =>
        trf("{0} renforce la protection de {1} contre le poison.", [actor, selected]),
      'guardian.sacrifice' =>
        trf("{0} accepte de mourir à la place de {1} en cas de mort nocturne directe.", [actor, selected]),
      'seer.inspect' =>
        trf("{0} observe {1} : {2}.", [actor, target, e['vision']?['kind'] == 'camp' ? switch (e['vision']?['value']) {
                'wolves' => tr('Loups-Garous'),
                'village' => tr('Village'),
                _ => tr('Solitaire'),
              } : role(e['vision']?['value'])]),
      'witch.potions' =>
        '$actor : ${e['save'] == true ? trf("potion de vie sur {0}", [name(e['victim'])]) : tr('aucune potion de vie')} ; ${e['kill'] != null ? trf("potion de mort sur {0}", [name(e['kill'])]) : tr('aucune potion de mort')}.',
      'hunter.shoot' => trf("{0} tire sur {1}.", [actor, target]),
      'hunter.ward' =>
        trf("{0} renonce au tir et transmet un bouclier à {1}.", [actor, selected]),
      'villager.watch' =>
        trf("{0} observe la maison de {1} pour cette nuit.", [actor, selected]),
      'witch.delay' => trf("{0} utilise son poison différé sur {1}.", [actor, selected]),
      'witch.curse' =>
        trf("{0} condamne {1} au prochain crépuscule, sauf exécution d’un loup.", [actor, selected]),
      'alpha.terror' =>
        trf("{0} remplace son attaque supplémentaire par la terreur sur {1}.", [actor, selected]),
      'white_wolf.defer' =>
        trf("{0} reporte son attaque personnelle à la nuit suivante.", [actor]),
      'white_wolf.outsider' =>
        trf("{0} chasse {1} hors de la meute et annonce la présence d’un traître.", [actor, selected]),
      'infection.immediate' =>
        trf("{0} choisit une conversion de {1} à la résolution de cette nuit.", [actor, selected]),
      'infection.dormant' =>
        trf("{0} laisse une infection dormante chez {1}.", [actor, selected]),
      'infection.activate' =>
        trf("{0} active son infection dormante chez {1}.", [actor, selected]),
      'idiot.ballot' => trf("{0} engage son unique bulletin exceptionnel.", [actor]),
      'idiot.contagion' =>
        trf("{0} prive publiquement {1} du prochain scrutin.", [actor, selected]),
      'piper.triple' => trf("{0} utilise son triple charme sur {1}.", [actor, selected]),
      'piper.illusion' =>
        trf("{0} ajoute {1} comme faux charmé, sans effet sur sa victoire.", [actor, selected]),
      'little_girl.false_whisper' =>
        trf("{0} dépose un faux murmure anonyme dans la meute.", [actor]),
      'elder.transfer' => trf("{0} transmet sa résistance intacte à {1}.", [actor, selected]),
      'elder.presage' =>
        trf("{0} prédit publiquement une attaque sur {1}.", [actor, selected]),
      'scapegoat.revote' =>
        trf("{0} relance le scrutin et renonce à son bulletin de ce tour.", [actor]),
      'scapegoat.accept' => trf("{0} accepte son sacrifice pour l’égalité.", [actor]),
      'scapegoat.mark' =>
        trf("{0} demande à {1} de révéler son camp ou de perdre son prochain vote.", [actor, selected]),
      'mark.reveal' => trf("{0} choisit de révéler publiquement son camp.", [actor]),
      'mark.refuse' =>
        trf("{0} garde son camp secret et perd son prochain vote.", [actor]),
      'mayor.strategy' =>
        trf("{0} renonce au vote double pour un éventuel second scrutin.", [actor]),
      'mayor.testament' =>
        trf("{0} scelle son testament en faveur de {1}.", [actor, selected]),
      'lovers.break_agree' => trf("{0} accepte la rupture du pacte amoureux.", [actor]),
      'lovers.break_decline' => trf("{0} refuse de rompre le pacte amoureux.", [actor]),
      'sisters.chat_agree' => trf("{0} accepte la rencontre privée des Sœurs.", [actor]),
      'sisters.chat_decline' => trf("{0} refuse la rencontre privée des Sœurs.", [actor]),
      'sisters.transfer_agree' =>
        trf("{0} désigne {1} comme sœur dont l’attaque sera transférée.", [actor, selected]),
      'metamorph.swap' =>
        trf("{0} échange les cartes de {1}.{2}", [actor, selected, e['new_roles'] is Map ? trf(" Nouveaux rôles : {0}.", [(e['new_roles'] as Map).entries.map((r) => '${name(r.key)} : ${role(r.value)}').join(', ')]) : '']),
      'cupid.link' => trf("{0} lie les amoureux : {1}.", [actor, selected]),
      'guardian.protect' => trf("{0} protège {1}.", [actor, selected]),
      'alpha.choose' => trf("{0} choisit une seconde victime : {1}.", [actor, selected]),
      'white_wolf.choose' => trf("{0} attaque {1}.", [actor, selected]),
      'infection.convert' => trf("{0} tente d’infecter {1}.", [actor, selected]),
      'piper.charm' => trf("{0} charme {1}.", [actor, selected]),
      'sulfuron.bluff' => trf("{0} choisit {1} pour son Bluff.", [actor, selected]),
      'sulfuron.reveal' => trf("{0} lance une Révélation-piège aléatoire.", [actor]),
      'sulfuron.mark' =>
        trf("{0} marque son accusateur {1} pour le prochain appel.", [actor, selected]),
      'scapegoat.voters' =>
        trf("{0} autorise à voter le lendemain : {1}.", [actor, selected.isEmpty ? 'personne' : selected]),
      'little_girl.peek' =>
        trf("{0} espionne la meute : {1}.", [actor, e['spotted'] == true ? tr('repérée') : tr('non repérée')]),
      'night.pass' => trf("{0} passe son action.", [actor]),
      _ => trf("{0} confirme une action.", [actor]),
    };
  }

  @override
  Widget build(BuildContext context) {
    final ended = game['phase'] == 'ended';
    final events = ended ? game['history'] as List? ?? [] : [];
    final cast = game['final_players'] as List? ?? players;
    final roles = game['revealed_roles'] as Map? ?? {};
    return DefaultTabController(
      length: 2,
      child: Scaffold(
        appBar: AppBar(
          title: const LocalText('Historique de la partie'),
          bottom: ended
              ? TabBar(
                  tabs: [
                    Tab(text: tr('Les joueurs')),
                    Tab(text: tr('Les manches')),
                  ],
                )
              : null,
        ),
        body: !ended
            ? const Center(
                child: LocalText('Le bilan sera disponible à la fin de la partie.'),
              )
            : TabBarView(
                children: [
                  GridView.builder(
                    padding: const EdgeInsets.all(16),
                    gridDelegate:
                        const SliverGridDelegateWithMaxCrossAxisExtent(
                          maxCrossAxisExtent: 240,
                          mainAxisExtent: 240,
                          mainAxisSpacing: 12,
                          crossAxisSpacing: 12,
                        ),
                    itemCount: cast.length,
                    itemBuilder: (context, index) {
                      final p = cast[index] as Map;
                      final r = roles[p['id']];
                      return Card(
                        child: Padding(
                          padding: const EdgeInsets.all(12),
                          child: Column(
                            children: [
                              PlayerAvatar(
                                avatar: p['avatar'] as Map?,
                                nickname: p['nickname'] as String? ?? '',
                                size: 74,
                              ),
                              const SizedBox(height: 8),
                              Text(
                                p['nickname'] as String? ?? 'Joueur',
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: const TextStyle(
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                              if (p['account_nickname'] is String)
                                Text(
                                  '@${p['account_nickname']}',
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                ),
                              const SizedBox(height: 8),
                              Text(
                                r is String
                                    ? configuredRole(
                                        r,
                                        edition:
                                            (game['revealed_editions']
                                                    as Map?)?[p['id']]
                                                as String? ??
                                            'classic',
                                      ).name
                                    : tr('Rôle non enregistré'),
                                textAlign: TextAlign.center,
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                              ),
                              if ((game['winner_ids'] as List? ?? []).contains(
                                p['id'],
                              ))
                                const LocalText(
                                  '✦ Victoire',
                                  style: TextStyle(color: Colors.amber),
                                ),
                            ],
                          ),
                        ),
                      );
                    },
                  ),
                  events.isEmpty
                      ? const Center(
                          child: Padding(
                            padding: EdgeInsets.all(24),
                            child: LocalText(
                              'Aucun historique détaillé disponible pour cette partie. Les nouvelles parties l’enregistreront après la mise à jour du serveur.',
                            ),
                          ),
                        )
                      : NarrativeJournal(events: events, describe: describe),
                ],
              ),
      ),
    );
  }
}
