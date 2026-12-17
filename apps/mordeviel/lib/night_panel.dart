import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'package:flutter/material.dart';
import 'cards/classic_role.dart';
import 'cards/card_gallery.dart';
import 'village/game_history.dart';
import 'design/action_spacing.dart';

typedef SendNightAction =
    void Function(
      String action,
      int revision, {
      String? target,
      bool? save,
      String? kill,
      String? text,
      List<String>? targets,
    });

class NightPanel extends StatefulWidget {
  const NightPanel({
    super.key,
    required this.room,
    this.privateState,
    required this.isHost,
    required this.connected,
    required this.onStart,
    required this.onAdvance,
    required this.onPause,
    required this.onResume,
    required this.onAction,
    this.showDayChat = true,
    this.onVote,
    this.onChat,
    this.onCallNight,
    this.onFinishNight,
  });
  final bool showDayChat;
  final Map<String, dynamic> room;
  final Map<String, dynamic>? privateState;
  final bool isHost;
  final bool connected;
  final void Function(int seconds) onStart;
  final VoidCallback onAdvance;
  final VoidCallback onPause;
  final VoidCallback onResume;
  final SendNightAction onAction;
  final void Function(int seconds)? onVote;
  final ValueChanged<bool>? onChat;
  final ValueChanged<String>? onCallNight;
  final VoidCallback? onFinishNight;
  @override
  State<NightPanel> createState() => _NightPanelState();
}

class _NightPanelState extends State<NightPanel> {
  late final Timer _ticker;
  final _elapsed = Stopwatch()..start();
  final _message = TextEditingController();
  String? _target;
  String? _kill;
  bool _save = false;
  int _seconds = 120;
  int _voteSeconds = 120;
  String? _voteChoice;
  final _chosenTargets = <String, Set<String>>{};
  final _abilityTexts = <String, String>{};
  Map<String, dynamic>? get game =>
      (widget.room['game'] as Map?)?.cast<String, dynamic>();
  @override
  void initState() {
    super.initState();
    _ticker = Timer.periodic(const Duration(seconds: 1), (_) {
      if (mounted) setState(() {});
    });
  }

  @override
  void didUpdateWidget(covariant NightPanel oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (!identical(oldWidget.room, widget.room)) _elapsed.reset();
    if ((oldWidget.room['game'] as Map?)?['phase_revision'] !=
            game?['phase_revision'] ||
        oldWidget.privateState?['role_version'] !=
            widget.privateState?['role_version']) {
      _target = null;
      _kill = null;
      _save = false;
      _message.clear();
      _voteChoice = null;
      _chosenTargets.clear();
      _abilityTexts.clear();
    }
  }

  @override
  void dispose() {
    _ticker.cancel();
    _message.dispose();
    super.dispose();
  }

  String name(dynamic id) =>
      (widget.room['players'] as List)
          .where((p) => p['id'] == id)
          .map((p) => p['nickname'] as String)
          .firstOrNull ??
      'Personne';

  Widget selection(
    String actor,
    String target, {
    bool confirmed = false,
  }) => Container(
    margin: const EdgeInsets.symmetric(vertical: 8),
    padding: const EdgeInsets.all(12),
    decoration: BoxDecoration(
      color: Theme.of(context).colorScheme.primary.withValues(alpha: .10),
      border: Border.all(
        color: Theme.of(context).colorScheme.primary.withValues(alpha: .45),
      ),
      borderRadius: BorderRadius.circular(12),
    ),
    child: Row(
      children: [
        Icon(confirmed ? Icons.check_circle_outline : Icons.touch_app_outlined),
        const SizedBox(width: 10),
        Expanded(
          child: Text(
            '$actor → $target\n${confirmed ? tr('Choix confirmé') : tr('Sélection à confirmer')}',
          ),
        ),
      ],
    ),
  );

  String get actorLabel =>
      '${name(widget.privateState?['id'])} · ${configuredRole(widget.privateState?['role'] as String? ?? 'villager').name}';

  String confirmedTarget(Map action) {
    if (action['action'] == 'night.pass') return tr('Action passée');
    if (action['action'] == 'little_girl.peek') return tr('Espionnage de la meute');
    if (action['action'] == 'witch.potions') {
      return [
        if (action['save'] == true) trf("Vie : {0}", [name(action['victim'])]),
        if (action['kill'] != null) trf("Mort : {0}", [name(action['kill'])]),
        if (action['save'] != true && action['kill'] == null) tr('Aucune potion'),
      ].join(' · ');
    }
    if (action['targets'] is List) {
      final ids = action['targets'] as List;
      return ids.isEmpty ? tr('Aucun joueur') : ids.map(name).join(', ');
    }
    return action['target'] == null ? tr('Vote blanc') : name(action['target']);
  }

  void send(
    String action, {
    String? target,
    bool? save,
    String? kill,
    String? text,
    List<String>? targets,
  }) => widget.onAction(
    action,
    game!['phase_revision'] as int,
    target: target,
    save: save,
    kill: kill,
    text: text,
    targets: targets,
  );

  Widget abilityPanel(Map ability) {
    final command = ability['action'] as String;
    final chosen = _chosenTargets.putIfAbsent(command, () => <String>{});
    final textInput = ability['text_input'] == true;
    final ids = (ability['targets'] as List).cast<String>();
    final minimum = ability['min'] as int;
    final maximum = ability['max'] as int;
    final selected = chosen.where(ids.contains).toList();
    return Container(
      margin: const EdgeInsets.symmetric(vertical: 6),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0x99101820),
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: const Color(0x667F7256)),
      ),
      child: Column(
        spacing: 12,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            tr(ability['label'] as String),
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
          if (maximum > 0) ...[
            const SizedBox(height: 8),
            Text(
              minimum == maximum
                  ? trf("Choisis {0} joueur(s) distinct(s).", [minimum])
                  : trf("Choisis de {0} à {1} joueurs.", [minimum, maximum]),
            ),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                for (final id in ids)
                  FilterChip(
                    label: Text(
                      '${name(id)}${id == widget.privateState?['id'] ? tr(' (moi)') : ''}',
                    ),
                    selected: selected.contains(id),
                    onSelected:
                        !selected.contains(id) && selected.length >= maximum
                        ? null
                        : (value) => setState(() {
                            if (value) {
                              chosen.add(id);
                            } else {
                              chosen.remove(id);
                            }
                          }),
                  ),
              ],
            ),
            Text(trf("{0} / {1} sélectionné(s)", [selected.length, maximum])),
            if (selected.isNotEmpty)
              selection(actorLabel, selected.map(name).join(', ')),
          ],
          if (textInput)
            TextField(
              key: ValueKey('ability-text-$command'),
              maxLength: 260,
              minLines: 1,
              maxLines: 3,
              decoration: InputDecoration(
                labelText: tr('Murmure anonyme'),
                hintText: tr('Une présence inconnue s’adresse à la meute…'),
              ),
              onChanged: (value) =>
                  setState(() => _abilityTexts[command] = value),
            ),
          FilledButton(
            onPressed:
                selected.length >= minimum &&
                    selected.length <= maximum &&
                    (!textInput ||
                        (_abilityTexts[command] ?? '').trim().isNotEmpty)
                ? () => send(
                    command,
                    targets: selected,
                    text: textInput ? _abilityTexts[command] : null,
                  )
                : null,
            child: Text(
              tr(ability['label'] as String),
              textAlign: TextAlign.center,
            ),
          ),
          if (ability['can_pass'] == true)
            TextButton(
              onPressed: () => send('night.pass'),
              child: const LocalText('Passer mon action'),
            ),
        ],
      ),
    );
  }

  Widget variantResult(Map result) {
    String camp(dynamic value) => value == 'village'
        ? tr('Village')
        : value == 'wolves'
        ? tr('Loups-Garous')
        : tr('Solitaire');
    final text = switch (result['kind']) {
      'comparison' =>
        '${(result['targets'] as List).map(name).join(' / ')} : ${result['same_camp'] == true ? tr('même camp') : tr('camps différents')}.',
      'visions' =>
        (result['visions'] as List)
            .map(
              (v) =>
                  '${name(v['target'])} : ${v['kind'] == 'camp' ? camp(v['value']) : configuredRole(v['value'] as String).name}',
            )
            .join('\n'),
      'camps' =>
        (result['camps'] as Map).entries
            .map((e) => '${name(e.key)} : ${camp(e.value)}')
            .join('\n'),
      'scent' =>
        trf("{0} : {1} au moment du flair.", [name(result['target']), result['protected'] == true ? tr('protection détectée') : tr('aucune protection détectée')]),
      'watch' =>
        '${name(result['target'])} : ${result['detailed'] == true
            ? switch (result['count']) {
                0 => tr('aucune action nocturne'),
                1 => tr('une action nocturne'),
                _ => tr('plusieurs actions nocturnes'),
              }
            : result['watched'] == true
            ? tr('au moins un pouvoir nocturne a visé cette maison')
            : tr('aucun pouvoir nocturne n’a visé cette maison')}.',
      _ => '',
    };
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Text(trf("Résultat privé : {0}", [text])),
    );
  }

  Widget choose(
    String label,
    List<String> ids,
    String? value,
    ValueChanged<String?> changed, {
    bool optional = false,
  }) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      DropdownButtonFormField<String>(
        key: ValueKey('$label-${game!['phase_revision']}'),
        initialValue: ids.contains(value) ? value : null,
        isExpanded: true,
        decoration: InputDecoration(
          labelText: label,
          border: const OutlineInputBorder(),
          prefixIcon: const Icon(Icons.person_search_outlined),
          helperText: trf("Sélection de {0}", [name(widget.privateState?['id'])]),
        ),
        items: [
          if (optional)
            const DropdownMenuItem(value: '', child: LocalText('Ne pas utiliser')),
          for (final id in ids)
            DropdownMenuItem(value: id, child: Text(name(id))),
        ],
        onChanged: (value) => changed(value == '' ? null : value),
      ),
      if (value != null && ids.contains(value))
        selection(actorLabel, name(value)),
    ],
  );

  Future<void> advance() async {
    if (game!['closed'] != true &&
        (game!['timed'] == true ||
            [
              'seer',
              'wolves',
              'witch',
              'hunter',
              'voting',
            ].contains(game!['phase']))) {
      final confirmed = await showDialog<bool>(
        context: context,
        builder: (context) => AlertDialog(
          title: const LocalText('Terminer cet appel ?'),
          content: const LocalText(
            'Les choix confirmés seront conservés. Les actions manquantes ne seront pas exécutées.',
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const LocalText('Attendre'),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(context, true),
              child: const LocalText('Continuer'),
            ),
          ],
        ),
      );
      if (confirmed != true || !mounted) return;
    }
    widget.onAdvance();
  }

  @override
  Widget build(BuildContext context) {
    final state = game;
    if (state == null) return const SizedBox.shrink();
    final phase = state['phase'] as String;
    final private = widget.privateState;
    final matching = private?['phase_revision'] == state['phase_revision'];
    final canActBase =
        widget.connected && matching && private?['can_act'] == true;
    final alive = (state['alive_ids'] as List).cast<String>();
    final ownId = private?['id'];
    final targets = alive.where((id) => id != ownId).toList();
    final remaining =
        ((state['remaining_ms'] as int? ?? 0) -
                (state['paused'] == true ? 0 : _elapsed.elapsedMilliseconds))
            .clamp(0, 3600000);
    final canAct = canActBase && remaining > 0 && state['paused'] != true;
    final timed =
        state['timed'] as bool? ??
        ['seer', 'wolves', 'witch', 'hunter', 'voting'].contains(phase);
    final daytime = [
      'day',
      'mayor_election',
      'voting',
      'vote_result',
    ].contains(phase);
    final canVote =
        widget.connected &&
        matching &&
        private?['can_vote'] == true &&
        remaining > 0 &&
        state['paused'] != true;
    final night =
        state['is_night'] as bool? ??
        ['sleep', 'seer', 'wolves', 'witch'].contains(phase);
    final host = (widget.room['game_host'] as Map?) ?? const {};
    final nextLabel = switch (phase) {
      'dawn' =>
        host['pending_hunter'] != null
            ? tr('Appeler le Chasseur')
            : tr('Ouvrir la journée'),
      'hunter' => tr('Terminer les réactions'),
      'scapegoat' => tr('Terminer le choix des électeurs'),
      'voting' => tr('Clore et révéler le scrutin'),
      'mayor_election' => tr('Clore l’élection du Maire'),
      'mayor_succession' => tr('Poursuivre après la succession'),
      'mediation' => tr('Terminer la médiation · sacrifice si aucun choix'),
      _ => tr('Continuer'),
    };
    return AnimatedContainer(
      duration: MediaQuery.disableAnimationsOf(context)
          ? Duration.zero
          : const Duration(milliseconds: 500),
      margin: const EdgeInsets.symmetric(vertical: 16),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: night ? const Color(0xFF18213C) : const Color(0xFF3B3020),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: const Color(0xFF98764B)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: spaceGameActions([
          Row(
            children: [
              Icon(
                night ? Icons.nights_stay_outlined : Icons.wb_sunny_outlined,
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  '${tr(night ? 'Nuit' : 'Jour')} ${state['night']} · ${tr(phase == 'role_reveal'
                      ? 'Préparation'
                      : phase == 'ended'
                      ? 'Fin de partie'
                      : night
                      ? 'Le village dort'
                      : 'Le village se réveille')}',
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Semantics(
            liveRegion: true,
            child: Text(
              tr(state['announcement'] as String),
              style: Theme.of(context).textTheme.titleLarge,
            ),
          ),
          if (state['second_ballot'] == true)
            const LocalText('Second scrutin · aucun troisième tour ne sera ajouté.'),
          for (final prediction in state['presages'] as List? ?? [])
            Text(
              trf("Présage public de {0} : {1} sera la victime de la meute.", [name(prediction['actor']), name(prediction['target'])]),
            ),
          if (state['mayor_strategy_active'] == true)
            const LocalText(
              'Le Maire a annoncé sa stratégie : son bulletin vaut une voix et une égalité déclenchera un second scrutin.',
            ),
          for (final id in state['contagion_targets'] as List? ?? [])
            Text(
              trf("Désignation publique du Fou contagieux : {0} perd le scrutin de condamnation prévu.", [name(id)]),
            ),
          for (final entry in (state['revealed_camps'] as Map? ?? {}).entries)
            Text(
              trf("Camp révélé de {0} : {1} au moment de son choix.", [name(entry.key), switch (entry.value) {
                'wolves' => tr('Loups-Garous'),
                'village' => tr('Village'),
                _ => tr('Solitaire'),
              }]),
            ),
          if (state['mayor_testament'] is Map)
            Text(
              (state['mayor_testament'] as Map)['valid'] == true
                  ? trf("Testament dévoilé : {0} transmet son titre à {1}.", [name(state['mayor_testament']['actor']), name(state['mayor_testament']['target'])])
                  : tr('Le successeur du testament est déjà mort. Une nouvelle élection sera proposée.'),
            ),
          if (state['mayor'] != null)
            TextButton.icon(
              onPressed: () => showRoleCard(
                context,
                configuredRole(
                  'mayor',
                  edition:
                      state['mayor_edition'] as String? ??
                      ((widget.room['card_styles'] as Map?)?['mayor'] ??
                              widget.room['visual_pack'] ??
                              'classic')
                          as String,
                ),
                ambience: CardAmbience.values.firstWhere(
                  (a) =>
                      a.asset ==
                      ((widget.room['card_styles'] as Map?)?['mayor'] ??
                          widget.room['visual_pack']),
                  orElse: () => CardAmbience.classic,
                ),
              ),
              icon: const Icon(Icons.workspace_premium),
              label: Text(
                trf("Maire : {0} · Consulter sa fonction", [name(state['mayor'])]),
              ),
            ),
          if (private?['sister_ids'] is List)
            Text(
              trf("Ta sœur : {0}. Cette reconnaissance ne garantit pas son camp après une infection.", [(private!['sister_ids'] as List).map(name).join(', ')]),
            ),
          if (timed)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 12),
              child: Text(
                state['paused'] == true
                    ? tr('Chronomètre en pause')
                    : state['closed'] == true || remaining == 0
                    ? tr('Temps écoulé · Le MDJ peut poursuivre')
                    : trf("{0} secondes restantes", [(remaining / 1000).ceil()]),
              ),
            ),
          if ([
            'dawn',
            'hunter',
            'day',
            'vote_result',
            'ended',
          ].contains(phase)) ...[
            const SizedBox(height: 12),
            Text(
              (state['deaths'] as List).isEmpty
                  ? phase == 'vote_result'
                        ? tr('Personne n’est éliminé au vote.')
                        : tr('Aucun décès à annoncer.')
                  : trf("Joueurs éliminés : {0}", [(state['deaths'] as List).map(name).join(', ')]),
            ),
          ],
          if (phase == 'day')
            const Padding(
              padding: EdgeInsets.only(top: 12),
              child: LocalText(
                'Débattez ensemble. Le MDJ ouvre le vote quand le village est prêt.',
              ),
            ),
          if (phase == 'ended') ...[
            const SizedBox(height: 12),
            FilledButton.icon(
              onPressed: () => showGameHistory(
                context,
                state,
                widget.room['players'] as List,
              ),
              icon: const Icon(Icons.history_edu),
              label: const LocalText('Voir l’histoire complète de la partie'),
            ),
            for (final entry in (state['revealed_roles'] as Map).entries)
              Text(
                '${name(entry.key)} : ${configuredRole(entry.value as String).name}',
              ),
          ],
          if (phase == 'voting')
            Text(
              trf("{0} / {1} bulletins reçus · Résultats encore secrets.", [state['votes_received'] ?? 0, state['vote_eligible_count'] ?? alive.length]),
            ),
          if (state['vote_result'] is Map &&
              ['hunter', 'vote_result', 'ended'].contains(phase)) ...[
            const Divider(),
            const LocalText(
              'Résultat du scrutin',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            for (final entry
                in ((state['vote_result'] as Map)['counts'] as Map).entries)
              Text(trf("{0} : {1} voix", [name(entry.key), entry.value])),
            Text(trf("Votes blancs : {0}", [(state['vote_result'] as Map)['blank']])),
            Text(
              trf("Abstentions : {0}", [(state['vote_result'] as Map)['abstentions']]),
            ),
            Text(switch ((state['vote_result'] as Map)['reason']) {
              'tie' => tr('Égalité : aucune élimination.'),
              'blank' => tr('Le vote blanc arrive en tête : aucune élimination.'),
              'abstention' => tr('Aucun bulletin reçu : aucune élimination.'),
              'idiot_grace' =>
                trf("{0} est gracié, mais perd son droit de vote.", [name((state['vote_result'] as Map)['graced'])]),
              'scapegoat' =>
                trf("{0}, le Bouc émissaire, est éliminé à cause de l’égalité.", [name((state['vote_result'] as Map)['eliminated'])]),
              _ =>
                (state['vote_result'] as Map)['resurrected'] != null
                    ? trf("{0} est condamné, mais une vie volée lui permet de revenir après la sentence.", [name((state['vote_result'] as Map)['resurrected'])])
                    : trf("{0} est éliminé par le village.", [name((state['vote_result'] as Map)['eliminated'])]),
            }),
          ],
          if (daytime && widget.showDayChat) ...[
            const SizedBox(height: 16),
            const LocalText(
              'Discussion générale',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            Text(
              state['chat_open'] == true
                  ? tr('Discussion ouverte')
                  : tr('Discussion fermée par le MDJ'),
            ),
            ConstrainedBox(
              constraints: const BoxConstraints(maxHeight: 220),
              child: SingleChildScrollView(
                primary: false,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    for (final message
                        in (state['day_messages'] as List? ?? []))
                      Padding(
                        padding: const EdgeInsets.symmetric(vertical: 4),
                        child: Text(
                          '${name(message['author'])} : ${message['text']}',
                        ),
                      ),
                  ],
                ),
              ),
            ),
            if (widget.isHost)
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const LocalText('Autoriser le chat général'),
                value: state['chat_open'] == true,
                onChanged: widget.onChat,
              ),
            if (!widget.isHost &&
                widget.connected &&
                matching &&
                private?['alive'] == true &&
                state['chat_open'] == true) ...[
              TextField(
                controller: _message,
                maxLength: 300,
                decoration: InputDecoration(
                  labelText: tr('Message au village'),
                ),
              ),
              TextButton(
                onPressed: () {
                  if (_message.text.trim().isNotEmpty) {
                    send('day.chat', text: _message.text);
                    _message.clear();
                  }
                },
                child: const LocalText('Envoyer au village'),
              ),
            ],
            if (!widget.isHost && matching && private?['alive'] == false)
              const LocalText(
                'Tu es éliminé : tu peux suivre le débat, sans écrire ni voter.',
              ),
          ],
          if (daytime && !widget.showDayChat && widget.isHost)
            Material(
              type: MaterialType.transparency,
              child: SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const LocalText('Autoriser le chat général'),
                value: state['chat_open'] == true,
                onChanged: widget.onChat,
              ),
            ),
          if (widget.isHost) ...[
            if (!['seer', 'wolves'].contains(phase))
              for (final action
                  in (host['confirmed_selections'] as List? ?? []))
                selection(
                  '${name(action['actor'])} · ${configuredRole(action['role'] as String).name}',
                  confirmedTarget(action as Map),
                  confirmed: true,
                ),
            if (phase == 'role_reveal' || phase == 'vote_result') ...[
              const SizedBox(height: 16),
              DropdownButtonFormField<int>(
                initialValue: _seconds,
                decoration: InputDecoration(
                  labelText: tr('Durée de chaque appel'),
                ),
                items: [
                  for (final seconds in [60, 120, 180])
                    DropdownMenuItem(
                      value: seconds,
                      child: Text(trf("{0} secondes", [seconds])),
                    ),
                ],
                onChanged: (value) => setState(() => _seconds = value!),
              ),
              FilledButton.icon(
                onPressed: () => widget.onStart(_seconds),
                icon: const Icon(Icons.nights_stay),
                label: Text(
                  phase == 'vote_result'
                      ? tr('Commencer la nuit suivante')
                      : tr('Endormir le village'),
                ),
              ),
            ],
            if (phase == 'day') ...[
              DropdownButtonFormField<int>(
                initialValue: _voteSeconds,
                decoration: InputDecoration(labelText: tr('Durée du vote')),
                items: [
                  for (final seconds in [30, 60, 120, 180, 300])
                    DropdownMenuItem(
                      value: seconds,
                      child: Text(trf("{0} secondes", [seconds])),
                    ),
                ],
                onChanged: (value) => setState(() => _voteSeconds = value!),
              ),
              FilledButton.icon(
                onPressed: widget.onVote == null
                    ? null
                    : () => widget.onVote!(_voteSeconds),
                icon: const Icon(Icons.how_to_vote),
                label: Text(
                  state['mayor_election_needed'] == true
                      ? tr('Élire le Maire')
                      : tr('Ouvrir le vote du village'),
                ),
              ),
            ],
            if (timed) ...[
              OutlinedButton(
                onPressed: state['closed'] == true
                    ? null
                    : state['paused'] == true
                    ? widget.onResume
                    : widget.onPause,
                child: Text(
                  state['paused'] == true
                      ? tr('Reprendre le chronomètre')
                      : tr('Mettre en pause'),
                ),
              ),
              if (phase == 'seer')
                Column(
                  children: [
                    Text(
                      trf("Consultations reçues : {0}", [(host['visions'] as Map? ?? {}).length]),
                    ),
                    for (final entry in (host['visions'] as Map? ?? {}).entries)
                      selection(
                        name(entry.key),
                        name(entry.value['target']),
                        confirmed: true,
                      ),
                  ],
                ),
              for (final entry
                  in (host['variant_results'] as Map? ?? {}).entries) ...[
                Text(trf("Variante de {0}", [name(entry.key)])),
                variantResult(entry.value as Map),
              ],
              if (phase == 'wolves') ...[
                const LocalText('Choix privés de la meute :'),
                for (final entry
                    in (host['wolf_choices'] as Map? ?? {}).entries)
                  selection(
                    name(entry.key),
                    name(entry.value),
                    confirmed: true,
                  ),
                for (final message in (host['wolf_messages'] as List? ?? []))
                  Text('${name(message['author'])} : ${message['text']}'),
              ],
              if (phase == 'witch')
                Text(
                  trf("Sorcière : {0} · Victime de la meute : {1}", [(host['witch_done'] as List? ?? []).isEmpty ? tr('en attente') : tr('choix confirmés'), name(host['victim'])]),
                ),
              for (final poison in host['delayed_poisons'] as List? ?? [])
                Text(
                  trf("{0} : {1} · nuit {2}.", [poison['curse'] == true ? tr('Malédiction au crépuscule') : tr('Poison au réveil'), name(poison['target']), poison['due_night']]),
                ),
              if (phase == 'hunter')
                Text(
                  host['hunter_done'] == true
                      ? tr('Tir effectué.')
                      : tr('Tir en attente. À défaut de choix, poursuivre sans tir.'),
                ),
              if (![
                'seer',
                'wolves',
                'witch',
                'hunter',
                'voting',
              ].contains(phase)) ...[
                Text(
                  trf("Actions confirmées : {0}", [(host['ability_done'] as List? ?? []).where((value) => (value as String).startsWith('$phase:')).length]),
                ),
                if (phase == 'guardian')
                  Text(trf("Protection : {0}", [name(host['protected'])])),
                if (phase == 'alpha')
                  Text(trf("Seconde victime : {0}", [name(host['extra_attack'])])),
                if (phase == 'white_wolf')
                  Text(trf("Cible du Loup Blanc : {0}", [name(host['white_attack'])])),
                if (phase == 'infection')
                  Text(trf("Infection : {0}", [name(host['infection_target'])])),
              ],
            ],
            if (night) ...[
              const SizedBox(height: 12),
              const LocalText('Appels de la nuit · ordre choisi par le MDJ'),
              for (final action in (host['night_actions'] as List? ?? [])) ...[
                OutlinedButton(
                  onPressed:
                      action['available'] == true &&
                          widget.connected &&
                          widget.onCallNight != null
                      ? () => widget.onCallNight!(action['action'] as String)
                      : null,
                  child: Text(
                    '${action['label'] != null ? tr(action['label'] as String) : switch (action['action']) {
                          'seer' => tr('Appeler la Voyante'),
                          'wolves' => tr('Appeler les Loups-Garous'),
                          'witch' => tr('Appeler la Sorcière'),
                          _ => tr('Appeler ce rôle'),
                        }}${action['completed'] == true ? tr(' · terminé') : ''}',
                  ),
                ),
                if (action['reason'] != null && action['completed'] != true)
                  LocalText(action['reason'] as String),
              ],
              if (phase == 'sleep')
                FilledButton(
                  onPressed: widget.connected && widget.onFinishNight != null
                      ? () async {
                          final unfinished =
                              (host['night_actions'] as List? ?? []).any(
                                (a) => a['completed'] != true,
                              );
                          if (unfinished) {
                            final confirmed = await showDialog<bool>(
                              context: context,
                              builder: (context) => AlertDialog(
                                title: const LocalText('Terminer la nuit ?'),
                                content: const LocalText(
                                  'Certains rôles n’ont pas été appelés. Leurs actions ne seront pas exécutées cette nuit.',
                                ),
                                actions: [
                                  TextButton(
                                    onPressed: () =>
                                        Navigator.pop(context, false),
                                    child: const LocalText('Retour'),
                                  ),
                                  FilledButton(
                                    onPressed: () =>
                                        Navigator.pop(context, true),
                                    child: const LocalText('Réveiller le village'),
                                  ),
                                ],
                              ),
                            );
                            if (confirmed != true || !mounted) return;
                          }
                          widget.onFinishNight?.call();
                        }
                      : null,
                  child: const LocalText('Réveiller le village'),
                )
              else
                FilledButton(
                  onPressed: state['paused'] == true ? null : advance,
                  child: const LocalText('Terminer cet appel'),
                ),
            ],
            if (!night &&
                !['role_reveal', 'day', 'vote_result', 'ended'].contains(phase))
              FilledButton(
                onPressed: state['paused'] == true ? null : advance,
                child: Text(nextLabel),
              ),
          ] else ...[
            for (final entry in (state['unveiled_roles'] as Map? ?? {}).entries)
              Text(
                trf("Le voile se dissipe : {0} était {1}.", [name(entry.key), configuredRole(entry.value as String).name]),
              ),
            if (matching) ...[
              if (private?['sulfuron_lives'] is int)
                Card(
                  child: ListTile(
                    leading: const Icon(
                      Icons.local_fire_department,
                      color: Color(0xFFFFBB65),
                    ),
                    title: Text(
                      trf("{0} vie(s) volée(s)", [private!['sulfuron_lives']]),
                    ),
                    subtitle: Text(
                      '${private['sulfuron_bluff_ready'] == true ? tr('Bluff disponible.') : tr('Bluff en recharge jusqu’à la nuit suivante.')} ${private['edition'] == 'classic'
                          ? tr('Le vote reste mortel.')
                          : private['sulfuron_vote_used'] == true
                          ? tr('Protection au vote déjà consommée.')
                          : tr('Une vie protège aussi de votre première condamnation.')}',
                    ),
                  ),
                ),
              if (private?['variant'] is Map)
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: ExpansionTile(
                    tilePadding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 4,
                    ),
                    childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
                    leading: const Icon(Icons.auto_awesome_outlined),
                    title: Text(private!['variant']['name'] as String),
                    subtitle: const LocalText('Règles et effets de cette carte'),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                      side: const BorderSide(color: Color(0x667F7256)),
                    ),
                    collapsedShape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                      side: const BorderSide(color: Color(0x667F7256)),
                    ),
                    children: [Text(private['variant']['rules'] as String)],
                  ),
                ),
              if (private?['variant_result'] is Map)
                variantResult(private!['variant_result'] as Map),
              if (private?['veil_requested'] == true)
                const LocalText(
                  'Voile demandé. La charge sera consommée uniquement si la victime commune est dévorée.',
                ),
              if (private?['role_notice'] != null)
                Text(private!['role_notice'] as String),
              if (private?['bond_chat'] is Map)
                const LocalText(
                  'Un échange privé est disponible dans « Discussions ». Il est temporaire et sera effacé à sa fermeture.',
                ),
              if (private?['camp_label'] != null)
                Text(trf("Ton camp actuel : {0}", [private!['camp_label']])),
              if (private?['lover'] != null)
                Text(
                  trf("Ton amoureux : {0}{1}", [name(private!['lover']), private['mixed_lovers'] == true ? tr(' · Votre couple doit rester seul en vie.') : '']),
                ),
              if (private?['charmed'] == true)
                Text(
                  trf("Tu es charmé. Autres joueurs charmés : {0}", [(private!['charmed_ids'] as List? ?? []).map(name).join(', ')]),
                ),
              if (private?['peek_message'] != null)
                Text(trf("Murmure capté : {0}", [private!['peek_message']])),
              if (private?['peek_spotted'] == true)
                const LocalText('La meute a repéré votre maison.'),
              if ((private?['spotted_girls'] as List? ?? []).isNotEmpty)
                Text(
                  trf("Repérée par la meute : {0}", [(private!['spotted_girls'] as List).map(name).join(', ')]),
                ),
              if (private?['ability_submitted'] == true)
                const LocalText('Action confirmée pour cet appel.'),
              if (private?['confirmed_selection'] is Map)
                selection(
                  actorLabel,
                  confirmedTarget(private!['confirmed_selection'] as Map),
                  confirmed: true,
                ),
              if (private?['vote_right'] == false &&
                  daytime &&
                  private?['alive'] == true)
                const LocalText(
                  'Tu peux discuter, mais tu ne disposes pas du droit de vote.',
                ),
            ],
            if (canAct && private?['ability'] is Map)
              abilityPanel(private!['ability'] as Map),
            if (canAct)
              for (final ability
                  in private?['variant_abilities'] as List? ?? [])
                abilityPanel(ability as Map),
            if (!widget.connected)
              const LocalText('Reconnecte-toi pour retrouver tes actions.'),
            if (['voting', 'mayor_election'].contains(phase) && matching) ...[
              if (private?['vote_submitted'] == true)
                Text(
                  private?['vote_target'] == null
                      ? tr('Ton bulletin actuel : vote blanc.')
                      : trf("Ton bulletin actuel : {0}.", [name(private?['vote_target'])]),
                ),
              if (canVote) ...[
                DropdownButtonFormField<String>(
                  key: ValueKey('vote-${state['phase_revision']}'),
                  isExpanded: true,
                  decoration: InputDecoration(
                    labelText: tr('Ton vote'),
                    border: OutlineInputBorder(),
                  ),
                  items: [
                    const DropdownMenuItem(
                      value: '_blank',
                      child: LocalText('Vote blanc'),
                    ),
                    for (final id in alive)
                      DropdownMenuItem(value: id, child: Text(name(id))),
                  ],
                  onChanged: (value) => setState(() => _voteChoice = value),
                ),
                if (_voteChoice != null)
                  selection(
                    name(private?['id']),
                    _voteChoice == '_blank' ? tr('Vote blanc') : name(_voteChoice),
                  ),
                FilledButton(
                  onPressed: _voteChoice == null
                      ? null
                      : () => send(
                          'vote.cast',
                          target: _voteChoice == '_blank' ? null : _voteChoice,
                        ),
                  child: LocalText(
                    private?['vote_submitted'] == true
                        ? 'Modifier mon vote'
                        : 'Confirmer mon vote',
                  ),
                ),
                const LocalText(
                  'Tu peux modifier ton bulletin jusqu’à la clôture. Ne pas voter compte comme une abstention.',
                ),
              ],
            ],
            if (matching &&
                private?['vision'] is Map &&
                private?['variant_result'] == null) ...[
              const SizedBox(height: 12),
              Text(() {
                final vision = private!['vision'] as Map;
                final value = vision['kind'] == 'camp'
                    ? switch (vision['value']) {
                        'wolves' => tr('Loups-Garous'),
                        'village' => tr('Village'),
                        _ => tr('Solitaire'),
                      }
                    : configuredRole(vision['value'] as String).name;
                return trf("Vision privée : {0} — {1}", [name(vision['target']), value]);
              }()),
            ],
            if (canAct && phase == 'seer' && private?['role'] == 'seer') ...[
              choose(
                'Qui observer ?',
                targets,
                _target,
                (id) => setState(() => _target = id),
              ),
              FilledButton(
                onPressed: _target == null
                    ? null
                    : () => send('seer.inspect', target: _target),
                child: const LocalText('Confirmer ma vision'),
              ),
            ],
            if (matching &&
                (private?['is_pack'] == true ||
                    private?['role'] == 'werewolf') &&
                phase == 'wolves' &&
                private?['alive'] == true) ...[
              const SizedBox(height: 12),
              const LocalText('Espace privé de la meute'),
              Text(
                trf("Meute : {0}", [(private!['pack'] as List).map(name).join(', ')]),
              ),
              for (final entry in (private['choices'] as Map).entries)
                selection(name(entry.key), name(entry.value), confirmed: true),
              for (final id in (private['pack'] as List))
                if (!(private['choices'] as Map).containsKey(id))
                  Text(trf("{0} → en attente de confirmation", [name(id)])),
              if (canAct) ...[
                choose(
                  'Victime proposée',
                  targets
                      .where((id) => !(private['pack'] as List).contains(id))
                      .toList(),
                  _target,
                  (id) => setState(() => _target = id),
                ),
                FilledButton(
                  onPressed: _target == null
                      ? null
                      : () => send('wolves.choose', target: _target),
                  child: const LocalText('Confirmer ce choix'),
                ),
                const LocalText(
                  'Tous les loups vivants doivent confirmer la même cible.',
                ),
                for (final message in (private['messages'] as List))
                  Text('${name(message['author'])} : ${message['text']}'),
                TextField(
                  controller: _message,
                  maxLength: 300,
                  decoration: InputDecoration(
                    labelText: tr('Message à la meute'),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    if (_message.text.trim().isNotEmpty) {
                      send('wolves.chat', text: _message.text);
                      _message.clear();
                    }
                  },
                  child: const LocalText('Envoyer à la meute'),
                ),
              ],
            ],
            if (canAct && phase == 'witch' && private?['role'] == 'witch') ...[
              const SizedBox(height: 12),
              Text(
                private!['life_available'] == true
                    ? trf("Victime des loups : {0}", [name(private['victim'])])
                    : tr('Potion de vie consommée : la victime reste secrète.'),
              ),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const LocalText('Utiliser la potion de vie'),
                value: _save,
                onChanged:
                    private['life_available'] == true &&
                        private['save_blocked'] != true &&
                        private['victim'] != null
                    ? (value) => setState(() => _save = value)
                    : null,
              ),
              if (private['death_available'] == true)
                choose(
                  'Potion de mort (facultative)',
                  alive,
                  _kill,
                  (id) => setState(() => _kill = id),
                  optional: true,
                )
              else
                const LocalText('Potion de mort déjà consommée.'),
              FilledButton(
                onPressed: () =>
                    send('witch.potions', save: _save, kill: _kill),
                child: const LocalText('Confirmer mes potions ou passer'),
              ),
            ],
            if (canAct && phase == 'hunter') ...[
              choose(
                'Dernière cible',
                targets,
                _target,
                (id) => setState(() => _target = id),
              ),
              FilledButton(
                onPressed: _target == null
                    ? null
                    : () => send('hunter.shoot', target: _target),
                child: const LocalText('Confirmer mon dernier tir'),
              ),
            ],
            if (!canAct &&
                !['day', 'voting', 'vote_result', 'ended'].contains(phase))
              const Padding(
                padding: EdgeInsets.only(top: 12),
                child: LocalText(
                  'Patiente pendant cet appel. Le MDJ dirige la suite.',
                ),
              ),
          ],
        ]),
      ),
    );
  }
}
