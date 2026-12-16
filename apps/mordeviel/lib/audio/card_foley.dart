import 'dart:async';
import 'package:audioplayers/audioplayers.dart';
import 'classic_audio.dart';
import 'secondary_audio_policy.dart';
import '../services/immersion_preferences.dart';

/// Generic private UI sound; never identifies a secret role.
class CardFoley {
  static AudioPlayer? _player;
  static void play() {
    final audio = ClassicAudio.instance;
    if (!ImmersionPreferences.instance.cardSounds ||
        audio.muted ||
        audio.scene == AudioScene.silent ||
        audio.effectLevel == 0) {
      return;
    }
    final player = _player ??= AudioPlayer();
    unawaited(() async {
      try {
        await prepareSecondaryAudioPlayer(player);
        await player.play(
          AssetSource('audio/classic/card_flick.wav'),
          volume: audio.effectVolume(.22),
        );
      } catch (_) {
        // A small interface sound must never interrupt or block narration.
      }
    }());
  }
}
