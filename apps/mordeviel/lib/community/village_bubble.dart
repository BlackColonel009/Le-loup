import 'package:flutter/material.dart';
import '../content/game_language.dart';
import '../profile/prestige.dart';
import '../social/online_navigation.dart';
import '../social/social_api.dart';
import '../social/social_service.dart';
import '../services/maintenance.dart';
import 'community_screen.dart';

String villageNotice(Map event, bool en) {
  switch (event['kind']) {
    case 'title':
      final level = event['level'];
      final title = level is int ? prestigeTitle(level, en) : null;
      if (title == null) return '';
      return en
          ? 'Level $level · Someone earned “$title”'
          : 'Niveau $level · Un membre a gagné le titre « $title »';
    case 'wolves':
      return en
          ? 'The pack won a public game.'
          : 'La meute a remporté une partie publique.';
    case 'village':
      return en
          ? 'The village defeated the wolves.'
          : 'Le village a vaincu les loups.';
    case 'seats':
      final count = event['seats'];
      final host = event['host'];
      if (host is String && host.isNotEmpty) {
        return en
            ? 'GM @$host needs $count more ${count == 1 ? "player" : "players"}.'
            : 'Le salon du MDJ @$host attend encore $count ${count == 1 ? "joueur" : "joueurs"}.';
      }
      final theme = switch (event['theme']) {
        'classic' => en ? 'Classic' : 'Classique',
        'intense' => 'Intense',
        'horror' => en ? 'Horror' : 'Horreur',
        _ => en ? 'Public room' : 'Salon public',
      };
      return en
          ? '$theme · $count ${count == 1 ? "seat" : "seats"} open'
          : '$theme · $count ${count == 1 ? "place libre" : "places libres"}';
    default:
      return '';
  }
}

List<Map<String, dynamic>> communityFeed(Map chat) {
  final rows = (chat['messages'] as List)
      .map((raw) => Map<String, dynamic>.from(raw as Map)..remove('_village'))
      .toList();
  for (final e
      in (chat['village_news'] as List? ?? const []).whereType<Map>()) {
    if (e['created'] is num && villageNotice(e, false).isNotEmpty) {
      rows.add({'created': e['created'], '_village': e});
    }
  }
  rows.sort((a, b) {
    final byDate = ((a['created'] as num?) ?? 0).compareTo(
      (b['created'] as num?) ?? 0,
    );
    return byDate != 0
        ? byDate
        : ((a['id'] as int?) ?? 0).compareTo((b['id'] as int?) ?? 0);
  });
  return rows;
}

class VillageBubble extends StatefulWidget {
  const VillageBubble({super.key, required this.event, this.home = false});
  final Map event;
  final bool home;
  @override
  State<VillageBubble> createState() => _VillageBubbleState();
}

class _VillageBubbleState extends State<VillageBubble> {
  bool busy = false;
  bool get en => GameLanguage.instance.english;
  Future<void> join() async {
    if (busy) return;
    final id = widget.event['room_id'];
    if (id is! String) return;
    setState(() => busy = true);
    try {
      final status = await readMaintenance();
      if (!mounted) return;
      if (status['online_enabled'] == false) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              en
                  ? 'Online play is under maintenance.'
                  : 'Le jeu en ligne est en maintenance.',
            ),
          ),
        );
        return;
      }
      await openOnlineLobby(
        context,
        resolveInvitation: () async {
          final result = await SocialApi.instance.request(
            '/social/village/${Uri.encodeComponent(id)}',
          );
          return result['code'] as String;
        },
      );
    } catch (error) {
      if (mounted) {
        final unavailable = error is SocialError && error.status == 404;
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              unavailable
                  ? (en
                        ? 'This room is no longer available.'
                        : 'Ce salon n’est plus disponible.')
                  : (en
                        ? 'Could not join. Please try again.'
                        : 'Connexion impossible. Réessaie.'),
            ),
          ),
        );
      }
    } finally {
      if (mounted) setState(() => busy = false);
      await SocialService.instance.refresh();
    }
  }

  @override
  Widget build(BuildContext context) {
    final event = widget.event;
    final invitation = event['kind'] == 'seats' && event['room_id'] is String;
    const gold = Color(0xffebc77f);
    final timestamp = event['created'];
    final time = timestamp is num
        ? TimeOfDay.fromDateTime(
            DateTime.fromMillisecondsSinceEpoch((timestamp * 1000).round()),
          ).format(context)
        : '';
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 5),
      child: Material(
        color: const Color(0xff1b3034),
        shape: RoundedRectangleBorder(
          side: const BorderSide(color: Color(0xff48605d)),
          borderRadius: BorderRadius.circular(15),
        ),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: widget.home
              ? () => Navigator.push(
                  context,
                  MaterialPageRoute<void>(
                    builder: (_) => const CommunityScreen(),
                  ),
                )
              : invitation && !busy
              ? join
              : null,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 10),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Row(
                  children: [
                    const Icon(Icons.campaign_outlined, size: 20, color: gold),
                    const SizedBox(width: 6),
                    Expanded(
                      child: Text(
                        en ? 'Village news' : 'Actualités du village',
                        style: const TextStyle(
                          color: gold,
                          fontSize: 13,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                    if (widget.home)
                      const Icon(Icons.forum_outlined, color: gold, size: 17)
                    else
                      Text(
                        time,
                        style: const TextStyle(
                          color: Colors.white70,
                          fontSize: 11,
                        ),
                      ),
                  ],
                ),
                const SizedBox(height: 4),
                Text(
                  villageNotice(event, en),
                  style: const TextStyle(
                    color: Colors.white,
                    height: 1.25,
                    fontSize: 14,
                  ),
                ),
                if (invitation)
                  Align(
                    alignment: Alignment.centerRight,
                    child: TextButton.icon(
                      style: TextButton.styleFrom(
                        visualDensity: VisualDensity.compact,
                      ),
                      onPressed: busy ? null : join,
                      icon: const Icon(Icons.login, size: 17),
                      label: Text(
                        busy
                            ? '…'
                            : en
                            ? 'Join'
                            : 'Rejoindre',
                      ),
                    ),
                  ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
