import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'dart:math' as math;
import '../services/immersion_preferences.dart';
import 'package:flutter/material.dart';
import '../cards/classic_role.dart';
import '../content/content_image.dart';
import '../content/pack_store.dart';
import '../cards/card_gallery.dart';
import 'elimination_damage.dart';
import 'sentence_separation.dart';
import 'electricity.dart';
import 'blood_splatter.dart';
import 'mayor_shatter.dart';
import 'sulfuron_scene.dart';
import 'wolf_devour_video.dart';

const sentenceIllustrations = [
  'assets/village/intense/sentences/guillotine.jpg',
  'assets/village/intense/sentences/pilori.jpg',
  'assets/village/intense/sentences/bannissement.jpg',
  'assets/village/intense/sentences/cachot.jpg',
  'assets/village/intense/sentences/echafaud.jpg',
  'assets/village/intense/sentences/exil.jpg',
  'assets/village/intense/sentences/jugement.jpg',
  'assets/village/intense/sentences/gibet.jpg',
];

class SentenceWheel extends StatefulWidget {
  const SentenceWheel({
    super.key,
    required this.game,
    required this.isHost,
    required this.onSpin,
    required this.name,
    this.onContinue,
    this.intense = false,
    this.horror = false,
    this.transitionPending = false,
  });
  final Map<String, dynamic> game;
  final bool isHost;
  final VoidCallback onSpin;
  final String Function(dynamic) name;
  final VoidCallback? onContinue;
  final bool intense;
  final bool horror;
  final bool transitionPending;
  @override
  State<SentenceWheel> createState() => _SentenceWheelState();
}

class _SentenceWheelState extends State<SentenceWheel>
    with SingleTickerProviderStateMixin {
  late final _animation = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 4500),
  );
  String? _id;
  void _sync() {
    final sentence = widget.game['sentence'] as Map?;
    if (sentence == null) {
      _id = null;
      _animation.value = 0;
      return;
    }
    if (_id == sentence['id']) return;
    _id = sentence['id'] as String;
    final remaining = (sentence['remaining_ms'] as int).clamp(0, 4500);
    _animation.value = 1 - remaining / 4500;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      if (MediaQuery.disableAnimationsOf(context)) {
        _animation.value = 1;
      } else {
        _animation.forward();
      }
    });
  }

  @override
  void initState() {
    super.initState();
    _sync();
  }

  @override
  void didUpdateWidget(covariant SentenceWheel oldWidget) {
    super.didUpdateWidget(oldWidget);
    _sync();
  }

  @override
  void dispose() {
    _animation.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final result = widget.game['vote_result'] as Map?;
    if (result?['eliminated'] == null) return const SizedBox.shrink();
    final sentence = widget.game['sentence'] as Map?;
    final labels = (widget.game['sentence_options'] as List? ?? const [])
        .cast<String>();
    final index = sentence?['index'] as int? ?? 0;
    final targetAngle =
        math.pi * 10 + (math.pi * 2 - (index + .5) * math.pi / 4);
    return Card(
      color: const Color(0xFF292115),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Text(
              trf("La sentence de {0}", [widget.name(result!['eliminated'])]),
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 8),
            const LocalText(
              'Une mise en scène : le résultat du vote reste inchangé.',
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 12),
            ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 360),
              child: AspectRatio(
                aspectRatio: 1,
                child: AnimatedBuilder(
                  animation: _animation,
                  builder: (context, child) => Stack(
                    children: [
                      if (widget.intense)
                        Positioned.fill(
                          child: Image.asset(
                            'assets/village/intense/wheel.png',
                          ),
                        ),
                      Positioned.fill(
                        child: Transform.rotate(
                          angle: sentence == null
                              ? 0
                              : targetAngle *
                                    Curves.easeOutCubic.transform(
                                      _animation.value,
                                    ),
                          child: Stack(
                            fit: StackFit.expand,
                            children: [
                              if (widget.horror)
                                ContentImage(
                                  'assets/village/horror/wheel.png',
                                  fit: BoxFit.contain,
                                  fallbackAsset: 'assets/village/wheel.png',
                                ),
                              if (!widget.intense && !widget.horror)
                                Image.asset(
                                  'assets/village/wheel.png',
                                  fit: BoxFit.contain,
                                ),
                              if (widget.intense)
                                Padding(
                                  padding: const EdgeInsets.all(36),
                                  child: CustomPaint(
                                    painter: _IntenseWheelDisk(),
                                  ),
                                ),
                              CustomPaint(painter: _WheelLabels(labels)),
                            ],
                          ),
                        ),
                      ),
                      Align(
                        alignment: Alignment.topCenter,
                        child: FractionallySizedBox(
                          widthFactor: .09,
                          child: Image.asset(
                            'assets/village/pointer.png',
                            fit: BoxFit.contain,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            if (widget.isHost && sentence == null)
              FilledButton.icon(
                onPressed: widget.transitionPending ? null : widget.onSpin,
                icon: const Icon(Icons.casino_outlined),
                label: Text(
                  widget.transitionPending
                      ? tr('Changement de phase en cours…')
                      : tr('Lancer la roue des sentences'),
                ),
              ),
            if (!widget.isHost && sentence == null)
              const LocalText('Le MDJ peut lancer la roue.'),
            if (sentence != null)
              AnimatedBuilder(
                animation: _animation,
                builder: (context, child) => Padding(
                  padding: const EdgeInsets.all(12),
                  child: Semantics(
                    liveRegion: true,
                    child: Text(
                      _animation.isCompleted
                          ? trf("Sentence : {0}", [tr(sentence['label'] as String)])
                          : tr('Le sort du village tourne…'),
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                  ),
                ),
              ),
            if (sentence != null && widget.isHost) ...[
              const SizedBox(height: 12),
              FilledButton.icon(
                onPressed: (sentence['remaining_ms'] as int? ?? 0) == 0
                    ? widget.onContinue
                    : null,
                icon: const Icon(Icons.arrow_forward),
                label: Text(
                  (sentence['remaining_ms'] as int? ?? 0) > 0
                      ? tr('La roue termine son annonce…')
                      : widget.game['phase'] == 'hunter'
                      ? tr('Reprendre le dernier tir du Chasseur')
                      : widget.game['phase'] == 'scapegoat'
                      ? tr('Reprendre le choix des électeurs')
                      : widget.game['phase'] == 'ended'
                      ? tr('Voir le résultat de la partie')
                      : tr('Commencer la nuit suivante'),
                ),
              ),
            ],
            if ((widget.intense || widget.horror) &&
                sentence != null &&
                (sentence['remaining_ms'] as int? ?? 0) == 0 &&
                index >= 0 &&
                index < 8)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 12),
                child: Column(
                  children: [
                    Text(
                      trf("La sentence de {0} : {1}", [widget.name(result['eliminated']), tr(sentence['label'] as String)]),
                    ),
                    const SizedBox(height: 10),
                    SizedBox(
                      height: 280,
                      child: Semantics(
                        label:
                            trf("Illustration de la sentence {0}", [tr(sentence['label'] as String)]),
                        image: true,
                        child: ContentImage(
                          widget.horror
                              ? 'assets/village/horror/sentences/${['guillotine', 'pilori', 'bannissement', 'cachot', 'echafaud', 'exil', 'jugement', 'gibet'][index]}.jpg'
                              : sentenceIllustrations[index],
                          fit: BoxFit.contain,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            if (sentence != null && !widget.isHost)
              const LocalText('Le MDJ poursuit la partie après cette annonce.'),
          ],
        ),
      ),
    );
  }
}

class _IntenseWheelDisk extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = math.min(size.width, size.height) / 2;
    final rect = Rect.fromCircle(center: center, radius: radius);
    for (var i = 0; i < 8; i++) {
      canvas.drawArc(
        rect,
        -math.pi / 2 + i * math.pi / 4,
        math.pi / 4,
        true,
        Paint()
          ..color = i.isEven
              ? const Color(0xFFD3BD91)
              : const Color(0xFF9FAEBA),
      );
      final angle = -math.pi / 2 + i * math.pi / 4;
      canvas.drawLine(
        center,
        center + Offset(math.cos(angle), math.sin(angle)) * radius,
        Paint()
          ..color = const Color(0xFF725628)
          ..strokeWidth = 2,
      );
    }
    canvas.drawCircle(
      center,
      radius,
      Paint()
        ..color = const Color(0xFFC9A759)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 5,
    );
    canvas.drawCircle(
      center,
      radius * .17,
      Paint()..color = const Color(0xFF344754),
    );
    canvas.drawCircle(
      center,
      radius * .17,
      Paint()
        ..color = const Color(0xFFC9A759)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3,
    );
  }

  @override
  bool shouldRepaint(covariant _IntenseWheelDisk oldDelegate) => false;
}

class _WheelLabels extends CustomPainter {
  _WheelLabels(this.labels);
  final List<String> labels;
  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    for (var i = 0; i < labels.length && i < 8; i++) {
      final angle = (i + .5) * math.pi / 4;
      final position =
          center +
          Offset(math.sin(angle), -math.cos(angle)) * (size.width * .32);
      final text = TextPainter(
        text: TextSpan(
          text: labels[i],
          style: TextStyle(
            color: const Color(0xFF20150B),
            fontSize: size.width * .033,
            fontWeight: FontWeight.bold,
            shadows: const [Shadow(color: Color(0xFFEBDDAD), blurRadius: 3)],
          ),
        ),
        textAlign: TextAlign.center,
        textDirection: TextDirection.ltr,
      )..layout(maxWidth: size.width * .23);
      canvas.save();
      canvas.translate(position.dx, position.dy);
      canvas.rotate(angle);
      text.paint(canvas, Offset(-text.width / 2, -text.height / 2));
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(covariant _WheelLabels oldDelegate) =>
      oldDelegate.labels != labels;
}

Future<void> showElimination(
  BuildContext context, {
  required String name,
  String? role,
  required String cause,
  String? devourPredator,
  String? effect,
  CardAmbience ambience = CardAmbience.classic,
  bool feminine = false,
  bool cursed = false,
  String? lastWords,
  VoidCallback? onRevealed,
  VoidCallback? onDismissed,
  bool hasNext = false,
  bool autoAdvance = false,
  bool wasMayor = false,
  CardAmbience? mayorAmbience,
}) async {
  final videoAsset = wolfDevourVideoFor(
    cause: cause,
    ambience: ambience,
    role: role,
    devourPredator: devourPredator,
  );
  String? videoPath;
  if (videoAsset != null && !MediaQuery.disableAnimationsOf(context)) {
    final store = PackStore.instance;
    try {
      await store.initialize();
      videoPath = store.pathFor(videoAsset);
    } catch (_) {
      // The regular card reveal is available offline.
    }
  }
  if (!context.mounted) return;
  return showGeneralDialog<void>(
    context: context,
    barrierDismissible: false,
    barrierLabel: tr('Annonce d’élimination'),
    barrierColor: const Color(0xF0080B10),
    pageBuilder: (_, _, _) => _DeathCard(
      name: name,
      role: role,
      cause: cause,
      effect: effect,
      ambience: ambience,
      feminine: feminine,
      cursed: cursed,
      lastWords: lastWords,
      onRevealed: onRevealed,
      onDismissed: onDismissed,
      hasNext: hasNext,
      autoAdvance: autoAdvance,
      wasMayor: wasMayor,
      mayorAmbience: mayorAmbience,
      videoPath: videoPath,
      whiteWolfFinishing: videoAsset == whiteWolfDevourVideoAsset,
    ),
  );
}

class _DeathCard extends StatefulWidget {
  const _DeathCard({
    required this.name,
    this.role,
    required this.cause,
    this.effect,
    required this.ambience,
    required this.feminine,
    required this.cursed,
    this.lastWords,
    this.onRevealed,
    this.onDismissed,
    this.hasNext = false,
    this.autoAdvance = false,
    this.wasMayor = false,
    this.mayorAmbience,
    this.videoPath,
    required this.whiteWolfFinishing,
  });
  final String? lastWords;
  final VoidCallback? onRevealed, onDismissed;
  final bool hasNext;
  final bool autoAdvance;
  final bool wasMayor;
  final CardAmbience? mayorAmbience;
  final bool feminine;
  final bool cursed;
  final CardAmbience ambience;
  final String name;
  final String? role;
  final String cause;
  final String? effect;
  final String? videoPath;
  final bool whiteWolfFinishing;
  @override
  State<_DeathCard> createState() => _DeathCardState();
}

class _DeathCardState extends State<_DeathCard>
    with SingleTickerProviderStateMixin, WidgetsBindingObserver {
  Widget _bloodScreen() => Positioned.fill(
    child: IgnorePointer(
      child: AnimatedBuilder(
        animation: _animation,
        builder: (context, _) => CustomPaint(
          painter: BloodSplatterPainter(
            ((_deathProgress - .55) / .45).clamp(0.0, 1.0),
            seed: widget.name.codeUnits.fold(0, (a, b) => a + b),
            reduced: MediaQuery.disableAnimationsOf(context),
          ),
        ),
      ),
    ),
  );
  bool _wolfVideoFailed = false;
  bool _reducedAnimations = false;
  bool get _usesWolfDevourVideo =>
      widget.videoPath != null && !_wolfVideoFailed && !_reducedAnimations;
  int get _baseMilliseconds => _usesWolfDevourVideo
      ? wolfDevourVideoDurationMilliseconds
      : widget.effect == 'sulfuron_fire'
      ? 4300
      : widget.cause == 'poison'
      ? 4000
      : widget.cause == 'hunter'
      ? 4400
      : widget.cause == 'vote'
      ? 2600
      : widget.cursed
      ? 2800
      : 1800;
  int get _mayorIntroMilliseconds =>
      widget.wasMayor && !_usesWolfDevourVideo ? 1600 : 0;
  double get _deathProgress =>
      ((_animation.value * (_baseMilliseconds + _mayorIntroMilliseconds) -
                  _mayorIntroMilliseconds) /
              _baseMilliseconds)
          .clamp(0.0, 1.0);
  Widget _mayorLayer(Widget child) =>
      !widget.wasMayor || _usesWolfDevourVideo || _concealed
      ? child
      : MayorShatter(
          progress: (_animation.value * (_baseMilliseconds + 1600) / 1600)
              .clamp(0.0, 1.0),
          mayorCard: RoleCardFront(
            role: configuredRole(
              'mayor',
              edition: (widget.mayorAmbience ?? widget.ambience).asset,
            ),
            ambience: widget.mayorAmbience ?? widget.ambience,
          ),
          child: child,
        );
  Widget _sentenceCard(Widget child) {
    final progress = ((_deathProgress - .55) / .45).clamp(0.0, 1.0);
    if (widget.effect == 'sulfuron_fire') {
      return widget.ambience == CardAmbience.horror
          ? BurningCard(progress: progress, child: child)
          : BottomUpGifBurningCard(progress: progress, child: child);
    }
    final sentenced = widget.cause != 'vote'
        ? child
        : SentenceSeparation(
            progress: progress,
            edition: widget.ambience.asset,
            seed: widget.name.codeUnits.fold<int>(0, (n, c) => n + c),
            child: child,
          );
    return sentenced;
  }

  late final _animation = AnimationController(
    vsync: this,
    duration: Duration(
      milliseconds: _baseMilliseconds + _mayorIntroMilliseconds,
    ),
  );
  bool _concealed = false;
  bool _spoken = false, _leaving = false;
  double _dragDistance = 0;

  void _advanceAfterAnimation() {
    if (mounted &&
        widget.autoAdvance &&
        !_concealed &&
        !_reducedAnimations &&
        ModalRoute.of(context)?.isCurrent == true) {
      unawaited(_dismiss());
    }
  }

  void _revealSpeech() {
    final revealThreshold = _usesWolfDevourVideo ? .16 : .55;
    if (_deathProgress >= revealThreshold &&
        !_spoken &&
        !_concealed &&
        !_leaving) {
      _spoken = true;
      ImmersionPreferences.instance.touch(strong: true);
      widget.onRevealed?.call();
    }
  }

  void _startDeathAnimation() {
    if (!mounted ||
        _concealed ||
        _animation.isAnimating ||
        _animation.isCompleted) {
      return;
    }
    if (_reducedAnimations) {
      _animation.value = 1;
    } else {
      _animation.forward();
    }
  }

  void _handleWolfVideoStarted() => _startDeathAnimation();

  void _handleWolfVideoFailed() {
    if (!mounted || _wolfVideoFailed) return;
    _animation.stop();
    setState(() => _wolfVideoFailed = true);
    _animation.duration = Duration(
      milliseconds: _baseMilliseconds + _mayorIntroMilliseconds,
    );
    _startDeathAnimation();
  }

  Future<void> _dismiss() async {
    if (_leaving) return;
    setState(() => _leaving = true);
    widget.onDismissed?.call();
    if (!MediaQuery.disableAnimationsOf(context)) {
      await Future<void>.delayed(const Duration(milliseconds: 260));
    }
    if (mounted) Navigator.pop(context);
  }

  @override
  void initState() {
    super.initState();
    final lifecycle = WidgetsBinding.instance.lifecycleState;
    _concealed = lifecycle != null && lifecycle != AppLifecycleState.resumed;
    WidgetsBinding.instance.addObserver(this);
    _animation.addListener(_revealSpeech);
    if (widget.autoAdvance) {
      _animation.addStatusListener((status) {
        if (status == AnimationStatus.completed && !_usesWolfDevourVideo) {
          _advanceAfterAnimation();
        }
      });
    }
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      if (!_usesWolfDevourVideo) _startDeathAnimation();
    });
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _reducedAnimations = MediaQuery.disableAnimationsOf(context);
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (!mounted) return;
    if (state != AppLifecycleState.resumed && !_concealed) {
      _animation.stop();
      setState(() => _concealed = true);
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _animation.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => PopScope(
    canPop: false,
    child: AnimatedSlide(
      offset: _leaving ? const Offset(0, 1) : Offset.zero,
      duration: MediaQuery.disableAnimationsOf(context)
          ? Duration.zero
          : const Duration(milliseconds: 260),
      child: Scaffold(
        backgroundColor: Colors.transparent,
        body: Stack(
          fit: StackFit.expand,
          children: [
            SafeArea(
              child: GestureDetector(
                behavior: HitTestBehavior.opaque,
                onVerticalDragStart: (_) => _dragDistance = 0,
                onVerticalDragUpdate: (details) =>
                    _dragDistance += details.primaryDelta ?? 0,
                onVerticalDragEnd: (details) {
                  if (_dragDistance > 56 ||
                      (details.primaryVelocity ?? 0) > 180) {
                    _dismiss();
                  }
                },
                child: Padding(
                  padding: const EdgeInsets.all(20),
                  child: Column(
                    children: [
                      Text(
                        widget.name,
                        style: Theme.of(context).textTheme.headlineSmall,
                      ),
                      Text(
                        widget.cursed
                            ? tr('Les pouvoirs du camp Village sont désactivés.')
                            : widget.cause == 'sulfuron_fire'
                            ? tr('Sulfuron consume cette carte et gagne une vie.')
                            : widget.cause == 'poison'
                            ? tr('Éliminé par une potion')
                            : widget.cause == 'love'
                            ? tr('Le chagrin a emporté son destin')
                            : widget.cause == 'white_wolf'
                            ? tr('Éliminé pendant la nuit')
                            : widget.cause == 'night'
                            ? tr('Éliminé pendant la nuit')
                            : widget.cause == 'hunter'
                            ? tr('Dernier tir du Chasseur')
                            : widget.cause == 'sacrifice'
                            ? tr('Le Gardien a offert sa vie')
                            : tr('Éliminé par le vote'),
                      ),
                      const SizedBox(height: 16),
                      Expanded(
                        child: Center(
                          child: AspectRatio(
                            aspectRatio: _usesWolfDevourVideo ? 9 / 16 : .7,
                            child: _usesWolfDevourVideo
                                ? WolfDevourVideo(
                                    role: configuredRole(
                                      widget.role!,
                                      feminine: widget.feminine,
                                      edition: widget.ambience.asset,
                                    ),
                                    videoPath: widget.videoPath!,
                                    whiteWolfFinishing:
                                        widget.whiteWolfFinishing,
                                    concealed: _concealed,
                                    onPlaybackStarted: _handleWolfVideoStarted,
                                    onPlaybackFailed: _handleWolfVideoFailed,
                                    onPlaybackCompleted: _advanceAfterAnimation,
                                  )
                                : AnimatedBuilder(
                                    animation: _animation,
                                    builder: (context, child) {
                                      final flip = ((_deathProgress - .1) / .45)
                                          .clamp(0.0, 1.0);
                                      final front =
                                          (widget.wasMayor || flip > .5) &&
                                          !_concealed &&
                                          widget.role != null;
                                      return _mayorLayer(
                                        Transform(
                                          alignment: Alignment.center,
                                          transform: Matrix4.identity()
                                            ..setEntry(3, 2, .001)
                                            ..rotateY(
                                              widget.wasMayor
                                                  ? 0
                                                  : (flip > .5
                                                            ? flip - 1
                                                            : flip) *
                                                        math.pi,
                                            ),
                                          child: EliminationDamage(
                                            cause: widget.cause,
                                            progress:
                                                ((_deathProgress - .55) / .45)
                                                    .clamp(0.0, 1.0),
                                            child: _sentenceCard(
                                              Stack(
                                                fit: StackFit.expand,
                                                children: [
                                                  if (front)
                                                    RoleCardFront(
                                                      role: configuredRole(
                                                        widget.role!,
                                                        feminine:
                                                            widget.feminine,
                                                        edition: widget
                                                            .ambience
                                                            .asset,
                                                      ),
                                                      ambience: widget.ambience,
                                                    )
                                                  else
                                                    ContentImage(
                                                      widget.ambience ==
                                                              CardAmbience
                                                                  .horror
                                                          ? 'assets/village/horror/card_back.png'
                                                          : widget.ambience ==
                                                                CardAmbience
                                                                    .intense
                                                          ? (widget.cause ==
                                                                    'night'
                                                                ? 'assets/village/intense/card_clawed.png'
                                                                : 'assets/village/intense/card_back.png')
                                                          : 'assets/village/card_back.png',
                                                      fit: BoxFit.contain,
                                                    ),
                                                  if (![
                                                    'curse',
                                                    'hunter',
                                                    'poison',
                                                    'vote',
                                                    'sulfuron_fire',
                                                  ].contains(widget.cause))
                                                    ClipRect(
                                                      clipper: _ScratchClipper(
                                                        ((_deathProgress -
                                                                    .55) /
                                                                .35)
                                                            .clamp(0.0, 1.0),
                                                      ),
                                                      child: Image.asset(
                                                        'assets/village/claws.png',
                                                        fit: BoxFit.fill,
                                                      ),
                                                    ),
                                                  if (widget.cursed)
                                                    Positioned.fill(
                                                      child: IgnorePointer(
                                                        child: CustomPaint(
                                                          painter: ElderLightning(
                                                            _deathProgress,
                                                            reduced:
                                                                MediaQuery.disableAnimationsOf(
                                                                  context,
                                                                ),
                                                          ),
                                                        ),
                                                      ),
                                                    ),
                                                ],
                                              ),
                                            ),
                                          ),
                                        ),
                                      );
                                    },
                                  ),
                          ),
                        ),
                      ),
                      const SizedBox(height: 12),
                      AnimatedBuilder(
                        animation: _animation,
                        builder: (context, child) => Text(
                          _concealed
                              ? tr('Carte masquée')
                              : widget.cursed && widget.role == null
                              ? tr('L’identité reste cachée, mais la malédiction frappe le Village.')
                              : widget.role == null
                              ? tr('Son rôle reste secret selon les règles du salon.')
                              : _deathProgress <
                                    (_usesWolfDevourVideo ? .16 : .55)
                              ? tr('La carte se révèle…')
                              : trf("Rôle : {0}", [configuredRole(widget.role!).name]),
                          textAlign: TextAlign.center,
                        ),
                      ),
                      const SizedBox(height: 12),
                      if (_concealed)
                        FilledButton.tonal(
                          onPressed: () {
                            setState(() => _concealed = false);
                            if (!_usesWolfDevourVideo) _startDeathAnimation();
                          },
                          child: const LocalText('Afficher la carte'),
                        ),
                      if (widget.lastWords != null)
                        AnimatedBuilder(
                          animation: _animation,
                          builder: (_, _) =>
                              !_concealed &&
                                  _deathProgress >=
                                      (_usesWolfDevourVideo ? .16 : .55)
                              ? ConstrainedBox(
                                  constraints: const BoxConstraints(
                                    maxHeight: 80,
                                  ),
                                  child: SingleChildScrollView(
                                    child: Padding(
                                      padding: const EdgeInsets.symmetric(
                                        vertical: 8,
                                      ),
                                      child: Text(
                                        '« ${tr(widget.lastWords!)} »',
                                        textAlign: TextAlign.center,
                                        style: const TextStyle(
                                          fontStyle: FontStyle.italic,
                                        ),
                                      ),
                                    ),
                                  ),
                                )
                              : const SizedBox.shrink(),
                        ),
                      const LocalText(
                        'Glisser vers le bas pour continuer',
                        style: TextStyle(fontSize: 12),
                      ),
                      FilledButton(
                        onPressed: _leaving ? null : _dismiss,
                        child: Text(
                          widget.hasNext
                              ? tr('Carte suivante')
                              : tr('Retourner au village'),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            if (widget.ambience == CardAmbience.horror &&
                widget.cause == 'vote' &&
                widget.effect != 'sulfuron_fire')
              _bloodScreen(),
          ],
        ),
      ),
    ),
  );
}

class _ScratchClipper extends CustomClipper<Rect> {
  _ScratchClipper(this.progress);
  final double progress;
  @override
  Rect getClip(Size size) =>
      Rect.fromLTWH(0, 0, size.width * progress, size.height);
  @override
  bool shouldReclip(covariant _ScratchClipper oldClipper) =>
      oldClipper.progress != progress;
}
