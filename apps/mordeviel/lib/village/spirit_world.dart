import 'dart:async';
import 'package:flutter/material.dart';
import '../stickers/chat_stickers.dart';
import 'package:local_host/local_host.dart'
    show stickerMessage, stickerFromMessage;
import '../content/game_language.dart';
import '../cards/classic_role.dart';
import '../cards/card_gallery.dart' show RoleCardFront, CardAmbience;

String _t(String fr, String en) => GameLanguage.instance.english ? en : fr;
String get spiritTitle => _t('Monde des esprits', 'Spirit World');
String get spiritRules => _t(
  'Les esprits découvrent les rôles au fil des appels et discutent en privé.',
  'Spirits discover roles as they are called and chat in private.',
);

class SpiritSeal extends StatelessWidget {
  const SpiritSeal(this.role, {super.key, this.size = 30, this.camp});
  final String role;
  final String? camp;
  final double size;
  static const symbols = {
    'villager': 0,
    'werewolf': 1,
    'seer': 2,
    'witch': 3,
    'hunter': 4,
    'little_girl': 5,
    'metamorph': 6,
    'cupid': 7,
    'guardian': 8,
    'elder': 9,
    'scapegoat': 10,
    'alpha_wolf': 11,
    'white_wolf': 12,
    'wolf_father': 13,
    'idiot': 14,
    'piper': 15,
    'angel': 16,
    'sisters': 17,
    'sulfuron': 18,
    'mayor': 19,
  };
  static String faction(String id) => switch (id) {
    'alpha_wolf' || 'werewolf' || 'wolf_father' => 'wolves',
    'white_wolf' || 'piper' || 'angel' || 'sulfuron' => 'solo',
    'mayor' => 'office',
    _ => 'village',
  };
  static String label(String camp) => switch (camp) {
    'wolves' => _t('Meute', 'Pack'),
    'village' => _t('Village', 'Village'),
    'office' => _t('Fonction publique', 'Public office'),
    'lovers' => _t('Amoureux', 'Lovers'),
    _ => _t('Solitaire', 'Solo'),
  };
  @override
  Widget build(BuildContext context) {
    final index = symbols[role];
    if (index == null) return const Icon(Icons.help_outline);
    final group = camp ?? faction(role);
    final color = switch (group) {
      'wolves' => const Color(0xffff414b),
      'lovers' => const Color(0xffff87c9),
      'office' => const Color(0xffcbdef0),
      'village' => const Color(0xffffcd55),
      _ => const Color(0xffb379ff),
    };
    final side = size * .86;
    final scale = side / 247;
    return Semantics(
      label: label(group),
      child: Container(
        width: size,
        height: size,
        padding: EdgeInsets.all(size * .07),
        decoration: BoxDecoration(shape: BoxShape.circle, color: color),
        child: ClipOval(
          child: Stack(
            children: [
              Positioned(
                left: side / 2 - (152 + 274 * (index % 5)) * scale,
                top: side / 2 - (144 + 278 * (index ~/ 5)) * scale,
                width: 1402 * scale,
                height: 1122 * scale,
                child: Image.asset(
                  'assets/cards/spirit-seals.png',
                  fit: BoxFit.fill,
                  filterQuality: FilterQuality.medium,
                  excludeFromSemantics: true,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class SealLegend extends StatelessWidget {
  const SealLegend({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: Text(_t('Icônes Mordeviel', 'Mordeviel icons'))),
    body: ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Text(
          _t(
            'Or · Village     Rouge · Meute     Violet · Solitaires\nRose · Amoureux     Argent · Maire',
            'Gold · Village     Red · Pack     Purple · Solo\nPink · Lovers     Silver · Mayor',
          ),
        ),
        const SizedBox(height: 12),
        Text(
          _t(
            'Le contour rose signale le lien amoureux. La clé du maire complète la carte secrète.',
            'A pink rim marks lovers. The mayor’s key appears alongside the secret card.',
          ),
        ),
        for (final card in collectionCards)
          ListTile(
            leading: SpiritSeal(card.id, size: 48),
            title: Text(card.name),
            subtitle: Text(SpiritSeal.label(SpiritSeal.faction(card.id))),
          ),
      ],
    ),
  );
}

class SpiritBadge extends StatelessWidget {
  const SpiritBadge(
    this.role,
    this.edition,
    this.campOnly, {
    super.key,
    this.camp,
  });
  final String role, edition;
  final bool campOnly;
  final String? camp;
  @override
  Widget build(BuildContext context) {
    final card = configuredRole(role, edition: edition, seerCampOnly: campOnly);
    return Tooltip(
      message: card.name,
      child: GestureDetector(
        onTap: () => showDialog<void>(
          context: context,
          builder: (ctx) => AlertDialog(
            title: Text(card.name),
            scrollable: true,
            content: Column(
              children: [
                SizedBox(
                  height: 150,
                  child: RoleCardFront(
                    role: card,
                    ambience: CardAmbience.values.firstWhere(
                      (v) => v.asset == edition,
                      orElse: () => CardAmbience.classic,
                    ),
                  ),
                ),
                Text(card.details),
              ],
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: Text(_t('Fermer', 'Close')),
              ),
            ],
          ),
        ),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 3),
          child: SpiritSeal(role, camp: camp),
        ),
      ),
    );
  }
}

String _reply(Map m) {
  if (m['text'] != null) return m['text'] as String;
  final lines = switch (m['cue']) {
    'hello' => [
      _t('Bienvenue de ce côté du voile !', 'Welcome beyond the veil!'),
      _t(
        'Salut ! Tu hantais quelle maison ?',
        'Hey! Which house were you haunting?',
      ),
      _t('Une âme de plus !', 'Another soul joins us!'),
    ],
    'night' => [
      _t('Qui verra le prochain matin ?', 'Who will see the next dawn?'),
      _t('Je surveille le puits cette nuit.', 'I’m watching the well tonight.'),
      _t('Le silence me donne des frissons…', 'The silence gives me chills…'),
    ],
    _ => [
      _t('Tu aurais voté contre qui ?', 'Who would you vote for?'),
      _t(
        'Ça paraît évident depuis ici, hein ?',
        'Looks obvious from here, right?',
      ),
      _t(
        'Tu crois que les loups vont gagner ?',
        'Do you think the wolves will win?',
      ),
    ],
  };
  return lines[int.parse(m['variant'])];
}

class SpiritPanel extends StatefulWidget {
  const SpiritPanel({
    super.key,
    this.selfId,
    this.expanded = false,
    required this.data,
    required this.players,
    required this.game,
    required this.online,
    required this.send,
  });
  final String? selfId;
  final bool expanded;
  final Map data, game;
  final List<Map<String, dynamic>> players;
  final bool online;
  final void Function(String, String) send;
  @override
  State<SpiritPanel> createState() => _SpiritPanelState();
}

class _SpiritPanelState extends State<SpiritPanel> {
  final _text = TextEditingController();
  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  void post() {
    final text = _text.text.trim();
    if (text.isEmpty || text.length > 240) return;
    widget.send('chat', text);
    _text.clear();
  }

  @override
  Widget build(BuildContext context) {
    final messages = widget.data['messages'] as List;
    final picks = widget.data['picks'] as Map;
    final night = widget.game['night'] as int;
    final open = ['day', 'sleep'].contains(widget.game['phase']);
    final names = {for (final p in widget.players) p['id']: p['nickname']};
    final winners = {
      'village': _t('Village', 'Village'),
      'wolves': _t('Loups', 'Wolves'),
      'white_wolf': _t('Loup blanc', 'White Wolf'),
      'lovers': _t('Amoureux', 'Lovers'),
      'piper': _t('Joueur de flûte', 'Piper'),
      'angel': _t('Ange', 'Angel'),
      'sulfuron': 'Sulfuron',
      'draw': _t('Égalité', 'Draw'),
    };
    Widget pick(String field, String title, Map<String, String> values) {
      final choice = picks[field];
      if (choice != null)
        return Text('$title · ${values[choice] ?? choice} 🔒');
      return PopupMenuButton<String>(
        enabled: open,
        onSelected: (value) => widget.send(field, value),
        itemBuilder: (_) => [
          for (final e in values.entries)
            PopupMenuItem(value: e.key, child: Text(e.value)),
        ],
        child: Chip(
          label: Text(title),
          avatar: Icon(open ? Icons.auto_awesome : Icons.lock_outline),
        ),
      );
    }

    final content = <Widget>[
      Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const Icon(Icons.lock_outline, size: 14, color: Color(0xffdac29c)),
          const SizedBox(width: 6),
          Flexible(
            child: Text(
              _t('Chat de l’au-delà · privé', 'Afterlife chat · private'),
              style: const TextStyle(
                color: Color(0xfff4daac),
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        ],
      ),
      Container(
        margin: const EdgeInsets.symmetric(vertical: 10),
        height: (MediaQuery.sizeOf(context).height * .34).clamp(190.0, 320.0),
        decoration: BoxDecoration(
          color: const Color(0xff171424),
          borderRadius: BorderRadius.circular(18),
        ),
        child: messages.isEmpty
            ? Center(
                child: Text(
                  _t(
                    'Qui hante la clairière avec toi ?',
                    'Who haunts the clearing with you?',
                  ),
                ),
              )
            : ListView.builder(
                padding: const EdgeInsets.all(10),
                primary: false,
                reverse: true,
                itemCount: messages.length,
                itemBuilder: (_, i) {
                  final index = messages.length - 1 - i;
                  final m = messages[index] as Map;
                  final id = m['id'];
                  final mine = widget.selfId != null && widget.selfId == id;
                  final grouped = index > 0 && messages[index - 1]['id'] == id;
                  final role = widget.data['roles']?[id] as String? ?? '';
                  return Padding(
                    padding: EdgeInsets.only(top: grouped ? 3 : 10),
                    child: Row(
                      mainAxisAlignment: mine
                          ? MainAxisAlignment.end
                          : MainAxisAlignment.start,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        if (!mine) ...[
                          grouped
                              ? const SizedBox(width: 32)
                              : SpiritSeal(
                                  role,
                                  size: 32,
                                  camp: widget.data["camps"]?[id],
                                ),
                          const SizedBox(width: 7),
                        ] else
                          const SizedBox(width: 32),
                        Flexible(
                          child: Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 12,
                              vertical: 8,
                            ),
                            decoration: BoxDecoration(
                              color: mine
                                  ? const Color(0xff604586)
                                  : const Color(0xff302b42),
                              borderRadius: BorderRadius.only(
                                topLeft: Radius.circular(
                                  !mine && !grouped ? 3 : 15,
                                ),
                                topRight: Radius.circular(
                                  mine && !grouped ? 3 : 15,
                                ),
                                bottomLeft: const Radius.circular(15),
                                bottomRight: const Radius.circular(15),
                              ),
                            ),
                            child: Column(
                              mainAxisSize: MainAxisSize.min,
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                if (!mine && !grouped)
                                  Text(
                                    names[id] ?? '👻',
                                    style: const TextStyle(
                                      fontSize: 13,
                                      color: Color(0xffffd796),
                                      fontWeight: FontWeight.bold,
                                    ),
                                  ),
                                if (stickerFromMessage(_reply(m))
                                    case final sticker?)
                                  ChatStickerImage(sticker: sticker, size: 86)
                                else
                                  Text(
                                    _reply(m),
                                    style: const TextStyle(
                                      fontSize: 15,
                                      height: 1.35,
                                      color: Colors.white,
                                    ),
                                  ),
                              ],
                            ),
                          ),
                        ),
                        if (!mine) const SizedBox(width: 16),
                      ],
                    ),
                  );
                },
              ),
      ),
      TextField(
        controller: _text,
        maxLength: 240,
        minLines: 1,
        maxLines: 3,
        textInputAction: TextInputAction.send,
        onSubmitted: (_) => post(),
        decoration: InputDecoration(
          hintText: _t('Parler aux esprits', 'Talk to spirits'),
          filled: true,
          fillColor: const Color(0xff171424),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(28),
            borderSide: const BorderSide(color: Color(0xff756385)),
          ),
          prefixIcon: IconButton(
            tooltip: _t('Stickers', 'Stickers'),
            icon: const Icon(Icons.add_reaction_outlined),
            onPressed: () async {
              final chosen = await showStickerPicker(context);
              if (mounted && chosen != null)
                widget.send('chat', stickerMessage(chosen));
            },
          ),
          suffixIcon: IconButton.filled(
            tooltip: _t('Envoyer', 'Send'),
            onPressed: post,
            icon: const Icon(Icons.send),
          ),
        ),
      ),
      Text(
        _t(
          'Pronostics définitifs · jour ou village endormi',
          'Final predictions · daytime or village asleep',
        ),
      ),
      Text(
        widget.online
            ? _t(
                '5 Lunes de bronze par réussite, 10 maximum à la fin.',
                '5 Bronze Moons per correct guess, up to 10 at the end.',
              )
            : _t('En local, sans récompense.', 'Local play, no rewards.'),
      ),
      Wrap(
        spacing: 10,
        children: [
          pick('winner', _t('Vainqueur', 'Winner'), winners),
          pick('night', _t('Nuit finale', 'Final night'), {
            for (int i = 0; i <= 5; i++)
              '${night + i}': '${_t("Nuit", "Night")} ${night + i} (+$i)',
          }),
        ],
      ),
    ];
    if (widget.expanded)
      return Padding(
        padding: const EdgeInsets.symmetric(horizontal: 10),
        child: Column(children: content),
      );
    return Card(
      color: const Color(0xff292039),
      child: ExpansionTile(
        title: Text('👻 $spiritTitle · ${messages.length}'),
        children: content,
      ),
    );
  }
}

class SpiritInbox {
  int? sequence;
  int unread = 0;
}

class SpiritDock extends StatefulWidget {
  const SpiritDock({
    super.key,
    required this.child,
    required this.panel,
    required this.enabled,
    this.inbox,
  });
  final SpiritInbox? inbox;
  final Widget child;
  final SpiritPanel? panel;
  final bool enabled;
  @override
  State<SpiritDock> createState() => SpiritDockState();
}

class SpiritDockState extends State<SpiritDock>
    with SingleTickerProviderStateMixin {
  bool open = false;
  late final inbox = widget.inbox ?? SpiritInbox();
  int get unread => inbox.unread;
  set unread(int n) => inbox.unread = n;
  String? preview;
  Timer? timer;
  late final pulse = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 680),
  );
  @override
  void initState() {
    super.initState();
    update();
  }

  @override
  void didUpdateWidget(SpiritDock old) {
    super.didUpdateWidget(old);
    update();
  }

  void update() {
    final p = widget.panel;
    if (p == null) {
      timer?.cancel();
      pulse.stop();
      open = false;
      unread = 0;
      preview = null;
      return;
    }
    final messages = p.data['messages'] as List;
    final previous = inbox.sequence;
    inbox.sequence = p.data['sequence'] as int? ?? messages.length;
    if (previous == null) {
      preview = _t(
        'Le Passeur · Rejoins le salon des fantômes !',
        'The Ferryman · Join the ghost chat!',
      );
      unread = 1;
    } else {
      final n = inbox.sequence! - previous;
      if (open || n <= 0) return;
      final fresh = messages.reversed.take(n).where((m) => m['id'] != p.selfId);
      if (fresh.isEmpty) return;
      unread += fresh.length;
      final m = fresh.first;
      final author =
          p.players.where((v) => v['id'] == m['id']).firstOrNull?['nickname'] ??
          spiritTitle;
      final text = _reply(m);
      preview =
          '$author · ${stickerFromMessage(text) == null ? text : "🎨 Sticker"}';
    }
    pulse.repeat(reverse: true);
    timer?.cancel();
    timer = Timer(const Duration(seconds: 5), () {
      pulse.stop();
      pulse.value = 0;
      if (mounted) setState(() => preview = null);
    });
  }

  bool collapse() {
    if (!open) return false;
    toggle();
    return true;
  }

  void toggle() {
    timer?.cancel();
    pulse.stop();
    pulse.value = 0;
    FocusScope.of(context).unfocus();
    setState(() {
      open = !open;
      unread = 0;
      preview = null;
    });
  }

  @override
  void dispose() {
    timer?.cancel();
    pulse.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final panel = widget.panel;
    return PopScope(
      canPop: !open,
      child: Stack(
        fit: StackFit.expand,
        children: [
          widget.child,
          if (panel != null && !open)
            Positioned(
              right: 10,
              bottom: 16,
              left: 10,
              child: Row(
                mainAxisAlignment: MainAxisAlignment.start,
                children: [
                  ScaleTransition(
                    scale: MediaQuery.disableAnimationsOf(context)
                        ? const AlwaysStoppedAnimation(1.0)
                        : Tween(begin: 1.0, end: 1.1).animate(pulse),
                    child: Badge.count(
                      count: unread,
                      isLabelVisible: unread > 0,
                      child: IconButton.filled(
                        key: const ValueKey('ghost-open'),
                        tooltip: spiritTitle,
                        onPressed: toggle,
                        style: IconButton.styleFrom(
                          backgroundColor: const Color(0xff684299),
                          fixedSize: const Size(50, 50),
                        ),
                        icon: Image.asset(
                          'assets/village/spectator_ghost.png',
                          width: 34,
                          height: 34,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  if (preview != null)
                    Flexible(
                      child: ConstrainedBox(
                        constraints: BoxConstraints(
                          maxWidth: (MediaQuery.sizeOf(context).width - 235)
                              .clamp(110.0, 260.0),
                        ),
                        child: Material(
                          color: const Color(0xf22c203e),
                          borderRadius: BorderRadius.circular(18),
                          child: InkWell(
                            onTap: toggle,
                            child: Padding(
                              padding: const EdgeInsets.all(10),
                              child: Text(
                                preview!,
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                              ),
                            ),
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            ),
          if (panel != null && open)
            Positioned.fill(
              child: Material(
                color: const Color(0xfa171424),
                child: Column(
                  children: [
                    Row(
                      children: [
                        const SizedBox(width: 14),
                        Expanded(
                          child: Text(
                            spiritTitle,
                            style: Theme.of(context).textTheme.titleLarge,
                          ),
                        ),
                        IconButton(
                          key: const ValueKey('ghost-close'),
                          tooltip: _t('Replier', 'Collapse'),
                          onPressed: toggle,
                          icon: const Icon(Icons.keyboard_arrow_down),
                        ),
                      ],
                    ),
                    Expanded(
                      child: SingleChildScrollView(
                        child: IgnorePointer(
                          ignoring: !widget.enabled,
                          child: panel,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
        ],
      ),
    );
  }
}
