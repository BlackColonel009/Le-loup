import 'dart:math' as math;
import 'package:flutter/material.dart';

/// Decorative lock only: the poster remains available on every tap.
class MereGrandTeaserButton extends StatefulWidget {
  const MereGrandTeaserButton({super.key, required this.onPressed});
  final VoidCallback onPressed;
  @override
  State<MereGrandTeaserButton> createState() => _MereGrandTeaserButtonState();
}

class _MereGrandTeaserButtonState extends State<MereGrandTeaserButton>
    with SingleTickerProviderStateMixin, WidgetsBindingObserver {
  late final _motion = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 4600),
  );
  bool _background = false;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  void _sync() {
    if (MediaQuery.disableAnimationsOf(context) || _background) {
      _motion.stop();
      _motion.value = 0;
    } else if (!_motion.isAnimating) {
      _motion.repeat();
    }
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _sync();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    _background = state != AppLifecycleState.resumed;
    if (mounted) _sync();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _motion.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AnimatedBuilder(
    animation: _motion,
    builder: (context, _) {
      final t = _motion.value;
      final energy = t < .22 ? math.sin(t / .22 * math.pi) : 0.0;
      final shake = math.sin(t * math.pi * 100) * energy;
      return Stack(
        children: [
          SizedBox(
            width: double.infinity,
            child: OutlinedButton.icon(
              key: const ValueKey('mere-grand-teaser'),
              style: OutlinedButton.styleFrom(
                padding: const EdgeInsets.fromLTRB(16, 22, 64, 22),
              ),
              onPressed: widget.onPressed,
              icon: const Icon(Icons.auto_stories_outlined),
              label: const Text('Soirée de Mère-Grand'),
            ),
          ),
          Positioned.fill(
            child: IgnorePointer(
              child: ExcludeSemantics(
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(14),
                  child: CustomPaint(painter: _InteriorGlow(t)),
                ),
              ),
            ),
          ),
          Positioned.fill(
            child: IgnorePointer(
              child: ExcludeSemantics(
                child: ClipRect(
                  child: CustomPaint(painter: _Chains(t, energy)),
                ),
              ),
            ),
          ),
          Positioned(
            right: 13,
            top: 10,
            bottom: 10,
            child: IgnorePointer(
              child: ExcludeSemantics(
                child: Transform.translate(
                  offset: Offset(shake * 3, shake.abs()),
                  child: Transform.rotate(
                    angle: shake * .10,
                    child: Image.asset(
                      'assets/store/gold_lock.png',
                      width: 43,
                      fit: BoxFit.contain,
                      errorBuilder: (_, _, _) => const Icon(
                        Icons.lock,
                        size: 36,
                        color: Color(0xFFE8BE70),
                      ),
                    ),
                  ),
                ),
              ),
            ),
          ),
        ],
      );
    },
  );
}

class _InteriorGlow extends CustomPainter {
  const _InteriorGlow(this.t);
  final double t;

  @override
  void paint(Canvas canvas, Size size) {
    // A slow, smooth pulse lights the button's face without washing out its label.
    final pulse = .5 - .5 * math.cos(t * math.pi * 2);
    final alpha = .035 + pulse * .105;
    final rect = Offset.zero & size;
    final paint = Paint()
      ..shader = RadialGradient(
        center: const Alignment(-.35, -.45),
        radius: 1.25,
        colors: [
          const Color(0xFFFFD77A).withValues(alpha: alpha),
          const Color(0xFFFFB83F).withValues(alpha: alpha * .42),
          Colors.transparent,
        ],
        stops: const [0, .58, 1],
      ).createShader(rect)
      ..blendMode = BlendMode.screen;
    canvas.drawRect(rect, paint);
  }

  @override
  bool shouldRepaint(_InteriorGlow old) => old.t != t;
}

class _Chains extends CustomPainter {
  const _Chains(this.t, this.energy);
  final double t, energy;
  @override
  void paint(Canvas canvas, Size size) {
    final steel = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.4;
    // Two strands leave the title readable and meet at the right-hand lock.
    for (final lower in [false, true]) {
      final length = size.width - 32;
      for (var i = 0; i < (length / 12).floor(); i++) {
        final x = 8.0 + i * 12;
        final y =
            (lower ? size.height - 8 : 8.0) +
            math.sin(i * .5 + t * math.pi * 12) * energy * 2;
        steel.color = i.isEven
            ? const Color(0xFFB8BEC4)
            : const Color(0xFF626D78);
        canvas.save();
        canvas.translate(x, y);
        canvas.rotate(lower ? -.05 : .05);
        canvas.drawOval(
          Rect.fromCenter(
            center: Offset.zero,
            width: 17,
            height: i.isEven ? 7 : 4,
          ),
          steel,
        );
        canvas.restore();
      }
    }
    if (energy <= 0) return;
    final origin = Offset(size.width - 32, size.height / 2);
    for (var i = 0; i < 12; i++) {
      final progress = (t * 7 + i / 12) % 1;
      final angle = i * 2.399;
      final direction = Offset(math.cos(angle), math.sin(angle));
      final point = origin + direction * (8 + progress * 35);
      final spark = Paint()
        ..color = const Color(
          0xFFFFC75B,
        ).withValues(alpha: (1 - progress) * energy)
        ..strokeWidth = 1.8;
      canvas.drawLine(point, point + direction * 5, spark);
    }
  }

  @override
  bool shouldRepaint(_Chains old) => old.t != t || old.energy != energy;
}
