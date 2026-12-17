import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/audio/classic_audio.dart';
import 'package:mordeviel/audio/voice_profiles.dart';
import 'package:mordeviel/village/ending_data.dart';
import 'package:mordeviel/cards/classic_role.dart';
import 'classic_audio_test.dart' show FakeAudio, recordedTestProfiles, state;

Future<void> flush() async {
  for (var i = 0; i < 12; i++) {
    await Future<void>.delayed(Duration.zero);
  }
}

void main() {
  test('Prestige 100 plays howl then chime then Sage', () async {
    final backend = FakeAudio();
    final audio = ClassicAudio(backend: backend, fadeDuration: Duration.zero);
    audio.room(state('ended', 10), isHost: true);
    await audio.settled;
    backend.calls.clear();
    final owner = Object();
    audio.celebrate(owner, 'immortal', () => true);
    for (final asset in [
      'prestige_howl.wav',
      'prestige_chime.wav',
      'sage/immortal.wav',
    ]) {
      await flush();
      expect(backend.calls.last, asset);
      backend.completed.add(null);
    }
    await audio.settled;
    audio.dispose();
  });

  test(
    'Trois tirs puis cri seulement pour un loup publiquement révélé',
    () async {
      for (final role in ['werewolf', 'villager']) {
        final backend = FakeAudio();
        final audio = ClassicAudio(
          backend: backend,
          fadeDuration: Duration.zero,
        );
        audio.room(state('ended', 10), isHost: true);
        await audio.settled;
        backend.calls.clear();
        audio.deathSpeech(role, cause: 'hunter');
        await flush();
        expect(backend.calls.last, 'hunter_volley.wav');
        backend.completed.add(null);
        await flush();
        if (role == 'werewolf') {
          expect(backend.calls.last, 'wolf_fall.wav');
          backend.completed.add(null);
          await flush();
        } else {
          expect(backend.calls, isNot(contains('wolf_fall.wav')));
        }
        audio.stopDeathSpeech();
        await audio.settled;
        audio.dispose();
      }
    },
  );
  test('Le son de combustion est réservé au feu de Sulfuron', () async {
    final backend = FakeAudio();
    final audio = ClassicAudio(backend: backend, fadeDuration: Duration.zero);
    audio.room(state('ended', 10), isHost: true);
    await audio.settled;
    backend.calls.clear();

    audio.deathSpeech('seer', cause: 'vote');
    await flush();
    expect(backend.calls, isNot(contains('sulfuron_fire.wav')));
    expect(backend.calls.last, 'neural/classic_female/death_seer.wav');

    audio.stopDeathSpeech();
    backend.completed.add(null);
    await flush();
    audio.deathSpeech('seer', cause: 'vote', burning: true);
    await flush();
    expect(backend.calls.last, 'sulfuron_fire.wav');
    audio.stopDeathSpeech();
    await audio.settled;
    audio.dispose();
  });
  test(
    'La réplique de sauvetage peut être écoutée en privé sur un téléphone local',
    () async {
      final backend = FakeAudio();
      final audio = ClassicAudio(backend: backend, fadeDuration: Duration.zero);
      audio.room(state('dawn', 1), isHost: false);
      await audio.settled;
      audio.revival();
      await flush();
      expect(backend.calls.last, 'neural/old_witch/revival.wav');
      backend.completed.add(null);
      await audio.settled;
      audio.dispose();
    },
  );
  TestWidgetsFlutterBinding.ensureInitialized();
  test('Tous les rôles et la Villageoise disposent de dernières paroles', () {
    expect(deathSpeeches.keys.toSet(), classicRoles.map((r) => r.id).toSet());
    expect(deathSpeechFor('villager', feminine: true), villagerFemaleSpeech);
    expect(deathSpeechFor(null), isNull);
    for (final speech in deathSpeeches.values) {
      expect(speech.text, isNotEmpty);
    }
  });
  test(
    'Passer une carte coupe sa voix puis démarre celle de la suivante',
    () async {
      final backend = FakeAudio();
      final audio = ClassicAudio(
        backend: backend,
        profiles: recordedTestProfiles,
        fadeDuration: Duration.zero,
      );
      addTearDown(audio.dispose);
      audio.room(state('ended', 10), isHost: true);
      await audio.settled;
      audio.deathSpeech('seer');
      await flush();
      expect(backend.calls.last, 'neural/classic_female/death_seer.wav');
      audio.stopDeathSpeech();
      audio.deathSpeech('guardian');
      await flush();
      expect(backend.calls.last, 'neural/intense_male/death_guardian.wav');
      backend.completed.add(null);
      await audio.settled;
      expect(audio.error, isNull);
    },
  );
  test(
    'Dernières paroles puis jingle puis victoire, sans chevauchement',
    () async {
      final backend = FakeAudio();
      final audio = ClassicAudio(
        backend: backend,
        profiles: recordedTestProfiles,
        fadeDuration: Duration.zero,
      );
      addTearDown(audio.dispose);
      audio.room(state('ended', 10), isHost: true);
      await audio.settled;
      backend.calls.clear();
      audio.deathSpeech('hunter');
      audio.ending('village');
      await flush();
      expect(backend.calls.last, 'neural/intense_male/death_hunter.wav');
      backend.completed.add(null);
      await flush();
      expect(backend.calls.last, 'ending_bright.wav');
      expect(backend.calls, isNot(contains('neural/duke/ended_village.wav')));
      backend.completed.add(null);
      await flush();
      expect(backend.calls.last, 'neural/duke/ended_village.wav');
      backend.completed.add(null);
      await audio.settled;
      expect(audio.error, isNull);
    },
  );

  test(
    'Voix coupées : le jingle sombre reste audible pour les Loups',
    () async {
      final backend = FakeAudio();
      final audio = ClassicAudio(
        backend: backend,
        profiles: recordedTestProfiles,
        fadeDuration: Duration.zero,
      );
      addTearDown(audio.dispose);
      audio.levels(narration: false);
      audio.room(state('ended', 10), isHost: true);
      await audio.settled;
      backend.calls.clear();
      audio.deathSpeech('seer');
      audio.ending('wolves');
      await flush();
      expect(backend.calls.where((s) => s.endsWith('.wav')), [
        'ending_dark.wav',
      ]);
      backend.completed.add(null);
      await audio.settled;
      expect(backend.calls.where((s) => s.endsWith('.wav')), [
        'ending_dark.wav',
      ]);
    },
  );

  test('Rôle secret et joueur local : aucune réplique révélatrice', () async {
    final backend = FakeAudio();
    final audio = ClassicAudio(
      backend: backend,
      profiles: recordedTestProfiles,
      fadeDuration: Duration.zero,
    );
    addTearDown(audio.dispose);
    audio.room(state('ended', 10), isHost: true);
    await audio.settled;
    backend.calls.clear();
    audio.deathSpeech(null);
    await audio.settled;
    expect(backend.calls, isEmpty);
    audio.room(state('ended', 10), isHost: false);
    await audio.settled;
    backend.calls.clear();
    audio.deathSpeech('elder', cursed: true);
    audio.ending('wolves');
    await audio.settled;
    expect(backend.calls, isEmpty);
  });

  test('Quitter la partie annule une annonce en cours et sa suite', () async {
    final backend = FakeAudio();
    final audio = ClassicAudio(
      backend: backend,
      profiles: recordedTestProfiles,
      fadeDuration: Duration.zero,
    );
    addTearDown(audio.dispose);
    audio.room(state('ended', 10), isHost: true);
    await audio.settled;
    audio.deathSpeech('elder', cursed: true);
    audio.ending('village');
    await flush();
    expect(backend.calls.last, 'neural/old_wizard/elder_curse.wav');
    audio.room(null, isHost: false);
    await audio.settled;
    expect(backend.calls, isNot(contains('ending_bright.wav')));
    expect(audio.error, isNull);
  });

  test('Silence général annule la suite de la cérémonie', () async {
    final backend = FakeAudio();
    final audio = ClassicAudio(
      backend: backend,
      profiles: recordedTestProfiles,
      fadeDuration: Duration.zero,
    );
    addTearDown(audio.dispose);
    audio.room(state('ended', 10), isHost: true);
    await audio.settled;
    audio.ending('wolves');
    await flush();
    expect(backend.calls.last, 'ending_dark.wav');
    audio.levels(mute: true);
    await audio.settled;
    expect(backend.calls, isNot(contains('neural/werewolf/ended_wolves.wav')));
    expect(audio.error, isNull);
  });

  test('Toutes les nouvelles annonces sont déclarées et livrées', () {
    for (final ending in gameEndings.values) {
      final profile = ending.profile == 'sulfuron'
          ? sulfuronCharacterVoice
          : voiceProfileById(ending.profile);
      expect(profile.supports(ending.cue), isTrue);
      expect(
        File(
          'assets/audio/classic/${profile.assetFor(ending.cue)}',
        ).existsSync(),
        isTrue,
      );
    }
    for (final speech in [
      ...deathSpeeches.values,
      elderCurseSpeech,
      villagerFemaleSpeech,
    ]) {
      final profile = speech.profile == 'sulfuron'
          ? sulfuronCharacterVoice
          : voiceProfileById(speech.profile);
      expect(profile.supports(speech.cue), isTrue);
      expect(
        File(
          'assets/audio/classic/${profile.assetFor(speech.cue)}',
        ).existsSync(),
        isTrue,
      );
    }
    for (final asset in ['ending_bright.wav', 'ending_dark.wav']) {
      expect(
        File('assets/audio/classic/$asset').lengthSync(),
        greaterThan(100000),
      );
    }
  });
}
