import 'dart:math';
import 'dart:collection';
import 'village_weather.dart';
import 'role_rules.dart';
import 'narration_lines.g.dart';
import 'chat_stickers.g.dart';
import 'card_variants.dart';
part 'night_roles.dart';
part 'night_variants.dart';
part 'night_expanded_variants.dart';
part 'night_predator_variants.dart';
part 'night_solitary_variants.dart';
part 'night_village_variants.dart';
part 'night_voting_variants.dart';
part 'night_bond_variants.dart';
part 'night_sulfuron.dart';
part 'night_spirits.dart';

/// Moteur autoritaire, indépendant du transport et de Flutter.
class NightGame {
  NightGame(
    Map<String, String> roles, {
    this.spiritMode = false,
    this.spiritBots = const {},
    this.campOnly = false,
    this.revealOnDeath = true,
    this.revealRescuer = false,
    this.electMayor = false,
    this.mayorEdition = 'classic',
    Map<String, String> editions = const {},
    DateTime Function()? clock,
    int Function(int)? weatherDraw,
    int Function(int)? chanceDraw,
    List<String>? sentenceOptions,
  }) : _roles = Map.of(roles),
       sentenceOptions = List.unmodifiable(sentenceOptions ?? sentences),
       alive = roles.keys.toSet(),
       _clock = clock ?? (() => DateTime.now().toUtc()),
       _weatherDraw = weatherDraw ?? Random.secure().nextInt,
       _chanceDraw = chanceDraw ?? Random.secure().nextInt {
    _recordNarration('role_reveal');
    for (final id in roles.keys) {
      final edition = editions[id] ?? 'classic';
      if (!cardEditions.contains(edition))
        throw ArgumentError('Édition inconnue.');
      _editions[id] = edition;
      _cardTokens[id] = 'card:$id';
    }
    _log('deal', {'roles': Map.of(_roles), 'editions': Map.of(_editions)});
    final sisters = roles.values.where((r) => r == 'sisters').length;
    if (!cardEditions.contains(mayorEdition))
      throw ArgumentError('Édition du Maire inconnue.');
    if (sisters != 0 && sisters != 2)
      throw ArgumentError(
        'Les Deux Sœurs se jouent ensemble, avec exactement deux cartes.',
      );
  }

  final Map<String, String> _roles;
  final Map<String, String> _editions = {}, _cardTokens = {};
  String editionOf(String id) => _editions[id] ?? 'classic';
  final Set<String> _variantSpent = {}, _veilRequests = {};
  final Map<String, Map<String, dynamic>> _variantInfo = {};
  final Map<String, List<String>> _metaPeek = {};
  final Map<String, int> _veiledUntil = {};
  final Map<String, Map<String, String>> _deathOrigins = {};
  String _guardMode = 'normal';
  String? _guardActor;
  final List<String> sentenceOptions;
  Map<String, String> get roles => UnmodifiableMapView(_roles);
  final _RoleState _extra = _RoleState();
  final _ExpandedVariantState _expanded = _ExpandedVariantState();
  final _SulfuronState _sulfuron = _SulfuronState();
  final int Function(int) _chanceDraw;
  final Set<String> alive;
  final bool spiritMode;
  final Set<String> spiritBots;
  final _spirits = _Spirits();
  bool isSpirit(String id) => spiritMode && roles.containsKey(id) &&
      !alive.contains(id) && phase != 'ended' && id != _hunter &&
      !_extra.hunters.contains(id) && id != _pendingMayor && id != _extra.scapegoat;
  final bool campOnly;
  final bool revealOnDeath;
  final bool revealRescuer;
  final List<Map<String, dynamic>> _rescues = [];
  String? _rescuer;
  final bool electMayor;
  final String mayorEdition;
  final List<Map<String, dynamic>> _deathEvents = [];
  String _deathBatch = 'night-0';
  final List<Map<String, dynamic>> _history = [];
  final _reactions = <String, Map<String, dynamic>>{};
  final _lastReaction = <String, DateTime>{};
  int _reactionSequence = 0;
  List<Map<String, dynamic>> _visibleReactions(String channel) => [
    for (final r in _reactions.values)
      if (r['channel'] == channel &&
          r['revision'] == revision &&
          (_clock().difference(r['at'] as DateTime).inMilliseconds < 4000))
        {
          'id': r['id'],
          'author': r['author'],
          'sticker': r['sticker'],
          'remaining_ms':
              (4000 - _clock().difference(r['at'] as DateTime).inMilliseconds)
                  .clamp(0, 4000),
        },
  ];

  /// Authoritative media access; infection and metamorphosis use current camps.
  Map<String, dynamic> voiceAccess(String id, {bool host = false}) {
    if (closed || paused) return {'channel': null, 'publish': false};
    final day = [
      'day',
      'mayor_election',
      'voting',
      'vote_result',
    ].contains(phase);
    if (phase == 'wolves') {
      if (host || alive.contains(id) && _isWolf(id)) {
        return {
          'channel': 'wolves',
          'publish': host || remainingMilliseconds > 0,
        };
      }
      return {'channel': null, 'publish': false};
    }
    return {
      'channel': day ? 'village' : 'narrator',
      'publish': host || day && chatOpen && alive.contains(id),
    };
  }

  void _log(String kind, Map<String, dynamic> details) {
    _history.add({
      'kind': kind,
      'night': night,
      'phase': phase,
      'at': _clock().toIso8601String(),
      ...details,
    });
  }

  Map<String, dynamic>? _sentence;
  static const sentences = [
    'Guillotine',
    'Pilori',
    'Bannissement',
    'Cachot',
    'Échafaud',
    'Exil',
    'Jugement',
    'Gibet',
  ];

  int get sentenceRemaining => _sentence == null
      ? 0
      : (DateTime.parse(_sentence!['started_at'] as String)
                .add(const Duration(milliseconds: 4500))
                .difference(_clock())
                .inMilliseconds)
            .clamp(0, 4500);

  void validateSpinSentence() {
    if (_voteSummary?['eliminated'] == null ||
        ![
          'hunter',
          'scapegoat',
          'mayor_succession',
          'vote_result',
          'ended',
        ].contains(phase)) {
      throw StateError(
        'Une sentence est réservée à un joueur éliminé par le vote.',
      );
    }
    if (_sentence != null) throw StateError('La sentence est déjà tirée.');
  }

  void spinSentence(int index) {
    validateSpinSentence();
    if (index < 0 || index >= sentenceOptions.length)
      throw ArgumentError('Sentence inconnue.');
    _sentence = {
      'id': 'sentence-$night',
      'target': _voteSummary!['eliminated'],
      'index': index,
      'label': sentenceOptions[index],
      'started_at': _clock().toIso8601String(),
      'duration_ms': 4500,
    };
    _log('sentence', {
      'target': _sentence!['target'],
      'label': sentenceOptions[index],
    });
  }

  void _recordDeath(
    String id,
    String cause,
    Iterable<String> simultaneousDeaths, {
    String? devourPredator,
  }) {
    _log('death', {
      'target': id,
      'cause': cause,
      'role': roles[id],
      'edition': editionOf(id),
      'camp': _camp(id),
      if (devourPredator != null) 'devour_predator': devourPredator,
      if (cause == 'night') 'pack_ids': alive.where(_isWolf).toList(),
      ...?_deathOrigins[id],
    });
    final burnedCard = _sulfuronVictimDied(id, cause, simultaneousDeaths);
    _deathEvents.add({
      'id': 'death-${_deathEvents.length + 1}',
      'player': id,
      'cause': cause,
      'night': night,
      'was_mayor': _pendingMayor == id || _mayor == id,
      'batch': _deathBatch,
      if (devourPredator != null) 'devour_predator': devourPredator,
      if (burnedCard != null) ...{
        'effect': 'sulfuron_fire',
        'sulfuron_card': burnedCard,
      },
    });
  }

  final DateTime Function() _clock;
  String phase = 'role_reveal';
  String? _sleepNarration;
  final List<Map<String, dynamic>> _narrationEvents = [];
  void _recordNarration(String cue) {
    if (!mdjNarrationLines.containsKey(cue)) return;
    _narrationEvents.add({
      'revision': revision,
      'cue': 'mdj_$cue.wav',
      'text': mdjNarrationLines[cue],
    });
    if (_narrationEvents.length > 32) _narrationEvents.removeAt(0);
  }

  int revision = 0;
  int night = 0;
  final int Function(int) _weatherDraw;
  String _nightWeather = 'clear';
  int _weatherSeed = 0;
  DateTime? _weatherStarted;

  Map<String, dynamic> get _publicWeather {
    final nighttime = _atNight;
    final weather = VillageWeather(
      kind: nighttime ? _nightWeather : 'clear',
      seed: _weatherSeed,
      night: night,
      rainbow: !nighttime && night > 0 && _nightWeather != 'clear',
    );
    return {
      'kind': weather.kind,
      'seed': weather.seed,
      'night': night,
      'rainbow': weather.rainbow,
      'elapsed_ms': _weatherStarted == null
          ? 0
          : _clock()
                .difference(_weatherStarted!)
                .inMilliseconds
                .clamp(0, 1 << 40),
    };
  }

  int durationSeconds = 120;
  DateTime? deadline;
  int? _pausedMilliseconds;
  bool closed = false;
  String? winner;
  final Map<String, String> _wolfChoices = {};
  final List<Map<String, String>> _wolfMessages = [];
  final Map<String, DateTime> _lastMessage = {};
  final Map<String, Map<String, String>> _visions = {};
  final Set<String> _witchDone = {};
  final Set<String> _nightCompleted = {};
  bool get _atNight => phase == 'sleep' || _nightCalls.containsKey(phase);
  bool _hasLivingRole(String role) =>
      alive.any((id) => roles[id] == role && _powerEnabled(id));
  List<Map<String, dynamic>> get nightActions => _buildNightActions();

  void callNight(String action) {
    if (phase != 'sleep' ||
        !nightActions.any(
          (a) => a['action'] == action && a['available'] == true,
        )) {
      throw StateError('Cet appel nocturne n’est pas disponible.');
    }
    if (action == 'sisters')
      _recognizedSisters.addAll(
        roles.keys.where((id) => roles[id] == 'sisters'),
      );
    _enter(action);
    if (action == 'sulfuron') _openSulfuronCall();
    _openInitialLoversMeeting(action);
  }

  void finishNight() {
    if (phase != 'sleep')
      throw StateError(
        'Terminez l’appel en cours avant de réveiller le village.',
      );
    _dawn();
  }

  final Set<String> _lifeSpent = {};
  final Set<String> _deathSpent = {};
  String? _attack;
  String? _poison;
  bool _saved = false;
  String? _hunter;
  bool _hunterDone = false;
  List<String> deaths = [];
  final Map<String, String?> _votes = {};
  String? _mayor, _pendingMayor;
  int _mayorElectionNight = -1;
  final Map<String, String?> _mayorBallots = {};
  final Set<String> _recognizedSisters = {};
  final List<Map<String, String>> _dayMessages = [];
  int _messageSequence = 0;
  Map<String, dynamic>? _voteSummary;
  bool chatOpen = true;
  int _chatEpoch = 0;
  bool get _councilChat =>
      ['mayor_election', 'voting', 'mediation'].contains(phase);
  bool get _publicChatAvailable => phase != 'ended';
  String _afterReactions = 'day';
  bool _dayComplete = false;

  void startVote({int seconds = 120}) {
    if (phase != 'day')
      throw StateError('Le vote se lance uniquement pendant le débat.');
    if (seconds < 15 || seconds > 600)
      throw ArgumentError('Durée entre 15 et 600 secondes.');
    _votes.clear();
    // A fresh council starts here. Keep its discussion after the ballot and
    // throughout the next night, until the next council is called.
    _dayMessages.clear();
    _chatEpoch++;
    chatOpen = true;
    deaths = [];
    _deathBatch = 'vote-$night';
    _expanded.voteSeconds = seconds;
    _voteSummary = null;
    if (electMayor && _mayor == null && _mayorElectionNight != night) {
      _mayorElectionNight = night;
      _mayorBallots.clear();
      _enter('mayor_election');
    } else {
      _enter('voting');
    }
    deadline = _clock().add(Duration(seconds: seconds));
  }

  void setChatOpen(bool value) {
    if (!_publicChatAvailable) throw StateError('La partie est terminée.');
    chatOpen = value;
  }

  bool get paused => _pausedMilliseconds != null;
  bool get timed =>
      (_atNight && phase != 'sleep') ||
      [
        'hunter',
        'scapegoat',
        'voting',
        'mayor_election',
        'mayor_succession',
        'mediation',
      ].contains(phase);
  int get remainingMilliseconds => paused
      ? _pausedMilliseconds!
      : deadline == null
      ? 0
      : deadline!.difference(_clock()).inMilliseconds.clamp(0, 3600000);

  String get announcement =>
      _sleepNarration ??
      mdjNarrationLines[phase] ??
      switch (phase) {
        'role_reveal' => 'Découvrez votre rôle à l’abri des regards.',
        'sleep' => 'Le village s’endort. Fermez les yeux…',
        'seer' =>
          'Voyante, ouvre les yeux. Quelle identité souhaites-tu découvrir ?',
        'wolves' => 'Loups-Garous, réveillez-vous. Quelle sera votre victime ?',
        'witch' =>
          'Les loups se rendorment. Sorcière, réveille-toi et prépare tes potions.',
        'dawn' =>
          'Le jour se lève. Le village découvre les événements de la nuit.',
        'hunter' => 'Chasseur, ton dernier souffle te laisse un dernier tir.',
        'day' => 'Le village est réveillé. Place au débat.',
        'voting' =>
          'Le village vote. Désignez un joueur ou choisissez le vote blanc.',
        'mediation' =>
          'Le scrutin est à égalité. Le Médiateur choisit un second vote sans son bulletin ou accepte son sacrifice.',
        'vote_result' =>
          'Le scrutin est terminé. Le village découvre le résultat.',
        'ended' => _victoryAnnouncement(),
        _ => _extraAnnouncement(),
      };

  Map<String, dynamic> get publicState => {
    'sulfuron_events': [for (final e in _sulfuron.publicEvents) Map.of(e)],
    ..._expandedPublic,
    'mayor': _mayor,
    'mayor_edition': mayorEdition,
    'mayor_election_needed':
        electMayor && _mayor == null && _mayorElectionNight != night,
    if (phase == 'mayor_election')
      'election_votes_received': _mayorBallots.length,
    'narration_events': [for (final e in _narrationEvents) Map.of(e)],
    if (phase == 'ended')
      'history': [for (final event in _history) _copyHistory(event)],
    if (phase == 'ended')
      'dealt_roles': Map.of(
        _history.firstWhere((e) => e['kind'] == 'deal')['roles'] as Map,
      ),
    'phase': phase,
    'phase_revision': revision,
    'night': night,
    'is_night': _atNight,
    'timed': timed,
    'announcement': announcement,
    'night_menu': phase == 'sleep' && _nightCompleted.isNotEmpty,
    'weather': _publicWeather,
    'deadline': deadline?.toIso8601String(),
    'paused': paused,
    'remaining_ms': remainingMilliseconds,
    'closed': closed,
    'alive_ids': alive.toList(),
    'deaths': List<String>.of(deaths),
    'winner': winner,
    'winner_ids': List<String>.of(_extra.winners),
    'village_powers_lost': _extra.villagePowersLost,
    'chat_open': chatOpen,
    'chat_epoch': _chatEpoch,
    'chat_context': _councilChat ? 'council' : 'free',
    'day_messages': [for (final message in _dayMessages) Map.of(message)],
    if (['day', 'mayor_election', 'voting', 'vote_result'].contains(phase))
      'reactions': _visibleReactions('day'),
    if (phase == 'voting') 'votes_received': _votes.length,
    'vote_eligible_count': _eligibleVoters.length,
    if (_voteSummary != null) 'vote_result': Map.of(_voteSummary!),
    'reveal_roles_on_death': revealOnDeath,
    'revealed_editions': {
      for (final entry in roles.entries)
        if (phase == 'ended' ||
            revealOnDeath &&
                !alive.contains(entry.key) &&
                !_roleVeiled(entry.key) ||
            _extra.gracedIdiots.contains(entry.key))
          entry.key: editionOf(entry.key),
    },
    'sentence_options': sentenceOptions,
    'death_batch': _deathBatch,
    'death_events': [
      for (final event in _deathEvents)
        {
          ...event,
          if ((revealOnDeath && !_roleVeiled(event['player'] as String)) ||
              phase == 'ended') ...{
            'role': roles[event['player']],
            'edition': editionOf(event['player'] as String),
          },
          if (_roleVeiled(event['player'] as String) && phase != 'ended')
            'veiled': true,
        },
    ],
    if (revealOnDeath)
      'unveiled_roles': {
        for (final id in _veiledUntil.keys)
          if (!_roleVeiled(id)) id: roles[id],
      },
    if (_sentence != null)
      'sentence': {..._sentence!, 'remaining_ms': sentenceRemaining},
    if (phase == 'ended' || revealOnDeath || _extra.gracedIdiots.isNotEmpty)
      'revealed_roles': {
        for (final entry in roles.entries)
          if (phase == 'ended' ||
              (revealOnDeath &&
                  !alive.contains(entry.key) &&
                  !_roleVeiled(entry.key)) ||
              _extra.gracedIdiots.contains(entry.key))
            entry.key: entry.value,
      },
  };

  Map<String, dynamic> privateState(String id) {
    final role = roles[id];
    final canAct =
        alive.contains(id) && !closed && !paused && remainingMilliseconds > 0;
    return {
      ..._sulfuronPrivate(id),
      if (isSpirit(id)) 'spirits': _spiritView(id),
      if (_latestSelection(id) != null)
        'confirmed_selection': _latestSelection(id),
      'id': id,
      'rescues': [
        for (final rescue in _rescues)
          if (rescue['player'] == id)
            {
              'id': rescue['id'],
              'night': rescue['night'],
              if (revealRescuer) 'rescuer': rescue['rescuer'],
            },
      ],
      'role': role,
      'phase_revision': revision,
      'alive': alive.contains(id),
      'can_vote':
          ['voting', 'mayor_election'].contains(phase) &&
          canAct &&
          _eligibleVoters.contains(id),
      if (roles[id] == 'sisters' && _recognizedSisters.contains(id))
        'sister_ids': _recognizedSisters.where((other) => other != id).toList(),
      if (phase == 'mayor_election') ...{
        'vote_submitted': _mayorBallots.containsKey(id),
        'vote_target': _mayorBallots[id],
      },
      if (['voting', 'vote_result'].contains(phase)) ...{
        'vote_submitted': _votes.containsKey(id),
        'vote_target': _votes[id],
      },
      'can_act':
          (phase == 'seer' && role == 'seer' && !_visions.containsKey(id) ||
                  phase == 'wolves' && _isWolf(id) ||
                  phase == 'witch' &&
                      role == 'witch' &&
                      !_witchDone.contains(id)) &&
              canAct &&
              _powerEnabled(id) ||
          phase == 'hunter' &&
              _hunter == id &&
              !_hunterDone &&
              !closed &&
              !paused &&
              remainingMilliseconds > 0,
      if (role == 'seer' && _visions[id] != null)
        'vision': Map.of(_visions[id]!),
      if (_isWolf(id) && alive.contains(id)) ...{
        'pack': [
          for (final entry in roles.entries)
            if (_isWolf(entry.key) && alive.contains(entry.key)) entry.key,
        ],
        if (phase == 'wolves') 'choices': Map.of(_wolfChoices),
        if (phase == 'wolves')
          'messages': [for (final message in _wolfMessages) Map.of(message)],
        if (phase == 'wolves') 'reactions': _visibleReactions('wolves'),
      },
      if (role == 'witch') ...{
        'life_available': !_lifeSpent.contains(id),
        'death_available': !_deathSpent.contains(id),
        'submitted': _witchDone.contains(id),
        if (phase == 'witch' && alive.contains(id) && !_lifeSpent.contains(id))
          'victim': _attack,
      },
      if (phase == 'hunter' && _hunter == id) 'hunter_done': _hunterDone,
      ..._additionalPrivate(id, canAct),
    };
  }

  Map<String, dynamic> get hostState => {
    if (spiritMode && phase == 'ended') 'spirit_bonus': _spiritBonus(),
    // Host-only scheduling information; never includes secret choices in public state.
    'pending_action_ids': [
      for (final id in roles.keys)
        if (privateState(id)['can_vote'] == true &&
                privateState(id)['vote_submitted'] != true ||
            privateState(id)['can_act'] == true &&
                (phase != 'wolves' || !_wolfChoices.containsKey(id)))
          id,
    ],
    ..._expandedHost,
    'confirmed_selections': [
      for (final id in roles.keys)
        if (_latestSelection(id) != null) _latestSelection(id),
    ],
    ..._additionalHost,
    if (_atNight) 'night_actions': nightActions,
    'wolf_messages': [for (final message in _wolfMessages) Map.of(message)],
    'wolf_reactions': _visibleReactions('wolves'),
    'wolf_choices': Map.of(_wolfChoices),
    'victim': _attack,
    'visions': {
      for (final entry in _visions.entries) entry.key: Map.of(entry.value),
    },
    'witch_done': _witchDone.toList(),
    'saved': _saved,
    'potion_used': _saved || _poison != null,
    'poison': _poison,
    'pending_hunter': _hunter,
    'hunter_done': _hunterDone,
    'life_spent': _lifeSpent.toList(),
    'death_spent': _deathSpent.toList(),
  };

  void startNight({int seconds = 120}) {
    validateStartNight(seconds: seconds);
    _startNightUnchecked(seconds);
  }

  void validateStartNight({int seconds = 120}) {
    if (sentenceRemaining > 0)
      throw StateError('Patientez pendant la roue des sentences.');
    if (phase != 'role_reveal' && !(phase == 'vote_result' && _dayComplete))
      throw StateError('La nuit ne peut pas commencer ici.');
    if (seconds < 15 || seconds > 600)
      throw ArgumentError('Durée entre 15 et 600 secondes.');
  }

  void _startNightUnchecked(int seconds) {
    durationSeconds = seconds;
    night++;
    _deathBatch = 'night-$night';
    _startExtraNight();
    final weatherRoll = _weatherDraw(100);
    _nightWeather = weatherRoll < 18
        ? 'storm'
        : weatherRoll < 45
        ? 'rain'
        : 'clear';
    _weatherSeed = _weatherDraw(1 << 30);
    _weatherStarted = _clock();
    _wolfChoices.clear();
    _visions.clear();
    _witchDone.clear();
    _nightCompleted.clear();
    deaths = [];
    _wolfMessages.clear();
    _lastMessage.clear();
    _attack = null;
    _poison = null;
    _saved = false;
    _hunter = null;
    _hunterDone = false;
    _dayComplete = false;
    _votes.clear();
    _voteSummary = null;
    _sentence = null;
    if (!_resolveTwilightPoisons()) _enter('sleep');
  }

  void _enter(String value) {
    if (value != phase && ['lovers', 'sisters'].contains(phase)) {
      _expanded.bondChats.clear();
    }
    final closing =
        value == 'sleep' && mdjNarrationLines.containsKey('close_$phase')
        ? 'close_$phase'
        : null;
    _sleepNarration = closing == null ? null : mdjNarrationLines[closing];
    phase = value;
    _revealCall(value);
    _log('phase', {'label': announcement});
    revision++;
    _recordNarration(closing ?? value);
    closed = false;
    _pausedMilliseconds = null;
    deadline = timed
        ? _clock().add(
            Duration(seconds: phase == 'hunter' ? 60 : durationSeconds),
          )
        : null;
  }

  bool expire() {
    if (timed && !paused && !closed && remainingMilliseconds == 0) {
      closed = true;
      return true;
    }
    return false;
  }

  void pause() {
    expire();
    if (!timed || paused || closed)
      throw StateError('Cet appel ne peut pas être suspendu.');
    _pausedMilliseconds = remainingMilliseconds;
    deadline = null;
  }

  void resume() {
    if (!paused) throw StateError('Le chronomètre n’est pas suspendu.');
    deadline = _clock().add(Duration(milliseconds: _pausedMilliseconds!));
    _pausedMilliseconds = null;
  }

  void advance() {
    if (sentenceRemaining > 0)
      throw StateError('Patientez pendant la roue des sentences.');
    if (paused)
      throw StateError('Reprenez le chronomètre avant de poursuivre.');
    switch (phase) {
      case 'sleep':
        throw StateError(
          'Choisissez un appel nocturne ou réveillez le village.',
        );
      case 'seer':
        _nightCompleted.add('seer');
        _enter('sleep');
      case 'sisters':
        _recognizedSisters.addAll(
          roles.keys.where((id) => roles[id] == 'sisters'),
        );
        _nightCompleted.add('sisters');
        _enter('sleep');
      case 'wolves':
        final wolves = alive.where(_isWolf).toList();
        final targets = wolves.map((id) => _wolfChoices[id]).toSet();
        _attack =
            wolves.isNotEmpty && targets.length == 1 && targets.single != null
            ? targets.single
            : null;
        _countNightTarget(_attack);
        _attack = _redirectSisterAttack(_attack);
        if (_guardBlocksPack(_attack)) {
          _log('effect', {
            'effect': 'protected',
            'target': _attack,
            'actor': _guardActor,
          });
          _attack = null;
        }
        if (_consumeHunterWard(_attack)) _attack = null;
        _nightCompleted.add('wolves');
        _wolfMessages.clear();
        _enter('sleep');
      case 'witch':
        _nightCompleted.add('witch');
        _enter('sleep');
      case 'dawn':
        _beginReactions();
      case 'hunter':
        _hunter = null;
        _hunterDone = false;
        _beginReactions();
      case 'scapegoat':
        _extra.scapegoat = null;
        _beginReactions();
      case 'voting':
        _resolveVote();
      case 'mayor_election':
        final counts = <String, int>{};
        for (final target in _mayorBallots.values) {
          if (target != null && alive.contains(target))
            counts[target] = (counts[target] ?? 0) + 1;
        }
        final best = counts.isEmpty ? 0 : counts.values.reduce(max);
        final leaders = counts.keys.where((id) => counts[id] == best).toList();
        if (leaders.length == 1) _mayor = leaders.single;
        _log('mayor_election', {
          'target': _mayor,
          'ballots': Map.of(_mayorBallots),
          'counts': counts,
        });
        _enter('day');
      case 'mayor_succession':
        _pendingMayor = null;
        _beginReactions();
      case 'mediation':
        _acceptMediation();
      default:
        if (_nightCalls.containsKey(phase)) {
          _nightCompleted.add(phase);
          _enter('sleep');
        } else {
          throw StateError('Aucune transition disponible.');
        }
    }
  }

  void _dawn() {
    _afterReactions = 'day';
    _deathBatch = 'night-$night';
    deaths = [];
    _resolveExtraDeaths();
    _enter('dawn');
  }

  void _finish() {
    _resolveVictory();
    _enter(winner == null ? _afterReactions : 'ended');
  }

  void _resolveVote() {
    _deathBatch = 'vote-$night';
    final eligible = _eligibleVoters.length;
    final counts = <String, int>{};
    var blank = 0;
    for (final ballot in _votes.entries) {
      final target = ballot.value;
      if (target == null) {
        blank++;
      } else {
        counts[target] = (counts[target] ?? 0) + _ballotWeight(ballot.key);
      }
    }
    final best = [blank, ...counts.values].reduce((a, b) => a > b ? a : b);
    final leaders = counts.entries
        .where((entry) => entry.value == best)
        .map((entry) => entry.key)
        .toList();
    final blankLeads = blank == best;
    final tie = leaders.length + (blankLeads ? 1 : 0) > 1;
    var eliminated = best > 0 && !blankLeads && !tie ? leaders.single : null;
    var reason = best == 0
        ? 'abstention'
        : tie
        ? 'tie'
        : blankLeads
        ? 'blank'
        : 'elimination';
    final goat = alive
        .where((id) => roles[id] == 'scapegoat' && _powerEnabled(id))
        .firstOrNull;
    if (best > 0 && tie && _interceptTie(goat, counts, blank, eligible)) return;
    if (best > 0 && tie && goat != null) {
      eliminated = goat;
      reason = 'scapegoat';
    }
    final graced =
        eliminated != null &&
            roles[eliminated] == 'idiot' &&
            _powerEnabled(eliminated) &&
            !_extra.gracedIdiots.contains(eliminated)
        ? eliminated
        : null;
    if (graced != null) {
      _extra.gracedIdiots.add(graced);
      eliminated = null;
      reason = 'idiot_grace';
    }
    _voteSummary = {
      'counts': counts,
      'blank': blank,
      'abstentions': eligible - _votes.length,
      'eligible': eligible,
      'cast': _votes.length,
      'eliminated': eliminated,
      'reason': reason,
      if (graced != null) 'graced': graced,
    };
    _log('vote_result', {
      ..._voteSummary!,
      'ballots': Map.of(_votes),
      'abstained': _eligibleVoters
          .where((id) => !_votes.containsKey(id))
          .toList(),
    });
    _resolveAngelVote(eliminated);
    deaths = [];
    _cancelCursesAfterVote(eliminated);
    if (eliminated != null) _kill({eliminated: 'vote'});
    _hunterDone = false;
    _dayComplete = true;
    _afterReactions = 'vote_result';
    _finishVoteVariants();
    _sulfuron.stakes.removeWhere(
      (_, stake) => stake.vote <= _expanded.voteRounds,
    );
    _beginReactions();
  }

  void act(String id, Map<String, dynamic> action) {
    if (action['action'] is String && (action['action'] as String).startsWith('spirit.')) {
      _spiritAction(id,action);
      return;
    }
    final event = <String, dynamic>{
      'kind': 'action',
      'night': night,
      'phase': phase,
      'phase_revision': revision,
      'at': _clock().toIso8601String(),
      'actor': id,
      'edition': editionOf(id),
      'camp': _camp(id),
      'role': roles[id],
      if (action['target'] is String)
        'target_camp': _camp(action['target'] as String),
      for (final key in ['action', 'target', 'targets', 'save', 'kill'])
        if (action.containsKey(key))
          key: action[key] is List ? List.of(action[key]) : action[key],
      if (action['action'] == 'witch.potions') 'victim': _attack,
    };
    final position = _history.length;
    _act(id, action);
    _countAcceptedNightAction(id, action);
    if (_variantInfo[id] != null &&
        [
          'seer.compare',
          'seer.double',
          'metamorph.peek',
          'wolves.scent',
        ].contains(action['action']))
      event['result'] = _copyHistory(_variantInfo[id]);
    // Record only accepted commands, never chat contents or failed attempts.
    if (!(action['action'] as String).endsWith('.chat') &&
        action['action'] != 'reaction.send') {
      if (action['action'] == 'seer.inspect')
        event['vision'] = Map.of(_visions[id]!);
      if (action['action'] == 'metamorph.swap') {
        event['new_roles'] = {
          for (final target in action['targets'] as List) target: roles[target],
        };
      }
      if (action['action'] == 'little_girl.peek') {
        event['spotted'] = _extra.spotted.contains(id);
      }
      _history.insert(position, event);
    }
  }

  dynamic _copyHistory(dynamic value) => value is Map
      ? {for (final e in value.entries) e.key: _copyHistory(e.value)}
      : value is List
      ? value.map(_copyHistory).toList()
      : value;

  Map<String, dynamic>? _latestSelection(String id) {
    final event = _history.reversed
        .where(
          (e) =>
              e['kind'] == 'action' &&
              e['actor'] == id &&
              e['phase_revision'] == revision,
        )
        .firstOrNull;
    return event == null
        ? null
        : Map<String, dynamic>.from(_copyHistory(event) as Map);
  }

  void _act(String id, Map<String, dynamic> action) {
    expire();
    if (action['action'] == 'reaction.send') {
      final day = [
        'day',
        'mayor_election',
        'voting',
        'vote_result',
      ].contains(phase);
      if (action['phase_revision'] != revision ||
          closed ||
          paused ||
          !alive.contains(id) ||
          !(day && chatOpen ||
              phase == 'wolves' && _isWolf(id) && remainingMilliseconds > 0)) {
        throw StateError('Les réactions sont fermées pour vous.');
      }
      final sticker = action['text'];
      if (sticker is! String || stickerFromMessage(sticker) == null) {
        throw ArgumentError('Choisissez un sticker du village.');
      }
      final now = _clock();
      if (_lastReaction[id] != null &&
          now.difference(_lastReaction[id]!).inSeconds < 5) {
        throw StateError('Patientez cinq secondes entre deux réactions.');
      }
      _lastReaction[id] = now;
      _reactions[id] = {
        'id': 'reaction-${++_reactionSequence}',
        'author': id,
        'sticker': stickerFromMessage(sticker)!.id,
        'at': now,
        'revision': revision,
        'channel': day ? 'day' : 'wolves',
      };
      return;
    }
    if (action['action'] == 'day.chat') {
      if (action['phase_revision'] != revision ||
          !alive.contains(id) ||
          !_publicChatAvailable ||
          paused ||
          !chatOpen) {
        throw StateError('Le chat général est fermé pour vous.');
      }
      _chat(
        id,
        action['text'],
        _dayMessages,
        replyTo: action['reply_to'],
        context: _councilChat ? 'council' : 'free',
      );
      return;
    }
    if (!timed &&
        action['phase_revision'] == revision &&
        !paused &&
        !closed &&
        _actExpanded(id, action))
      return;
    if (action['phase_revision'] != revision ||
        paused ||
        closed ||
        !timed ||
        remainingMilliseconds == 0) {
      throw StateError('Cet appel est terminé ou suspendu.');
    }
    final role = roles[id];
    final target = action['target'];
    if (phase == 'mayor_succession' &&
        _pendingMayor == id &&
        action['action'] == 'mayor.succeed') {
      final targets = action['targets'];
      if (targets is! List ||
          targets.length != 1 ||
          targets.single is! String ||
          !alive.contains(targets.single))
        throw ArgumentError('Choisissez un successeur vivant.');
      _mayor = targets.single as String;
      _pendingMayor = null;
      _log('mayor_succession', {'actor': id, 'target': _mayor});
      return;
    }
    bool validTarget() =>
        target is String && target != id && alive.contains(target);
    if (phase == 'hunter' &&
        _hunter == id &&
        !_hunterDone &&
        action['action'] == 'hunter.shoot') {
      if (!validTarget())
        throw ArgumentError('Choisissez un autre joueur vivant.');
      final extraShot =
          _variant(id, 'hunter', 'horror') &&
          (_expanded.hunterShots[id] ?? 0) == 0 &&
          _isWolf(target as String);
      _expanded.hunterShots[id] = (_expanded.hunterShots[id] ?? 0) + 1;
      _kill({target as String: 'hunter'});
      _hunterDone = !extraShot || alive.isEmpty || !_powerEnabled(id);
      if (!_hunterDone)
        _notice(
          id,
          'Votre tir a éliminé un membre de la meute. Un second et dernier tir est disponible.',
        );
      return;
    }
    if (!alive.contains(id)) {
      if (_actExpanded(id, action)) return;
      if (_actExtra(id, action)) return;
      throw StateError('Un joueur éliminé ne peut plus agir.');
    }
    if (action['action'] == 'bond.chat') {
      _sendBondMessage(id, action['text'], replyTo: action['reply_to']);
      return;
    }
    if (['voting', 'mayor_election'].contains(phase) &&
        action['action'] == 'vote.cast') {
      if (!_eligibleVoters.contains(id))
        throw StateError('Vous ne disposez pas du droit de vote.');
      if (target != null && (target is! String || !alive.contains(target))) {
        throw ArgumentError('Désignez un joueur vivant ou votez blanc.');
      }
      (phase == 'mayor_election' ? _mayorBallots : _votes)[id] =
          target as String?;
      return;
    }
    if (phase == 'wolves' && _isWolf(id) && action['action'] == 'wolves.chat') {
      _chat(id, action['text'], _wolfMessages, replyTo: action['reply_to']);
      return;
    }
    if (_actVariants(id, action)) return;
    if (_actExtra(id, action)) return;
    if (!_powerEnabled(id)) throw StateError('Votre pouvoir est désactivé.');
    if (phase == 'seer' &&
        role == 'seer' &&
        action['action'] == 'seer.inspect' &&
        !_visions.containsKey(id)) {
      if (!validTarget())
        throw ArgumentError('Choisissez un autre joueur vivant.');
      _visions[id] = {
        'target': target as String,
        'kind': campOnly ? 'camp' : 'role',
        'value': campOnly ? _camp(target) : roles[target]!,
      };
    } else if (phase == 'wolves' &&
        _isWolf(id) &&
        action['action'] == 'wolves.choose') {
      if (!validTarget() || _isWolf(target))
        throw ArgumentError('Choisissez une victime hors de la meute.');
      _wolfChoices[id] = target as String;
    } else if (phase == 'witch' &&
        role == 'witch' &&
        action['action'] == 'witch.potions' &&
        !_witchDone.contains(id)) {
      final save = action['save'];
      final kill = action['kill'];
      if (save is! bool ||
          kill != null && (kill is! String || !alive.contains(kill)))
        throw ArgumentError('Choix de potions invalide.');
      if (save && (_attack == null || _lifeSpent.contains(id)))
        throw StateError('Potion de vie indisponible.');
      if (save && _cannotProtect(_attack))
        throw StateError(
          'L’Ange du sursis ne peut recevoir aucune protection nocturne pendant son épreuve.',
        );
      if (kill != null && _deathSpent.contains(id))
        throw StateError('Potion de mort indisponible.');
      if (save) {
        _rescuer = id;
        _lifeSpent.add(id);
        _saved = true;
      }
      if (kill != null) {
        _deathSpent.add(id);
        _poison = kill as String;
      }
      _witchDone.add(id);
    } else {
      throw StateError(
        'Ce pouvoir n’est pas autorisé pour vous pendant cet appel.',
      );
    }
  }

  void _chat(
    String id,
    dynamic text,
    List<Map<String, String>> messages, {
    dynamic replyTo,
    String? context,
  }) {
    if (text is! String || text.trim().isEmpty || text.length > 300)
      throw ArgumentError('Message de 1 à 300 caractères.');
    validateStickerMessage(text);
    final quoted = replyTo == null
        ? null
        : messages.where((m) => m['id'] == replyTo).firstOrNull;
    if (replyTo != null && (replyTo is! String || quoted == null)) {
      throw ArgumentError(
        'Le message cité n’est plus disponible dans cet échange.',
      );
    }
    if (_lastMessage[id] != null &&
        _clock().difference(_lastMessage[id]!).inMilliseconds < 1000) {
      throw StateError('Patientez une seconde entre deux messages.');
    }
    _lastMessage[id] = _clock();
    messages.add({
      'id': 'message-${++_messageSequence}',
      'author': id,
      'text': text.trim(),
      if (context != null) 'context': context,
      if (quoted != null) ...{
        'reply_id': quoted['id']!,
        'reply_author': quoted['author']!,
        'reply_text': quoted['text']!,
      },
    });
    if (messages.length > 100) messages.removeAt(0);
  }
}
