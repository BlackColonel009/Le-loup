import 'dart:math' as math;
import 'package:flutter/material.dart';
import '../content/game_language.dart';

String _t(String fr, String en) => GameLanguage.instance.english ? en : fr;
String get blessingTitle =>
    _t('La Bénédiction du Créateur', "The Creator’s Blessing");
String get blessingOffer => _t(
  '2 mois • Intense et Horreur • Toutes les cartes et voix',
  '2 months • Intense and Horror • All cards and voices',
);

String blessingTime(Map info) {
  final end = DateTime.parse(info['expires_at'] as String).toLocal();
  final days = info['days'];
  final date = GameLanguage.instance.english
      ? '${end.month}/${end.day}/${end.year}'
      : '${end.day}/${end.month}/${end.year}';
  final time =
      '${end.hour.toString().padLeft(2, '0')}:${end.minute.toString().padLeft(2, '0')}';
  if (info['active'] != true)
    return _t('Terminée le $date à $time', 'Ended $date at $time');
  return _t(
    '$days j restants · Jusqu’au $date à $time',
    '$days d left · Until $date at $time',
  );
}

class BlessingPanel extends StatefulWidget {
  const BlessingPanel({super.key, this.receipt, this.title = true});
  final Map? receipt;
  final bool title;
  @override
  State<BlessingPanel> createState() => _BlessingPanelState();
}

class _BlessingPanelState extends State<BlessingPanel>
    with SingleTickerProviderStateMixin {
  late final AnimationController spin = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 2350),
  );
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context) ||
        MediaQuery.accessibleNavigationOf(context)) {
      spin.stop();
      spin.value = 0;
    } else if (!spin.isAnimating) {
      spin.repeat();
    }
  }

  @override
  void dispose() {
    spin.dispose();
    super.dispose();
  }

  Widget card(int i) {
    final tint = i == 0 ? const Color(0xff6feaff) : const Color(0xffffd085);
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        AnimatedBuilder(
          animation: spin,
          builder: (_, child) {
            final t = ((spin.value - i * .09) / .34).clamp(0.0, 1.0);
            final angle = Curves.easeInOutCubic.transform(t) * 2 * math.pi;
            return Transform(
              alignment: Alignment.center,
              transform: Matrix4.identity()
                ..setEntry(3, 2, .0025)
                ..rotateY(i == 0 ? angle : -angle),
              child: child,
            );
          },
          child: DecoratedBox(
            decoration: BoxDecoration(
              gradient: RadialGradient(colors: [
                tint.withValues(alpha: .36),
                tint.withValues(alpha: 0),
              ]),
            ),
            child: ClipRect(
              child: Align(
                alignment: Alignment(i == 0 ? -1 : 1, 0),
                widthFactor: .5,
                child: Image.asset(
                  'assets/rewards/blessing.png',
                  width: 150,
                  height: 74,
                  fit: BoxFit.fill,
                  excludeFromSemantics: true,
                ),
              ),
            ),
          ),
        ),
        Text(
          i == 0 ? 'Intense' : _t('Horreur', 'Horror'),
          style: TextStyle(color: tint, fontWeight: FontWeight.bold),
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) => Container(
    margin: const EdgeInsets.symmetric(vertical: 8),
    padding: const EdgeInsets.symmetric(vertical: 9, horizontal: 6),
    decoration: BoxDecoration(
      borderRadius: BorderRadius.circular(16),
      border: Border.all(color: const Color(0x778e795a)),
      gradient: const LinearGradient(
        colors: [Color(0xff0c253c), Color(0xff211829), Color(0xff301640)],
      ),
    ),
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        if (widget.title)
          Text(
            blessingTitle,
            textAlign: TextAlign.center,
            style: const TextStyle(
              color: Color(0xffffd88c),
              fontWeight: FontWeight.bold,
            ),
          ),
        const SizedBox(height: 5),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
          children: [card(0), card(1)],
        ),
        Text(
          _t(
            '2 mois • Thèmes, cartes et voix inclus',
            '2 months • Themes, cards and voices included',
          ),
          textAlign: TextAlign.center,
          style: const TextStyle(color: Colors.white, fontSize: 13),
        ),
        Text(
          widget.receipt == null
              ? _t(
                  'Dès l’ouverture du coffre',
                  'From the moment you open this chest',
                )
              : blessingTime(widget.receipt!),
          textAlign: TextAlign.center,
          style: const TextStyle(color: Colors.white70, fontSize: 12),
        ),
      ],
    ),
  );
}
