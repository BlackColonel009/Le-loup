import '../content/game_language.dart';
import 'package:flutter/material.dart';
import 'classic_audio.dart';
import 'package:local_host/local_host.dart' show mdjNarrationLines;
import '../content/pack_store.dart';
import '../content/downloads_screen.dart';
import '../content/require_packs.dart';

class VoiceSettings extends StatelessWidget {
  const VoiceSettings({super.key, required this.audio, this.onNarrationChange});
  final ClassicAudio audio;
  final void Function(String profile, bool automatic)? onNarrationChange;
  Future<void> select(BuildContext context, String id) async {
    if (onNarrationChange != null &&
        audio.roomAutomatic &&
        !id.startsWith('classic_')) {
      if (!await ensurePacksAvailable(
            context,
            ['voice-${id.replaceAll('_', '-')}'],
            reason:
                tr('Pour lire les annonces du MDJ avec cette voix, installe son pack audio. Les extraits de test sont déjà inclus.'),
          ) ||
          !context.mounted) {
        return;
      }
    }
    if (onNarrationChange == null) {
      audio.selectVoice(id);
    } else {
      onNarrationChange!(id, audio.roomAutomatic);
    }
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: audio,
    builder: (context, _) {
      final selected = audio.voiceProfile;
      final available = audio.availableVoices;
      if (available.isEmpty) {
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            LocalText('Narration', style: Theme.of(context).textTheme.titleLarge),
            const SizedBox(height: 8),
            const LocalText('Les appels sont lus en direct par le maître du jeu.'),
            const SizedBox(height: 8),
            const LocalText(
              'Les nouvelles voix expressives seront proposées après validation des essais.',
            ),
            const SizedBox(height: 20),
          ],
        );
      }
      final choices = available.where(
        (profile) => profile.edition == selected.edition,
      );
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          LocalText('Voix OFF', style: Theme.of(context).textTheme.titleLarge),
          if (onNarrationChange != null)
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              title: const LocalText('Voix automatique du MDJ'),
              subtitle: const LocalText(
                'Appels et rendormissements pour tout le salon. Désactive pour les annoncer toi-même.',
              ),
              value: audio.roomAutomatic,
              onChanged: (value) async {
                if (value && !selected.id.startsWith('classic_')) {
                  if (!await ensurePacksAvailable(
                        context,
                        ['voice-${selected.id.replaceAll('_', '-')}'],
                        reason:
                            tr('Les annonces automatiques nécessitent le pack de la voix choisie.'),
                      ) ||
                      !context.mounted) {
                    return;
                  }
                }
                onNarrationChange!(selected.id, value);
              },
            ),
          SwitchListTile(
            contentPadding: EdgeInsets.zero,
            title: Text(
              onNarrationChange == null
                  ? tr('Activer les voix OFF')
                  : tr('Écouter les voix sur cet appareil'),
            ),
            value: audio.narrationEnabled,
            onChanged: (value) => audio.levels(narration: value),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            key: ValueKey('edition-${selected.edition}'),
            initialValue: selected.edition,
            isExpanded: true,
            decoration: InputDecoration(labelText: tr('Ambiance de la voix')),
            items: [
              for (final edition in available.map((p) => p.edition).toSet())
                DropdownMenuItem(value: edition, child: LocalText(edition)),
            ],
            onChanged: (edition) {
              if (edition != null) {
                select(
                  context,
                  available
                      .firstWhere((profile) => profile.edition == edition)
                      .id,
                );
              }
            },
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            key: ValueKey('voice-${selected.id}'),
            initialValue: selected.id,
            isExpanded: true,
            decoration: InputDecoration(
              labelText: tr('Narrateur ou narratrice'),
            ),
            items: [
              for (final profile in choices)
                DropdownMenuItem(value: profile.id, child: LocalText(profile.label)),
            ],
            onChanged: (id) {
              if (id != null) select(context, id);
            },
          ),
          const SizedBox(height: 10),
          LocalText(selected.description),
          if (!GameLanguage.instance.english && !selected.id.startsWith('classic_'))
            ListenableBuilder(
              listenable: PackStore.instance,
              builder: (context, _) => ListTile(
                contentPadding: EdgeInsets.zero,
                leading: Icon(
                  GameLanguage.instance.english || PackStore.instance.installed(
                        'voice-${selected.id.replaceAll('_', '-')}',
                      )
                      ? Icons.offline_pin
                      : Icons.download,
                ),
                title: Text(
                  GameLanguage.instance.english || PackStore.instance.installed(
                        'voice-${selected.id.replaceAll('_', '-')}',
                      )
                      ? tr('Voix disponible hors connexion')
                      : tr('Pack vocal à télécharger avant de jouer'),
                ),
                trailing: TextButton(
                  onPressed: () => Navigator.of(context).push(
                    MaterialPageRoute<void>(
                      builder: (_) => DownloadsScreen(
                        requiredPackIds: {
                          'voice-${selected.id.replaceAll('_', '-')}',
                        },
                      ),
                    ),
                  ),
                  child: const LocalText('Ouvrir'),
                ),
              ),
            ),
          if (!mdjNarrationLines.keys.every(
            (cue) => selected.supports('mdj_$cue.wav'),
          )) ...[
            const SizedBox(height: 8),
            Text(
              trf("{0}/{1} annonces disponibles. Les autres annonces restent à lire par le maître du jeu pendant leur préparation.", [mdjNarrationLines.keys.where((cue) => selected.supports('mdj_$cue.wav')).length, mdjNarrationLines.length]),
            ),
          ],
          const SizedBox(height: 10),
          OutlinedButton.icon(
            onPressed: audio.canPreviewVoice ? audio.previewVoice : null,
            icon: const Icon(Icons.record_voice_over_outlined),
            label: const LocalText('Écouter cette voix'),
          ),
          Text(
            onNarrationChange != null
                ? tr('Le profil choisi par le MDJ s’applique à tous les joueurs du salon.')
                : tr('Voix validée. Le choix est conservé et s’applique au prochain appel.'),
            style: Theme.of(context).textTheme.bodySmall,
          ),
          const SizedBox(height: 20),
        ],
      );
    },
  );
}
