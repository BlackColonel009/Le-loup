import 'package:flutter/material.dart';
import '../content/game_language.dart';
import '../cards/classic_role.dart';

String _t(String fr, String en) => GameLanguage.instance.english ? en : fr;
String get spiritTitle => _t('Monde des esprits', 'Spirit World');
String get spiritRules => _t(
  'Les morts voient les rôles et discutent entre eux. Gardez leurs secrets !',
  'The dead see roles and chat together. Keep their secrets!',
);

class SpiritBadge extends StatelessWidget {
  const SpiritBadge(this.role, this.edition, this.campOnly, {super.key});
  final String role, edition;
  final bool campOnly;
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
                Image.asset(
                  card.asset,
                  height: 150,
                  errorBuilder: (_, _, _) => const SizedBox.shrink(),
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
          child: Text(
            const {
                  'villager': '🌾',
                  'werewolf': '🐺',
                  'seer': '🔮',
                  'witch': '🧪',
                  'hunter': '🏹',
                  'little_girl': '👧',
                  'metamorph': '🎭',
                  'cupid': '💘',
                  'guardian': '🛡️',
                  'elder': '🧙',
                  'scapegoat': '🐐',
                  'alpha_wolf': '👑',
                  'white_wolf': '🤍',
                  'wolf_father': '🐾',
                  'idiot': '🃏',
                  'piper': '🎵',
                  'angel': '👼',
                  'sisters': '👭',
                  'sulfuron': '😈',
                }[role] ??
                '👻',
            style: const TextStyle(fontSize: 21),
          ),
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
    required this.data,
    required this.players,
    required this.game,
    required this.online,
    required this.send,
  });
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

    return Card(
      color: const Color(0xff292039),
      child: ExpansionTile(
        title: Text('👻 $spiritTitle · ${messages.length}'),
        subtitle: Text(
          _t(
            'Touche la carte pour flotter ou une icône pour voir le rôle.',
            'Tap the map to float or a badge to see a role.',
          ),
        ),
        childrenPadding: const EdgeInsets.all(10),
        children: [
          Text(_t('Chat de l’au-delà · privé', 'Afterlife chat · private')),
          if (messages.isNotEmpty)
            SizedBox(
              height: 150,
              child: ListView.builder(
                reverse: true,
                itemCount: messages.length,
                itemBuilder: (_, i) {
                  final m = messages[messages.length - i - 1] as Map;
                  return Text('${names[m["id"]] ?? "👻"} · ${_reply(m)}');
                },
              ),
            ),
          TextField(
            controller: _text,
            maxLength: 240,
            onSubmitted: (_) => post(),
            decoration: InputDecoration(
              hintText: _t('Parler aux esprits', 'Talk to spirits'),
              suffixIcon: IconButton(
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
        ],
      ),
    );
  }
}
