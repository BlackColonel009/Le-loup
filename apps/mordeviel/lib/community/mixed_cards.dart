import 'package:flutter/material.dart';
import '../cards/classic_role.dart';
import '../cards/card_gallery.dart';
import '../content/game_language.dart';

String mixedText(String fr, String en) =>
    GameLanguage.instance.english ? en : fr;

String editionName(String id) => switch (id) {
  'intense' => 'Intense',
  'horror' => mixedText('Horreur', 'Horror'),
  'mixed' => mixedText('Mixte', 'Mixed'),
  _ => mixedText('Classique', 'Classic'),
};

const editionColors = {
  'classic': Color(0xffffc17d),
  'intense': Color(0xff67daff),
  'horror': Color(0xffd3a1ff),
  'mixed': Color(0xff73e5c4),
};

class MixedCardsScreen extends StatefulWidget {
  const MixedCardsScreen({super.key, required this.request});
  final Future<Map<String, dynamic>> Function(
    String path, {
    String method,
    Map<String, dynamic>? body,
  })
  request;
  @override
  State<MixedCardsScreen> createState() => _MixedCardsState();
}

class _MixedCardsState extends State<MixedCardsScreen> {
  Map<String, String> styles = {};
  Map options = {};
  List expired = [];
  bool busy = true;
  bool guide = false;
  String? error;

  @override
  void initState() {
    super.initState();
    sync();
  }

  Future<void> sync({bool save = false}) async {
    setState(() {
      busy = true;
      error = null;
    });
    try {
      final data = await widget.request(
        'mixed-cards',
        method: save ? 'PUT' : 'GET',
        body: save ? {'styles': Map.of(styles)} : null,
      );
      if (!mounted) return;
      styles = Map<String, String>.from(data['styles'] as Map);
      options = data['options'] as Map;
      expired = data['expired'] as List;
      if (save)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              mixedText(
                'Composition enregistrée sur ton compte.',
                'Lineup saved to your account.',
              ),
            ),
          ),
        );
    } catch (_) {
      error = mixedText(
        'Impossible de synchroniser. Vérifie ta connexion et tes accès. Recharger annulera les changements non enregistrés.',
        'Could not sync. Check your connection and access. Reloading discards unsaved changes.',
      );
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: Text(mixedText('Mes cartes mixtes', 'My mixed cards')),
    ),
    bottomNavigationBar: styles.isEmpty
        ? null
        : SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: FilledButton.icon(
                icon: const Icon(Icons.cloud_upload_outlined),
                onPressed: busy ? null : () => sync(save: true),
                label: Text(
                  mixedText('Enregistrer ma composition', 'Save my lineup'),
                ),
              ),
            ),
          ),
    body: ListView(
      padding: const EdgeInsets.all(14),
      children: [
        Container(
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(20),
            border: Border.all(color: const Color(0xff786044)),
            gradient: const LinearGradient(
              colors: [Color(0xff39302b), Color(0xff1a242e)],
            ),
          ),
          child: Column(
            children: [
              InkWell(
                onTap: () => setState(() => guide = !guide),
                child: Row(
                  children: [
                    SizedBox(
                      width: 84,
                      height: 104,
                      child: ClipRect(
                        child: OverflowBox(
                          alignment: guide
                              ? Alignment.topRight
                              : Alignment.topLeft,
                          minWidth: 168,
                          maxWidth: 168,
                          minHeight: 208,
                          maxHeight: 208,
                          child: Image.asset(
                            'assets/events/sage.png',
                            fit: BoxFit.contain,
                          ),
                        ),
                      ),
                    ),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            mixedText(
                              'Le conseil du Sage',
                              'Advice from the Sage',
                            ),
                            style: Theme.of(context).textTheme.titleLarge
                                ?.copyWith(
                                  fontSize: 22,
                                  color: const Color(0xffffdc98),
                                ),
                          ),
                          Text(
                            mixedText(
                              'Choisis une édition par rôle, puis joue en mode Mixte.',
                              'Pick an edition for each role, then play in Mixed mode.',
                            ),
                          ),
                          Text(
                            guide
                                ? mixedText('Masquer le guide', 'Hide guide')
                                : mixedText('Voir le guide', 'Read guide'),
                            style: const TextStyle(
                              color: Color(0xfff3c78b),
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                    ),
                    Icon(guide ? Icons.expand_less : Icons.expand_more),
                    const SizedBox(width: 8),
                  ],
                ),
              ),
              if (guide)
                Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        mixedText(
                          '1. Choisis une édition par rôle et pour le Maire. Touche une carte pour lire ses pouvoirs.\n\n2. Enregistre ta composition. Un cadenas indique une édition à débloquer. À la fin d’un accès temporaire, la carte revient en Classique.\n\n3. Comme MDJ, choisis Mixte dans ton salon. Ajoute les rôles souhaités. Tes éditions s’appliquent à chaque exemplaire. Tu peux ensuite modifier une carte pour cette partie uniquement.',
                          '1. Choose an edition for each role and the Mayor. Tap a card to read its powers.\n\n2. Save your lineup. A lock marks an unavailable edition. When temporary access ends, the card falls back to Classic.\n\n3. As host, select Mixed in your room. Add the roles you want. Your editions apply to every copy. You can then change individual cards just for this game.',
                        ),
                      ),
                    ],
                  ),
                ),
            ],
          ),
        ),
        if (busy) const LinearProgressIndicator(),
        if (error != null)
          ListTile(
            title: Text(error!),
            trailing: TextButton(
              onPressed: busy ? null : () => sync(),
              child: Text(mixedText('Recharger', 'Reload')),
            ),
          ),
        if (expired.isNotEmpty)
          Text(
            mixedText('Retour en Classique pour ', 'Back to Classic for ') +
                collectionCards
                    .where((r) => expired.contains(r.id))
                    .map((r) => r.name)
                    .join(', '),
          ),
        if (styles.isNotEmpty) ...[
          const SizedBox(height: 14),
          Row(
            children: [
              for (final style in editionColors.keys.take(3))
                Expanded(
                  child: Container(
                    margin: const EdgeInsets.symmetric(horizontal: 2),
                    padding: const EdgeInsets.symmetric(vertical: 9),
                    decoration: BoxDecoration(
                      color: editionColors[style]!.withValues(alpha: .09),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: editionColors[style]!.withValues(alpha: .38),
                      ),
                    ),
                    child: Column(
                      children: [
                        Text(
                          '${styles.values.where((v) => v == style).length}',
                          style: TextStyle(
                            fontSize: 21,
                            fontWeight: FontWeight.bold,
                            color: editionColors[style],
                          ),
                        ),
                        Text(editionName(style)),
                      ],
                    ),
                  ),
                ),
            ],
          ),
          TextButton.icon(
            icon: const Icon(Icons.restart_alt),
            label: Text(
              mixedText('Tout remettre en Classique', 'Reset all to Classic'),
            ),
            onPressed: busy
                ? null
                : () => setState(() => styles.updateAll((k, v) => 'classic')),
          ),
          for (final role in collectionCards) card(role),
        ],
      ],
    ),
  );

  Widget card(ClassicRole role) {
    final id = role.id;
    final edition = styles[id] ?? 'classic';
    final current = configuredRole(id, edition: edition);
    final available = options[id] as List? ?? ['classic'];
    final tint = editionColors[edition]!;
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: tint.withValues(alpha: .45)),
        gradient: LinearGradient(
          colors: [
            Color.alphaBlend(
              tint.withValues(alpha: .14),
              const Color(0xff15222e),
            ),
            const Color(0xff14202b),
          ],
        ),
      ),
      child: Column(
        children: [
          InkWell(
            onTap: () => showDialog<void>(
              context: context,
              builder: (ctx) => AlertDialog(
                title: Text(current.name),
                content: SingleChildScrollView(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      SizedBox(
                        width: 180,
                        height: 270,
                        child: RoleCardFront(
                          role: current,
                          ambience: CardAmbience.values.firstWhere(
                            (e) => e.asset == edition,
                          ),
                        ),
                      ),
                      const SizedBox(height: 12),
                      Text(current.details),
                    ],
                  ),
                ),
                actions: [
                  TextButton(
                    onPressed: () => Navigator.pop(ctx),
                    child: Text(mixedText('Fermer', 'Close')),
                  ),
                ],
              ),
            ),
            child: Row(
              children: [
                AnimatedSwitcher(
                  duration: MediaQuery.disableAnimationsOf(context)
                      ? Duration.zero
                      : const Duration(milliseconds: 380),
                  transitionBuilder: (child, animation) => AnimatedBuilder(
                    animation: animation,
                    child: child,
                    builder: (_, face) {
                      final angle = (1 - animation.value) * 3.14159265;
                      if (angle > 1.5708)
                        return const SizedBox(width: 74, height: 102);
                      return Transform(
                        alignment: Alignment.center,
                        transform: Matrix4.identity()
                          ..setEntry(3, 2, .002)
                          ..rotateY(angle),
                        child: face,
                      );
                    },
                  ),
                  child: SizedBox(
                    key: ValueKey('$id-$edition'),
                    width: 74,
                    height: 102,
                    child: RoleCardFront(
                      role: current,
                      ambience: CardAmbience.values.firstWhere(
                        (v) => v.asset == edition,
                      ),
                      offer: true,
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        role.name,
                        style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          fontSize: 23,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      Text(
                        current.summary,
                        maxLines: 3,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          fontSize: 13,
                          color: Color(0xffd1d6da),
                        ),
                      ),
                    ],
                  ),
                ),
                Icon(Icons.info_outline, color: tint, size: 20),
              ],
            ),
          ),
          const SizedBox(height: 6),
          Padding(
            padding: EdgeInsets.zero,
            child: Wrap(
              spacing: 6,
              alignment: WrapAlignment.center,
              children: [
                for (final style in ['classic', 'intense', 'horror'])
                  ChoiceChip(
                    showCheckmark: style == edition,
                    padding: const EdgeInsets.symmetric(horizontal: 2),
                    labelPadding: const EdgeInsets.symmetric(horizontal: 6),
                    selectedColor: editionColors[style]!.withValues(alpha: .23),
                    side: BorderSide(
                      color: style == edition ? tint : const Color(0xff45525d),
                    ),
                    labelStyle: TextStyle(
                      color: style == edition ? tint : Colors.white70,
                      fontWeight: FontWeight.bold,
                    ),
                    label: Text(editionName(style)),
                    selected: style == edition,
                    avatar: available.contains(style)
                        ? null
                        : const Icon(Icons.lock_outline, size: 15),
                    onSelected: busy || !available.contains(style)
                        ? null
                        : (_) => setState(() => styles[id] = style),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class EditionTile extends StatelessWidget {
  const EditionTile({
    super.key,
    required this.mode,
    required this.selected,
    required this.onTap,
  });
  final String mode;
  final bool selected;
  final VoidCallback onTap;
  @override
  Widget build(BuildContext context) {
    final tint = editionColors[mode]!;
    return Semantics(
      selected: selected,
      button: true,
      child: InkWell(
        borderRadius: BorderRadius.circular(17),
        onTap: onTap,
        child: Container(
          height: MediaQuery.sizeOf(context).width < 370 ? 102 : 126,
          clipBehavior: Clip.antiAlias,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(17),
            border: Border.all(
              color: selected ? tint : tint.withValues(alpha: .45),
              width: selected ? 2 : 1,
            ),
            gradient: RadialGradient(
              radius: .92,
              center: const Alignment(0, -.3),
              colors: [tint.withValues(alpha: .32), const Color(0xff101621)],
            ),
          ),
          child: Stack(
            alignment: Alignment.center,
            children: [
              Positioned(
                top: 6,
                height: MediaQuery.sizeOf(context).width < 370 ? 64 : 81,
                width: 108,
                child: switch (mode) {
                  'classic' => Transform.rotate(
                    angle: -.12,
                    child: Image.asset('assets/cards/hunter.jpg'),
                  ),
                  'mixed' => Stack(
                    alignment: Alignment.center,
                    children: [
                      for (final i in [-1, 1])
                        Transform.translate(
                          offset: Offset(20.0 * i, 3),
                          child: Transform.rotate(
                            angle: i * .26,
                            child: SizedBox(
                              width: 80,
                              height: 80,
                              child: EditionIcon(horror: i == 1),
                            ),
                          ),
                        ),
                      Image.asset('assets/cards/seer.jpg', height: 72),
                    ],
                  ),
                  _ => EditionIcon(horror: mode == 'horror'),
                },
              ),
              Positioned(
                bottom: 6,
                child: Text(
                  editionName(mode),
                  style: TextStyle(
                    fontFamily: 'Cormorant',
                    fontWeight: FontWeight.bold,
                    color: tint,
                    fontSize: 21,
                  ),
                ),
              ),
              if (selected)
                Positioned(
                  right: 6,
                  top: 6,
                  child: Icon(Icons.check_circle, color: tint, size: 20),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
