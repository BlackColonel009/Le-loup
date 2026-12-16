import 'dart:async';
import 'package:flutter/widgets.dart';
import 'package:audioplayers/audioplayers.dart';
import '../audio/classic_audio.dart';
import '../audio/secondary_audio_policy.dart';

/// Original short UI chimes, independent of the narrator's audio channel.
class ChallengeSounds {
  static AudioPlayer? _player;
  static DateTime? _last;
  static void play({bool completed = false}) {
    final settings = ClassicAudio.instance;
    final state = WidgetsBinding.instance.lifecycleState;
    if (state != null && state != AppLifecycleState.resumed) return;
    if (settings.muted || settings.effectLevel == 0) return;
    final now = DateTime.now();
    if (_last != null && now.difference(_last!).inMilliseconds < 850) return;
    _last = now;
    final player = _player ??= AudioPlayer();
    unawaited(() async {
      try {
        await prepareSecondaryAudioPlayer(player);
        await player.play(
            AssetSource(
              'audio/classic/challenge_${completed ? 'unlock' : 'progress'}.wav',
            ),
          volume: settings.effectVolume(.42),
          );
      } catch (_) {
        // A reward chime must never take focus from the game voice.
      }
    }());
  }

  static void stop() {
    unawaited(
      _player?.stop().catchError((Object _) {}) ?? Future<void>.value(),
    );
  }
}
