import 'package:mordeviel/content/game_language.dart';
import 'package:flutter/material.dart';

/// A room alias is never saved to the community account or reused automatically.
class RoomIdentity {
  const RoomIdentity(this.nickname, this.appearance);
  final String nickname;
  final String? appearance;
}

Future<String?> chooseRoomNickname(BuildContext context) async =>
    (await chooseRoomIdentity(context))?.nickname;

Future<RoomIdentity?> chooseRoomIdentity(
  BuildContext context, {
  bool asHost = false,
}) async {
  final controller = TextEditingController();
  String? appearance;
  final form = GlobalKey<FormState>();
  final result = await showDialog<RoomIdentity>(
    context: context,
    builder: (dialog) {
      void submit() {
        if (form.currentState!.validate()) {
          Navigator.pop(
            dialog,
            RoomIdentity(controller.text.trim(), appearance),
          );
        }
      }

      return AlertDialog(
        title: const LocalText('Qui seras-tu dans ce village ?'),
        content: SingleChildScrollView(
          child: Form(
            key: form,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const LocalText(
                  'Choisis un pseudo pour ce salon. Ton pseudo de compte reste inchangé ; tu pourras choisir un autre nom à ta prochaine entrée.',
                ),
                const SizedBox(height: 18),
                TextFormField(
                  key: const ValueKey('room-nickname'),
                  controller: controller,
                  autofocus: true,
                  maxLength: 24,
                  textCapitalization: TextCapitalization.words,
                  textInputAction: TextInputAction.next,
                  decoration: InputDecoration(
                    labelText: tr('Pseudo de partie'),
                    border: OutlineInputBorder(),
                  ),
                  validator: (value) =>
                      value == null ||
                          value.trim().isEmpty ||
                          value.trim().length > 24
                      ? 'Choisis un pseudo de 1 à 24 caractères.'
                      : null,
                  onFieldSubmitted: (_) => submit(),
                ),
                if (!asHost) ...[
                  const SizedBox(height: 14),
                  DropdownButtonFormField<String>(
                    key: const ValueKey('room-appearance'),
                    isExpanded: true,
                    decoration: InputDecoration(
                      labelText: tr('Votre carte de village'),
                      border: OutlineInputBorder(),
                    ),
                    hint: const LocalText('Villageois ou Villageoise ?'),
                    items: const [
                      DropdownMenuItem(
                        value: 'male',
                        child: LocalText('Masculin · Villageois'),
                      ),
                      DropdownMenuItem(
                        value: 'female',
                        child: LocalText('Féminin · Villageoise'),
                      ),
                    ],
                    validator: (value) => value == null
                        ? 'Choisis Villageois ou Villageoise.'
                        : null,
                    onChanged: (value) => appearance = value,
                  ),
                  const SizedBox(height: 8),
                  const LocalText(
                    'Ce choix détermine votre carte de Simple Villageois, sans changer ses pouvoirs.',
                    style: TextStyle(fontSize: 12),
                  ),
                ],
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
            onPressed: submit,
            child: const LocalText('Entrer dans le village'),
          ),
        ],
      );
    },
  );
  // Wait for the dialog exit animation before disposing the editing controller.
  await Future<void>.delayed(const Duration(milliseconds: 250));
  controller.dispose();
  return result;
}
