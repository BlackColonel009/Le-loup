import 'dart:math';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:mordeviel/audio/classic_audio.dart';
import 'package:mordeviel/audio/village_whispers.dart';
import 'classic_audio_test.dart' show FakeAudio;

class ProbeAudio extends ClassicAudio {
  ProbeAudio(FakeAudio backend)
    : super(backend: backend, fadeDuration: Duration.zero);
  int resets = 0;
  @override
  void stopOwnedStory(Object owner) {
    resets++;
    super.stopOwnedStory(owner);
  }
}

void main() {
  test('Day, night and voice rotation over 10000 draws', () {
    final history = <int>[];
    final random = Random(100);
    for (int i = 0; i < 10000; i++) {
      final hour = i % 24;
      final id = chooseWhisper(hour, history, random);
      expect(history.reversed.take(14), isNot(contains(id)));
      if (history.isNotEmpty) expect(id % 4, isNot(history.last % 4));
      if (id >= 16) expect(id < 20, hour >= 6 && hour < 18);
      history.add(id);
    }
    expect(history.toSet().length, 24);
  });
  testWidgets(
    'Idle only, touch interrupts, no immediate repeat, mute respected',
    (tester) async {
      SharedPreferences.setMockInitialValues({});
      final backend = FakeAudio();
      final audio = ProbeAudio(backend);
      audio.levels(effects: 0);
      audio.welcome();
      await tester.pumpWidget(
        MaterialApp(
          home: VillageWhispers(
            audio: audio,
            available: () => true,
            random: Random(23),
            child: const Scaffold(),
          ),
        ),
      );
      await tester.pump(const Duration(seconds: 40));
      expect(backend.calls.where((x) => x.startsWith('whispers/')), isEmpty);
      await tester.tapAt(const Offset(25, 30));
      await tester.pump(const Duration(seconds: 40));
      expect(backend.calls.where((x) => x.startsWith('whispers/')), isEmpty);
      // Tap while the cue is still playing, before the backend's 20s timeout.
      for (
        var i = 0;
        i < 51 && !backend.calls.any((x) => x.startsWith('whispers/'));
        i++
      ) {
        await tester.pump(const Duration(seconds: 1));
      }
      await tester.pump();
      expect(
        backend.calls.where((x) => x.startsWith('whispers/')),
        hasLength(1),
      );
      expect(audio.error, isNull);
      expect(audio.canWhisper, isFalse);
      final resets = audio.resets;
      await tester.tapAt(const Offset(150, 200));
      await tester.pump();
      expect(audio.resets, greaterThan(resets));
      await tester.pump(const Duration(milliseconds: 10));
      expect(backend.calls, contains('stop-cue'));
      await tester.pump(const Duration(seconds: 100));
      expect(
        backend.calls.where((x) => x.startsWith('whispers/')),
        hasLength(1),
      );
      audio.levels(whispers: false);
      expect(audio.canWhisper, isFalse);
      await tester.pumpWidget(const SizedBox());
      await tester.pump(const Duration(seconds: 1));
      audio.dispose();
    },
  );
}
