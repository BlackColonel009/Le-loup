import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'audio/classic_audio.dart';
import 'challenges/challenges_screen.dart';
import 'challenges/reward_claim_dialog.dart';
import 'audio/audio_settings.dart';
import 'audio/voice_settings.dart';
import 'design/game_theme.dart';
import 'joining/invite_qr_card.dart';
import 'joining/scan_invitation_screen.dart';
import 'joining/online_invitation.dart';
import 'room_compatibility.dart';
import 'services/server_config.dart';
import 'services/game_background_session.dart';
import 'social/social_notifications.dart';
import 'content/prepare_room_content.dart';
import 'social/social_api.dart';
import 'community/mixed_cards.dart';
import 'social/online_hub.dart';
import 'night_panel.dart';
import 'village/village_map.dart';
import 'village/spirit_world.dart';
import 'village/village_navigation.dart';
import 'village/village_chat.dart';
import 'village/ceremonies.dart';
import 'village/sulfuron_scene.dart';
import 'village/phase_transition_banner.dart';
import 'village/revival_scene.dart';
import 'joining/host_identity.dart';
import 'joining/room_entrance.dart';
import 'village/victory_scene.dart';
import 'village/ending_data.dart';
import 'cards/classic_role.dart';
import 'design/action_spacing.dart';
import 'cards/card_gallery.dart';
import 'cards/game_codex.dart';
import 'cards/lineup_thumbnail.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:local_host/local_host.dart';
import 'package:wakelock_plus/wakelock_plus.dart';
import 'stickers/chat_stickers.dart';
import 'voice/game_voice.dart';
import 'voice/voice_bar.dart';
import 'voice/voice_tip.dart';
import 'voice/voice_settings.dart';

class LocalLobbyScreen extends StatefulWidget {
  const LocalLobbyScreen({
    super.key,
    this.online = false,
    this.initialCode,
    this.initialNickname,
    this.initialAppearance,
    this.communityToken,
    this.autoStart = false,
    this.publicRoom = false,
    this.roomTitle = 'Le village de la nuit',
    this.initialTheme = 'classic',
    this.hostFactory,
    this.clientFactory,
  });
  final bool online;
  final String? initialCode, initialNickname, communityToken;
  final String? initialAppearance;
  final bool autoStart, publicRoom;
  final String roomTitle, initialTheme;
  @visibleForTesting
  final GameHost Function()? hostFactory;
  @visibleForTesting
  final LobbyClient Function()? clientFactory;
  @override
  State<LocalLobbyScreen> createState() => _LocalLobbyScreenState();
}

class _LocalLobbyScreenState extends State<LocalLobbyScreen>
    with WidgetsBindingObserver {
  bool _appForeground = true;
  bool _backgroundSessionStarted = false;
  final _gameStartAlert = GameStartAlertTracker();
  final _phaseNotice = PhaseTransitionNotice();
  GameVoice? _voice;
  final _voiceSpeakers = ValueNotifier<Set<String>>({});
  bool _supportsFeature(String feature) =>
      (_room?['features'] as List? ?? const []).contains(feature);
  final _seenVoiceTips = <String>{};

  Widget? get _voiceControls {
    final controls = _voiceBar;
    if (controls == null || !_connected || !_supportsFeature('voice') ||
        _room?['phase'] != 'lobby') return controls;
    final enabled = _room?['voice_enabled'] == true;
    final tip = enabled ? 'join' : 'disabled';
    final message = enabled
        ? tr('Touche le casque pour rejoindre le vocal. Maintiens le micro pour parler et relâche pour le couper. Le cadenas garde le micro ouvert.')
        : _host is OnlineHost
        ? tr('Tu es le MDJ. Active le vocal ci-dessous pour que les joueurs puissent se parler dès maintenant.')
        : _room?['auto_mdj'] != null
        ? tr('Le vocal est désactivé dans ce salon automatique. Utilise l’onglet Chats pour discuter.')
        : tr('Quand le MDJ active le vocal, touche le casque pour rejoindre la discussion. En attendant, utilise l’onglet Chats.');
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        if (!_seenVoiceTips.contains(tip))
          VoiceTip(message, key: ValueKey(tip), onDismiss: () => _seenVoiceTips.add(tip)),
        controls,
      ],
    );
  }

  Widget? get _voiceBar {
    if (_voice == null) return null;
    if (!_supportsFeature('voice')) {
      return _host == null
          ? null
          : const Padding(
              padding: EdgeInsets.all(8),
              child: LocalText(
                'Le vocal nécessite une mise à jour du service de jeu.',
                style: TextStyle(fontSize: 12),
              ),
            );
    }
    if (_room?['voice_enabled'] != true) {
      if (_room?['phase'] != 'lobby') return _host is OnlineHost
          ? TextButton.icon(
              onPressed: () => showVoiceSettings(context, _host as OnlineHost),
              icon: const Icon(Icons.headset_mic_outlined),
              label: const LocalText('Configurer le vocal'),
            ) : null;
      if (_host is OnlineHost) {
        return TextButton.icon(
          onPressed: () => showVoiceSettings(context, _host as OnlineHost),
          icon: const Icon(Icons.headset_mic_outlined),
          label: const LocalText('Activer le vocal du salon'),
        );
      }
      return const Padding(
        padding: EdgeInsets.all(6),
        child: LocalText('Vocal désactivé dans ce salon', style: TextStyle(fontSize: 12)),
      );
    }
    return VoiceBar(
      voice: _voice!,
      onSettings: _host is OnlineHost
          ? () => showVoiceSettings(context, _host as OnlineHost)
          : null,
    );
  }

  void _voiceChanged() {
    if (!mounted) return;
    final next = _voice?.speakers ?? <String>{};
    final current = _voiceSpeakers.value;
    if (next.length != current.length || !next.containsAll(current)) {
      _voiceSpeakers.value = Set.of(next);
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    _appForeground = state == AppLifecycleState.resumed;
    _client?.setBackground(!_appForeground);
    if (_appForeground) {
      unawaited(cancelGameStartedNotification());
      if (!_connected && _client != null) {
        unawaited(_client!.reconnect().catchError((_) {}));
      }
    }
  }

  Future<void> _startBackgroundSession(String code) async {
    final available = await GameBackgroundSession.start(code);
    if (!available && mounted && _room != null && _appForeground) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: LocalText(
            'Les alertes en arrière-plan sont indisponibles. Vérifie les notifications de Mordeviel dans les réglages Android.',
          ),
        ),
      );
    }
  }

  CardAmbience _styleFor(String? id, {String? edition}) {
    final style = edition ?? (_room?['card_styles'] as Map?)?[id];
    return CardAmbience.values.firstWhere(
      (a) => a.asset == style,
      orElse: () => _ambience,
    );
  }

  CardAmbience get _ambience => _room?['visual_pack'] == 'intense'
      ? CardAmbience.intense
      : _room?['visual_pack'] == 'horror'
      ? CardAmbience.horror
      : CardAmbience.classic;
  String? _protectedPlayerId(Map? game) {
    if (game?['is_night'] != true) return null;
    dynamic value;
    if (_host != null) {
      final hostState = _room?['game_host'] as Map?;
      value = hostState?['protected'];
    } else {
      value = _nightPrivate?['guardian_protected_id'];
    }
    return value is String ? value : null;
  }

  Future<void> _showRole(
    BuildContext context,
    ClassicRole role, {
    bool covered = false,
    String? edition,
  }) => showRoleCard(
    context,
    configuredRole(
      role.id,
      feminine: role.feminine,
      seerCampOnly: _room?['seer_camp_only'] == true,
      edition:
          edition ??
          _nightPrivate?['edition'] as String? ??
          _styleFor(role.id).asset,
    ),
    ambience: _styleFor(
      role.id,
      edition: edition ?? _nightPrivate?['edition'] as String?,
    ),
    covered: covered,
  );

  Future<void> _editSentences() async {
    final current = (_room?['sentence_options'] as List? ?? NightGame.sentences)
        .cast<String>();
    final fields = current.map((s) => TextEditingController(text: s)).toList();
    final saved = await showDialog<List<String>>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const LocalText('Personnaliser les sentences'),
        content: SizedBox(
          width: 420,
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const LocalText(
                  'Huit mises en scène narratives, sans effet sur les pouvoirs.',
                ),
                for (var i = 0; i < fields.length; i++)
                  TextField(
                    controller: fields[i],
                    maxLength: 32,
                    decoration: InputDecoration(labelText: trf("Sentence {0}", [i + 1])),
                  ),
              ],
            ),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: const LocalText('Annuler'),
          ),
          FilledButton(
            onPressed: () {
              if (fields.any((f) => f.text.trim().isEmpty)) return;
              Navigator.pop(
                dialogContext,
                fields.map((f) => f.text.trim()).toList(),
              );
            },
            child: const LocalText('Appliquer'),
          ),
        ],
      ),
    );
    // Wait for the dialog route to finish disposing its text fields.
    await Future<void>.delayed(const Duration(milliseconds: 300));
    for (final field in fields) {
      field.dispose();
    }
    if (saved != null && mounted && _host != null) {
      _nightCommand(
        () => _host!.configure(
          Map.of(_host!.deck),
          campOnly: _room?['seer_camp_only'] == true,
          sentences: saved,
        ),
      );
    }
  }

  Future<void> _selectEdition(String? value) async {
    final host = _host;
    if(value==null || host==null || _room==null)return;
    final styles=<String,String>{};
    if(value=='mixed'){
      try {
        final data=await SocialApi.instance.request('/community/mixed-cards',deviceToken:widget.communityToken);
        styles.addAll(Map<String,String>.from(data['styles'] as Map));
      } catch(_){
        if(mounted)setState(()=>_error=mixedText('Connecte-toi et vérifie ta connexion pour charger tes cartes mixtes.', 'Sign in and check your connection to load your mixed cards.'));
        return;
      }
    }
    if(!mounted || host!=_host || _room==null)return;
    if(!await prepareRoomContent(context,{..._room!,
      'visual_pack':value=='mixed'?'classic':value,'card_styles':styles,
    },playsAudio:true)||!mounted||host!=_host)return;
    _nightCommand(()=>host.configure(Map.of(host.deck),campOnly:_room?['seer_camp_only']==true,
      pack:value,cardStyles:styles));
  }

  Future<void> _editCardStyles() async {
    final room = _room;
    if (room == null || _host == null) return;
    final styles = Map<String, String>.from(room['card_styles'] as Map? ?? {});
    final chosen = await showDialog<Map<String, String>>(
      context: context,
      builder: (dialog) => StatefulBuilder(
        builder: (context, update) => AlertDialog(
          title: const LocalText('Collections mélangées'),
          content: SizedBox(
            width: 520,
            child: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const LocalText(
                    'Choisis l’édition de chaque carte : ses pouvoirs Classiques, Intense ou Horreur la suivent en partie mixte. Consulte le Codex avant de démarrer. L’environnement reste celui du salon.',
                  ),
                  for (final role in collectionCards)
                    for (
                      var copy = 0;
                      copy <
                          (role.id == 'mayor'
                              ? 1
                              : ((room['deck'] as Map)[role.id] as int? ?? 0));
                      copy++
                    )
                      if (role.id == 'mayor' ||
                          ((room['deck'] as Map)[role.id] as int? ?? 0) > 0)
                        Padding(
                          padding: const EdgeInsets.symmetric(vertical: 8),
                          child: DropdownButtonFormField<String>(
                            initialValue:
                                styles[role.id == 'mayor'
                                    ? role.id
                                    : '${role.id}#$copy'] ??
                                styles[role.id] ??
                                room['visual_pack'] as String? ??
                                'classic',
                            isExpanded: true,
                            decoration: InputDecoration(
                              labelText:
                                  '${role.name}${((room['deck'] as Map)[role.id] as int? ?? 0) > 1 ? trf(" · carte {0}", [copy + 1]) : ''}',
                            ),
                            items: [
                              for (final style in CardAmbience.values)
                                DropdownMenuItem(
                                  value: style.asset,
                                  child: LocalText(style.label),
                                ),
                            ],
                            onChanged: (value) => update(() {
                              if (value != null) {
                                styles[role.id == 'mayor'
                                        ? role.id
                                        : '${role.id}#$copy'] =
                                    value;
                              }
                            }),
                          ),
                        ),
                ],
              ),
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(dialog),
              child: const LocalText('Annuler'),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(dialog, styles),
              child: const LocalText('Appliquer les éditions'),
            ),
          ],
        ),
      ),
    );
    if (chosen == null || !mounted) return;
    if (!await prepareRoomContent(context, {
          ...room,
          'card_styles': chosen,
        }, playsAudio: true) ||
        !mounted) {
      return;
    }
    _nightCommand(
      () => _host!.configure(
        Map.of(_host!.deck),
        campOnly: room['seer_camp_only'] == true,
        cardStyles: chosen,
      ),
    );
  }

  Future<void> _inviteFriend() async {
    try {
      final data = await SocialApi.instance.request('/social/friends');
      if (!mounted) return;
      final friends = (data['friends'] as List)
          .where((f) => f['status'] == 'accepted')
          .toList();
      final id = await showDialog<int>(
        context: context,
        builder: (dialog) => SimpleDialog(
          title: const LocalText('Inviter un compagnon'),
          children: [
            if (friends.isEmpty)
              const Padding(
                padding: EdgeInsets.all(20),
                child: LocalText(
                  'Retrouve tes joueurs récents dans Amis pour construire ton cercle.',
                ),
              ),
            for (final f in friends)
              SimpleDialogOption(
                onPressed: () => Navigator.pop(dialog, f['id']),
                child: Text(f['nickname'] as String),
              ),
          ],
        ),
      );
      if (id == null) return;
      await SocialApi.instance.request(
        '/social/rooms/${_room!['code']}/invitations',
        method: 'POST',
        body: {'target_id': id},
      );
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(const SnackBar(content: LocalText('Invitation envoyée.')));
      }
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text('$error')));
      }
    }
  }

  bool _speakerReminderDismissed = false;
  VillageDestination _destination = VillageDestination.village;
  bool _mapPointerActive = false;
  final _name = TextEditingController();
  String? _appearance;
  bool _femaleFor(dynamic id) => (_room?['players'] as List? ?? const []).any(
    (p) => p['id'] == id && p['appearance'] == 'female',
  );
  final _nameFocus = FocusNode();
  bool _scanning = false;
  final _address = TextEditingController();
  final _code = TextEditingController();
  GameHost? _host;
  TestBotTable? _testBots;
  bool _botAdmin = false;
  bool _addingBots = false;
  DateTime? _botAdminUntil;
  bool get _canManageBots =>
      !widget.online &&
      _botAdmin &&
      (_botAdminUntil?.isAfter(DateTime.now()) ?? false);
  bool get _canAddBots =>
      _host is OnlineHost || (_host is LocalHost && _canManageBots);
  bool get _botsPaused => _testBots?.paused ?? _room?['bots_paused'] == true;
  int get _botDelay => _room?['bot_delay_ms'] as int? ?? 900;

  Future<void> _configureBots({bool? paused, int? delay}) async {
    try {
      final host = _host;
      if (host is OnlineHost) {
        await host.configureBots(
          paused: paused ?? _botsPaused,
          delayMilliseconds: delay ?? _botDelay,
        );
      } else if (_testBots != null && _canManageBots) {
        if (paused != null) _testBots!.paused = paused;
        if (delay != null) _testBots!.delay = Duration(milliseconds: delay);
        if (mounted) setState(() {});
      }
    } catch (failure) {
      if (mounted) setState(() => _error = gameFailureMessage(failure));
    }
  }

  Future<bool> _checkBotAdmin() async {
    if (widget.online) return false;
    var allowed = false;
    DateTime? until;
    try {
      final session = await SocialApi.instance.session();
      if (session != null) {
        final profile = await SocialApi.instance.request('/community/me');
        final current = await SocialApi.instance.session();
        allowed =
            (profile['user'] as Map?)?['role'] == 'admin' &&
            current?.token == session.token &&
            session.expiresAt.isAfter(DateTime.now());
        until = session.expiresAt;
      }
    } catch (_) {
      // Never grant administrator access from an offline cache or a nickname.
    }
    if (!mounted) return false;
    setState(() {
      _botAdmin = allowed;
      _botAdminUntil = until;
    });
    return allowed;
  }

  Future<void> _addTestBots() async {
    if (_addingBots || !_canAddBots || _room?['phase'] != 'lobby') {
      return;
    }
    setState(() => _addingBots = true);
    try {
      if (_host is LocalHost && !await _checkBotAdmin()) {
        throw StateError(
          'Connecte-toi avec ton compte administrateur pour utiliser les bots.',
        );
      }
      if (!mounted) return;
      final host = _host!;
      final players = (_room?['players'] as List? ?? []).length;
      final missing =
          host.deck.values.fold<int>(0, (sum, count) => sum + count) - players;
      var count = missing.clamp(1, (20 - players).clamp(1, 20));
      final chosen = await showDialog<int>(
        context: context,
        builder: (dialog) => StatefulBuilder(
          builder: (context, update) => AlertDialog(
            title: Text(
              host is OnlineHost
                  ? tr('Compléter le salon avec des bots')
                  : tr('Joueurs virtuels · Admin'),
            ),
            content: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  host is OnlineHost
                      ? tr('Les bots comblent les places manquantes, jouent leurs rôles et restent prêts. Prévois une carte par joueur. Les statistiques publiques sont désactivées pour cette partie.')
                      : tr('Partie locale de test, sans statistiques publiques. Tu gardes les commandes du MDJ. Prévois une carte par joueur.'),
                ),
                const SizedBox(height: 16),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    IconButton(
                      onPressed: count > 1 ? () => update(() => count--) : null,
                      icon: const Icon(Icons.remove_circle_outline),
                    ),
                    Text('$count bot${count > 1 ? 's' : ''}'),
                    IconButton(
                      onPressed: count < 20 - players
                          ? () => update(() => count++)
                          : null,
                      icon: const Icon(Icons.add_circle_outline),
                    ),
                  ],
                ),
              ],
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(dialog),
                child: const LocalText('Annuler'),
              ),
              FilledButton(
                onPressed: players < 20
                    ? () => Navigator.pop(dialog, count)
                    : null,
                child: const LocalText('Ajouter'),
              ),
            ],
          ),
        ),
      );
      if (chosen == null || !mounted || !identical(_host, host)) return;
      // Revalidate after the dialog: the account may have expired meanwhile.
      if (host is OnlineHost) {
        await host.addBots(chosen);
      } else if (host is LocalHost) {
        if (!await _checkBotAdmin() || !identical(_host, host)) return;
        _testBots ??= TestBotTable(host);
        await _testBots!.add(chosen);
      }
    } catch (error) {
      if (mounted) {
        setState(
          () => _error = gameFailureMessage(error, online: widget.online),
        );
      }
    } finally {
      if (mounted) setState(() => _addingBots = false);
    }
  }

  LobbyClient? _client;
  StreamSubscription<Map<String, dynamic>>? _subscription;
  Map<String, dynamic>? _room;
  List<String> _addresses = [];
  bool _busy = false;
  bool _copyingInvitation = false;
  bool _connected = false;
  String? _error;
  Timer? _joinTimeout;
  String? _role;
  Map<String, dynamic>? _nightPrivate;
  final _phasePanelKey = GlobalKey();
  final _sentenceKey = GlobalKey();
  final _listKey = GlobalKey();
  final _lobbyScroll = ScrollController();

  @override
  void initState() {
    super.initState();
    if (widget.online) _voice = GameVoice()..addListener(_voiceChanged);
    WidgetsBinding.instance.addObserver(this);
    if (!widget.online) unawaited(_checkBotAdmin());
    _name.text = widget.initialNickname ?? '';
    _appearance = ['male', 'female'].contains(widget.initialAppearance)
        ? widget.initialAppearance
        : null;
    _code.text = widget.initialCode ?? '';
    if (widget.online) {
      _address.text = apiBaseUrl;
    }
    if (widget.autoStart) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) _start(widget.initialCode == null);
      });
    }
  }

  void _continueSentence() {
    setState(() => _destination = VillageDestination.actions);
    final nextNight = _room?['phase'] == 'vote_result';
    final wheel = _sentenceKey.currentContext?.findRenderObject();
    final viewport = _listKey.currentContext?.findRenderObject();
    double? destination;
    if (wheel is RenderBox &&
        viewport is RenderBox &&
        _lobbyScroll.hasClients) {
      final point = wheel.localToGlobal(
        Offset(0, nextNight ? 0 : wheel.size.height),
      );
      destination =
          _lobbyScroll.offset +
          point.dy -
          viewport.localToGlobal(Offset.zero).dy;
    }
    if (nextNight) {
      _nightCommand(() => _host!.schedulePhase('night'));
    }
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      final duration = MediaQuery.disableAnimationsOf(context)
          ? Duration.zero
          : const Duration(milliseconds: 300);
      if (destination != null && _lobbyScroll.hasClients) {
        final offset = destination.clamp(
          0.0,
          _lobbyScroll.position.maxScrollExtent,
        );
        if (duration == Duration.zero) {
          _lobbyScroll.jumpTo(offset);
        } else {
          _lobbyScroll.animateTo(
            offset,
            duration: duration,
            curve: Curves.easeOut,
          );
        }
        return;
      }
      if (_phasePanelKey.currentContext == null) return;
      Scrollable.ensureVisible(
        _phasePanelKey.currentContext!,
        alignment: 0,
        duration: duration,
      );
    });
  }

  final _villageFeed = ValueNotifier<Map<String, dynamic>>({});
  final _seenDeaths = <String>{};
  final _seenSulfuron = <String>{};
  final _sulfuronQueue = <Map<String, dynamic>>[];
  int get _readySulfuronIndex => _sulfuronQueue.indexWhere((e) {
    final game = _room?['game'] as Map?;
    if (e['kind'] != 'resurrection' || game?['phase'] != 'vote_result') {
      return true;
    }
    final sentence = game?['sentence'] as Map?;
    return sentence != null && (sentence['remaining_ms'] as num? ?? 0) <= 0;
  });
  final _deathQueue = <Map<String, dynamic>>[];
  final _rescueQueue = <Map<String, dynamic>>[];
  final _seenRescues = <String>{};
  bool _deathFeedInitialized = false;
  bool _roomEntranceShown = false;
  bool _showingDeaths = false;
  bool _elderCursed = false, _anonymousCurse = false;
  String? _endingShown;
  Map<String, dynamic>? _pendingEnding;

  void _refreshVillage() {
    final previousRoom = _villageFeed.value['room'] as Map?;
    if (previousRoom?['phase'] == 'lobby' && _room?['phase'] != 'lobby' &&
        _destination == VillageDestination.chat) {
      _destination = VillageDestination.village;
    }
    _phaseNotice.update(context, _room?['transition'] as Map?, _ambience.asset);
    if (_room != null && _connected && !_backgroundSessionStarted) {
      _backgroundSessionStarted = true;
      unawaited(_startBackgroundSession(_room!['code'] as String));
    }
    final phase = _room?['phase'] as String?;
    if (_gameStartAlert.update(phase, background: !_appForeground) &&
        _client != null) {
      unawaited(
        showGameStartedNotification(
          _room!['code'] as String,
        ).catchError((_) {}),
      );
    }
    if ((_room?['game'] as Map?)?['phase'] == 'ended') {
      unawaited(GameBackgroundSession.stop());
    }
    ClassicAudio.instance.room(
      _room,
      isHost: (_host != null || widget.online) && _connected,
    );
    final game = _room?['game'] as Map?;
    _voice?.updateContext(
      code: _room?['code'] as String?,
      credential: _host is OnlineHost
          ? (_host as OnlineHost).roomToken
          : _client?.roomToken,
      contextKey:
          '${_room?['phase']}:${game?['phase_revision']}:${game?['chat_open']}:${game?['paused']}:${game?['alive_ids']}:${_room?['voice_open']}:${_room?['transition']?['target']}',
      enabled: _room?['voice_enabled'] == true,
      gameConnected: _connected,
    );
    _villageFeed.value = {
      'room': _room,
      'private': _nightPrivate,
      'connected': _connected,
      'is_host': _host != null,
    };
  }

  void _configureNarration(String profile, bool automatic) {
    ClassicAudio.instance.selectVoice(profile);
    ClassicAudio.instance.preferAutomaticNarration(automatic);
    _host?.setNarration(profile: profile, automatic: automatic);
  }

  Future<void> _showQueuedSulfuron(int index) {
    final event = _sulfuronQueue.removeAt(index);
    final player = (_room?['players'] as List? ?? [])
        .where((p) => p['id'] == event['player'])
        .firstOrNull;
    return showSulfuronScene(
      context,
      event: event,
      playerName: player?['nickname'] as String? ?? 'Joueur',
      ambience: _styleFor(
        event['role'] as String?,
        edition:
            event['edition'] as String? ?? _nightPrivate?['edition'] as String?,
      ),
      voteUsed: _nightPrivate?['sulfuron_vote_used'] == true,
    );
  }

  void _receiveDeaths(Map<String, dynamic> room) {
    final game = room['game'] as Map?;
    final sulfuronEvents = [
      ...(game?['sulfuron_events'] as List? ?? const []),
      ...(_nightPrivate?['sulfuron_events'] as List? ?? const []),
    ].whereType<Map>();
    final events = ((room['game'] as Map?)?['death_events'] as List? ?? [])
        .cast<Map<String, dynamic>>();
    if (!_deathFeedInitialized) {
      _seenDeaths.addAll(events.map((event) => event['id'] as String));
      _seenSulfuron.addAll(sulfuronEvents.map((e) => e['id'] as String));
      _deathFeedInitialized = room['game'] != null;
      _elderCursed = game?['village_powers_lost'] == true;
      if (game?['phase'] == 'ended') {
        _endingShown = '${room['code']}:${game?['night']}:${game?['winner']}';
      }
      return;
    }
    for (final e in sulfuronEvents) {
      if (_seenSulfuron.add(e['id'] as String) &&
          !(e['kind'] == 'revived' && e['cause'] == 'vote')) {
        _sulfuronQueue.add(Map<String, dynamic>.from(e));
      }
    }
    final curse = !_elderCursed && game?['village_powers_lost'] == true;
    _elderCursed = game?['village_powers_lost'] == true;
    var illustratedCurse = false;
    final batch = game?['death_batch'];
    bool stale(Map event) =>
        event['sulfuron_card'] == null &&
        batch != null &&
        event['batch'] != null &&
        event['batch'] != batch;
    _deathQueue.removeWhere(stale);
    for (final event in events) {
      if (_seenDeaths.add(event['id'] as String)) {
        if (stale(event)) continue;
        final cursedCard = curse && event['role'] == 'elder';
        if (cursedCard) illustratedCurse = true;
        _deathQueue.add({...event, 'elder_curse': cursedCard});
      }
    }
    if (curse && !illustratedCurse) _anonymousCurse = true;
    if (game?['phase'] == 'ended') {
      final key = '${room['code']}:${game?['night']}:${game?['winner']}';
      if (key != _endingShown) {
        _endingShown = key;
        _pendingEnding = Map<String, dynamic>.from(game!);
      }
    }
    if ((_deathQueue.isEmpty &&
            _rescueQueue.isEmpty &&
            _readySulfuronIndex < 0 &&
            !_anonymousCurse &&
            _pendingEnding == null) ||
        _showingDeaths) {
      return;
    }
    _showingDeaths = true;
    WidgetsBinding.instance.addPostFrameCallback((_) async {
      try {
        while (mounted &&
            (_deathQueue.isNotEmpty ||
                _rescueQueue.isNotEmpty ||
                _readySulfuronIndex >= 0 ||
                _anonymousCurse ||
                _pendingEnding != null)) {
          if (_rescueQueue.isNotEmpty) {
            if (!mounted) break;
            final rescue = _rescueQueue.removeAt(0);
            final witch = (_room?['players'] as List? ?? [])
                .where((p) => p['id'] == rescue['rescuer'])
                .firstOrNull;
            await showRevival(
              context,
              role: _role ?? 'villager',
              feminine: _femaleFor(_client?.id),
              ambience: _styleFor(
                _role,
                edition: _nightPrivate?['edition'] as String?,
              ),
              rescuer: witch?['nickname'] as String?,
              onReveal: ClassicAudio.instance.revival,
              onClose: ClassicAudio.instance.stopDeathSpeech,
            );
            continue;
          }
          if (_deathQueue.isEmpty && _anonymousCurse) {
            if (!mounted) break;
            _anonymousCurse = false;
            await showElimination(
              context,
              name: 'La malédiction de l’Ancien',
              cause: 'curse',
              cursed: true,
              ambience: _ambience,
              lastWords: elderCurseSpeech.text,
              onRevealed: () =>
                  ClassicAudio.instance.deathSpeech(null, cursed: true),
              onDismissed: ClassicAudio.instance.stopDeathSpeech,
              hasNext: _pendingEnding != null,
            );
            continue;
          }
          if (_deathQueue.isEmpty && _readySulfuronIndex >= 0) {
            await _showQueuedSulfuron(_readySulfuronIndex);
            continue;
          }
          if (_deathQueue.isEmpty && _pendingEnding != null) {
            if (!mounted) break;
            final ending = _pendingEnding!;
            _pendingEnding = null;
            ClassicAudio.instance.ending(ending['winner'] as String?);
            var rewardsOffered = false;
            await showVictory(
              context,
              game: ending,
              matchId: widget.online && _client != null
                  ? (_room?['match_id'] as String?)
                  : null,
              players: _room?['players'] as List? ?? [],
              ambience: _ambience,
              onRewardsReady: widget.online && _client != null
                  ? (context) async {
                      rewardsOffered = await presentPendingChallengeRewards(
                        context,
                      );
                    }
                  : null,
              continueLabel: widget.online && _client != null
                  ? tr('Continuer · voir mes défis')
                  : tr('Voir les rôles et retourner au village'),
            );
            if (mounted && _client != null && widget.online) {
              await Navigator.of(context).push<void>(
                MaterialPageRoute(
                  builder: (_) => ChallengesScreen(
                    matchId: _room?['match_id'] as String?,
                    autoPresentRewards: !rewardsOffered,
                  ),
                ),
              );
            }
            continue;
          }
          if (!mounted) break;
          final event = _deathQueue.removeAt(0);
          final player = (_room?['players'] as List? ?? [])
              .where((p) => p['id'] == event['player'])
              .firstOrNull;
          final role =
              event['role'] as String? ??
              (event['player'] == _client?.id ? _role : null);
          final burnedCard = event['sulfuron_card'] as Map?;
          final name = player?['nickname'] as String? ?? 'Joueur';
          final feminine = _femaleFor(event['player']);
          await showElimination(
            context,
            name: name,
            role: role,
            cause: event['cause'] as String,
            devourPredator: event['devour_predator'] as String?,
            effect: burnedCard == null ? event['effect'] as String? : null,
            wasMayor: event['was_mayor'] == true,
            mayorAmbience: _styleFor('mayor'),
            feminine: feminine,
            ambience: _styleFor(role, edition: event['edition'] as String?),
            cursed: event['elder_curse'] == true,
            lastWords: deathSpeechFor(
              event['role'] as String?,
              feminine: feminine,
              cursed: event['elder_curse'] == true,
            )?.text,
            onRevealed: () => ClassicAudio.instance.deathSpeech(
              event['role'] as String?,
              feminine: feminine,
              cursed: event['elder_curse'] == true,
              burning: burnedCard == null && event['effect'] == 'sulfuron_fire',
              cause: event['cause'] as String?,
              edition: event['edition'] as String? ?? _ambience.asset,
            ),
            onDismissed: ClassicAudio.instance.stopDeathSpeech,
            autoAdvance: burnedCard != null,
            hasNext:
                burnedCard != null ||
                _deathQueue.isNotEmpty ||
                _anonymousCurse ||
                _pendingEnding != null,
          );
          if (burnedCard != null && mounted && _room?['code'] == room['code']) {
            final burnedRole = burnedCard['role'] as String;
            await showElimination(
              context,
              name: name,
              role: burnedRole,
              cause: 'sulfuron_fire',
              effect: 'sulfuron_fire',
              feminine: feminine,
              ambience: _styleFor(
                burnedRole,
                edition: burnedCard['edition'] as String?,
              ),
              onRevealed: () => ClassicAudio.instance.deathSpeech(
                null,
                cause: 'sulfuron_fire',
              ),
              onDismissed: ClassicAudio.instance.stopDeathSpeech,
              autoAdvance: true,
              hasNext:
                  _readySulfuronIndex >= 0 ||
                  _deathQueue.isNotEmpty ||
                  _pendingEnding != null,
            );
            if (!mounted || _room?['code'] != room['code']) break;
            final gainIndex = _sulfuronQueue.indexWhere(
              (gain) =>
                  gain['kind'] == 'soul_gained' &&
                  gain['victim'] == event['player'],
            );
            if (gainIndex >= 0) await _showQueuedSulfuron(gainIndex);
          }
        }
      } finally {
        _showingDeaths = false;
      }
    });
  }

  void _openChat() => setState(() {
    _mapPointerActive = false;
    _destination = VillageDestination.chat;
  });

  void _mapPointerActivity(bool active) {
    if (mounted && _mapPointerActive != active) {
      setState(() => _mapPointerActive = active);
    }
  }

  int _prepTab = 0;

  Widget _preparation() {
    if (_host == null || _room?['phase'] != 'lobby' || !hasRoomConfiguration(_room!)) {
      return _section(VillageDestination.preparation);
    }
    final players = (_room!['players'] as List).cast<Map<String,dynamic>>();
    final ready = players.where((p)=>p['ready']==true).length;
    final total = Map<String,int>.from(_room!['deck'] as Map).values.fold<int>(0,(x,y)=>x+y);
    final tabs = [mixedText('Salon','Room'),mixedText('Éditions','Editions'),mixedText('Composition','Lineup'),mixedText('Règles','Rules')];
    const icons = [Icons.groups_rounded,Icons.style_rounded,Icons.view_carousel_rounded,Icons.tune_rounded];
    return LayoutBuilder(builder: (context,box) {
      final compact=box.maxHeight<340;
      final controls=Row(children:[for(var i=0;i<4;i++)
        Expanded(flex:i==2?13:10,child:InkWell(
          onTap:()=>setState(()=>_prepTab=i),
          child:Container(padding:const EdgeInsets.symmetric(vertical:7),decoration:BoxDecoration(
            color:_prepTab==i?GameTheme.gold.withValues(alpha:.13):null,
            border:Border(bottom:BorderSide(color:_prepTab==i?GameTheme.gold:GameTheme.line,width:2))),
            child:Column(mainAxisSize:MainAxisSize.min,children:[
              if(!compact)Icon(icons[i],size:20,color:_prepTab==i?GameTheme.gold:GameTheme.muted),
              FittedBox(child:Text(tabs[i],style:TextStyle(fontSize:13,color:_prepTab==i?GameTheme.gold:GameTheme.muted,fontWeight:FontWeight.bold))),
            ]))))]);
      final footer=Container(color:GameTheme.panel,padding:const EdgeInsets.symmetric(horizontal:12,vertical:6),child:Row(children:[
        Expanded(child: Text(mixedText('$ready/${players.length} prêts · $total cartes','$ready/${players.length} ready · $total cards'),style:const TextStyle(fontSize:13,fontWeight:FontWeight.bold))),
        const SizedBox(width:6),
        Flexible(child: FilledButton.icon(
              style: FilledButton.styleFrom(padding: const EdgeInsets.symmetric(horizontal:8)),
              onPressed: players.any((p) => p['ready'] != true)
                  ? () {
                      try {
                        _host!.startGame();
                      } catch (error) {
                        setState(() => _error = error.toString());
                      }
                    }
                  : _room!['launch_error'] == null
                  ? () async {
                      final confirm = await showDialog<bool>(
                        context: context,
                        builder: (context) => AlertDialog(
                          title: const LocalText('Distribuer les rôles ?'),
                          content: Text(
                            trf("{0} cartes seront distribuées secrètement. La composition sera verrouillée.", [total]),
                          ),
                          actions: [
                            TextButton(
                              onPressed: () => Navigator.pop(context, false),
                              child: const LocalText('Annuler'),
                            ),
                            FilledButton(
                              onPressed: () => Navigator.pop(context, true),
                              child: const LocalText('Distribuer'),
                            ),
                          ],
                        ),
                      );
                      if (confirm == true && mounted) {
                        if (!await prepareRoomContent(
                              context,
                              _room!,
                              playsAudio: true,
                            ) ||
                            !mounted) {
                          return;
                        }
                        try {
                          _host!.startGame();
                        } catch (error) {
                          setState(() => _error = error.toString());
                        }
                      }
                    }
                  : null,
              icon: const Icon(Icons.play_arrow),
              label: Text(ready < players.length ? mixedText('Rappeler','Remind') : mixedText('Lancer la partie','Start game')),
            )),
      ]));
      if(box.maxHeight<200) return ListView(children:[controls,footer,..._lobby(VillageDestination.preparation)]);
      return Column(children:[controls,Expanded(child:KeyedSubtree(key:ValueKey(_prepTab),child:_section(VillageDestination.preparation))),footer]);
    });
  }

  Widget _editionGrid() {
    final selected=_room?['pack_label']??'classic';
    final modes=editionColors.keys.toList();
    return Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
      Text(mixedText('Choisis ton édition','Choose your edition'),style:Theme.of(context).textTheme.titleLarge),
      const SizedBox(height:10),
      for(var i=0;i<4;i+=2) Padding(padding:const EdgeInsets.only(bottom:10),child:Row(children:[
        for(final mode in modes.skip(i).take(2)) ...[
          if(mode==modes[i+1]) const SizedBox(width:10),
          Expanded(child:EditionTile(mode:mode,selected:mode==selected,onTap:()=>_selectEdition(mode))),
        ]
      ])),
    ]);
  }

  Widget _section(VillageDestination section) => LayoutBuilder(
    builder: (context, size) => ListView(
      key: section == VillageDestination.actions ? _listKey : ValueKey(section),
      controller: section == VillageDestination.actions ? _lobbyScroll : null,
      physics: section == VillageDestination.village && _mapPointerActive
          ? const NeverScrollableScrollPhysics()
          : null,
      padding: section==VillageDestination.village?const EdgeInsets.all(6):const EdgeInsets.all(20),
      children: spaceGameActions([
        if (_error != null)
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: LocalText(_error!),
            ),
          ),
        if (!_connected && (_client != null || _host is OnlineHost))
          ListTile(
            title: const LocalText('Connexion interrompue'),
            trailing: TextButton(
              onPressed: _busy ? null : _reconnect,
              child: const LocalText('Reconnecter'),
            ),
          ),
        ..._lobby(
          section,
          mapHeight: section == VillageDestination.village
              ? (size.maxWidth > size.maxHeight
                        ? size.maxHeight - 104
                        : size.maxHeight - (_room?['phase']=='lobby'&&_host!=null?112:48))
                    .clamp(110, 760)
              : null,
        ),
      ]),
    ),
  );

  final _spiritDockKey=GlobalKey<SpiritDockState>();
  SpiritInbox _inbox=SpiritInbox();
  Map? get _spiritData {
    final game=_room?['game'] as Map?;
    return _client != null && _nightPrivate?['alive']==false &&
        _nightPrivate?['id']==_client?.id && game!=null &&
        game['phase']!='ended' && _room?['spirit_mode']==true &&
        (game['alive_ids'] as List?)?.contains(_client?.id)!=true &&
        (_nightPrivate?['spirits'] is Map)
        ? (_nightPrivate?['spirits'] as Map?) : null;
  }

  bool _checkingReady=false;
  Future<void> _confirmReady(bool ready) async {
    final client=_client;
    if(client==null||_checkingReady)return;
    if(!ready){client.setReady(false);return;}
    setState(()=>_checkingReady=true);
    try {
      while(mounted && _connected && client==_client && _room?['phase']=='lobby'){
        final required=roomPackIds(_room!,playsAudio:widget.online);
        if(!await prepareRoomContent(context,_room!,playsAudio:widget.online))return;
        if(!mounted||!_connected||client!=_client||_room?['phase']!='lobby')return;
        if(!required.containsAll(roomPackIds(_room!,playsAudio:widget.online)))continue;
        client.setReady(true);
        return;
      }
    } finally {
      if(mounted)setState(()=>_checkingReady=false);
    }
  }

  Widget _readySwitch(Map<String,dynamic> self,VillageDestination section) =>
SwitchListTile(
          key: const ValueKey('player-ready-control'),
          title: const LocalText('Je suis prêt'),
          subtitle: section==VillageDestination.village?null:const LocalText(
            'Je confirme les règles. Je reste prêt en arrière-plan et une alerte m’avertira au lancement si les notifications sont autorisées.',
          ),
          dense:section==VillageDestination.village,
          value: self['ready'] as bool,
          onChanged: _connected && !_checkingReady ? _confirmReady : null,
        );

  Widget _villageWithSpirits(){
    final data=_spiritData;
    final game=_room?['game'] as Map?;
    final self=(_room!['players'] as List).cast<Map<String,dynamic>>().where((p)=>p['id']==_client?.id).firstOrNull;
    if(_client!=null && self!=null && _room!['phase']=='lobby'){
      return Column(children:[
        _readySwitch(self,VillageDestination.village),
        Expanded(child:_section(VillageDestination.village)),
      ]);
    }
    return SpiritDock(key:_spiritDockKey,inbox:_inbox,
      enabled:_connected && game?['paused']!=true && _nightPrivate?['phase_revision']==game?['phase_revision'],
      panel:data==null?null:SpiritPanel(
        expanded:true, selfId:_client?.id,data:data,game:game!,
        players:(_room!['players'] as List).cast<Map<String,dynamic>>(),
        online:widget.online,
        send:(action,value){
          if(_spiritData==null||!_connected||game['paused']==true||game['phase_revision']!=_nightPrivate?['phase_revision'])return;
          _client?.gameAction('spirit.$action',game['phase_revision'] as int,
              target:action=='chat'?null:value,text:action=='chat'?value:null);
        }),
      child:_section(VillageDestination.village),
    );
  }

  Widget _villagePage() => VillageNavigation(
    room: _room,
    privateState: _nightPrivate,
    selfId: _client?.id,
    connected: _connected,
    onContinueCouncil: _client == null
        ? null
        : () {
            final revision = (_room?['game'] as Map?)?['phase_revision'];
            if (revision is int) _client?.gameAction('day.continue', revision);
          },
    onRoleCard: _client != null && _role != null
        ? () => _showRole(
            context,
            configuredRole(
              _role!,
              feminine: _femaleFor(_client?.id),
              seerCampOnly: _room!['seer_camp_only'] == true,
            ),
            covered: true,
            edition: _nightPrivate?['edition'] as String?,
          )
        : null,
    voiceControl: _voiceControls,
    banner: _host != null && !widget.online && !_speakerReminderDismissed
        ? Material(
            color: GameTheme.panel,
            child: ListTile(
              leading: const Icon(
                Icons.speaker_outlined,
                color: GameTheme.gold,
              ),
              title: const LocalText(
                'Connecte une enceinte pour plus d’immersion',
                style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
              ),
              subtitle: const LocalText(
                'Les sons de la partie sont diffusés uniquement sur ton appareil de MDJ.',
              ),
              trailing: IconButton(
                tooltip: tr('Fermer le rappel'),
                icon: const Icon(Icons.close),
                onPressed: () =>
                    setState(() => _speakerReminderDismissed = true),
              ),
            ),
          )
        : null,
    audioControl: _host != null
        ? AudioSettingsButton(onNarrationChange: _configureNarration)
        : null,
    destination: _destination,
    phase: _room!['phase'] as String,
    isHost: _host != null,
    code: _room!['code'] as String,
    onSelect: (value) {
      setState(() {
        _mapPointerActive = false;
        _destination = value;
      });
      if (_host is LocalHost) unawaited(_checkBotAdmin());
    },
    onCodex: () => showGameCodex(context, _room!),
    village: _villageWithSpirits(),
    actions: _section(VillageDestination.actions),
    preparation: _preparation(),
    councilChat: VillageChat(
      publicOnly: true,
      selfId: _client?.id,
      room: _room!,
      privateState: _nightPrivate,
      isHost: _host != null,
      connected: _connected,
      fullPage: true,
      onSend: (action, revision, text, {replyTo}) =>
          _client?.gameAction(action, revision, text: text, replyTo: replyTo),
    ),
    chat: VillageChat(
      selfId: _client?.id,
      room: _room!,
      privateState: _nightPrivate,
      isHost: _host != null,
      connected: _connected,
      fullPage: true,
      onSend: (action, revision, text, {replyTo}) =>
          _client?.gameAction(action, revision, text: text, replyTo: replyTo),
    ),
  );

  String? _playerEdition(dynamic id) {
    if (id == _client?.id) return _nightPrivate?['edition'] as String?;
    if (_host != null) {
      final host = _room?['game_host'] as Map?;
      return (host?['editions'] as Map?)?[id] as String?;
    }
    final game = _room?['game'] as Map?;
    return (game?['revealed_editions'] as Map?)?[id] as String?;
  }

  void _openHouse(Map<String, dynamic> player) {
    final game = _room!['game'] as Map?;
    String? role;
    if (player['id'] == _client?.id) {
      role = _role;
    } else if (_host != null) {
      role = (_room!['assignments'] as Map?)?[player['id']] as String?;
    } else {
      role = (game?['revealed_roles'] as Map?)?[player['id']] as String?;
    }
    final day = [
      'day',
      'mayor_election',
      'voting',
      'vote_result',
    ].contains(_room!['phase']);
    final pack =
        _room!['phase'] == 'wolves' &&
        (_host != null ||
            (_nightPrivate?['is_pack'] == true ||
                    _nightPrivate?['role'] == 'werewolf') &&
                _nightPrivate?['alive'] == true);
    showModalBottomSheet<void>(
      context: context,
      builder: (sheetContext) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            spacing: 12,
            children: [
              Text(
                trf("Maison de {0}", [player['nickname']]),
                style: Theme.of(context).textTheme.titleLarge,
              ),
              Text(
                player['connected'] == true
                    ? tr('Connecté au village')
                    : tr('Connexion interrompue · Maison conservée pendant la partie'),
              ),
              if (role == null)
                const LocalText('L’identité de cet habitant reste secrète.'),
              if (role != null)
                FilledButton(
                  onPressed: () {
                    Navigator.pop(sheetContext);
                    _showRole(
                      context,
                      configuredRole(
                        role!,
                        feminine: _femaleFor(player['id']),
                        seerCampOnly: _room!['seer_camp_only'] == true,
                      ),
                      covered: player['id'] == _client?.id,
                      edition: _playerEdition(player['id']),
                    );
                  },
                  child: Text(
                    _host != null
                        ? tr('Voir la carte · MDJ')
                        : tr('Consulter la carte'),
                  ),
                ),
              if (day || pack)
                OutlinedButton.icon(
                  onPressed: () {
                    Navigator.pop(sheetContext);
                    _openChat();
                  },
                  icon: const Icon(Icons.chat_bubble_outline),
                  label: Text(
                    day ? tr('Discussion générale') : tr('Discussion de la meute'),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _keepAwake(bool enabled) async {
    try {
      await WakelockPlus.toggle(enable: enabled);
    } on MissingPluginException {
      // Les tests de widgets n'exécutent pas les plugins natifs.
      debugPrint('Maintien de l’écran indisponible sur cette plateforme.');
    } on PlatformException {
      // Keeping the screen awake is optional and must never hide the salon.
      debugPrint('Le maintien de l’écran n’a pas pu être activé.');
    }
  }

  @override
  void dispose() {
    _voice?.removeListener(_voiceChanged);
    _voice?.dispose();
    _voiceSpeakers.dispose();
    _phaseNotice.dispose();
    WidgetsBinding.instance.removeObserver(this);
    unawaited(GameBackgroundSession.stop());
    unawaited(cancelGameStartedNotification());
    ClassicAudio.instance.leaveRoom();
    _joinTimeout?.cancel();
    _subscription?.cancel();
    _client?.dispose();
    _testBots?.dispose();
    _host?.dispose();
    _keepAwake(false);
    _name.dispose();
    _nameFocus.dispose();
    _address.dispose();
    _code.dispose();
    _villageFeed.dispose();
    _lobbyScroll.dispose();
    super.dispose();
  }

  Future<void> _reset() async {
    _prepTab = 0;
    _seenVoiceTips.clear();
    ClassicAudio.instance.leaveRoom();
    await _voice?.leave();
    await GameBackgroundSession.stop();
    await cancelGameStartedNotification();
    _backgroundSessionStarted = false;
    _gameStartAlert.reset();
    _joinTimeout?.cancel();
    await _subscription?.cancel();
    _subscription = null;
    await _client?.dispose();
    await _testBots?.dispose();
    _testBots = null;
    await _host?.dispose();
    _client = null;
    _host = null;
    await _keepAwake(false);
    if (mounted) {
      setState(() {
        _room = null;
        _inbox=SpiritInbox();
        _speakerReminderDismissed = false;
        _destination = VillageDestination.village;
        _role = null;
        _nightPrivate = null;
        _connected = false;
        _busy = false;
      });
      _seenDeaths.clear();
      _seenSulfuron.clear();
      _sulfuronQueue.clear();
      _deathQueue.clear();
      _rescueQueue.clear();
      _seenRescues.clear();
      _deathFeedInitialized = false;
      _roomEntranceShown = false;
      _elderCursed = false;
      _anonymousCurse = false;
      _pendingEnding = null;
      _endingShown = null;
      _refreshVillage();
    }
  }

  Future<void> _start(bool hosting) async {
    if (_busy || _room != null) return;
    if (_name.text.trim().isEmpty || _name.text.trim().length > 24) {
      setState(() => _error = 'Choisis un pseudo de 1 à 24 caractères.');
      _nameFocus.requestFocus();
      return;
    }
    if (!hosting && _appearance == null) {
      setState(
        () => _error =
            'Choisis Masculin · Villageois ou Féminin · Villageoise avant de rejoindre.',
      );
      return;
    }
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      if (hosting) {
        final selectedNarrator = ClassicAudio.instance.voiceProfile.id;
        if(widget.online && !await prepareRoomContent(context,{
          'visual_pack':widget.initialTheme,
          'narration_profile':selectedNarrator,
          'automatic_narration':ClassicAudio.instance.automaticNarrationPreferred,
        },playsAudio:true)){
          if(mounted)setState(()=>_busy=false);
          return;
        }
        if(!mounted)return;
        final GameHost host =
            widget.hostFactory?.call() ??
            (widget.online
                ? OnlineHost(
                    _address.text,
                    communityToken:
                        widget.communityToken ??
                        (await SocialApi.instance.session())?.token,
                    publicRoom: widget.publicRoom,
                    title: widget.roomTitle,
                    initialTheme: widget.initialTheme,
                  )
                : LocalHost());
        _host = host;
        if (!widget.online) unawaited(_checkBotAdmin());
        await host.start(nickname: _name.text, port: 0);
        host.setNarration(
          profile: selectedNarrator,
          automatic: ClassicAudio.instance.automaticNarrationPreferred,
        );
        if (!mounted) {
          await host.dispose();
          return;
        }
        if (!await prepareRoomContent(
              context,
              host.snapshot,
              playsAudio: true,
            ) ||
            !mounted) {
          await _reset();
          return;
        }
        final addresses = await host.addresses();
        await _keepAwake(true);
        if (!mounted) {
          await host.dispose();
          return;
        }
        _subscription = host.updates.listen((room) {
          if (mounted) {
            setState(() {
              _room = hostDisplayRoom(room);
              _connected = room['online_connected'] != false;
              _error =
                  room['online_error'] as String? ??
                  room['transition_error'] as String?;
              _busy = false;
            });
            _refreshVillage();
            _receiveDeaths(room);
          }
        });
        setState(() {
          _addresses = addresses;
          _room = hostDisplayRoom(host.snapshot);
          _connected = true;
          _busy = false;
        });
        _refreshVillage();
      } else {
        final client = widget.clientFactory?.call() ?? LobbyClient();
        _client = client;
        _subscription = client.events.listen((event) {
          if (!mounted) return;
          if (event['type'] == 'room.closed' && widget.online) {
            unawaited(_returnToOnlineVillages(closedByHost: true));
          } else if (event['type'] == 'room.snapshot') {
            _joinTimeout?.cancel();
            setState(() {
              _room = event;
              _connected = true;
              _busy = false;
              _error = null;
            });
            _refreshVillage();
            _receiveDeaths(event);
            if (!_roomEntranceShown) {
              _roomEntranceShown = true;
              final theme = _room?['visual_pack'] as String? ?? 'classic';
              WidgetsBinding.instance.addPostFrameCallback((_) async {
                if (mounted && _client == client && _connected && !_checkingReady) {
                  setState(()=>_checkingReady=true);
                  try{
                    if(!await prepareRoomContent(context,event,playsAudio:widget.online))return;
                    if(mounted && _client==client && _connected && _room?['phase']=='lobby'){
                      await showRoomEntrance(context, theme);
                    }
                  }finally{
                    if(mounted)setState(()=>_checkingReady=false);
                  }
                }
              });
            }
          } else if (event['type'] == 'room.ready_reminder') {
            unawaited(
              showReadyReminderNotification(
                _room?['code'] as String? ?? _code.text,
              ).catchError((Object _) {}),
            );
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(
                content: LocalText(
                  'On vous attend pour débuter le jeu. Indiquez que vous êtes prêt.',
                ),
              ),
            );
          } else if (event['type'] == 'game.role') {
            setState(() => _role = event['role'] as String);
            _refreshVillage();
          } else if (event['type'] == 'game.private') {
            setState(() {
              _nightPrivate = event;
              _role = event['role'] as String? ?? _role;
            });
            for (final rescue
                in (event['rescues'] as List? ?? []).whereType<Map>()) {
              if (event['alive'] == true &&
                  rescue['night'] == (_room?['game'] as Map?)?['night'] &&
                  _seenRescues.add(rescue['id'] as String)) {
                _rescueQueue.add(Map<String, dynamic>.from(rescue));
              }
            }
            if (_room != null) _receiveDeaths(_room!);
            _refreshVillage();
          } else if (event['type'] == 'error' ||
              event['type'] == 'disconnected') {
            final message = event['message'] as String;
            if (_room == null) {
              _reset().then((_) {
                if (mounted) setState(() => _error = message);
              });
            } else {
              setState(() {
                _error = message;
                _busy = false;
                if (event['type'] == 'disconnected') {
                  _connected = false;
                  _role = null;
                  _nightPrivate = null;
                  if (event['terminal'] == true) {
                    unawaited(GameBackgroundSession.stop());
                  }
                }
              });
              _refreshVillage();
            }
          }
        });
        final accountSession = await SocialApi.instance.session().catchError(
          (Object _) => null,
        );
        await client.connect(
          widget.online
              ? onlineSocketUri(
                  onlineServerUri(_address.text),
                  _code.text.trim(),
                ).toString()
              : _address.text,
          _code.text,
          _name.text,
          appearance: _appearance!,
          communityNickname: accountSession?.nickname,
          communityToken: widget.online
              ? widget.communityToken ?? accountSession?.token
              : null,
        );
        if (!mounted) return;
        if (_busy) {
          _joinTimeout = Timer(const Duration(seconds: 10), () async {
            await _reset();
            if (mounted) {
              setState(
                () => _error =
                    'Le salon ne répond pas. Vérifie le code et le réseau.',
              );
            }
          });
        }
      }
    } catch (failure) {
      await _reset();
      if (mounted) {
        setState(
          () => _error = gameFailureMessage(failure, online: widget.online),
        );
      }
    }
  }

  Future<bool> _confirmLeave() async {
    if (_room == null && !_busy) return true;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: LocalText(_host != null ? 'Fermer le salon ?' : 'Quitter le salon ?'),
        content: Text(
          _host != null
              ? tr('Tous les joueurs seront déconnectés.')
              : _room != null && _room!['phase'] != 'lobby'
              ? tr('Quitter cet écran efface ta session privée sur cet appareil. Tu ne pourras plus récupérer ton rôle dans cette partie.')
              : tr('Tu pourras rejoindre de nouveau avec le même code.'),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const LocalText('Rester'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: const LocalText('Quitter'),
          ),
        ],
      ),
    );
    if (confirmed != true) return false;
    final host = _host;
    if (host is OnlineHost) {
      try {
        await host.closeRoom();
      } catch (_) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: LocalText(
                'Fermeture non confirmée par le serveur. Vérifie ta connexion et réessaie.',
              ),
            ),
          );
        }
        return false;
      }
    }
    return true;
  }

  bool _returningToVillages = false;

  Future<void> _returnToOnlineVillages({bool closedByHost = false}) async {
    if (_returningToVillages || !mounted) return;
    _returningToVillages = true;
    final navigator = Navigator.of(context);
    final roomRoute = ModalRoute.of(context);
    await _reset();
    if (!mounted) return;
    // Remove the room and any sheet, ceremony or conversation covering it.
    // Recreate discovery so a closed room cannot remain in its cached list.
    unawaited(
      navigator.pushAndRemoveUntil<void>(
        MaterialPageRoute(builder: (_) => const OnlineHubScreen()),
        (route) => route.isFirst && !identical(route, roomRoute),
      ),
    );
    if (closedByHost) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: LocalText('Le MDJ a fermé le salon.')));
    }
  }

  Future<void> _leaveRoom({bool popLocal = false}) async {
    if (!await _confirmLeave() || !mounted) return;
    if (widget.online) {
      await _returnToOnlineVillages();
    } else {
      await _reset();
      if (popLocal && mounted) Navigator.pop(context);
    }
  }

  @override
  Widget build(BuildContext context) => PopScope(
    canPop: _room == null && !_busy,
    onPopInvokedWithResult: (didPop, result) async {
      if (didPop || _spiritDockKey.currentState?.collapse()==true) return;
      if (_room != null && _destination != VillageDestination.village) {
        setState(() => _destination = VillageDestination.village);
        return;
      }
      await _leaveRoom(popLocal: true);
    },
    child: Scaffold(
      appBar: _room != null && hasRoomConfiguration(_room!)
          ? null
          : AppBar(
              title: Text(
                widget.online
                    ? tr('Le village · En ligne')
                    : tr('Le village · Salon local'),
              ),
              actions: const [AudioSettingsButton()],
            ),
      body: _room != null && hasRoomConfiguration(_room!)
          ? _villagePage()
          : Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 600),
                child: ListView(
                  padding: const EdgeInsets.all(24),
                  children: [
                    if (_error != null)
                      Card(
                        color: Theme.of(context).colorScheme.errorContainer,
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: LocalText(_error!),
                        ),
                      ),
                    if (_room == null)
                      ...spaceGameActions(_entry())
                    else
                      ..._lobby(VillageDestination.preparation),
                  ],
                ),
              ),
            ),
    ),
  );

  Future<void> _scanToJoin() async {
    if (_busy || _scanning || _room != null) return;
    if (_name.text.trim().isEmpty || _name.text.trim().length > 24) {
      setState(() => _error = 'Choisis un pseudo de 1 à 24 caractères.');
      _nameFocus.requestFocus();
      return;
    }
    if (_appearance == null) {
      setState(
        () => _error =
            'Choisis Villageois ou Villageoise avant de scanner le salon.',
      );
      return;
    }
    setState(() {
      _scanning = true;
      _error = null;
    });
    LocalInvitation? invitation;
    try {
      invitation = await Navigator.of(context).push<LocalInvitation>(
        MaterialPageRoute(builder: (_) => const ScanInvitationScreen()),
      );
    } finally {
      if (mounted) setState(() => _scanning = false);
    }
    if (!mounted || invitation == null || _busy || _room != null) return;
    _address.text = invitation.address;
    _code.text = invitation.code;
    await _start(false);
  }

  void _showInviteQr() {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (context) => SafeArea(
        child: ConstrainedBox(
          constraints: BoxConstraints(
            maxHeight: MediaQuery.sizeOf(context).height * .9,
          ),
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: InviteQrCard(
              addresses: _addresses,
              code: _room!['code'] as String,
            ),
          ),
        ),
      ),
    );
  }

  Future<void> _copyOnlineInvitation() async {
    final code = _room?['code'] as String?;
    if (code == null || _copyingInvitation) return;
    setState(() => _copyingInvitation = true);
    try {
      final invitation = await loadOnlineInvitation(code);
      if (!mounted || _room?['code'] != code) return;
      await Clipboard.setData(ClipboardData(text: invitation));
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: LocalText('Invitation copiée : partage-la avec tes amis.'),
          ),
        );
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: LocalText('Impossible de copier l’invitation. Réessaie.'),
          ),
        );
      }
    } finally {
      if (mounted) setState(() => _copyingInvitation = false);
    }
  }

  List<Widget> _entry() => [
    LocalText(
      'Rassemble ton village',
      style: Theme.of(context).textTheme.headlineMedium,
    ),
    const SizedBox(height: 12),
    Text(
      widget.online
          ? trf("Rejoins le village de tes amis avec leur code de salon. Retrouvez le jeu sur {0}.", [publicSiteUrl])
          : tr('Connectez vos appareils au même Wi-Fi. Aucun compte ni accès Internet requis.'),
    ),
    const SizedBox(height: 24),
    TextField(
      controller: _name,
      focusNode: _nameFocus,
      enabled: !_busy,
      maxLength: 24,
      decoration: InputDecoration(
        labelText: tr('Pseudo de partie'),
        helperText:
            tr('Visible dans ce salon uniquement. Ton compte reste inchangé.'),
        helperMaxLines: 2,
        border: OutlineInputBorder(),
      ),
    ),
    const SizedBox(height: 12),
    DropdownButtonFormField<String>(
      isExpanded: true,
      initialValue: _appearance,
      key: const ValueKey('lobby-appearance'),
      hint: const LocalText('Choisis Villageois ou Villageoise'),
      decoration: InputDecoration(
        labelText: tr('Sexe / apparence de la carte'),
        helperText: tr('Choix visuel uniquement, sans effet sur les pouvoirs.'),
      ),
      items: const [
        DropdownMenuItem(value: 'male', child: LocalText('Masculin · Villageois')),
        DropdownMenuItem(value: 'female', child: LocalText('Féminin · Villageoise')),
      ],
      onChanged: _busy ? null : (value) => setState(() => _appearance = value),
    ),
    if (widget.online) ...[
      const Center(
        child: Padding(
          padding: EdgeInsets.symmetric(vertical: 12),
          child: LocalText(
            'mordeviel.newtechnologiestg.com',
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
          ),
        ),
      ),
      const SizedBox(height: 16),
    ],
    FilledButton.icon(
      onPressed: _busy ? null : () => _start(true),
      icon: const Icon(Icons.cottage_outlined),
      label: const LocalText('Créer un salon · Je suis le MDJ'),
    ),
    const Padding(
      padding: EdgeInsets.symmetric(vertical: 24),
      child: Divider(),
    ),
    if (!widget.online)
      FilledButton.icon(
        onPressed: _busy || _scanning ? null : _scanToJoin,
        icon: const Icon(Icons.qr_code_scanner),
        label: const LocalText('Scanner pour rejoindre'),
      ),
    const SizedBox(height: 8),
    Text(
      widget.online
          ? tr('Pour rejoindre, saisis le code à six chiffres partagé par le MDJ.')
          : tr('Choisis ton pseudo, puis scanne le QR du MDJ. Ou saisis son adresse et son code ci-dessous.'),
    ),
    const SizedBox(height: 20),
    if (!widget.online)
      TextField(
        controller: _address,
        enabled: !_busy,
        autocorrect: false,
        keyboardType: TextInputType.url,
        decoration: InputDecoration(
          labelText: tr('Adresse affichée par le MDJ'),
          hintText: '192.168.1.10:8080',
          border: OutlineInputBorder(),
        ),
      ),
    const SizedBox(height: 16),
    TextField(
      controller: _code,
      enabled: !_busy,
      keyboardType: TextInputType.number,
      inputFormatters: [
        FilteringTextInputFormatter.digitsOnly,
        LengthLimitingTextInputFormatter(6),
      ],
      decoration: InputDecoration(
        labelText: tr('Code du salon'),
        border: OutlineInputBorder(),
      ),
    ),
    const SizedBox(height: 16),
    OutlinedButton.icon(
      onPressed: _busy ? null : () => _start(false),
      icon: const Icon(Icons.group_add_outlined),
      label: const LocalText('Rejoindre le village'),
    ),
    if (_busy)
      const Padding(
        padding: EdgeInsets.all(24),
        child: Center(child: CircularProgressIndicator()),
      ),
    const SizedBox(height: 24),
    const LocalText(
      'Créez votre salon, choisissez les rôles et découvrez votre carte secrète. Le MDJ guide les nuits, les débats et les votes.',
    ),
  ];

  Future<void> _reconnect() async {
    if (_busy) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      if (_host is OnlineHost) {
        await (_host as OnlineHost).reconnect();
        if (mounted) {
          setState(() {
            _connected = true;
            _busy = false;
            _error = null;
          });
        }
        return;
      }
      await _client!.reconnect();
      _joinTimeout?.cancel();
      _joinTimeout = Timer(const Duration(seconds: 10), () {
        if (mounted && !_connected) {
          setState(() {
            _busy = false;
            _error =
                'Le MDJ ne répond pas. Garde cet écran pour conserver ta session et réessaie.';
          });
        }
      });
    } catch (_) {
      if (mounted) {
        setState(() {
          _busy = false;
          _error = widget.online
              ? tr('Reconnexion impossible. Vérifie Internet et réessaie.')
              : tr('Reconnexion impossible. Vérifie le Wi-Fi et réessaie.');
        });
      }
    }
  }

  Future<void> _configure(String id, int count) async {
    final host=_host, room=_room;
    if(host==null || room==null)return;
    final deck = Map<String, int>.from(host.deck);
    final before=deck[id]??0;
    deck[id] = count;
    if(count>before){
      final needed=roomPackIds({...room,'deck':deck},playsAudio:true)
          .difference(roomPackIds(room,playsAudio:true));
      if(needed.isNotEmpty && !await prepareRoomContent(context,{...room,'deck':deck},playsAudio:true))return;
    }
    if(!mounted || host!=_host || _room?['phase']!='lobby' || (host.deck[id]??0)!=before)return;
    host.configure({...host.deck,id:count}, campOnly: _room!['seer_camp_only'] == true);
  }

  void _nightCommand(VoidCallback command) {
    try {
      command();
      if (mounted && _error != null) setState(() => _error = null);
    } catch (error) {
      setState(() => _error = gameFailureMessage(error, online: widget.online));
    }
  }

  bool _checkingActionPacks = false;
  Future<void> _narratedCommand(VoidCallback command) async {
    final room = _room, host = _host;
    if (_checkingActionPacks || room == null || host == null) return;
    _checkingActionPacks = true;
    final revision = (room['game'] as Map?)?['phase_revision'];
    try {
      if (!await prepareRoomContent(context, room, playsAudio: true) ||
          !mounted ||
          !identical(_host, host)) {
        return;
      }
      if ((_room?['game'] as Map?)?['phase_revision'] != revision) {
        setState(
          () => _error =
              'Le jeu a avancé pendant le téléchargement. Consulte la phase actuelle avant de relancer ton action.',
        );
        return;
      }
      _nightCommand(command);
    } finally {
      _checkingActionPacks = false;
    }
  }

  List<Widget> _lobby(VillageDestination section, {double? mapHeight}) {
    if (!hasRoomConfiguration(_room!)) {
      return [IncompatibleRoomNotice(onLeave: _leaveRoom)];
    }
    final players = (_room!['players'] as List).cast<Map<String, dynamic>>();
    final self = players.where((p) => p['id'] == _client?.id).firstOrNull;
    final ready = players.where((p) => p['ready'] == true).length;
    final started = _room!['phase'] != 'lobby';
    final deck = Map<String, int>.from(_room!['deck'] as Map);
    final assignments = _room!['assignments'];
    if (started &&
        _host != null &&
        (assignments is! Map ||
            players.any(
              (player) => !classicRoles.any(
                (role) => role.id == assignments[player['id']],
              ),
            ))) {
      return [IncompatibleRoomNotice(onLeave: _leaveRoom)];
    }
    final total = deck.values.fold(0, (a, b) => a + b);
    final game = _room!['game'] as Map?;
    final day = [
      'day',
      'mayor_election',
      'voting',
      'vote_result',
    ].contains(_room!['phase']);
    final pack =
        _room!['phase'] == 'wolves' &&
        (_host != null ||
            (_nightPrivate?['is_pack'] == true ||
                    _nightPrivate?['role'] == 'werewolf') &&
                _nightPrivate?['alive'] == true);
    List messages = [];
    if (day) {
      messages = game?['day_messages'] as List? ?? [];
    } else if (pack && _host != null) {
      messages = (_room!['game_host'] as Map?)?['wolf_messages'] as List? ?? [];
    } else if (pack) {
      messages = _nightPrivate?['messages'] as List? ?? [];
    }
    final bubbleAuthors = messages
        .map((message) => message['author'] as String)
        .toSet();
    dynamic rawReactions;
    if (day) {
      rawReactions = game?['reactions'];
    } else if (pack) {
      if (_host != null) {
        final hostGame = _room?['game_host'] as Map?;
        rawReactions = hostGame?['wolf_reactions'];
      } else {
        rawReactions = _nightPrivate?['reactions'];
      }
    }
    final spirits = _spiritData;
    void sendSpirit(String action,String value){
      _client?.gameAction('spirit.$action',game!['phase_revision'] as int,
        target:action=='chat'?null:value,text:action=='chat'?value:null);
    }
    final mapReactions = (rawReactions as List? ?? const [])
        .whereType<Map>()
        .toList();
    return [
      if (_client != null &&
          self != null &&
          !started &&
          [
            VillageDestination.preparation,
            VillageDestination.actions,
          ].contains(section))
        _readySwitch(self,section),
      if (_canAddBots && (section!=VillageDestination.preparation || _prepTab==0) &&
          !started &&
          [
            VillageDestination.village,
            VillageDestination.preparation,
            VillageDestination.actions,
          ].contains(section))
        OutlinedButton.icon(
          key: const ValueKey('add-room-bots'),
          onPressed: _addingBots || !_connected ? null : _addTestBots,
          icon: const Icon(Icons.smart_toy_outlined),
          label: Text(
            _addingBots
                ? tr('Connexion des bots…')
                : tr('Ajouter des joueurs virtuels'),
          ),
        ),
      if (section == VillageDestination.preparation && (started || _host==null || _prepTab==0)) ...[
        if(!started && _host!=null)
          Container(
            margin:const EdgeInsets.only(bottom:12),
            padding:const EdgeInsets.all(16),
            decoration:BoxDecoration(
              borderRadius:BorderRadius.circular(18),
              border:Border.all(color:GameTheme.gold.withValues(alpha:.5)),
              image:const DecorationImage(image:AssetImage('assets/backgrounds/landscape.jpg'),fit:BoxFit.cover),
            ),
            child:Container(
              padding:const EdgeInsets.symmetric(horizontal:14,vertical:10),
              decoration:BoxDecoration(borderRadius:BorderRadius.circular(12),color:GameTheme.ink.withValues(alpha:.86)),
              child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
                Text(tr('Code du salon'),style:const TextStyle(color:GameTheme.gold)),
                SelectableText(_room!['code'] as String,style:Theme.of(context).textTheme.displaySmall?.copyWith(letterSpacing:4,fontWeight:FontWeight.bold)),
                Text("${editionName(_room!['pack_label']??'classic')}   ·   ${trf('Maître du jeu : {0}',[_room!['host']])}"),
              ]),
            ),
          )
        else ...[
        Text(
          !started
              ? tr('Le village se rassemble')
              : _room!['phase'] == 'ended'
              ? tr('La partie est terminée')
              : day
              ? tr('Le village est en conseil')
              : _room!['phase'] == 'role_reveal'
              ? tr('Découvrez vos cartes')
              : tr('Le village vit son histoire'),
          style: Theme.of(context).textTheme.headlineMedium,
        ),
        const SizedBox(height: 16),
        LocalText('Code du salon', style: Theme.of(context).textTheme.labelLarge),
        SelectableText(
          _room!['code'] as String,
          style: Theme.of(context).textTheme.displaySmall,
        ),
        Text(trf("Maître du jeu : {0}", [_room!['host']])),
        ],
        OutlinedButton.icon(
          onPressed: () => showGameCodex(context, _room!),
          icon: const Icon(Icons.menu_book),
          label: const LocalText('Codex et règles de la partie'),
        ),
        const SizedBox(height: 16),
      ],
      if (section == VillageDestination.village) ...[
        ValueListenableBuilder<Set<String>>(
          valueListenable: _voiceSpeakers,
          builder: (context, speakers, _) => VillageMap(
            spirits:spirits,
            onFloat:spirits==null||game?['paused']==true?null:(point)=>sendSpirit('move','${point.dx.toStringAsFixed(4)},${point.dy.toStringAsFixed(4)}'),
            speakers: speakers,
            reactions: mapReactions,
            onPointerActivity: _mapPointerActivity,
            protectedPlayerId: _protectedPlayerId(game),
            spyingHouses: {
              if (game?['phase'] == 'wolves') ...[
                if (_host != null)
                  ...((_room?['game_host'] as Map?)?['spotted_girls']
                              as List? ??
                          const [])
                      .whereType<String>()
                else if (_nightPrivate?['phase_revision'] ==
                    game?['phase_revision']) ...[
                  ...(_nightPrivate?['spotted_girls'] as List? ?? const [])
                      .whereType<String>(),
                  if (_nightPrivate?['role'] == 'little_girl' &&
                      _nightPrivate?['alive'] == true &&
                      _nightPrivate?['is_pack'] != true &&
                      _client?.id != null)
                    _client!.id!,
                ],
              ],
            },
            displayHeight: mapHeight,
            room: _room!,
            selfId: _client?.id,
            bubbleAuthors: bubbleAuthors,
            onHouse: _openHouse,
            onChat: _openChat,
          ),
        ),
        if (_client != null &&
            _supportsFeature('house_reactions') &&
            _nightPrivate?['alive'] == true &&
            (day && game?['chat_open'] == true ||
                pack && _nightPrivate?['can_act'] == true))
          TextButton.icon(
            icon: const Icon(Icons.add_reaction_outlined),
            label: const LocalText('Réagir sur ma maison'),
            onPressed: () async {
              final sticker = await showStickerPicker(context);
              if (!mounted || sticker == null || _room == null) return;
              _client?.gameAction(
                'reaction.send',
                (_room!['game'] as Map)['phase_revision'] as int,
                text: stickerMessage(sticker),
              );
            },
          ),
        const SizedBox(height: 20),
        Text(
          started
              ? (day
                    ? tr('Le conseil vous attend')
                    : tr('Le village retient son souffle'))
              : tr('Votre histoire commence ici'),
          style: Theme.of(context).textTheme.headlineSmall,
        ),
        const SizedBox(height: 12),
        FilledButton.icon(
          onPressed: () => setState(
            () => _destination = !started
                ? VillageDestination.preparation
                : day
                ? VillageDestination.council
                : VillageDestination.actions,
          ),
          icon: Icon(
            !started
                ? Icons.tune
                : day
                ? Icons.forum_outlined
                : Icons.nights_stay_outlined,
          ),
          label: LocalText(
            !started
                ? 'Préparer la partie'
                : day
                ? 'Rejoindre le conseil'
                : _host != null
                ? 'Conduire la nuit'
                : 'Voir mon action',
          ),
        ),
        if (!started && _host != null && !widget.online)
          OutlinedButton.icon(
            onPressed: _showInviteQr,
            icon: const Icon(Icons.qr_code_2),
            label: const LocalText('Inviter par QR code'),
          ),
      ],
      if (section == VillageDestination.village ||
          (section == VillageDestination.preparation && (started || _host==null || _prepTab==0)) ||
          section == VillageDestination.actions) ...[
        if (_canAddBots) ...[
          if (_testBots != null || (_room?['bot_count'] as int? ?? 0) > 0)
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(
                      widget.online
                          ? tr('Joueurs virtuels · MDJ')
                          : tr('Simulation · Administrateur'),
                      style: const TextStyle(fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 8),
                    const LocalText(
                      'Les bots décident seuls. Lance les appels et les votes avec les commandes du MDJ.',
                    ),
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const LocalText('Pause des bots'),
                      value: _botsPaused,
                      onChanged: !_connected
                          ? null
                          : (value) => _configureBots(paused: value),
                    ),
                    DropdownButtonFormField<int>(
                      key: ValueKey('bot-speed-$_botDelay'),
                      initialValue: _botDelay,
                      decoration: InputDecoration(
                        labelText: tr('Vitesse de décision'),
                      ),
                      items: const [
                        DropdownMenuItem(
                          value: 250,
                          child: LocalText('Rapide · 0,25 s'),
                        ),
                        DropdownMenuItem(
                          value: 900,
                          child: LocalText('Normale · 0,9 s'),
                        ),
                        DropdownMenuItem(
                          value: 2500,
                          child: LocalText('Lente · 2,5 s'),
                        ),
                      ],
                      onChanged: (value) {
                        if (value != null) {
                          _configureBots(delay: value);
                        }
                      },
                    ),
                  ],
                ),
              ),
            ),
        ],
        if (_room?['test_mode'] == true || _room?['has_bots'] == true)
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 12),
            child: LocalText(
              'PARTIE AVEC BOTS · Statistiques publiques désactivées',
              style: TextStyle(
                color: GameTheme.gold,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
      ],
      if (section == VillageDestination.village) ...[
        if (started && _role != null)
          OutlinedButton.icon(
            onPressed: () => _showRole(
              context,
              configuredRole(
                _role!,
                feminine: _femaleFor(_client?.id),
                seerCampOnly: _room!['seer_camp_only'] == true,
              ),
              covered: true,
            ),
            icon: const Icon(Icons.style_outlined),
            label: const LocalText('Ma carte secrète'),
          ),
      ],
      if (section == VillageDestination.actions) ...[
        if (!started)
          const LocalText('La partie commencera après la préparation du salon.'),
        if (game != null &&
            (game['vote_result'] as Map?)?['eliminated'] != null)
          SentenceWheel(
            transitionPending: _room?['transition'] != null,
            intense: _ambience == CardAmbience.intense,
            horror: _ambience == CardAmbience.horror,
            key: _sentenceKey,
            game: game.cast<String, dynamic>(),
            isHost: _host != null,
            onSpin: () => _nightCommand(() => _host!.spinSentence()),
            onContinue: _host == null
                ? null
                : () => _narratedCommand(_continueSentence),
            name: (id) =>
                players
                    .where((player) => player['id'] == id)
                    .map((player) => player['nickname'] as String)
                    .firstOrNull ??
                'Joueur',
          ),
        if (started)
          NightPanel(
            key: _phasePanelKey,
            showDayChat: false,
            room: _room!,
            privateState: _nightPrivate,
            isHost: _host != null,
            connected: _connected,
            onStart: (seconds) => _narratedCommand(
              () => _host!.schedulePhase('night', seconds: seconds),
            ),
            onAdvance: () => _narratedCommand(() => _host!.advanceNight()),
            onCallNight: (action) =>
                _narratedCommand(() => _host!.callNight(action)),
            onFinishNight: () =>
                _narratedCommand(() => _host!.schedulePhase('day')),
            onPause: () => _nightCommand(() => _host!.pauseNight()),
            onResume: () => _nightCommand(() => _host!.resumeNight()),
            onVote: (seconds) =>
                _narratedCommand(() => _host!.startVote(seconds: seconds)),
            onChat: (value) => _nightCommand(() => _host!.setDayChat(value)),
            onAction: (action, revision, {target, save, kill, text, targets}) =>
                _client!.gameAction(
                  action,
                  revision,
                  target: target,
                  save: save,
                  kill: kill,
                  text: text,
                  targets: targets,
                ),
          ),
      ],
      if (section == VillageDestination.preparation) ...[
        if (_host != null) ...[
          const SizedBox(height: 16),
          if (!started) ...[
            if(_prepTab==0) ...[
            if (!widget.online)
              InviteQrCard(
                addresses: _addresses,
                code: _room!['code'] as String,
              ),
            if (widget.online)
              OutlinedButton.icon(
                onPressed: _copyingInvitation ? null : _copyOnlineInvitation,
                icon: const Icon(Icons.copy),
                label: Text(
                  _copyingInvitation
                      ? tr('Préparation de l’invitation…')
                      : tr('Copier l’invitation en ligne'),
                ),
              ),
            const SizedBox(height: 12),
            Text(
              widget.online
                  ? tr('Copie l’invitation pour partager le site, le code du salon et le lien de téléchargement disponible.')
                  : tr('Partage une adresse Wi-Fi et le code avec tes amis :'),
            ),
            if (!widget.online)
              for (final address in _addresses)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  title: SelectableText(address),
                  trailing: IconButton(
                    tooltip: tr('Copier l’adresse'),
                    icon: const Icon(Icons.copy),
                    onPressed: () =>
                        Clipboard.setData(ClipboardData(text: address)),
                  ),
                ),
            if (!widget.online && _addresses.isEmpty)
              const LocalText(
                'Aucune adresse réseau détectée. Vérifie ta connexion Wi-Fi.',
              ),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              title: const LocalText('Accepter de nouveaux joueurs'),
              value: !(_room!['locked'] as bool),
              onChanged: (value) => _host!.setLocked(!value),
            ),
            if (widget.online)
              OutlinedButton.icon(
                onPressed: _inviteFriend,
                icon: const Icon(Icons.person_add_alt),
                label: const LocalText('Inviter un ami'),
              ),
            ],
            if(_prepTab==1) ...[
              _editionGrid(),
            if (_room!['pack_label']=='mixed')
              Text(mixedText('Profil → Mes cartes mixtes · Modifie les exemplaires pour ce salon uniquement.', 'Profile → My mixed cards · Customize individual copies for this room only.')),
            const LocalText(
              'Le décor est partagé. Les pouvoirs suivent chaque carte : consulte le Codex pour les variantes Intense/Horreur.',
            ),
            OutlinedButton.icon(
              onPressed: _editCardStyles,
              icon: const Icon(Icons.style_outlined),
              label: const LocalText('Personnaliser les cartes · Mode Mixte'),
            ),
            ],
            if(_prepTab==2) ...[
            Text(
              mixedText('Répartition des rôles','Role distribution'),
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const LocalText(
              'Chaque modification remet les joueurs en attente de confirmation.',
            ),
            for (final role in playableClassicRoles)
              ListTile(
                contentPadding: EdgeInsets.zero,
                leading: LineupThumbnail(role:role,room:_room!,count:deck[role.id]??0),
                title: Text(role.name),
                subtitle: Text(
                  role.id == 'villager' || role.id == 'werewolf'
                      ? tr(role.camp)
                      : role.id == 'sisters'
                      ? tr('Village · Deux cartes ensemble')
                      : trf("{0} · Unique", [tr((role.camp).toString())]),
                ),
                trailing: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    IconButton(
                      tooltip: trf("Retirer {0}", [role.name]),
                      icon: const Icon(Icons.remove_circle_outline),
                      onPressed: (deck[role.id] ?? 0) > 0
                          ? () => _configure(
                              role.id,
                              (deck[role.id] ?? 0) -
                                  (role.id == 'sisters' ? 2 : 1),
                            )
                          : null,
                    ),
                    Text('${deck[role.id] ?? 0}'),
                    IconButton(
                      tooltip: trf("Ajouter {0}", [role.name]),
                      icon: const Icon(Icons.add_circle_outline),
                      onPressed:
                          (deck[role.id] ?? 0) <
                              (role.id == 'villager' || role.id == 'werewolf'
                                  ? 20
                                  : role.id == 'sisters'
                                  ? 2
                                  : 1)
                          ? () => _configure(
                              role.id,
                              (deck[role.id] ?? 0) +
                                  (role.id == 'sisters' ? 2 : 1),
                            )
                          : null,
                    ),
                  ],
                ),
              ),
            ],
            if(_prepTab==3) ...[
              Text(mixedText('Règles et ambiance','Rules and atmosphere'),style:Theme.of(context).textTheme.titleLarge),
            VoiceSettings(
              audio: ClassicAudio.instance,
              onNarrationChange: _configureNarration,
            ),
            OutlinedButton.icon(
              onPressed: _editSentences,
              icon: const Icon(Icons.edit_outlined),
              label: const LocalText('Modifier les sentences de la roue'),
            ),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              title: const LocalText('Variante Voyante : camp uniquement'),
              subtitle: const LocalText('Désactivé : elle découvre le rôle exact.'),
              value: _room!['seer_camp_only'] == true,
              onChanged: (value) => _host!.configure(deck, campOnly: value),
            ),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              title: const LocalText('Révéler les cartes à l’élimination'),
              subtitle: const LocalText(
                'Sinon les autres joueurs voient un dos de carte. Ce choix est public au Codex.',
              ),
              value: _room!['reveal_roles_on_death'] == true,
              onChanged: (value) => _host!.configure(
                deck,
                campOnly: _room!['seer_camp_only'] == true,
                revealOnDeath: value,
              ),
            ),
            SwitchListTile(
              title: const LocalText('Révéler la Sorcière au joueur sauvé'),
              subtitle: const LocalText(
                'Son pseudo est montré uniquement à la personne sauvée par sa potion de vie.',
              ),
              value: _room!['reveal_rescuer'] == true,
              onChanged: (value) => _host!.configure(
                deck,
                campOnly: _room!['seer_camp_only'] == true,
                revealRescuer: value,
              ),
            ),
            SwitchListTile(
              title:Text('👻 $spiritTitle'),subtitle:Text(spiritRules),
              value:_room!['spirit_mode']==true,
              onChanged:(value)=>_host!.configure(deck,campOnly:_room!['seer_camp_only']==true,spiritMode:value),
            ),
            ],
            if (_room!['launch_error'] != null)
              LocalText(_room!['launch_error'] as String),
          ] else
            ExpansionTile(
              title: const LocalText('Distribution privée · MDJ'),
              subtitle: const LocalText('À consulter à l’abri des regards'),
              children: [
                for (final player in players)
                  ListTile(
                    title: Text(player['nickname'] as String),
                    subtitle: Text(
                      configuredRole(
                        (_room!['assignments'] as Map)[player['id']] as String,
                        feminine: _femaleFor(player['id']),
                      ).name,
                    ),
                  ),
              ],
            ),
          if(started || _prepTab==0) ...[
          const SizedBox(height: 12),
          const LocalText(
            'Garde cette application ouverte au premier plan. Le MDJ ne compte pas parmi les joueurs.',
          ),
          ExpansionTile(
            title: const LocalText('Diagnostic des connexions'),
            children: [
              for (final line
                  in (_room!['connection_diagnostics'] as List? ?? const []))
                ListTile(dense: true, title: Text(line as String)),
            ],
          ),
          ],
        ] else ...[
          const SizedBox(height: 16),
          Text(
            _connected
                ? tr('Connecté au village')
                : tr('Déconnecté — garde cet écran pour récupérer ta session.'),
          ),
          if (!_connected)
            FilledButton.icon(
              onPressed: _busy ? null : _reconnect,
              icon: const Icon(Icons.refresh),
              label: Text(_busy ? tr('Reconnexion…') : tr('Se reconnecter')),
            ),
          if (started && _connected && _role != null)
            FilledButton.icon(
              onPressed: () => _showRole(
                context,
                configuredRole(
                  _role!,
                  feminine: _femaleFor(_client?.id),
                  seerCampOnly: _room!['seer_camp_only'] == true,
                ),
                covered: true,
              ),
              icon: const Icon(Icons.visibility_outlined),
              label: const LocalText('Consulter ma carte secrète'),
            ),
          if (!started)
            Text(
              _room!['locked'] == true
                  ? tr('Les inscriptions sont fermées.')
                  : tr('Les inscriptions sont ouvertes.'),
            ),
        ],
        if (started || _host == null || _prepTab == 0) ...[
        const SizedBox(height: 24),
        Text(
          started
              ? trf("{0} joueurs · Distribution terminée", [players.length])
              : trf("{0}/{1} joueurs · {2} prêts", [players.length, _room!['capacity'] ?? 20, ready]),
          style: Theme.of(context).textTheme.titleLarge,
        ),
        if (players.isEmpty)
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 24),
            child: LocalText('Les maisons attendent leurs habitants…'),
          ),
        for (final player in players)
          Card(
            child: ListTile(
              leading: Icon(
                player['background'] == true && player['ready'] == true
                    ? Icons.check_circle
                    : player['connected'] != true
                    ? Icons.wifi_off
                    : player['ready'] == true
                    ? Icons.check_circle
                    : Icons.person_outline,
              ),
              title: Text(
                '${player['nickname']}${player['is_bot'] == true ? tr(' · Virtuel') : ''}${player['id'] == _client?.id ? tr(' (toi)') : ''}',
              ),
              subtitle: LocalText(
                !started &&
                        player['background'] == true &&
                        player['ready'] == true
                    ? 'Prêt · En arrière-plan'
                    : player['connected'] != true
                    ? 'Déconnecté'
                    : started &&
                          (_room!['game'] as Map?)?['alive_ids'] is List &&
                          !((_room!['game'] as Map)['alive_ids'] as List)
                              .contains(player['id'])
                    ? 'Éliminé'
                    : started
                    ? 'Dans la partie'
                    : player['ready'] == true
                    ? 'Prêt'
                    : 'En préparation',
              ),
              trailing: _host == null || started
                  ? null
                  : IconButton(
                      tooltip: tr('Retirer ce joueur'),
                      icon: const Icon(Icons.person_remove_outlined),
                      onPressed: () async {
                        try {
                          await _host!.kick(player['id'] as String);
                        } catch (_) {
                          if (mounted) {
                            setState(
                              () => _error = 'Impossible de retirer ce joueur.',
                            );
                          }
                        }
                      },
                    ),
            ),
          ),
        const SizedBox(height: 24),
        Text(
          started
              ? tr('Le MDJ dirige les appels, la discussion et les votes du village.')
              : trf("Pack {0} · 4 joueurs minimum, hors MDJ.", [switch (_room?["pack_label"]) {
                  "mixed" => tr("Mixte"),
                  "horror" => tr("Horreur"),
                  "intense" => tr("Intense Premium · Gratuit"),
                  _ => tr("Classique"),
                }]),
        ),
        const SizedBox(height: 16),
        OutlinedButton(
          onPressed: _leaveRoom,
          child: LocalText(_host != null ? 'Fermer le salon' : 'Quitter le salon'),
        ),
        ],
      ],
    ];
  }
}
