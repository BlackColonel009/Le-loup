import 'dart:math' as math;
import 'package:flutter/material.dart';

import 'package:shared_preferences/shared_preferences.dart';

class MereGrandTeaserButton extends StatefulWidget {
  const MereGrandTeaserButton({
    super.key,
    required this.onPressed,
    this.account = 'guest',
    this.admin = false,
  });
  final String? account;
  final bool admin;
  final VoidCallback onPressed;
  @override
  State<MereGrandTeaserButton> createState() => _MereGrandTeaserButtonState();
}

class _MereGrandTeaserButtonState extends State<MereGrandTeaserButton>
    with TickerProviderStateMixin, WidgetsBindingObserver {
  late final _motion = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 4600),
  );
  late final _burst = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 1150),
  );
  OverlayEntry? _entry;
  bool _locked = true, _hint = false, _ready = false;
  String get _key => 'mereGrand.broken.${widget.account}';

  Future<void> _restore() async {
    if (widget.account == null) return;
    var seen = false;
    try {
      seen =
          !widget.admin &&
          ((await SharedPreferences.getInstance()).getBool(_key) ?? false);
    } catch (_) {
      /* Keep the interaction usable without storage. */
    }
    if (mounted) {
      setState(() {
        _locked = !seen;
        _ready = true;
      });
    }
  }

  Future<void> _remember() async {
    final key = _key;
    try {
      await (await SharedPreferences.getInstance()).setBool(key, true);
    } catch (_) {
      debugPrint('Mère-grand : sauvegarde locale indisponible');
    }
  }

  void _clearOverlay() {
    _entry?.remove();
    _entry?.dispose();
    _entry = null;
  }

  Future<void> _tap() async {
    if (!_ready || _entry != null) return;
    if (!_locked) {
      setState(() {
        _hint = false;
        _locked = widget.admin;
      });
      widget.onPressed();
      return;
    }
    if (!widget.admin) _remember();
    setState(() {
      _locked = false;
      _hint = true;
    });
    if (MediaQuery.disableAnimationsOf(context)) return;
    final overlay = Overlay.of(context, rootOverlay: true);
    final box = context.findRenderObject()! as RenderBox;
    final rect =
        box.localToGlobal(
          Offset.zero,
          ancestor: overlay.context.findRenderObject(),
        ) &
        box.size;
    _entry = OverlayEntry(
      builder: (_) => Positioned.fill(
        child: IgnorePointer(
          child: RepaintBoundary(
            child: CustomPaint(painter: _Shatter(rect, _burst)),
          ),
        ),
      ),
    );
    overlay.insert(_entry!);
    try {
      await _burst.forward(from: 0).orCancel;
    } on TickerCanceled {
      return;
    }
    _clearOverlay();
    if (mounted) setState(() {});
  }

  bool _background = false;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _restore();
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
    _clearOverlay();
    _burst.dispose();
    _motion.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AnimatedBuilder(
    animation: _motion,
    builder: (context, _) {
      final t = _motion.value;
      final energy = math.min(t * t * 1.35, (1 - t) * 10);
      final shake = math.sin(t * math.pi * 100) * energy;
      return Stack(
        clipBehavior: Clip.none,
        children: [
          Positioned.fill(
            child: IgnorePointer(
              child: ClipRRect(
                borderRadius: BorderRadius.circular(14),
                child: CustomPaint(painter: _InteriorGlow(t, !_locked)),
              ),
            ),
          ),
          SizedBox(
            width: double.infinity,
            child: OutlinedButton.icon(
              key: const ValueKey('mere-grand-teaser'),
              style: OutlinedButton.styleFrom(
                padding: const EdgeInsets.fromLTRB(16, 22, 64, 22),
              ),
              onPressed: _ready ? _tap : null,
              icon: const Icon(Icons.auto_stories_outlined),
              label: const Text('Soirée de Mère-Grand'),
            ),
          ),
          if (!_locked)
            Positioned.fill(child: IgnorePointer(child: _Garden(t))),
          if (_locked)
            Positioned.fill(
              child: IgnorePointer(
                child: ExcludeSemantics(
                  child: ClipRect(
                    child: CustomPaint(painter: _Chains(t, energy)),
                  ),
                ),
              ),
            ),
          if (_locked)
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
          if (_ready && (_locked || _hint) && _entry == null)
            Positioned(
              right: 1,
              bottom: -8,
              child: IgnorePointer(
                child: ExcludeSemantics(
                  child: Transform.translate(
                    offset: Offset(0, 5 * math.cos(t * math.pi * 8)),
                    child: Transform.rotate(
                      angle: -.52,
                      child: const Icon(
                        Icons.touch_app_rounded,
                        size: 34,
                        color: Colors.white,
                        shadows: [
                          Shadow(
                            color: Colors.black,
                            blurRadius: 5,
                            offset: Offset(1, 2),
                          ),
                          Shadow(color: Colors.amber, blurRadius: 9),
                        ],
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
  const _InteriorGlow(this.t, this.open);
  final bool open;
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
    if (open) {
      final mist = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 7
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 5)
        ..color = const Color(0x57ffbb36);
      for (var i = 0; i < 5; i++) {
        final path = Path();
        for (var x = 0.0; x <= size.width; x += 3) {
          final phase = x / 36 + i * 1.4 + t * math.pi * 2;
          final y =
              (i.isEven ? 9 : size.height - 9) +
              7 * math.sin(phase) +
              4 * math.cos(phase * 2 + i);
          if (x == 0) {
            path.moveTo(x, y);
          } else {
            path.lineTo(x, y);
          }
        }
        canvas.drawPath(path, mist);
      }
    }
  }

  @override
  bool shouldRepaint(_InteriorGlow old) => old.t != t || old.open != open;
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

class _Garden extends StatelessWidget {
  const _Garden(this.t);
  final double t;
  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      return Stack(
        clipBehavior: Clip.none,
        children: [
          for (final (i, x) in [
            .058,
            .145,
            .27,
            .42,
            .59,
            .77,
            .92,
            .09,
            .21,
            .37,
            .53,
            .68,
            .84,
            .948,
          ].indexed)
            _sprout(i, x * box.maxWidth, i < 7 ? 9 : box.maxHeight + 6),
        ],
      );
    },
  );

  Widget _sprout(int i, double x, double base) {
    final d = [35.0, 18.0, 26.0, 14.0, 21.0][i % 5];
    final wave = .5 + .5 * math.cos(2 * math.pi * (t + i * .31));
    final growth = Curves.easeOutBack.transform(
      ((wave - .08) * 1.5).clamp(0.0, 1.0),
    );
    return Positioned(
      left: x - d / 2,
      top: base - d,
      width: d,
      height: d,
      child: Transform.scale(
        scale: growth,
        alignment: Alignment.bottomCenter,
        child: ClipRect(
          child: OverflowBox(
            alignment: Alignment(i.isEven ? -1 : 1, i % 4 < 2 ? -1 : 1),
            minWidth: d * 2,
            maxWidth: d * 2,
            minHeight: d * 2,
            maxHeight: d * 2,
            child: Image.asset(
              'assets/events/mere_grand_mushrooms.png',
              excludeFromSemantics: true,
            ),
          ),
        ),
      ),
    );
  }
}

class _Shatter extends CustomPainter {
  _Shatter(this.button, this.animation) : super(repaint: animation);
  final Rect button;
  final Animation<double> animation;
  @override
  void paint(Canvas c, Size size) {
    final t = animation.value;
    final lock = button.centerRight - const Offset(34, 0);
    final p = Paint();
    final links = ((button.width - 32) / 12).floor();
    for (var i = 0; i < links * 2 + 48; i++) {
      final metal = i < links * 2;
      final start = metal
          ? Offset(
              button.left + 8 + 12.0 * (i ~/ 2),
              i.isEven ? button.top + 8 : button.bottom - 8,
            )
          : lock;
      final u = (i * .618034) % 1;
      final edge = switch (i % 4) {
        0 => Offset(6, size.height * u),
        1 => Offset(size.width - 6, size.height * u),
        2 => Offset(size.width * u, 6),
        _ => Offset(size.width * u, size.height - 6),
      };
      final hit = .36 + .33 * ((i * .371) % 1);
      final bounce = math.max(0.0, (t - hit) / (1 - hit));
      final point =
          Offset.lerp(start, edge, math.min(1.0, t / hit) - .24 * bounce)! +
          Offset(0, 90 * bounce * bounce);
      c.save();
      c.translate(point.dx, point.dy);
      c.rotate(i + t * (i.isEven ? 14 : -16));
      c.scale(1 + t * 1.4);
      p
        ..color = (metal ? const Color(0xffb9c7d3) : const Color(0xffffc052))
            .withValues(alpha: 1 - bounce)
        ..style = metal ? PaintingStyle.stroke : PaintingStyle.fill
        ..strokeWidth = 2.4;
      if (metal) {
        c.drawOval(const Rect.fromLTWH(-8, -3, 16, 6), p);
      } else {
        c.drawPath(
          Path()
            ..moveTo(-5, -4)
            ..lineTo(5, -2)
            ..lineTo(2, 5)
            ..close(),
          p,
        );
      }
      if (bounce > 0 && bounce < .23) {
        c.drawCircle(
          Offset.zero,
          3 + 45 * bounce,
          Paint()
            ..color = Colors.white.withValues(alpha: 1 - bounce / .23)
            ..style = PaintingStyle.stroke,
        );
      }
      c.restore();
    }
  }

  @override
  bool shouldRepaint(_Shatter old) =>
      old.button != button || old.animation != animation;
}
