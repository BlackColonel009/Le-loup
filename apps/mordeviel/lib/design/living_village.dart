import 'dart:async';
import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'drifting_backdrop.dart';

double daylight(DateTime time) {
  final hours = time.hour + time.minute / 60;
  final ramp = math.min((hours - 5) / 2, (19 - hours) / 2).clamp(0.0, 1.0);
  return Curves.easeInOut.transform(ramp);
}

double tavernOpacity(double seconds) {
  final t = seconds % 72;
  return Curves.easeInOut.transform(
    math.min((t - 46) / 3, (69 - t) / 3).clamp(0.0, 1.0),
  );
}

class LivingVillage extends StatefulWidget {
  const LivingVillage({super.key, required this.reduced, this.clock});
  final bool reduced;
  final DateTime Function()? clock;
  @override
  State<LivingVillage> createState() => _LivingVillageState();
}

class _LivingVillageState extends State<LivingVillage>
    with SingleTickerProviderStateMixin, WidgetsBindingObserver {
  late final _cycle = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 72),
  );
  Timer? _minute;
  bool _foreground = true;
  late double _light;
  double get _current => daylight(widget.clock?.call() ?? DateTime.now());

  @override
  void initState() {
    super.initState();
    _light = _current;
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _sync();
  }

  @override
  void didUpdateWidget(LivingVillage old) {
    super.didUpdateWidget(old);
    _sync();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    _foreground = state == AppLifecycleState.resumed;
    if (mounted) setState(_sync);
  }

  void _sync() {
    _light = _current;
    final visible = _foreground && TickerMode.valuesOf(context).enabled;
    if (visible) {
      _minute ??= Timer.periodic(const Duration(minutes: 1), (_) {
        if (_current != _light) setState(() => _light = _current);
      });
    } else {
      _minute?.cancel();
      _minute = null;
    }
    if (!visible || widget.reduced) {
      _cycle.stop();
    } else if (!_cycle.isAnimating) {
      _cycle.repeat();
    }
  }

  @override
  void dispose() {
    _minute?.cancel();
    _cycle.dispose();
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: RepaintBoundary(
      child: LayoutBuilder(
        builder: (context, box) {
          final wide = box.maxWidth > box.maxHeight;
          Widget scene(bool inside) {
            final size = inside
                ? Size(wide ? 1408 : 380, 768)
                : const Size(1024, 1536);
            final asset = inside
                ? (wide ? 'landscape.jpg' : 'portrait.jpg')
                : 'village.png';
            final twilight = 4 * _light * (1 - _light);
            final image = Image.asset(
              'assets/backgrounds/$asset',
              fit: BoxFit.fill,
              color: inside
                  ? null
                  : Color.fromRGBO(
                      (96 + 159 * _light).round(),
                      (141 + 114 * _light - 27 * twilight).round(),
                      (207 + 48 * _light - 58 * twilight).round(),
                      1,
                    ),
              colorBlendMode: BlendMode.modulate,
            );
            return FittedBox(
              fit: BoxFit.cover,
              clipBehavior: Clip.hardEdge,
              alignment: inside
                  ? Alignment.topCenter
                  : wide
                  ? const Alignment(0, -.14)
                  : Alignment.center,
              child: SizedBox.fromSize(
                size: size,
                child: CustomPaint(
                  foregroundPainter: _Atmosphere(_cycle, inside, _light),
                  child: RepaintBoundary(child: image),
                ),
              ),
            );
          }

          final outside = scene(false);
          if (widget.reduced) return outside;
          // Keep the wick below the fixed challenges banner on phones.
          final tavern = wide
              ? scene(true)
              : ColoredBox(
                  color: const Color(0xff24160e),
                  child: Padding(
                    padding: EdgeInsets.only(
                      top: math.max(0, 115 - box.maxWidth * .14),
                    ),
                    child: scene(true),
                  ),
                );
          return DriftingBackdrop(
            child: AnimatedBuilder(
              animation: _cycle,
              builder: (context, _) {
                final mix = tavernOpacity(_cycle.value * 72);
                return Stack(
                  fit: StackFit.expand,
                  children: [
                    Offstage(offstage: mix == 1, child: outside),
                    Opacity(opacity: mix, child: tavern),
                  ],
                );
              },
            ),
          );
        },
      ),
    ),
  );
}

class _Atmosphere extends CustomPainter {
  _Atmosphere(this.cycle, this.inside, this.light) : super(repaint: cycle);
  final Animation<double> cycle;
  final bool inside;
  final double light;
  @override
  bool shouldRepaint(_Atmosphere old) =>
      old.light != light || old.inside != inside || old.cycle != cycle;

  @override
  void paint(Canvas c, Size size) {
    final t = cycle.value * 72;
    final p = Paint();
    void halo(Offset center, double radius, Color color) {
      final rect = Rect.fromCircle(center: center, radius: radius);
      p.shader = RadialGradient(
        colors: [color, color.withAlpha(0)],
      ).createShader(rect);
      c.drawCircle(center, radius, p);
      p.shader = null;
    }

    if (inside) {
      void flame(double x, double y, double height, double tilt) {
        final beat = t * 7 + x;
        final flicker =
            .55 * math.sin(beat) +
            .3 * math.sin(beat * 2.3) +
            .15 * math.sin(beat * 4.7);
        final lean = tilt + flicker * 6;
        final h = height * (1 + .12 * flicker);
        c.save();
        c.translate(x, y);
        halo(
          Offset(lean, -h * .55),
          100 + 17 * flicker,
          Color.fromRGBO(255, 150, 35, .26 + .09 * flicker),
        );
        final wick = Path()
          ..moveTo(0, 0)
          ..cubicTo(-10, -7, lean - 5, -h * .6, lean, -h)
          ..cubicTo(lean + 3, -h * .53, 13, -13, 0, 0);
        p.shader = const LinearGradient(
          begin: Alignment.bottomCenter,
          end: Alignment.topCenter,
          colors: [
            Color(0x557783fa),
            Color(0xffffe499),
            Color(0xfffffff1),
            Color(0xdfffbd4e),
          ],
          stops: [0, .19, .56, 1],
        ).createShader(Rect.fromLTWH(-12, -h, 24, h));
        c.drawPath(wick, p);
        p.shader = null;
        c.restore();
      }

      if (size.width > 1000) {
        flame(98, 99, 51, -9);
        flame(1308, 106, 53, 9);
        halo(
          const Offset(204, 94),
          168 + 20 * math.sin(t * 6),
          Color.fromRGBO(255, 128, 27, .24 + .07 * math.sin(t * 10)),
        );
      }
      flame(size.width > 1000 ? 704 : 186, 125, 66, 0);
      return;
    }
    final dark = 1 - light;
    const moon = Offset(708, 350);
    if (dark > 0) {
      halo(moon, 164, Color.fromRGBO(191, 221, 255, .46 * dark));
      c.drawCircle(
        moon,
        46,
        p..color = Color.fromRGBO(230, 243, 255, .93 * dark),
      );
      for (var i = 0; i < 18; i++) {
        c.drawCircle(
          moon + Offset.fromDirection(i * 2.4, math.sqrt(i) * 9),
          2 + i % 5.0,
          p..color = Color.fromRGBO(123, 151, 194, .13 * dark),
        );
      }
    }
    for (final window in const [
      Offset(165, 765),
      Offset(165, 1027),
      Offset(787, 900),
      Offset(955, 1050),
      Offset(481, 955),
      Offset(627, 1046),
    ]) {
      final glow = .55 + .45 * math.sin(t * .84 + window.dx);
      halo(
        window,
        window.dy < 1000 ? 48 : 66,
        Color.fromRGBO(255, 155, 42, (.19 + .4 * dark) * glow),
      );
    }
    for (final chimney in const [
      Offset(714, 742),
      Offset(940, 660),
      Offset(135, 542),
    ]) {
      for (var i = 0; i < 9; i++) {
        final u = (t * .13 + i / 9 + chimney.dx * .13) % 1;
        final wind = u * (37 + 14 * math.sin(7 * u - t * 1.1));
        halo(
          chimney + Offset(wind, -u * 153),
          9 + 33 * u,
          Color.fromRGBO(202, 212, 219, .23 * (1 - u)),
        );
      }
    }
    for (var i = 0; i < 5; i++) {
      c.save();
      c.translate((t * (10 + i * 2) + i * 370) % 1800 - 400, 670 + i * 107);
      c.scale(1, .16);
      halo(Offset.zero, 390, Color.fromRGBO(204, 223, 231, .12 + .07 * dark));
      c.restore();
    }
    for (var i = 0; i < 23; i++) {
      final a = t * math.pi / 36;
      final loc = Offset(
        (i * 187) % 970 + 28 + 31 * math.sin(a * 5 + i),
        740 + (i * 131) % 615 + 30 * math.cos(a * 7 + i),
      );
      final glow = (.5 + .5 * math.sin(a * 20 + i * 3)) * (.36 + .64 * dark);
      halo(loc, 13, Color.fromRGBO(255, 198, 60, glow * .66));
      c.drawCircle(loc, 2.2, p..color = Color.fromRGBO(255, 246, 156, glow));
    }
  }
}
