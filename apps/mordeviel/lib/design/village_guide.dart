import '../content/game_language.dart';
import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../social/social_api.dart';
import '../services/immersion_preferences.dart';
import 'game_theme.dart';

enum GuideDestination { cards, online, community, home }

/// Four equally sized cells in reading order. Each guide owns their dialogue.
class VillageGuide {
  const VillageGuide({
    required this.name,
    required this.sheet,
    required this.lines,
    this.aspect = .73,
  });
  final String name, sheet;
  final double aspect;
  final List<String> lines;
}

const currentGuide = VillageGuide(
  name: 'Le Sage',
  sheet: 'assets/events/sage.png',
  lines: [
    'Je suis le Sage, l’Ancien du village. Approche, {nom}. Avant ta première nuit, laisse-moi te confier un secret…',
    'Même ton meilleur ami peut être un loup. Regarde ta carte en secret et attends que le maître du jeu appelle ton rôle.',
    'Au réveil, écoute les autres. Si quelqu’un change de version, demande-lui pourquoi avant de voter. Et toi, à qui ferais-tu confiance ?',
    'À toi de jouer ! Pour essayer avec des bots, rejoins le salon quotidien Classique et appuie sur « Prêt ». Tu peux aussi explorer à ton rythme.',
  ],
);

Future<GuideDestination?> openVillageGuide(
  BuildContext context, {
  bool automatic = false,
  VillageGuide guide = currentGuide,
}) async {
  const key = 'village_guide_seen_v1';
  SharedPreferences? prefs;
  String? name;
  try {
    prefs = await SharedPreferences.getInstance();
    if (automatic && prefs.getBool(key) == true) return null;
  } catch (_) {
    if (automatic) return null;
  }
  try {
    final session = await SocialApi.instance.session();
    if (session != null && session.expiresAt.isAfter(DateTime.now())) {
      name = session.nickname;
    }
  } catch (_) {
    /* Offline guests can still take the tour. */
  }
  if (!context.mounted || ModalRoute.of(context)?.isCurrent != true) {
    return GuideDestination.home;
  }
  final result = await Navigator.of(context).push<GuideDestination>(
    PageRouteBuilder(
      transitionDuration: ImmersionPreferences.instance.reduced(context)
          ? Duration.zero
          : const Duration(milliseconds: 350),
      pageBuilder: (_, _, _) => VillageTour(guide: guide, nickname: name),
      transitionsBuilder: (_, animation, _, child) =>
          FadeTransition(opacity: animation, child: child),
    ),
  );
  try {
    await prefs?.setBool(key, true);
  } catch (_) {
    /* The tour remains replayable. */
  }
  return result ?? GuideDestination.home;
}

class VillageTour extends StatefulWidget {
  const VillageTour({super.key, this.guide = currentGuide, this.nickname});
  final VillageGuide guide;
  final String? nickname;
  @override
  State<VillageTour> createState() => _VillageTourState();
}

class _VillageTourState extends State<VillageTour> {
  int step = 0;
  final scroll = ScrollController();
  @override
  void dispose() {
    scroll.dispose();
    super.dispose();
  }

  void change(int next) {
    if (scroll.hasClients) scroll.jumpTo(0);
    setState(() => step = next);
  }

  void finish(GuideDestination destination) =>
      Navigator.pop(context, destination);

  @override
  Widget build(BuildContext context) {
    final guide = widget.guide;
    assert(guide.lines.length == 4);
    final duration = ImmersionPreferences.instance.reduced(context)
        ? Duration.zero
        : const Duration(milliseconds: 320);
    final last = step == 3;
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          Image.asset(
            'assets/backgrounds/village.png',
            fit: BoxFit.cover,
            excludeFromSemantics: true,
          ),
          const DecoratedBox(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: [
                  Color(0xd308141e),
                  Color(0x48203940),
                  Color(0xf008121a),
                ],
              ),
            ),
          ),
          SafeArea(
            child: Column(
              children: [
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  child: Row(
                    children: [
                      IconButton(
                        tooltip: step == 0 ? tr('Quitter') : tr('Retour'),
                        onPressed: () => step == 0
                            ? finish(GuideDestination.home)
                            : change(step - 1),
                        icon: Icon(
                          step == 0 ? Icons.close : Icons.arrow_back_rounded,
                        ),
                      ),
                      const Expanded(
                        child: LocalText(
                          'MORDEVIEL',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            letterSpacing: 3,
                            color: GameTheme.ivory,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                      TextButton(
                        onPressed: () => finish(GuideDestination.home),
                        child: LocalText(last ? 'Fermer' : 'Passer'),
                      ),
                    ],
                  ),
                ),
                Expanded(
                  child: LayoutBuilder(
                    builder: (context, bounds) {
                      final wide = bounds.maxWidth > bounds.maxHeight * 1.25;
                      final height = wide
                          ? math.min(420.0, bounds.maxHeight * .94)
                          : math.min(
                              last ? 224.0 : 365.0,
                              bounds.maxHeight * (last ? .32 : .49),
                            );
                      final figure = AnimatedSwitcher(
                        duration: duration,
                        child: SizedBox(
                          key: ValueKey(step),
                          height: height,
                          width: height * guide.aspect,
                          child: ClipRect(
                            child: OverflowBox(
                              alignment: Alignment(
                                step.isEven ? -1 : 1,
                                step < 2 ? -1 : 1,
                              ),
                              minWidth: height * guide.aspect * 2,
                              maxWidth: height * guide.aspect * 2,
                              minHeight: height * 2,
                              maxHeight: height * 2,
                              child: Image.asset(
                                guide.sheet,
                                fit: BoxFit.fill,
                                excludeFromSemantics: true,
                              ),
                            ),
                          ),
                        ),
                      );
                      final panel = Container(
                        constraints: const BoxConstraints(maxWidth: 460),
                        padding: const EdgeInsets.fromLTRB(20, 18, 20, 16),
                        decoration: BoxDecoration(
                          color: const Color(0xf8101c23),
                          borderRadius: BorderRadius.circular(24),
                          border: Border.all(color: const Color(0xaae4bb78)),
                          boxShadow: const [
                            BoxShadow(
                              color: Colors.black45,
                              blurRadius: 24,
                              offset: Offset(0, 10),
                            ),
                          ],
                        ),
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Row(
                              children: [
                                const Icon(
                                  Icons.auto_stories_outlined,
                                  color: GameTheme.gold,
                                  size: 21,
                                ),
                                const SizedBox(width: 10),
                                Expanded(
                                  child: Text(
                                    tr(guide.name),
                                    style: Theme.of(context)
                                        .textTheme
                                        .headlineSmall
                                        ?.copyWith(color: GameTheme.gold),
                                  ),
                                ),
                                Semantics(
                                  label: trf("Étape {0} sur 4", [step + 1]),
                                  child: Row(
                                    children: [
                                      for (var i = 0; i < 4; i++)
                                        Container(
                                          width: i == step ? 18 : 6,
                                          height: 6,
                                          margin: const EdgeInsets.only(
                                            left: 4,
                                          ),
                                          decoration: BoxDecoration(
                                            color: i <= step
                                                ? GameTheme.gold
                                                : GameTheme.line,
                                            borderRadius: BorderRadius.circular(
                                              4,
                                            ),
                                          ),
                                        ),
                                    ],
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 8),
                            Semantics(
                              liveRegion: true,
                              child: Text(
                                tr(guide.lines[step]).replaceAll(
                                  '{nom}',
                                  widget.nickname ?? tr('voyageur'),
                                ),
                                style: const TextStyle(
                                  color: GameTheme.ivory,
                                  fontSize: 17,
                                  height: 1.38,
                                ),
                              ),
                            ),
                            const SizedBox(height: 16),
                            if (!last)
                              FilledButton(
                                onPressed: () => change(step + 1),
                                child: LocalText(
                                  [
                                    'Je t’écoute',
                                    'Et au réveil ?',
                                    'Je suis prêt',
                                  ][step],
                                ),
                              )
                            else ...[
                              FilledButton.icon(
                                onPressed: () =>
                                    finish(GuideDestination.online),
                                icon: const Icon(Icons.groups_outlined),
                                label: const LocalText('Voir les salons en ligne'),
                              ),
                              const SizedBox(height: 8),
                              OutlinedButton(
                                onPressed: () => finish(GuideDestination.cards),
                                child: const LocalText('Découvrir les cartes'),
                              ),
                              TextButton(
                                onPressed: () =>
                                    finish(GuideDestination.community),
                                child: const LocalText('Rejoindre la communauté'),
                              ),
                              TextButton(
                                onPressed: () => finish(GuideDestination.home),
                                child: const LocalText('Explorer librement'),
                              ),
                            ],
                          ],
                        ),
                      );
                      final content = SingleChildScrollView(
                        controller: scroll,
                        padding: const EdgeInsets.fromLTRB(16, 4, 16, 16),
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [if (!wide) figure, panel],
                        ),
                      );
                      if (!wide) return Center(child: content);
                      return Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Flexible(child: content),
                          figure,
                          const SizedBox(width: 20),
                        ],
                      );
                    },
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
