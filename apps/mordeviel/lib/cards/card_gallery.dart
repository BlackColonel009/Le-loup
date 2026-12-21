import 'package:mordeviel/content/game_language.dart';
import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'classic_role.dart';
import 'card_captions.dart';
import '../village/spirit_world.dart';
import '../design/living_village.dart';
import '../content/content_image.dart';
import 'package:flutter/physics.dart';
import 'card_motion.dart';
import '../services/immersion_preferences.dart';
import '../audio/card_foley.dart';
import 'package:local_host/card_variants.dart' show cardVariant;
import '../profile/avatar_gallery.dart';
import '../content/require_packs.dart';

enum CardAmbience {
  classic('Classique', 'classic'),
  intense('Intense', 'intense'),
  horror('Horreur', 'horror');

  const CardAmbience(this.label, this.asset);
  final String label;
  final String asset;
}

/// Décor adaptatif : chaque orientation possède son propre fichier source.
class TavernBackground extends StatelessWidget {
  const TavernBackground({
    super.key,
    required this.child,
    this.dim = .71,
    this.animate = false,
    this.clock,
  });
  final Widget child;
  final double dim;
  final bool animate;
  final DateTime Function()? clock;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, size) {
      final landscape = size.maxWidth > size.maxHeight;
      return Stack(
        fit: StackFit.expand,
        children: [
          if (animate)
            Positioned.fill(
              child: ListenableBuilder(
                listenable: ImmersionPreferences.instance,
                builder: (context, _) => LivingVillage(
                  clock: clock,
                  reduced: ImmersionPreferences.instance.reduced(context),
                ),
              ),
            )
          else
            Image.asset(
              'assets/backgrounds/${landscape ? 'landscape' : 'portrait'}.jpg',
              fit: BoxFit.cover,
              alignment: Alignment.topCenter,
            ),
          ColoredBox(color: const Color(0xFF101015).withValues(alpha: dim)),
          child,
        ],
      );
    },
  );
}

class CardGalleryScreen extends StatefulWidget {
  const CardGalleryScreen({super.key});
  @override
  State<CardGalleryScreen> createState() => _CardGalleryScreenState();
}

class _CardGalleryScreenState extends State<CardGalleryScreen> {
  CardAmbience _ambience = CardAmbience.classic;
  bool _feminine = false;

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const LocalText('Les cartes du village')),
    body: TavernBackground(
      child: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 960),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Card(
                    child: ListTile(
                      leading: const SpiritSeal('seer', size: 40),
                      title: Text(
                        GameLanguage.instance.english
                            ? 'Mordeviel icons'
                            : 'Icônes Mordeviel',
                      ),
                      trailing: const Icon(Icons.chevron_right),
                      onTap: () => Navigator.push(
                        context,
                        MaterialPageRoute<void>(
                          builder: (_) => const SealLegend(),
                        ),
                      ),
                    ),
                  ),
                  Card(
                    child: ListTile(
                      leading: const Icon(Icons.face_retouching_natural),
                      title: const LocalText(
                        'Découvrir les avatars des joueurs',
                      ),
                      subtitle: const LocalText(
                        '4 portraits Classiques disponibles · cadeaux de défis',
                      ),
                      trailing: const Icon(Icons.chevron_right),
                      onTap: () => Navigator.push(
                        context,
                        MaterialPageRoute<void>(
                          builder: (_) => const AvatarGalleryScreen(),
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),
                  LocalText(
                    'Les cartes du village',
                    style: Theme.of(context).textTheme.headlineMedium,
                  ),
                  const SizedBox(height: 12),
                  Text(
                    trf(
                          "Explore les {0} rôles et la fonction de Maire. Retourne une carte pour lire ses règles, ",
                          [classicRoles.length],
                        ) +
                        tr('puis masque-la en la faisant glisser vers le bas.'),
                  ),
                  const SizedBox(height: 8),
                  const LocalText(
                    'Les 18 rôles et le titre public de Maire possèdent leurs fiches. Consulte les pouvoirs et les conditions de victoire au verso.',
                  ),
                  const SizedBox(height: 20),
                  const LocalText(
                    'Chaque rôle possède une variante Intense et une variante Horreur. En partie mixte, le pouvoir suit chaque carte et son édition. Consulte le dos des cartes et le Codex avant la partie.',
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final ambience in CardAmbience.values)
                        ChoiceChip(
                          label: LocalText(ambience.label),
                          selected: _ambience == ambience,
                          onSelected: (_) async {
                            final packs = switch (ambience) {
                              CardAmbience.intense => ['intense-cards'],
                              CardAmbience.horror => ['horror-cards'],
                              _ => <String>[],
                            };
                            if (!await ensurePacksAvailable(
                                  context,
                                  packs,
                                  reason: tr(
                                    'Installe les cartes de cette collection pour les découvrir.',
                                  ),
                                ) ||
                                !mounted) {
                              return;
                            }
                            setState(() => _ambience = ambience);
                          },
                        ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  SwitchListTile(
                    contentPadding: EdgeInsets.zero,
                    title: const LocalText('Voir la Villageoise'),
                    subtitle: const LocalText(
                      'Même rôle et mêmes pouvoirs que le Villageois.',
                    ),
                    value: _feminine,
                    onChanged: (value) => setState(() => _feminine = value),
                  ),
                  LayoutBuilder(
                    builder: (context, constraints) {
                      final columns = constraints.maxWidth >= 800
                          ? 4
                          : constraints.maxWidth >= 520
                          ? 3
                          : 2;
                      return GridView.builder(
                        shrinkWrap: true,
                        physics: const NeverScrollableScrollPhysics(),
                        itemCount: collectionCards.length,
                        gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                          crossAxisCount: columns,
                          crossAxisSpacing: 16,
                          mainAxisSpacing: 16,
                          childAspectRatio: 0.63,
                        ),
                        itemBuilder: (context, index) {
                          final role = configuredRole(
                            collectionCards[index].id,
                            feminine: _feminine,
                            edition: _ambience.asset,
                          );
                          return Semantics(
                            button: true,
                            label: trf("Consulter {0}", [role.name]),
                            child: InkWell(
                              onTap: () => showRoleCard(
                                context,
                                role,
                                ambience: _ambience,
                              ),
                              borderRadius: BorderRadius.circular(14),
                              child: Column(
                                children: [
                                  Expanded(
                                    child: ClipRRect(
                                      borderRadius: BorderRadius.circular(12),
                                      child: RoleCardFront(
                                        role: role,
                                        ambience: _ambience,
                                      ),
                                    ),
                                  ),
                                  const SizedBox(height: 8),
                                  Text(
                                    role.name,
                                    textAlign: TextAlign.center,
                                    style: Theme.of(
                                      context,
                                    ).textTheme.titleSmall,
                                  ),
                                  if (!role.implemented)
                                    const LocalText(
                                      'Pouvoir à intégrer',
                                      style: TextStyle(fontSize: 11),
                                      textAlign: TextAlign.center,
                                    ),
                                ],
                              ),
                            ),
                          );
                        },
                      );
                    },
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    ),
  );
}

Future<void> showRoleCard(
  BuildContext context,
  ClassicRole role, {
  CardAmbience ambience = CardAmbience.classic,
  bool covered = false,
}) => showGeneralDialog<void>(
  context: context,
  barrierDismissible: false,
  barrierLabel: tr('Carte de rôle'),
  barrierColor: const Color(0xEE080B10),
  transitionDuration: MediaQuery.disableAnimationsOf(context)
      ? Duration.zero
      : const Duration(milliseconds: 200),
  pageBuilder: (context, animation, secondaryAnimation) =>
      RoleCardViewer(role: role, ambience: ambience, covered: covered),
);

class RoleCardViewer extends StatefulWidget {
  const RoleCardViewer({
    super.key,
    required this.role,
    required this.ambience,
    this.covered = false,
  });
  final ClassicRole role;
  final CardAmbience ambience;
  final bool covered;
  @override
  State<RoleCardViewer> createState() => _RoleCardViewerState();
}

class _RoleCardViewerState extends State<RoleCardViewer>
    with TickerProviderStateMixin, WidgetsBindingObserver {
  late final _flip = AnimationController.unbounded(vsync: this);
  late final _hide = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 400),
  );
  bool _closing = false;
  bool _concealed = false;
  bool _peeking = false;
  bool _dragging = false;
  int _turnGeneration = 0;
  late bool _covered;

  @override
  void initState() {
    super.initState();
    _covered = widget.covered;
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state != AppLifecycleState.resumed && mounted && !_concealed) {
      _turnGeneration++;
      _flip.stop();
      setState(() {
        _concealed = true;
        _peeking = false;
        _dragging = false;
      });
      // Cache immédiatement la carte quand l'application perd le premier plan.
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _flip.dispose();
    _hide.dispose();
    super.dispose();
  }

  Future<void> _dismiss() async {
    if (_closing) return;
    _turnGeneration++;
    _flip.stop();
    setState(() {
      _closing = true;
      _peeking = false;
    });
    CardFoley.play();
    if (!ImmersionPreferences.instance.reduced(context)) {
      await _hide.forward();
    }
    if (mounted) Navigator.of(context).pop();
  }

  Future<void> _turn() async {
    if (_closing || _concealed || _dragging || _flip.isAnimating) return;
    _peek(false);
    ImmersionPreferences.instance.touch();
    CardFoley.play();
    await _settleTurn(_flip.value.roundToDouble() + 1, 0);
  }

  void _startTurn() {
    if (_closing || _concealed) return;
    _turnGeneration++;
    _flip.stop();
    _peek(false);
    setState(() => _dragging = true);
    ImmersionPreferences.instance.touch();
    CardFoley.play();
  }

  void _dragTurn(double delta) {
    if (!_dragging || _closing || _concealed) return;
    final next = _flip.value + delta;
    _flip.value = _covered ? next.clamp(-1.0, 1.0) : next;
  }

  void _releaseTurn(double velocity) {
    if (!_dragging || _closing || _concealed) return;
    var target = cardTurnTarget(_flip.value, velocity);
    if (_covered) target = target.clamp(-1.0, 1.0);
    _settleTurn(target, velocity);
  }

  void _cancelTurn() {
    if (!_dragging || _closing || _concealed) return;
    _settleTurn(_covered ? 0 : _flip.value.roundToDouble(), 0);
  }

  Future<void> _settleTurn(double target, double velocity) async {
    final generation = ++_turnGeneration;
    setState(() => _dragging = false);
    if (ImmersionPreferences.instance.reduced(context)) {
      _flip.value = target;
    } else {
      try {
        await _flip
            .animateWith(
              SpringSimulation(cardTurnSpring, _flip.value, target, velocity),
            )
            .orCancel;
      } on TickerCanceled {
        return;
      }
    }
    if (!mounted || generation != _turnGeneration || _concealed || _closing) {
      return;
    }
    if (_covered && target.round().isOdd) {
      setState(() {
        _covered = false;
        _flip.value = 0;
      });
    } else {
      // Equivalent physical pose, without accumulating huge angle values.
      _flip.value = (target.round() % 2).toDouble();
    }
  }

  void _peek(bool value) {
    if (!mounted ||
        value == _peeking ||
        value && (!_covered || _concealed || _closing)) {
      return;
    }
    setState(() => _peeking = value);
  }

  Widget _card() => LayoutBuilder(
    builder: (context, size) {
      final width = math.min(
        440.0,
        math.min(size.maxWidth, size.maxHeight * .7),
      );
      final front = Semantics(
        label: trf("Recto illustré de {0}. Retournez pour lire les règles.", [
          widget.role.name,
        ]),
        image: true,
        child: widget.ambience == CardAmbience.classic
            ? RoleCardFront(role: widget.role, ambience: widget.ambience)
            : CardFinish(
                horror: widget.ambience == CardAmbience.horror,
                child: RoleCardFront(
                  role: widget.role,
                  ambience: widget.ambience,
                ),
              ),
      );
      final rules = _CardBack(role: widget.role, ambience: widget.ambience);
      return Center(
        child: AnimatedBuilder(
          animation: Listenable.merge([_flip, _hide]),
          builder: (context, child) {
            final back = cardFaceIsBack(_flip.value);
            return Transform.translate(
              offset: Offset(
                0,
                Curves.easeInCubic.transform(_hide.value) *
                    (MediaQuery.sizeOf(context).height + 180),
              ),
              child: Opacity(
                opacity: 1 - _hide.value,
                child: CardMotion(
                  enabled: !_closing && !_concealed,
                  halfTurns: _flip.value,
                  onTurnStart: _startTurn,
                  onTurnUpdate: _dragTurn,
                  onTurnEnd: _releaseTurn,
                  onTurnCancel: _cancelTurn,
                  canPeek: _covered && !_concealed && !_closing,
                  onPeek: _peek,
                  onDismiss: _dismiss,
                  child: SizedBox(
                    width: width,
                    height: width / .7,
                    child: _concealed
                        ? const Card(
                            child: Center(
                              child: Icon(Icons.visibility_off, size: 64),
                            ),
                          )
                        : _covered && !back
                        ? Stack(
                            fit: StackFit.expand,
                            children: [
                              ContentImage(
                                widget.ambience == CardAmbience.horror
                                    ? 'assets/village/horror/card_back.png'
                                    : widget.ambience == CardAmbience.intense
                                    ? 'assets/village/intense/card_back.png'
                                    : 'assets/village/card_back.png',
                                fit: BoxFit.contain,
                                fallbackAsset: 'assets/village/card_back.png',
                              ),
                              if (_peeking)
                                ClipPath(
                                  key: const ValueKey('secret-card-peek'),
                                  clipper: PeekCornerClip(),
                                  child: ExcludeSemantics(
                                    child: RoleCardFront(
                                      role: widget.role,
                                      ambience: widget.ambience,
                                    ),
                                  ),
                                ),
                            ],
                          )
                        : back && !_covered
                        ? rules
                        : front,
                  ),
                ),
              ),
            );
          },
        ),
      );
    },
  );

  List<Widget> _buttons() => [
    if (_covered && !_concealed)
      const Padding(
        padding: EdgeInsets.only(bottom: 8),
        child: LocalText(
          'Maintiens un coin de la carte pour un coup d’œil. Relâche pour masquer.',
          textAlign: TextAlign.center,
          style: TextStyle(fontSize: 12),
        ),
      ),
    if (!_concealed)
      const Padding(
        padding: EdgeInsets.only(bottom: 8),
        child: LocalText(
          'Glisse sur les côtés pour retourner la carte. Un geste vif la fait tournoyer.',
          textAlign: TextAlign.center,
          style: TextStyle(fontSize: 12),
        ),
      ),
    if (!_concealed)
      AnimatedBuilder(
        animation: _flip,
        builder: (context, child) => FilledButton.icon(
          onPressed: _closing || _dragging || _flip.isAnimating ? null : _turn,
          icon: const Icon(Icons.flip),
          label: Text(
            _covered
                ? tr('Découvrir ma carte')
                : cardFaceIsBack(_flip.value)
                ? tr('Voir l’illustration')
                : tr('Retourner la carte'),
          ),
        ),
      ),
    TextButton.icon(
      onPressed: _closing ? null : _dismiss,
      icon: const Icon(Icons.keyboard_arrow_down),
      label: const LocalText('Cacher la carte'),
    ),
  ];

  @override
  Widget build(BuildContext context) => PopScope(
    canPop: _closing,
    onPopInvokedWithResult: (didPop, result) {
      if (!didPop) _dismiss();
    },
    child: Scaffold(
      backgroundColor: Colors.transparent,
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: LayoutBuilder(
            builder: (context, size) {
              final title = Text(
                _concealed
                    ? tr('Carte masquée')
                    : _covered
                    ? tr('Ma carte secrète')
                    : widget.role.name,
                style: Theme.of(context).textTheme.titleLarge,
              );
              if (size.maxWidth > size.maxHeight && size.maxWidth > 560) {
                return Row(
                  children: [
                    Expanded(child: _card()),
                    const SizedBox(width: 24),
                    SizedBox(
                      width: math.min(280, size.maxWidth * .4),
                      child: SingleChildScrollView(
                        primary: false,
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            title,
                            const SizedBox(height: 24),
                            ..._buttons(),
                          ],
                        ),
                      ),
                    ),
                  ],
                );
              }
              return Column(
                children: [
                  title,
                  const SizedBox(height: 12),
                  Expanded(child: _card()),
                  const SizedBox(height: 12),
                  ..._buttons(),
                ],
              );
            },
          ),
        ),
      ),
    ),
  );
}

String editionArt(ClassicRole role, bool horror) {
  final id = role.id == 'villager' && role.feminine
      ? 'villager_female'
      : role.id;
  if (horror) return 'assets/cards/horror/$id.png';
  if (id == 'villager_female') return 'assets/cards/intense/$id.png';
  final ext = const ['sisters', 'mayor', 'scapegoat'].contains(id)
      ? 'png'
      : 'jpg';
  return 'assets/cards/intense/${id}_intense.$ext';
}

class EditionIcon extends StatelessWidget {
  const EditionIcon({super.key, required this.horror});
  final bool horror;

  @override
  Widget build(BuildContext context) => Center(
    child: AspectRatio(
      aspectRatio: 1,
      child: LayoutBuilder(
        builder: (_, box) => ClipRect(
          child: OverflowBox(
            alignment: horror ? Alignment.centerRight : Alignment.centerLeft,
            minWidth: box.maxWidth * 2,
            maxWidth: box.maxWidth * 2,
            child: Image.asset(
              'assets/rewards/blessing.png',
              fit: BoxFit.fill,
              excludeFromSemantics: true,
            ),
          ),
        ),
      ),
    ),
  );
}

/// Draw only the illustration region of legacy assets, including offline packs.
class RoleCardFront extends StatelessWidget {
  const RoleCardFront({
    super.key,
    required this.role,
    required this.ambience,
    this.offer = false,
  });
  final ClassicRole role;
  final CardAmbience ambience;
  final bool offer;

  static bool hasIntense(String id) =>
      id == 'mayor' || classicRoles.any((role) => role.id == id);

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: GameLanguage.instance,
    builder: (_, _) {
      final horror = ambience == CardAmbience.horror;
      final classic = ambience == CardAmbience.classic;
      final blank = 'assets/cards/blank_${ambience.asset}.png';
      final art = classic ? role.asset : editionArt(role, horror);
      final frame = Image.asset(
        blank,
        fit: BoxFit.fill,
        excludeFromSemantics: true,
      );
      final variant = cardVariant(role.id, ambience.asset);
      final en = GameLanguage.instance.english;
      final name = switch (role.id) {
        'seer' => en ? 'The Seer' : 'La Voyante',
        'villager' when role.feminine => tr('Villageoise'),
        'metamorph' => tr('Métamorphe'),
        'guardian' => tr('Salvateur'),
        'white_wolf' => tr('Loup Blanc'),
        'alpha_wolf' => tr('Grand Méchant Loup'),
        'sulfuron' => 'Sulfuron',
        _ =>
          collectionCards
              .firstWhere((c) => c.id == role.id, orElse: () => role)
              .name,
      };
      final subtitle = variant == null
          ? null
          : tr(variant['name']!).split(' · ').last;
      final summary =
          role.id == 'seer' &&
              classic &&
              role.summary !=
                  classicRoles.firstWhere((c) => c.id == 'seer').summary
          ? (en
                ? 'Each night, learn another player’s team.'
                : 'Chaque nuit, découvrez le camp d’un autre joueur.')
          : cardCaption(role.id, ambience.asset, en) ?? role.summary;
      final camp = classic
          ? '${en ? "TEAM" : "CAMP"} • ${tr(role.camp).toUpperCase()}'
          : trf('Camp : {0}', [tr(role.camp)]);
      final titleInk = classic
          ? const Color(0xffffdf9a)
          : horror
          ? const Color(0xff650d08)
          : const Color(0xff361905);
      final top = horror ? 393.0 : 363.0;
      final cut = switch (ambience) {
        CardAmbience.classic => role.id == 'sulfuron' ? .58 : .586,
        CardAmbience.intense =>
          role.id == 'metamorph'
              ? .533
              : role.id == 'sulfuron'
              ? .536
              : .592,
        CardAmbience.horror => .624,
      };
      Widget surface(Widget image) => Stack(
        fit: StackFit.expand,
        children: [
          frame,
          if (role.id != 'seer' || image is ColoredBox) ...[
            Positioned(
              top: 0,
              left: 0,
              right: 0,
              height: top + 1,
              child: ClipRect(
                child: OverflowBox(
                  alignment: Alignment.topCenter,
                  minHeight: top / cut,
                  maxHeight: top / cut,
                  child: image,
                ),
              ),
            ),
            Positioned(
              top: top - 1,
              left: 0,
              right: 0,
              height: 3,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    colors: horror
                        ? const [
                            Color(0xff1e0e08),
                            Color(0xffae7742),
                            Color(0xff1e0e08),
                          ]
                        : const [
                            Color(0xff4e2a12),
                            Color(0xffdfaf60),
                            Color(0xff4e2a12),
                          ],
                  ),
                ),
              ),
            ),
          ],
          Positioned(
            top: horror ? 421 : 363,
            height: horror ? 28 : 49,
            left: horror ? 76 : 48,
            right: horror ? 76 : 48,
            child: Center(
              child: FittedBox(
                fit: BoxFit.scaleDown,
                child: Text(
                  name.toUpperCase(),
                  style: TextStyle(
                    fontFamily: 'Cormorant',
                    fontWeight: FontWeight.w700,
                    fontVariations: const [FontVariation('wght', 700)],
                    fontSize: horror ? 28 : 34,
                    letterSpacing: 1.5,
                    color: titleInk,
                    shadows: [
                      if (classic)
                        const Shadow(
                          offset: Offset(0, 2),
                          blurRadius: 4,
                          color: Colors.black,
                        ),
                      // Reinforce the thin strokes without changing title width.
                      Shadow(offset: const Offset(-.45, 0), color: titleInk),
                      Shadow(offset: const Offset(.45, 0), color: titleInk),
                    ],
                  ),
                ),
              ),
            ),
          ),
          Positioned(
            top: horror ? 449 : 416,
            left: horror
                ? 103
                : classic
                ? 46
                : 66,
            right: horror
                ? 103
                : classic
                ? 46
                : 66,
            height: horror ? 78 : 96,
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: SizedBox(
                width: horror
                    ? 214
                    : classic
                    ? 328
                    : 288,
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    if (subtitle != null)
                      FittedBox(
                        fit: BoxFit.scaleDown,
                        child: Text(
                          subtitle,
                          style: const TextStyle(
                            fontFamily: 'Cormorant',
                            fontSize: 21,
                            height: 1,
                            fontWeight: FontWeight.w700,
                            color: Color(0xff641c0f),
                          ),
                        ),
                      ),
                    Text(
                      camp,
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontFamily: 'VillageSans',
                        fontSize: classic ? 16 : 15,
                        height: 1.15,
                        fontWeight: FontWeight.w700,
                        letterSpacing: classic ? 2 : .5,
                        color: const Color(0xff65351b),
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      summary,
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontFamily: 'VillageSans',
                        fontSize: classic ? 22 : 18,
                        height: 1.08,
                        fontWeight: FontWeight.w600,
                        color: const Color(0xff2b160e),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      );
      return Center(
        child: AspectRatio(
          aspectRatio: .7,
          child: FittedBox(
            child: SizedBox(
              width: 420,
              height: 600,
              child: classic
                  ? surface(
                      Image.asset(
                        art,
                        fit: BoxFit.fill,
                        cacheWidth: 768,
                        excludeFromSemantics: true,
                      ),
                    )
                  : ContentImage(
                      art,
                      fit: BoxFit.fill,
                      cacheWidth: offer ? 540 : 864,
                      imageBuilder: surface,
                      placeholder: offer
                          ? EditionIcon(horror: horror)
                          : surface(
                              ColoredBox(
                                color: const Color(0xff100c19),
                                child: EditionIcon(horror: horror),
                              ),
                            ),
                    ),
            ),
          ),
        ),
      );
    },
  );
}

class _CardBack extends StatelessWidget {
  const _CardBack({required this.role, required this.ambience});
  final ClassicRole role;
  final CardAmbience ambience;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(
      borderRadius: BorderRadius.circular(16),
      image: DecorationImage(
        image: AssetImage('assets/frames/${ambience.asset}.jpg'),
        fit: BoxFit.fill,
      ),
    ),
    child: LayoutBuilder(
      builder: (context, size) => Padding(
        // Zones intérieures communes aux trois cadres, sans recouvrir leurs ornements.
        padding: EdgeInsets.fromLTRB(
          size.maxWidth * .14,
          size.maxHeight * .14,
          size.maxWidth * .14,
          size.maxHeight * .15,
        ),
        child: DecoratedBox(
          decoration: BoxDecoration(
            color: const Color(0xFFEEDDB9).withValues(alpha: .96),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Scrollbar(
            thumbVisibility: true,
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(12),
              child: DefaultTextStyle.merge(
                style: const TextStyle(
                  color: Color(0xFF2B1B12),
                  fontSize: 16,
                  height: 1.4,
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      role.name,
                      style: const TextStyle(
                        fontSize: 22,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 12),
                    if (!role.implemented) ...[
                      const LocalText(
                        'Fiche de collection · Pouvoir à intégrer',
                        style: TextStyle(fontWeight: FontWeight.bold),
                      ),
                      const SizedBox(height: 12),
                    ],
                    Text(
                      trf("Camp : {0}", [tr((role.camp).toString())]),
                      style: const TextStyle(fontWeight: FontWeight.bold),
                    ),
                    Text(trf("Action : {0}", [role.phase])),
                    const SizedBox(height: 8),
                    const LocalText(
                      'Les règles de cette carte s’appliquent aussi en partie mixte. Consulte le Codex pour les réglages du salon.',
                    ),
                    const Divider(color: Color(0x88755036), height: 24),
                    Text(role.summary),
                    const SizedBox(height: 16),
                    const LocalText(
                      'Précisions du jeu',
                      style: TextStyle(fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 8),
                    Text(role.details),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    ),
  );
}
