import 'package:flutter/material.dart';
import '../content/game_language.dart';
import '../profile/prestige.dart';
import '../social/social_service.dart';
import 'game_theme.dart';

import '../community/village_bubble.dart';
export '../community/village_bubble.dart' show villageNotice;

class HomeVillage extends StatelessWidget {
  const HomeVillage({
    super.key,
    required this.cards,
    required this.online,
    required this.local,
  });
  final VoidCallback online, local, cards;
  @override
  Widget build(BuildContext context) {
    final social = SocialService.instance;
    return ListenableBuilder(
      listenable: social,
      builder: (context, _) {
        final en = GameLanguage.instance.english;
        final news = social.villageNews;
        final event = news.isEmpty
            ? null
            : news[(DateTime.now().millisecondsSinceEpoch ~/ 30000) %
                  news.length];
        final message = event == null ? '' : villageNotice(event, en);
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (social.signedIn && social.prestige != null) ...[
              PrestigeCard(
                social.prestige!,
                compact: true,
                refresh: () => social.refresh(afterCurrent: true),
              ),
              const SizedBox(height: 10),
            ],
            DecoratedBox(
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [Color(0xffffe5a3), Color(0xffdfa04d)],
                ),
                border: Border.all(color: const Color(0xffffedbf)),
                borderRadius: BorderRadius.circular(17),
                boxShadow: const [
                  BoxShadow(
                    color: Color(0x55d18427),
                    blurRadius: 18,
                    offset: Offset(0, 4),
                  ),
                ],
              ),
              child: Material(
                color: Colors.transparent,
                child: InkWell(
                  borderRadius: BorderRadius.circular(17),
                  onTap: online,
                  child: Padding(
                    padding: const EdgeInsets.symmetric(
                      vertical: 15,
                      horizontal: 12,
                    ),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        const Icon(
                          Icons.play_arrow_rounded,
                          size: 34,
                          color: Color(0xff36200e),
                        ),
                        const SizedBox(width: 6),
                        Flexible(
                          child: Text(
                            en ? 'Play online' : 'Jouer en ligne',
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              color: Color(0xff36200e),
                              fontWeight: FontWeight.w900,
                              fontSize: 23,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 8),
            Row(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 5,
                        vertical: 10,
                      ),
                    ),
                    onPressed: local,
                    icon: const Icon(Icons.cottage_outlined, size: 18),
                    label: const LocalText(
                      'Jouer en local',
                      textAlign: TextAlign.center,
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: OutlinedButton.icon(
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 5,
                        vertical: 10,
                      ),
                    ),
                    onPressed: cards,
                    icon: const Icon(Icons.style_outlined, size: 18),
                    label: const LocalText(
                      'Découvrir les cartes',
                      textAlign: TextAlign.center,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10),
            AnimatedSwitcher(
              duration: MediaQuery.disableAnimationsOf(context)
                  ? Duration.zero
                  : const Duration(milliseconds: 420),
              child: message.isEmpty
                  ? const LocalText(
                      'Une nuit. Des secrets.',
                      style: TextStyle(
                        color: GameTheme.gold,
                        fontStyle: FontStyle.italic,
                      ),
                    )
                  : VillageBubble(
                      key: ValueKey(
                        event!['room_id'] ?? event['event_id'] ?? message,
                      ),
                      event: event,
                      home: true,
                    ),
            ),
            const SizedBox(height: 8),
          ],
        );
      },
    );
  }
}
