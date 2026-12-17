import 'package:mordeviel/content/game_language.dart';
import 'package:flutter/material.dart';
import 'classic_audio.dart';
import '../content/language_screen.dart';
import 'voice_settings.dart';
import '../content/downloads_screen.dart';
import '../village/horror_ambience.dart';
import '../services/immersion_preferences.dart';

void showAudioSettings(
  BuildContext context, {
  void Function(String, bool)? onNarrationChange,
}) => showModalBottomSheet<void>(
  context: context,
  isScrollControlled: true,
  builder: (context) => SafeArea(
    child: SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: ListenableBuilder(
        listenable: Listenable.merge([ClassicAudio.instance, GameLanguage.instance]),
        builder: (context, _) {
          final audio = ClassicAudio.instance;
          Widget volume(
            String label,
            double value,
            ValueChanged<double> change,
          ) => Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('${tr(label)} · ${(value * 100).round()} %'),
              Slider(
                value: value,
                label: '${(value * 100).round()} %',
                onChanged: change,
              ),
            ],
          );
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            mainAxisSize: MainAxisSize.min,
            children: [
              LocalText(
                'Ambiance et immersion',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 8),
              ListTile(leading:const Icon(Icons.language),title:const LocalText('Langue · Language'),
                onTap:()=>Navigator.push(context,MaterialPageRoute<void>(builder:(_)=>const LanguageScreen()))),
              const LocalText('Musique, narration, mouvements et vibrations.'),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const LocalText('Couper tous les sons'),
                value: audio.muted,
                onChanged: (value) => audio.levels(mute: value),
              ),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(GameLanguage.instance.english ? 'Village whispers' : 'Murmures du village'),
                subtitle: Text(GameLanguage.instance.english
                    ? 'Occasional voices while idle on the home screen.'
                    : 'Voix occasionnelles pendant les pauses sur l’accueil.'),
                value: audio.whispersEnabled,
                onChanged: (value) => audio.levels(whispers: value),
              ),
              VoiceSettings(audio: audio, onNarrationChange: onNarrationChange),
              ListenableBuilder(
                listenable: ImmersionPreferences.instance,
                builder: (context, _) {
                  final prefs = ImmersionPreferences.instance;
                  return Column(
                    children: [
                      SwitchListTile(
                        contentPadding: EdgeInsets.zero,
                        title: const LocalText('Vibrations des interactions'),
                        value: prefs.vibrations,
                        onChanged: (v) => prefs.configure(haptics: v),
                      ),
                      SwitchListTile(
                        contentPadding: EdgeInsets.zero,
                        title: const LocalText('Bruitages des cartes'),
                        value: prefs.cardSounds,
                        onChanged: (v) => prefs.configure(sounds: v),
                      ),
                      SwitchListTile(
                        contentPadding: EdgeInsets.zero,
                        title: const LocalText('Effets visuels légers'),
                        subtitle: const LocalText(
                          'Moins de mouvements et de particules',
                        ),
                        value: prefs.lightEffects,
                        onChanged: (v) => prefs.configure(light: v),
                      ),
                    ],
                  );
                },
              ),
              ListenableBuilder(
                listenable: HorrorPreferences.instance,
                builder: (context, _) => SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: const LocalText('Frayeurs du thème Horreur'),
                  subtitle: const LocalText(
                    'Hibou, chauves-souris et sons surprises',
                  ),
                  value: HorrorPreferences.instance.scares,
                  onChanged: HorrorPreferences.instance.setScares,
                ),
              ),
              ListTile(
                leading: const Icon(Icons.download_for_offline_outlined),
                title: const LocalText('Mes téléchargements'),
                subtitle: const LocalText('Voix, stickers et thème Horreur'),
                onTap: () => Navigator.of(context).push(
                  MaterialPageRoute<void>(
                    builder: (_) => const DownloadsScreen(),
                  ),
                ),
              ),
              volume(
                'Musique',
                audio.musicLevel,
                (value) => audio.levels(music: value),
              ),
              if (audio.availableVoices.isNotEmpty)
                volume(
                  'Voix du maître du jeu',
                  audio.voiceLevel,
                  (value) => audio.levels(voice: value),
                ),
              volume(
                'Effets sonores',
                audio.effectLevel,
                (value) => audio.levels(effects: value),
              ),
              if (audio.canReplay)
                OutlinedButton.icon(
                  onPressed: audio.muted ? null : audio.replay,
                  icon: const Icon(Icons.replay),
                  label: Text(
                    audio.scene == AudioScene.welcome
                        ? tr('Réécouter le hurlement')
                        : tr('Répéter le dernier appel'),
                  ),
                ),
              if (audio.error != null)
                Text(
                  audio.error!,
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
                ),
              if (audio.missingPackIds.isNotEmpty)
                FilledButton.icon(
                  onPressed: () => Navigator.of(context).push(
                    MaterialPageRoute<void>(
                      builder: (_) => DownloadsScreen(
                        requiredPackIds: audio.missingPackIds.toSet(),
                      ),
                    ),
                  ),
                  icon: const Icon(Icons.download),
                  label: const LocalText('Télécharger le pack audio'),
                ),
              const SizedBox(height: 12),
              const LocalText(
                'En local, les sons de la partie sont diffusés uniquement chez le MDJ. Pense à connecter une enceinte.',
              ),
              const ExpansionTile(
                title: LocalText('Crédits sonores'),
                children: [
                  Padding(
                    padding: EdgeInsets.all(12),
                    child: Text(
                      'Hurlement : Wolf howl, NaturesTemper, Freesound nº 398430, CC0.\n'
                      'Musique : composition originale pour Mordeviel.\n'
                      'Griffures d’ouverture : effets originaux synthétisés pour Mordeviel.\n'
                      'Pluie et grondement : créations originales pour Mordeviel.\n'
                      'Narration neuronale : profils expressifs validés, annonces communes choisies par le maître du jeu.',
                    ),
                  ),
                ],
              ),
            ],
          );
        },
      ),
    ),
  ),
);

class AudioSettingsButton extends StatelessWidget {
  const AudioSettingsButton({super.key, this.onNarrationChange});
  final void Function(String, bool)? onNarrationChange;
  @override
  Widget build(BuildContext context) => IconButton(
    tooltip: tr('Ambiance sonore'),
    onPressed: () =>
        showAudioSettings(context, onNarrationChange: onNarrationChange),
    icon: const Icon(Icons.volume_up_outlined),
  );
}
