import '../content/game_language.dart';
import 'dart:async';
import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:local_host/local_host.dart';
import 'voice_profiles.dart';
import '../village/ending_data.dart';
import '../content/pack_store.dart';
import '../content/pack_messages.dart';
import 'secondary_audio_policy.dart';

enum AudioScene { welcome, host, silent }

abstract interface class AudioBackend {
  Stream<void> get cueFinished;
  Future<void> music(double volume);
  Future<void> cue(String asset, double volume);
  Future<void> musicVolume(double volume);
  Future<void> cueVolume(double volume);
  Future<void> stopCue();
  Future<void> weather(String? asset, double volume);
  Future<void> thunder(double volume);
  Future<void> stop();
  Future<void> dispose();
}

class AssetAudioBackend implements AudioBackend {
  static bool available(String asset) =>
      GameLanguage.instance.path(asset)!=null ||
      !asset.startsWith('neural/') ||
      asset.startsWith('neural/classic_') ||
      asset.endsWith('/preview.wav') ||
      PackStore.instance.pathFor('assets/audio/classic/$asset') != null;
  final _music = AudioPlayer();
  final _cue = AudioPlayer();
  final _rain = AudioPlayer();
  final _thunder = AudioPlayer();
  String? _rainAsset;
  int _weatherGeneration = 0;

  Future<void> fadeWeather() async {
    final generation = ++_weatherGeneration;
    if (_rainAsset == null) {
      await weather(null, 0);
      return;
    }
    final rain = _rain.volume;
    final thunder = _thunder.volume;
    for (var step = 15; step >= 0; step--) {
      await Future<void>.delayed(const Duration(milliseconds: 50));
      if (generation != _weatherGeneration) return;
      await Future.wait([
        _rain.setVolume(rain * step / 16),
        _thunder.setVolume(thunder * step / 16),
      ]);
    }
    if (generation == _weatherGeneration) await weather(null, 0);
  }
  @override
  Stream<void> get cueFinished => _cue.onPlayerComplete;
  @override
  Future<void> music(double volume) async {
    await prepareSecondaryAudioPlayer(_music);
    if (_music.state == PlayerState.playing) {
      await _music.setVolume(volume);
      return;
    }
    await _music.setReleaseMode(ReleaseMode.loop);
    await _music.play(
      AssetSource('audio/classic/moonlit_village.wav'),
      volume: volume,
    );
  }

  @override
  Future<void> cue(String asset, double volume) async {
    await prepareNarrationAudioPlayer(_cue);
    await _cue.stop();
    final path = GameLanguage.instance.path(asset) ?? PackStore.instance.pathFor('assets/audio/classic/$asset');
    if (!available(asset)) {
      throw MissingPackException(downloadablePackForAsset(asset)!);
    }
    await _cue.play(
      path == null
          ? AssetSource('audio/classic/$asset')
          : DeviceFileSource(path),
      volume: volume,
    );
  }

  @override
  Future<void> musicVolume(double volume) async {
    if (volume > 0 && _music.state != PlayerState.playing) {
      await music(volume);
    } else {
      await _music.setVolume(volume);
    }
  }

  @override
  Future<void> cueVolume(double volume) => _cue.setVolume(volume);
  @override
  Future<void> stopCue() => _cue.stop();
  @override
  Future<void> weather(String? asset, double volume) async {
    final generation = ++_weatherGeneration;
    if (asset == null || volume == 0) {
      _rainAsset = null;
      await Future.wait([_rain.release(), _thunder.release()]);
    } else if (_rainAsset == asset) {
      await _rain.setVolume(volume);
      await _thunder.setVolume((volume * 2).clamp(0, 1));
    } else {
      await prepareSecondaryAudioPlayer(_rain);
      await _rain.setReleaseMode(ReleaseMode.loop);
      if (generation != _weatherGeneration) return;
      await _rain.play(AssetSource('audio/classic/$asset'), volume: volume);
      if (generation != _weatherGeneration) {
        await _rain.release();
        return;
      }
      _rainAsset = asset;
    }
  }

  @override
  Future<void> thunder(double volume) async {
    await prepareSecondaryAudioPlayer(_thunder);
    await _thunder.stop();
    await _thunder.play(
      AssetSource('audio/classic/thunder.wav'),
      volume: volume,
    );
  }

  @override
  Future<void> stop() async {
    await Future.wait([_cue.stop(), _music.stop(), weather(null, 0)]);
  }

  @override
  Future<void> dispose() async {
    _weatherGeneration++;
    await _cue.dispose();
    await _music.dispose();
    await _rain.dispose();
    await _thunder.dispose();
  }
}

/// Une seule régie par appareil. Les instantanés réseau ne rejouent pas un appel.
class ClassicAudio extends ChangeNotifier with WidgetsBindingObserver {
  ClassicAudio({
    AudioBackend? backend,
    List<VoiceProfile>? profiles,
    this.fadeDuration = const Duration(seconds: 3),
  }) : _backend = backend,
       _profiles = List.unmodifiable(profiles ?? voiceProfiles) {
    _voiceProfile = _findVoice(null);
    _completion = backend?.cueFinished.listen((_) => _cueEnded());
  }
  static final instance = ClassicAudio();
  static const _voiceDuck = .16;
  static const _musicReturnDuration = Duration(milliseconds: 450);
  final Duration fadeDuration;
  AudioBackend? _backend;
  final List<VoiceProfile> _profiles;
  List<VoiceProfile> get availableVoices =>
      _profiles.where((p) => p.isApproved).toList(growable: false);
  VoiceProfile _findVoice(String? id) => _profiles.firstWhere(
    (p) => p.id == id && p.isApproved,
    orElse: () => _profiles.firstWhere(
      (p) => p.isApproved,
      orElse: () => disabledVoiceProfile,
    ),
  );
  SharedPreferences? _preferences;
  StreamSubscription<void>? _completion;
  Future<void> _pending = Future.value();
  Timer? _save;
  Timer? _storm;
  VillageWeather _weather = const VillageWeather();
  final _weatherClock = Stopwatch();
  bool _gamePaused = false;
  bool _finished = false;
  bool _returningHome = false;
  bool get matchFinished => _finished;
  int? _lastThunder;
  AudioScene scene = AudioScene.silent;
  double musicLevel = .35, voiceLevel = .85, effectLevel = .65;
  bool muted = false;
  bool narrationEnabled = true, whispersEnabled = true;
  bool _foreground = true, _howled = false, _ducked = false, _disposed = false;
  bool _cueIsVoice = false;
  bool _conversation = false;
  bool get narrationPlaying =>
      _ducked && _cueIsVoice && !muted && narrationEnabled;
  double effectVolume(double relativeLevel) =>
      effectLevel * mordevielMasterMix * relativeLevel *
      (narrationPlaying ? .25 : 1);
  void conversation(bool active) {
    if (_conversation == active || _disposed) return;
    _conversation = active;
    _queue((backend) => backend.musicVolume(_bedVolume));
  }

  bool _opening = false;
  Completer<void>? _welcomeHowl;
  bool _welcomeHowlActive = false;
  Future<void> get welcomeHowlFinished =>
      _welcomeHowl?.future.timeout(
        const Duration(seconds: 15),
        onTimeout: () {},
      ) ??
      Future<void>.value();
  int _epoch = 0, _fade = 0, _cueTicket = 0;
  String? _lastCue, _currentVoice, _lastPotionCue;
  int _stories = 0;
  int _deathTicket = 0;
  Completer<void>? _cancelCurrentStory;
  String? error;
  List<String> missingPackIds = const [];
  VoiceProfile _voiceProfile = voiceProfiles.first;
  VoiceProfile? _roomVoice;
  bool roomAutomatic = true;
  bool automaticNarrationPreferred = true;
  VoiceProfile get voiceProfile => _roomVoice ?? _voiceProfile;
  String? _narrationRoom;
  int _narrationRevision = -1;
  int _narrationGeneration = 0;
  bool _currentStoryAutomatic = false;
  Future<void> get settled => _pending;

  Future<void> initialize() async {
    try {
      await PackStore.instance.initialize();
    } catch (_) {
      /* Classic audio works without optional download storage. */
    }
    WidgetsBinding.instance.addObserver(this);
    restoreSettings(await SharedPreferences.getInstance());
    _backend = AssetAudioBackend();
    _completion = _backend!.cueFinished.listen((_) => _cueEnded());
    // The opening screen may have selected its scene before initialization ended.
    _queue((backend) async {
      if (_audible) await backend.music(_bedVolume);
    });
  }

  void restoreSettings(SharedPreferences preferences) {
    _preferences = preferences;
    musicLevel = (_preferences!.getDouble('audio.music') ?? .35).clamp(0, 1);
    voiceLevel = (_preferences!.getDouble('audio.voice') ?? .85).clamp(0, 1);
    effectLevel = (_preferences!.getDouble('audio.effect') ?? .65).clamp(0, 1);
    muted = _preferences!.getBool('audio.muted') ?? false;
    whispersEnabled = _preferences!.getBool('audio.whispers') ?? true;
    narrationEnabled = _preferences!.getBool('audio.narration') ?? true;
    automaticNarrationPreferred =
        _preferences!.getBool('audio.automaticMDJ') ?? true;
    _voiceProfile = _findVoice(_preferences!.getString('audio.voiceProfile'));
    notifyListeners();
  }

  void selectVoice(String id) {
    final next = _findVoice(id);
    if (_voiceProfile.id == next.id) return;
    _voiceProfile = next;
    _saveSettings();
    notifyListeners();
  }

  void preferAutomaticNarration(bool value) {
    automaticNarrationPreferred = value;
    _saveSettings();
  }

  bool get canPreviewVoice =>
      _backend != null &&
      voiceProfile.supports('preview.wav') &&
      !muted &&
      _foreground &&
      narrationEnabled &&
      !_opening &&
      voiceLevel > 0;
  void previewVoice() {
    if (canPreviewVoice) _play('preview.wav', voice: true, preview: true);
  }

  bool get _audible => !muted && _foreground && scene != AudioScene.silent;
  double get _bedVolume => _audible
      ? musicLevel *
            mordevielMasterMix *
            (_ducked
                ? _voiceDuck
                : _conversation
                ? .5
                : 1)
      : 0;

  void _queue(Future<void> Function(AudioBackend) action) {
    final backend = _backend;
    if (backend == null || _disposed) return;
    _pending = _pending.then((_) async {
      if (_disposed) return;
      try {
        await action(backend);
      } catch (failure) {
        missingPackIds = failure is MissingPackException
            ? [failure.packId]
            : const [];
        error = failure is MissingPackException
            ? failure.message
            : 'Lecture audio indisponible. Vérifie la sortie sonore puis réessaie.';
        _ducked = false;
        try {
          await backend.musicVolume(_bedVolume);
        } catch (_) {
          /* Sortie absente. */
        }
        if (!_disposed) notifyListeners();
      }
    });
  }

  void _setScene(AudioScene next) {
    if (scene == next) return;
    if (scene == AudioScene.host) _returningHome = true;
    _finished = false;
    _deathTicket++;
    _cancelStory();
    scene = next;
    if (next != AudioScene.host) {
      _storm?.cancel();
      _storm = null;
      _weather = const VillageWeather();
      _weatherClock.stop();
      _lastThunder = null;
    }
    _lastCue = null;
    _currentVoice = null;
    _ducked = false;
    final epoch = ++_epoch;
    _fade++;
    _queue((backend) async {
      await backend.stop();
      if (epoch != _epoch || !_audible) return;
      await backend.music(0);
      _fadeIn(epoch, duration: next == AudioScene.welcome && _returningHome
          ? const Duration(milliseconds: 1500) : null);
      _returningHome = false;
    });
    notifyListeners();
  }

  void welcome() {
    _opening = false;
    _setScene(AudioScene.welcome);
    if (!_howled) {
      _howled = true;
      _welcomeHowl = Completer<void>();
      if (_backend == null || muted || effectLevel == 0) {
        _welcomeHowl!.complete();
      }
      _play('wolf_howl.mp3', voice: false);
    }
  }

  void opening() {
    _opening = true;
    _setScene(AudioScene.welcome);
  }

  void openingScratch(int strike) {
    if (_opening &&
        scene == AudioScene.welcome &&
        (strike == 1 || strike == 2)) {
      _play('claw_$strike.wav', voice: false);
    }
  }

  void openingTear() {
    if (_opening && scene == AudioScene.welcome) {
      _play('curtain_tear.wav', voice: false);
    }
  }

  void silence() {
    _opening = false;
    _setScene(AudioScene.silent);
  }

  void leaveRoom() {
    if (scene == AudioScene.welcome) return;
    _narrationGeneration++;
    _cueTicket++;
    _cancelStory();
    _roomVoice = null;
    roomAutomatic = true;
    _narrationRoom = null;
    _narrationRevision = -1;
    if (scene == AudioScene.silent) {
      _epoch++;
      _ducked = false;
      _queue((backend) => backend.stop());
    } else {
      silence();
    }
  }

  void room(Map<String, dynamic>? room, {required bool isHost}) {
    if (room == null) {
      leaveRoom();
      return;
    }
    _opening = false;
    final voice = room['narration_profile'] as String?;
    final next = voice == null ? null : _findVoice(voice);
    final automatic = room['automatic_narration'] != false;
    if (_roomVoice?.id != next?.id || roomAutomatic != automatic) {
      _narrationGeneration++;
      _roomVoice = next;
      roomAutomatic = automatic;
      _cancelStory();
      _cueTicket++;
      _queue((backend) => backend.stopCue());
      notifyListeners();
    }
    if (!isHost) {
      _narrationRoom = null;
      _narrationRevision = -1;
      silence();
      return;
    }
    _setScene(AudioScene.host);
    final game = room['game'] as Map?;
    final ended = game?['phase'] == 'ended' || room['phase'] == 'ended';
    final changed = ended != _finished;
    _finished = ended;
    if (ended && changed) {
      _storm?.cancel();
      _storm = null;
      _weather = const VillageWeather();
      _weatherClock.stop();
      _lastThunder = null;
      _cueTicket++;
      if (_currentStoryAutomatic || (_stories == 0 && _ducked)) {
        _cancelStory();
        _ducked = false;
        _queue((backend) => backend.stopCue());
      }
      final backend = _backend;
      if (backend is AssetAudioBackend) {
        unawaited(backend.fadeWeather().catchError((Object _) {
          if (_finished) _queue((b) => b.weather(null, 0));
        }));
      } else {
        _queue((b) => b.weather(null, 0));
      }
    }
    if (!ended) _updateWeather(game);
    if (changed) notifyListeners();
    if (game == null) {
      _narrationRoom = room['code'] as String?;
      _narrationRevision = -1;
      _lastCue = null;
      _currentVoice = null;
      return;
    }
    final phase = game['phase'] as String? ?? room['phase'] as String?;
    final potionId = '${room['code']}:${game['night']}';
    if (phase == 'witch' &&
        game['narration_events'] is List &&
        (room['game_host'] as Map?)?['potion_used'] == true &&
        _lastPotionCue != potionId) {
      _lastPotionCue = potionId;
      _story([(asset: 'witch_potion.wav', profile: 'old_witch')]);
    }
    if (game['narration_events'] is List) {
      final previousVoice = _currentVoice;
      final events = (game['narration_events'] as List).cast<Map>();
      if (_narrationRoom != room['code']) {
        _narrationRoom = room['code'] as String?;
        _narrationRevision = events.isEmpty
            ? -1
            : (events.last['revision'] as int) - 1;
      }
      if (phase == 'ended') {
        _narrationGeneration++;
        if (_currentStoryAutomatic) _cancelStory();
        if (events.isNotEmpty) {
          _narrationRevision = events.last['revision'] as int;
        }
        _currentVoice = null;
        if (previousVoice != null) notifyListeners();
        return;
      }
      final latest = events
          .where((event) => (event['revision'] as int) > _narrationRevision)
          .lastOrNull;
      if (latest != null) {
        final event = latest;
        _narrationGeneration++;
        if (_currentStoryAutomatic) _cancelStory();
        _narrationRevision = event['revision'] as int;
        _currentVoice = event['cue'] as String;
        if (roomAutomatic) {
          final generation = _narrationGeneration;
          _story(
            [(asset: _currentVoice!, profile: voiceProfile.id)],
            automatic: true,
            isCurrent: () => generation == _narrationGeneration,
          );
        }
      }
      if (previousVoice != _currentVoice) notifyListeners();
      return;
    }
    if (!roomAutomatic) return;
    if (phase == 'witch' &&
        (room['game_host'] as Map?)?['potion_used'] == true &&
        _lastPotionCue != potionId) {
      _lastPotionCue = potionId;
      final witch = _profiles.where((p) => p.id == 'old_witch').firstOrNull;
      if (witch != null) {
        _play('witch_potion.wav', voice: true, profile: witch);
      }
      return;
    }
    if (game['night_menu'] == true) {
      if (_currentVoice != null) {
        _currentVoice = null;
        _cueTicket++;
        notifyListeners();
      }
      return;
    }
    final id =
        '${room['code']}:${game['night']}:${game['phase_revision']}:$phase';
    if (id == _lastCue) return;
    _lastCue = id;
    // The final ceremony is scheduled after the death cards, never twice here.
    if (phase == 'ended') {
      _currentVoice = null;
      notifyListeners();
      return;
    }
    final asset = '$phase.wav';
    if (!voiceAssets.contains(asset)) {
      if (_currentVoice != null) {
        _currentVoice = null;
        _cueTicket++;
        notifyListeners();
      }
      return;
    }
    _currentVoice = asset;
    _play(asset, voice: true);
  }

  static const voiceAssets = {
    'role_reveal.wav',
    'sleep.wav',
    'seer.wav',
    'wolves.wav',
    'witch.wav',
    'dawn.wav',
    'hunter.wav',
    'day.wav',
    'voting.wav',
    'vote_result.wav',
    'ended_village.wav',
    'ended_wolves.wav',
    'ended_draw.wav',
  };

  void _updateWeather(Map? game) {
    final next = VillageWeather.fromMap(game?['weather'] as Map?);
    final changed = next.session != _weather.session;
    _gamePaused = game?['paused'] == true;
    if (changed || next.elapsedMs != _weather.elapsedMs) {
      _weatherClock
        ..reset()
        ..start();
    }
    _weather = next;
    if (changed) {
      _lastThunder = null;
      final epoch = _epoch;
      _queue((backend) async {
        if (epoch == _epoch) await _applyWeather(backend);
      });
    }
    _scheduleStorm();
  }

  Future<void> _applyWeather(AudioBackend backend) async {
    if (_finished) return;
    try {
      await backend.weather(
        _audible &&
                scene == AudioScene.host &&
                _weather.raining &&
                effectLevel > 0
            ? 'rain_loop.wav'
            : null,
        effectLevel * .32 * mordevielMasterMix * (_ducked ? .25 : 1),
      );
    } catch (_) {
      // Une ambiance indisponible ne doit pas empêcher l'annonce d'un rôle.
      error = 'L’ambiance météo est indisponible sur cette sortie sonore.';
      if (!_disposed) notifyListeners();
    }
  }

  void _scheduleStorm() {
    if (_backend == null ||
        !_audible ||
        scene != AudioScene.host ||
        !_weather.storm ||
        effectLevel == 0) {
      _storm?.cancel();
      _storm = null;
      return;
    }
    _storm ??= Timer.periodic(
      const Duration(milliseconds: 200),
      (_) => _stormTick(),
    );
  }

  void _stormTick() {
    if (!_audible || _ducked || _gamePaused || scene != AudioScene.host) return;
    final event = _weather.thunderAt(
      _weather.elapsedMs + _weatherClock.elapsedMilliseconds,
    );
    if (event == null || event == _lastThunder) return;
    _lastThunder = event;
    final epoch = _epoch;
    _queue((backend) async {
      if (epoch == _epoch &&
          _audible &&
          !_ducked &&
          _weather.storm &&
          effectLevel > 0) {
        await backend.thunder(effectLevel * .65 * mordevielMasterMix);
      }
    });
  }

  void _cancelStory() {
    final current = _cancelCurrentStory;
    if (current != null && !current.isCompleted) current.complete();
  }

  void stopDeathSpeech() {
    _deathTicket++;
    _cancelStory();
    _queue((backend) => backend.stopCue());
  }

  void deathSpeech(
    String? publicRole, {
    String? cause,
    String? edition,
    bool cursed = false,
    bool feminine = false,
    bool burning = false,
  }) {
    final speech = deathSpeechFor(
      publicRole,
      cursed: cursed,
      feminine: feminine,
    );
    if (!_audible || scene != AudioScene.host) return;
    if (speech == null &&
        !burning &&
        cause != 'sulfuron_fire' &&
        cause != 'hunter' &&
        !(cause == 'vote' && edition == 'intense')) {
      return;
    }
    stopDeathSpeech();
    final ticket = _deathTicket;
    _story([
      if (burning || cause == 'sulfuron_fire')
        (asset: 'sulfuron_fire.wav', profile: null),
      if (cause == 'hunter') (asset: 'hunter_volley.wav', profile: null),
      if (cause == 'hunter' && wolfRoleIds.contains(publicRole))
        (asset: 'wolf_fall.wav', profile: null),
      if (cause == 'vote' && edition == 'intense')
        (asset: 'sentence_electric.wav', profile: null),
      if (speech != null) (asset: speech.cue, profile: speech.profile),
    ], isCurrent: () => ticket == _deathTicket);
  }

  void revival() {
    stopDeathSpeech();
    final ticket = _deathTicket;
    _story(
      [(asset: 'revival.wav', profile: 'old_witch')],
      privateCue: true,
      isCurrent: () => ticket == _deathTicket,
    );
  }

  void sulfuronSpeech(String cue, {bool private = false}) {
    // Local players stay silent: a private sound would identify the Fourbe.
    if (private && scene == AudioScene.silent) return;
    stopDeathSpeech();
    final ticket = _deathTicket;
    _story(
      [(asset: '$cue.wav', profile: 'sulfuron')],
      privateCue: private,
      isCurrent: () => ticket == _deathTicket,
    );
  }

  static const _whisper = VoiceProfile('whisper', 'Village', 'Accueil', '', 'whispers/', isApproved: true);
  bool get canWhisper => _backend != null && !_disposed && _audible &&
      scene == AudioScene.welcome && !_opening && !_ducked && _stories == 0 &&
      whispersEnabled && narrationEnabled && voiceLevel > 0;

  bool whisper(Object owner, int id, bool Function() current) {
    final asset = '$id.wav';
    if (!canWhisper || !current() || (GameLanguage.instance.english &&
        GameLanguage.instance.path('whispers/$asset') == null)) return false;
    _story([(asset: asset, profile: 'whisper')], privateCue: true, owner: owner,
      isCurrent: () => scene == AudioScene.welcome && !_opening && whispersEnabled && current());
    return true;
  }

  static const _sage = VoiceProfile('sage', 'Sage', 'Prestige', '', 'sage/', isApproved: true);
  Object? _storyOwner;
  void welcomeChest(Object owner, bool opened, bool Function() current,
      {bool loyalty = false, bool blessed = false, bool accessOnly = false}) {
    final line = opened ? 'welcome_gold.wav' : 'welcome_intro.wav';
    bool available(String name) => !GameLanguage.instance.english ||
        GameLanguage.instance.path('sage/$name') != null;
    _story([
      if (opened) (asset: 'prestige_chime.wav', profile: null),
      if (!opened && loyalty && available('loyalty.wav'))
        (asset: 'loyalty.wav', profile: 'sage')
      else if (!loyalty && !opened && available(line))
        (asset: line, profile: 'sage'),
      if (opened && blessed && available('blessing.wav'))
        (asset: 'blessing.wav', profile: 'sage'),
      if (opened && !accessOnly && available(line))
        (asset: line, profile: 'sage'),
    ], privateCue: true, owner: owner, isCurrent: current);
  }

  void celebrate(Object owner, String cue, bool Function() current) {
    _story([
      if (cue == 'immortal') (asset: 'prestige_howl.wav', profile: null),
      (asset: 'prestige_chime.wav', profile: null),
      if (cue != 'xp' && (!GameLanguage.instance.english ||
          GameLanguage.instance.path('sage/$cue.wav') != null))
        (asset: '$cue.wav', profile: 'sage'),
    ], isCurrent: current, privateCue: true, owner: owner);
  }

  void stopOwnedStory(Object owner) {
    if (identical(owner, _storyOwner) && _cancelCurrentStory?.isCompleted == false) {
      _cancelStory();
    }
  }

  void ending(String? winner) {
    final ending = gameEndings[winner];
    _story([
      (
        asset: winner == 'wolves' ? 'ending_dark.wav' : 'ending_bright.wav',
        profile: null,
      ),
      if (ending != null) (asset: ending.cue, profile: ending.profile),
    ]);
  }

  void _story(
    List<({String asset, String? profile})> cues, {
    bool Function()? isCurrent,
    bool automatic = false,
    bool privateCue = false,
    Object? owner,
  }) {
    if (_backend == null ||
        _disposed ||
        (!(_audible && scene == AudioScene.host) &&
            !(privateCue && !muted && _foreground))) {
      return;
    }
    final epoch = _epoch;
    _stories++;
    _cueTicket++; // Cancel ordinary phase announcements waiting in the queue.
    _queue((backend) async {
      final cancel = Completer<void>();
      _storyOwner = owner;
      _cancelCurrentStory = cancel;
      _currentStoryAutomatic = automatic;
      try {
        for (final cue in cues) {
          if (epoch != _epoch ||
              (!_audible && !(privateCue && !muted && _foreground)) ||
              cancel.isCompleted ||
              (automatic && !roomAutomatic) ||
              isCurrent?.call() == false) {
            break;
          }
          final voice = cue.profile != null;
          final profile = cue.profile == 'whisper' ? _whisper : cue.profile == 'sage' ? _sage : cue.profile == 'sulfuron'
              ? sulfuronCharacterVoice
              : voice
              ? _profiles.where((p) => p.id == cue.profile).firstOrNull
              : null;
          if (voice &&
              (!narrationEnabled ||
                  voiceLevel == 0 ||
                  profile?.supports(cue.asset) != true)) {
            continue;
          }
          if (!voice && effectLevel == 0) continue;
          if (backend is AssetAudioBackend &&
              !AssetAudioBackend.available(
                voice ? profile!.assetFor(cue.asset) : cue.asset,
              )) {
            final id = downloadablePackForAsset(
              voice ? profile!.assetFor(cue.asset) : cue.asset,
            );
            if (id != null) {
              missingPackIds = [id];
              error = MissingPackException(id).message;
              notifyListeners();
            }
            continue;
          }
          _ducked = true;
          _cueIsVoice = voice;
          notifyListeners();
          _fade++;
          await backend.musicVolume(_bedVolume);
          await _applyWeather(backend);
          if (epoch != _epoch || cancel.isCompleted || _disposed || isCurrent?.call() == false) break;
          final finished = Completer<void>();
          final sub = backend.cueFinished.listen((_) {
            if (!finished.isCompleted) finished.complete();
          });
          try {
            await backend.cue(
              voice ? profile!.assetFor(cue.asset) : cue.asset,
              (voice ? voiceLevel : effectLevel) * mordevielMasterMix,
            );
            await Future.any([
              finished.future,
              cancel.future,
            ]).timeout(const Duration(seconds: 20));
            if (owner != null && cancel.isCompleted) await backend.stopCue();
          } finally {
            await sub.cancel();
          }
        }
      } finally {
        if (identical(_cancelCurrentStory, cancel)) {
          _storyOwner = null;
          _cancelCurrentStory = null;
          _currentStoryAutomatic = false;
        }
        _stories--;
        if (_stories == 0) _cueEnded();
      }
    });
  }

  void replay() {
    if (scene == AudioScene.host && _currentVoice != null) {
      _play(_currentVoice!, voice: true);
    }
    if (scene == AudioScene.welcome) _play('wolf_howl.mp3', voice: false);
  }

  bool get canReplay =>
      scene == AudioScene.welcome ||
      scene == AudioScene.host &&
          _currentVoice != null &&
          voiceProfile.supports(_currentVoice!);

  void _play(
    String asset, {
    required bool voice,
    VoiceProfile? profile,
    bool preview = false,
  }) {
    if (_stories > 0 && voice && !preview) return;
    if (voice && !(profile ?? voiceProfile).supports(asset)) return;
    final epoch = _epoch;
    final ticket = ++_cueTicket;
    _queue((backend) async {
      if (epoch != _epoch ||
          ticket != _cueTicket ||
          (!_audible && !(preview && !muted && _foreground && !_opening)) ||
          (voice && !narrationEnabled) ||
          (voice ? voiceLevel : effectLevel) == 0 ||
          (voice && !(profile ?? voiceProfile).supports(asset))) {
        return;
      }
      _ducked = true;
      _cueIsVoice = voice;
      notifyListeners();
      _fade++;
      await backend.musicVolume(_bedVolume);
      if (scene == AudioScene.host) await _applyWeather(backend);
      if (asset == 'wolf_howl.mp3' && scene == AudioScene.welcome) {
        _welcomeHowlActive = true;
      }
      await backend.cue(
        voice ? (profile ?? voiceProfile).assetFor(asset) : asset,
        (voice ? voiceLevel : effectLevel) * mordevielMasterMix,
      );
      if (error != null) {
        error = null;
        missingPackIds = const [];
        notifyListeners();
      }
    });
  }

  void _cueEnded() {
    if (_welcomeHowlActive) {
      _welcomeHowlActive = false;
      if (_welcomeHowl?.isCompleted == false) _welcomeHowl!.complete();
    }
    if (_stories > 0) return;
    _ducked = false;
    if (!_disposed) notifyListeners();
    _fadeIn(
      _epoch,
      from: musicLevel * mordevielMasterMix * _voiceDuck,
      duration: _musicReturnDuration,
    );
    _queue(_applyWeather);
  }

  void _fadeIn(int epoch, {double from = 0, Duration? duration}) {
    final fade = ++_fade;
    final fadeDuration = duration ?? this.fadeDuration;
    unawaited(() async {
      final steps = fadeDuration == Duration.zero ? 1 : 12;
      for (var step = 1; step <= steps; step++) {
        if (fadeDuration != Duration.zero) {
          await Future<void>.delayed(fadeDuration ~/ steps);
        }
        if (_disposed || fade != _fade || epoch != _epoch || !_audible) return;
        final volume = from + (_bedVolume - from) * step / steps;
        _queue((backend) async {
          if (fade == _fade && epoch == _epoch && _audible) {
            await backend.musicVolume(volume);
          }
        });
      }
    }());
  }

  void levels({
    double? music,
    double? voice,
    double? effects,
    bool? mute,
    bool? narration,
    bool? whispers,
  }) {
    whispersEnabled = whispers ?? whispersEnabled;
    if (mute == true || narration == false || voice == 0 || effects == 0) {
      _cancelStory();
    }
    narrationEnabled = narration ?? narrationEnabled;
    musicLevel = (music ?? musicLevel).clamp(0, 1);
    voiceLevel = (voice ?? voiceLevel).clamp(0, 1);
    effectLevel = (effects ?? effectLevel).clamp(0, 1);
    final wasMuted = muted;
    muted = mute ?? muted;
    _fade++;
    final epoch = _epoch;
    _queue((backend) async {
      if (epoch != _epoch) return;
      if (!_audible) {
        await backend.stop();
        _ducked = false;
      } else if (wasMuted) {
        await backend.music(_bedVolume);
        await _applyWeather(backend);
      } else {
        final cueLevel = _cueIsVoice
            ? (narrationEnabled ? voiceLevel : 0.0)
            : effectLevel;
        if (cueLevel == 0) {
          await backend.stopCue();
          _ducked = false;
        } else {
          await backend.cueVolume(cueLevel * mordevielMasterMix);
        }
        await backend.musicVolume(_bedVolume);
        await _applyWeather(backend);
      }
    });
    _scheduleStorm();
    _saveSettings();
    notifyListeners();
  }

  void _saveSettings() {
    _save?.cancel();
    _save = Timer(const Duration(milliseconds: 300), () async {
      await _preferences?.setDouble('audio.music', musicLevel);
      await _preferences?.setDouble('audio.voice', voiceLevel);
      await _preferences?.setDouble('audio.effect', effectLevel);
      await _preferences?.setBool('audio.muted', muted);
      await _preferences?.setBool('audio.whispers', whispersEnabled);
      await _preferences?.setBool('audio.narration', narrationEnabled);
      await _preferences?.setBool(
        'audio.automaticMDJ',
        automaticNarrationPreferred,
      );
      await _preferences?.setString('audio.voiceProfile', _voiceProfile.id);
    });
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    // A microphone permission dialog takes focus while the game stays visible.
    // GameVoice independently silences capture when focus is lost.
    if (state == AppLifecycleState.inactive) return;
    final foreground = state == AppLifecycleState.resumed;
    if (_foreground == foreground) return;
    _cancelStory();
    _foreground = foreground;
    _epoch++;
    _fade++;
    _ducked = false;
    _queue((backend) async {
      await backend.stop();
      if (_audible) await backend.music(_bedVolume);
      if (_audible) await _applyWeather(backend);
    });
    _scheduleStorm();
    // Ne jamais rejouer une narration après un retour au premier plan.
  }

  @override
  void dispose() {
    _cancelStory();
    _disposed = true;
    _fade++;
    _save?.cancel();
    _storm?.cancel();
    _weatherClock.stop();
    _completion?.cancel();
    WidgetsBinding.instance.removeObserver(this);
    final backend = _backend;
    if (backend != null) unawaited(_pending.then((_) => backend.dispose()));
    super.dispose();
  }
}
