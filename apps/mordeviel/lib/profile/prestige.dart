import 'dart:math' as math;
import '../audio/classic_audio.dart';
import 'package:flutter/material.dart';
import '../content/game_language.dart';
import '../social/social_api.dart';

const _tiers = [
  (1, 'Nouveau villageois', 'New Villager', 'Cuivre', 'Copper'),
  (5, 'Habitant de Mordeviel', 'Mordeviel Resident', 'Bronze', 'Bronze'),
  (10, 'Veilleur nocturne', 'Night Watcher', 'Argent', 'Silver'),
  (
    20,
    'Survivant de la pleine lune',
    'Full Moon Survivor',
    'Platine',
    'Platinum',
  ),
  (30, 'Chasseur d’ombres', 'Shadow Hunter', 'Or', 'Gold'),
  (40, 'Maître du mensonge', 'Master of Lies', 'Or royal', 'Royal gold'),
  (50, 'Terreur du village', 'Terror of the Village', 'Rubis', 'Ruby'),
  (60, 'Gardien des secrets', 'Keeper of Secrets', 'Émeraude', 'Emerald'),
  (75, 'Seigneur de la nuit', 'Lord of the Night', 'Améthyste', 'Amethyst'),
  (90, 'Légende de Mordeviel', 'Legend of Mordeviel', 'Diamant', 'Diamond'),
  (100, 'Immortel de Mordeviel', 'Immortal of Mordeviel', 'Saphir', 'Sapphire'),
];
const _gold = Color(0xfff4cd80);
String _t(String fr, String en) => GameLanguage.instance.english ? en : fr;

String? prestigeTitle(int level, bool english) {
  final tier = _tiers.where((t) => t.$1 == level).firstOrNull;
  if (tier == null) return null;
  return english ? tier.$3 : tier.$2;
}

class _Trophy extends StatelessWidget {
  const _Trophy(this.index, this.size);
  final int index;
  final double size;
  @override
  Widget build(BuildContext context) {
    // Atlas coordinates normalized to the original 1254 px artwork.
    final row = index ~/ 4;
    final edges = row == 2
        ? [0, 311, 590, 982, 1254]
        : [0, 316, 628, 938, 1254];
    const ys = [0, 410, 811, 1254];
    final col = index % 4;
    final w = edges[col + 1] - edges[col], h = ys[row + 1] - ys[row];
    return SizedBox.square(
      dimension: size,
      child: FittedBox(
        child: SizedBox(
          width: w.toDouble(),
          height: h.toDouble(),
          child: Stack(
            children: [
              Positioned(
                left: -edges[col].toDouble(),
                top: -ys[row].toDouble(),
                width: 1254,
                height: 1254,
                child: Image.asset(
                  'assets/branding/prestige.png',
                  excludeFromSemantics: true,
                  fit: BoxFit.fill,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

LinearGradient prestigeGradient(double progress) {
  final colors = switch (progress) {
    <= .25 => const [Color(0xffae47e9), Color(0xffff8bd7)],
    < .50 => const [Color(0xff2055c7), Color(0xff84e5ff)],
    < .80 => const [Color(0xff108452), Color(0xffa2fa98)],
    _ => const [Color(0xffda9839), _gold, Color(0xffffe6a6)],
  };
  return LinearGradient(colors: colors);
}

class PrestigeCard extends StatelessWidget {
  const PrestigeCard(this.data, {super.key, this.refresh, this.compact=false});
  final bool compact;
  final Map data;
  final Future<void> Function()? refresh;

  Future<void> _gallery(BuildContext context) async {
    final level = data['level'] as int;
    final selected = await showModalBottomSheet<int>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      backgroundColor: const Color(0xff181720),
      builder: (ctx) => FractionallySizedBox(
        heightFactor: .82,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Text(
              _t('Titres de prestige', 'Prestige titles'),
              style: const TextStyle(
                color: _gold,
                fontSize: 22,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              _t(
                '100 XP par partie terminée, comme joueur ou MDJ, même avec des bots.',
                '100 XP per completed game as a player or Game Master, including games with bots.',
              ),
              style: const TextStyle(color: Colors.white70),
            ),
            if (refresh != null)
              SwitchListTile(
                title: Text(
                  _t('Meilleur titre automatique', 'Auto-equip highest title'),
                ),
                value: data['automatic'] == true,
                onChanged: (v) =>
                    Navigator.pop(ctx, v ? 0 : data['tier'] as int),
              ),
            for (final (i, t) in _tiers.indexed)
              ListTile(
                contentPadding: EdgeInsets.zero,
                leading: _Trophy(t.$1 <= level ? i : 11, 52),
                title: Text(
                  _t(t.$2, t.$3),
                  style: TextStyle(
                    color: t.$1 <= level ? _gold : Colors.white54,
                  ),
                ),
                subtitle: Text(
                  '${_t("Niveau", "Level")} ${t.$1} · ${_t(t.$4, t.$5)}',
                ),
                trailing: data['tier'] == t.$1
                    ? const Icon(Icons.check_circle, color: _gold)
                    : null,
                onTap: refresh != null && t.$1 <= level
                    ? () => Navigator.pop(ctx, t.$1)
                    : null,
              ),
          ],
        ),
      ),
    );
    if (selected == null || !context.mounted) return;
    try {
      await SocialApi.instance.request(
        '/social/prestige',
        method: 'POST',
        body: {'tier': selected},
      );
      if (context.mounted) await refresh!();
    } catch (_) {
      if (context.mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              _t(
                'Titre non enregistré. Réessaie.',
                'Could not save title. Try again.',
              ),
            ),
          ),
        );
    }
  }

  @override
  Widget build(BuildContext context) {
    final i = _tiers.indexWhere((t) => t.$1 == data['tier']);
    if (i < 0) return const SizedBox.shrink();
    final t = _tiers[i];
    final xp = data['xp'] as int,
        next = data['next_xp'] as int?;
    // Match the cumulative XP counter even at exact level boundaries.
    final progress = next == null ? 1.0 : (xp / next).clamp(0.0, 1.0);
    return Card(
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(
        side: const BorderSide(color: Color(0xff89653e)),
        borderRadius: BorderRadius.circular(18),
      ),
      child: Ink(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            colors: [Color(0xff392b22), Color(0xff171723)],
          ),
        ),
        child: InkWell(
          onTap: () => _gallery(context),
          child: Padding(
            padding: EdgeInsets.symmetric(vertical: compact?8:18, horizontal: 10),
            child: Row(
              children: [
                _Trophy(i, compact?56:78),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        '${_t("Niveau", "Level")} ${data["level"]} · ${_t(t.$4, t.$5)}',
                        style: const TextStyle(color: _gold, fontSize: 13),
                      ),
                      Text(
                        _t(t.$2, t.$3),
                        style: const TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.bold,
                          fontSize: 18,
                        ),
                      ),
                      SizedBox(height: compact?5:10),
                      TweenAnimationBuilder<double>(
                        duration: const Duration(milliseconds: 850),
                        curve: Curves.easeOutCubic,
                        tween: Tween(begin: 0, end: progress),
                        builder: (_, value, child) => DecoratedBox(
                          decoration: BoxDecoration(
                            border: Border.all(color: const Color(0xffbd9058)),
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Padding(
                            padding: const EdgeInsets.all(2),
                            child: ClipRRect(
                              borderRadius: BorderRadius.circular(5),
                              child: ColoredBox(
                                color: const Color(0xff514339),
                                child: ShaderMask(
                                  blendMode: BlendMode.srcIn,
                                  shaderCallback: (bounds) =>
                                      prestigeGradient(value).createShader(
                                        Rect.fromLTWH(0, 0,
                                            math.max(1.0, bounds.width * value),
                                            bounds.height),
                                      ),
                                  child: LinearProgressIndicator(
                                    key: const ValueKey('prestige-xp'),
                                    value: value,
                                    color: Colors.white,
                                    backgroundColor: Colors.transparent,
                                    minHeight: 8,
                                    borderRadius: BorderRadius.circular(5),
                                  ),
                                ),
                              ),
                            ),
                          ),
                        ),
                      ),
                      const SizedBox(height: 5),
                      Text(
                        next == null ? '$xp XP · MAX' : '$xp / $next XP',
                        style: const TextStyle(
                          color: Colors.white70,
                          fontSize: 12,
                        ),
                      ),
                    ],
                  ),
                ),
                const Icon(Icons.chevron_right, color: _gold),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

Future<void> showPrestigeEvent(BuildContext context, String matchId) async {
  Map event;
  try {
    event = await SocialApi.instance
        .request(
          '/social/prestige/events/${Uri.encodeComponent(matchId)}',
          method: 'POST',
        )
        .timeout(const Duration(seconds: 4));
  } catch (_) {
    return;
  }
  if (!context.mounted || event['before'] is! Map || event['after'] is! Map)
    return;
  await showGeneralDialog<void>(
    context: context,
    barrierDismissible: false,
    pageBuilder: (_, a, b) =>
        PrestigeCeremony(before: event['before'], after: event['after']),
  );
}

class PrestigeCeremony extends StatefulWidget {
  const PrestigeCeremony({
    super.key,
    required this.before,
    required this.after,
  });
  final Map before, after;
  @override
  State<PrestigeCeremony> createState() => _PrestigeCeremonyState();
}

class _PrestigeCeremonyState extends State<PrestigeCeremony>
    with SingleTickerProviderStateMixin {
  late final bool levelUp = widget.after['level'] != widget.before['level'];
  late final bool unlocked = widget.before['tier'] != widget.after['tier'];
  late final bool immortal = levelUp && widget.after['level'] == 100;
  late final String cue = immortal
      ? 'immortal'
      : unlocked
      ? 'title'
      : levelUp
      ? 'level'
      : 'xp';
  late final AnimationController motion = AnimationController(
    vsync: this,
    duration: Duration(
      milliseconds: immortal
          ? 6500
          : unlocked
          ? 4100
          : levelUp
          ? 2800
          : 1600,
    ),
  );
  bool started = false;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (started) return;
    started = true;
    if (MediaQuery.disableAnimationsOf(context)) {
      motion.value = 1;
    } else {
      motion.forward();
    }
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted)
        ClassicAudio.instance.celebrate(
          this,
          cue,
          () => mounted && ModalRoute.of(context)?.isCurrent == true,
        );
    });
  }

  @override
  void dispose() {
    ClassicAudio.instance.stopOwnedStory(this);
    motion.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final accent = immortal ? const Color(0xff92dcff) : _gold;
    final old = widget.before, now = widget.after;
    final tier = _tiers.indexWhere((e) => e.$1 == now['tier']);
    final title = _tiers[tier];
    final start = old['next_xp'] == null
        ? 1.0
        : (old['xp'] - old['floor']) / (old['next_xp'] - old['floor'])
              as double;
    final end = levelUp || now['next_xp'] == null
        ? 1.0
        : (now['xp'] - now['floor']) / (now['next_xp'] - now['floor'])
              as double;
    return Material(
      color: const Color(0xff0c0b14),
      child: SafeArea(
        child: AnimatedBuilder(
          animation: motion,
          builder: (context, child) {
            final t = motion.value;
            final fill = Curves.easeOutCubic.transform((t / .35).clamp(0, 1));
            final reveal = ((t - .34) / .32).clamp(0.0, 1.0);
            final earned = reveal > 0;
            return Stack(
              fit: StackFit.expand,
              children: [
                DecoratedBox(
                  decoration: BoxDecoration(
                    gradient: RadialGradient(
                      colors: [
                        immortal
                            ? const Color(0xff163779)
                            : const Color(0xff57321d),
                        const Color(0xff0c0b14),
                      ],
                      radius: .75,
                    ),
                  ),
                ),
                CustomPaint(painter: _PrestigeSky(t, immortal)),
                Center(
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 26,
                      vertical: 20,
                    ),
                    child: ConstrainedBox(
                      constraints: const BoxConstraints(maxWidth: 410),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text(
                            immortal
                                ? _t('PLEINE LUNE', 'FULL MOON')
                                : unlocked
                                ? _t('NOUVEAU TITRE', 'NEW TITLE')
                                : levelUp
                                ? _t('NIVEAU SUPÉRIEUR', 'LEVEL UP')
                                : _t('EXPÉRIENCE', 'EXPERIENCE'),
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              letterSpacing: 3,
                              fontWeight: FontWeight.bold,
                              color: accent,
                            ),
                          ),
                          const SizedBox(height: 14),
                          if (unlocked) ...[
                            Opacity(
                              opacity: reveal,
                              child: Transform.scale(
                                scale:
                                    .25 +
                                    .75 * Curves.easeOutBack.transform(reveal),
                                child: _Trophy(
                                  tier,
                                  math.min(
                                    immortal ? 245.0 : 182.0,
                                    MediaQuery.sizeOf(context).width * .67,
                                  ),
                                ),
                              ),
                            ),
                            Opacity(
                              opacity: reveal,
                              child: Text(
                                _t(title.$2, title.$3),
                                textAlign: TextAlign.center,
                                style: const TextStyle(
                                  fontFamily: 'Cormorant',
                                  fontSize: 32,
                                  fontWeight: FontWeight.bold,
                                  color: _gold,
                                ),
                              ),
                            ),
                          ] else
                            Icon(Icons.auto_awesome, size: 70, color: accent),
                          const SizedBox(height: 14),
                          Text(
                            '${_t("Niveau", "Level")} ${earned ? now["level"] : old["level"]}',
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 25,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          const SizedBox(height: 12),
                          LinearProgressIndicator(
                            value: start + (end - start) * fill,
                            color: accent,
                            backgroundColor: Colors.white12,
                            minHeight: 9,
                            borderRadius: BorderRadius.circular(8),
                          ),
                          const SizedBox(height: 10),
                          Text(
                            '+${now["xp"] - old["xp"]} XP  ·  ${(old["xp"] + (now["xp"] - old["xp"]) * fill).round()} XP',
                            style: TextStyle(color: accent, fontSize: 17),
                          ),
                          const SizedBox(height: 18),
                          if (levelUp)
                            Text(
                              immortal
                                  ? _t(
                                      'Les loups hurlent en ton honneur… Tu es désormais un Immortel de Mordeviel.',
                                      'The wolves howl in your honor. You are now an Immortal of Mordeviel.',
                                    )
                                  : unlocked
                                  ? _t(
                                      'Le village se souviendra de ton nom… Une nouvelle légende s’écrit.',
                                      'The village will remember your name. A new legend begins.',
                                    )
                                  : _t(
                                      'Ton voyage continue. Tu viens de franchir un nouveau niveau.',
                                      'Your journey continues. You have reached a new level.',
                                    ),
                              textAlign: TextAlign.center,
                              style: const TextStyle(
                                color: Colors.white,
                                fontSize: 17,
                                fontStyle: FontStyle.italic,
                              ),
                            ),
                          const SizedBox(height: 24),
                          FilledButton(
                            style: FilledButton.styleFrom(
                              backgroundColor: accent,
                              foregroundColor: Colors.black,
                            ),
                            onPressed: () => Navigator.of(context).pop(),
                            child: Text(_t('Continuer', 'Continue')),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}

class _PrestigeSky extends CustomPainter {
  const _PrestigeSky(this.t, this.immortal);
  final double t;
  final bool immortal;
  @override
  void paint(Canvas canvas, Size size) {
    final origin = Offset(size.width * .5, size.height * .36);
    final seed = math.Random(100);
    final brush = Paint();
    final u = ((t - .34) / .66).clamp(0.0, 1.0);
    if (immortal) {
      final r = size.shortestSide * .34;
      brush.shader = RadialGradient(
        colors: [
          Colors.white.withValues(alpha: .45 * u),
          Colors.lightBlue.withValues(alpha: .12 * u),
          Colors.transparent,
        ],
      ).createShader(Rect.fromCircle(center: origin, radius: r * 1.5));
      canvas.drawCircle(origin, r * 1.5, brush);
      brush.shader = null;
      brush.style = PaintingStyle.stroke;
      for (int i = 0; i < 3; i++) {
        brush.color = const Color(
          0xffa1dcff,
        ).withValues(alpha: .45 * math.sin(math.pi * u));
        canvas.drawCircle(origin, r * (.55 + u * (1 + i * .32)), brush);
      }
      brush.style = PaintingStyle.fill;
    }
    for (int i = 0; i < (immortal ? 165 : 86); i++) {
      final theta = seed.nextDouble() * math.pi * 2;
      final spark = i.isEven;
      final v = spark ? u : (seed.nextDouble() + t * .52) % 1;
      final pos = spark
          ? origin +
                Offset.fromDirection(
                  theta,
                  (.12 + seed.nextDouble() * .62) *
                      size.shortestSide *
                      Curves.easeOutCubic.transform(v),
                ) +
                Offset(0, 80 * v * v)
          : Offset(
              seed.nextDouble() * size.width + 12 * math.sin(theta + t * 4),
              size.height * (1 - v),
            );
      final color = immortal && i % 3 == 0 ? Colors.lightBlueAccent : _gold;
      brush.color = color.withValues(alpha: .8 * math.sin(math.pi * v).abs());
      canvas.drawCircle(pos, seed.nextDouble() * 2 + .5, brush);
    }
  }

  @override
  bool shouldRepaint(_PrestigeSky old) =>
      t != old.t || immortal != old.immortal;
}
