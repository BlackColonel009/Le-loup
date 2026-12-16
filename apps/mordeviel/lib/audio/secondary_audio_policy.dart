import 'package:audioplayers/audioplayers.dart';

const mordevielMasterMix = .92;

/// UI sounds must mix with the game narrator instead of requesting audio focus.
final _secondaryAudioSetup = Expando<Future<void>>();
final _narrationAudioSetup = Expando<Future<void>>();

Future<void> prepareSecondaryAudioPlayer(AudioPlayer player) {
  final existing = _secondaryAudioSetup[player];
  if (existing != null) return existing;

  final setup = player.setAudioContext(
    AudioContextConfig(
      focus: AudioContextConfigFocus.mixWithOthers,
    ).build(),
  );
  _secondaryAudioSetup[player] = setup;
  return setup;
}

/// The narrator is the one player allowed to claim the app's audio focus.
Future<void> prepareNarrationAudioPlayer(AudioPlayer player) {
  final existing = _narrationAudioSetup[player];
  if (existing != null) return existing;

  final setup = player.setAudioContext(
    AudioContextConfig(focus: AudioContextConfigFocus.gain).build(),
  );
  _narrationAudioSetup[player] = setup;
  return setup;
}
