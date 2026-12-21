import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'pack_store.dart';
import 'language_io.dart' if (dart.library.html) 'language_web.dart';

class GameLanguage extends ChangeNotifier {
  static final instance = GameLanguage();
  static const pack = 'language-en',
      base = 'assets/language/en/',
      key = 'mordeviel.language';
  bool choose = false;
  Map<String, String> _words = {};
  bool get english => _words.isNotEmpty;
  static const _roomEnglish = {
    'Habitants et préparation':'Room setup',
    'Code du salon':'Room code',
    'Le village se rassemble':'Gather your village',
    'Codex et règles de la partie':'Codex and game rules',
    'Copier l’invitation en ligne':'Copy invite link',
    'Copie l’invitation pour partager le site, le code du salon et le lien de téléchargement disponible.':'Share the website, room code and download link with your friends.',
    'Chaque modification remet les joueurs en attente de confirmation.':'Players must confirm they are ready after each change.',
    'Voix OFF':'Narration',
    'Voix automatique du MDJ':'Automatic narration',
    'Appels et rendormissements pour tout le salon. Désactive pour les annoncer toi-même.':'Announce when roles wake up and go back to sleep. Turn off to lead the game yourself.',
    'Écouter les voix sur cet appareil':'Play voices on this device',
    'Narrateur français posé et clair.':'Calm, clear narration.',
    'Tu es le MDJ. Active le vocal ci-dessous pour que les joueurs puissent se parler dès maintenant.':'As host, you can turn on voice chat for everyone in the room.',
    'Les alertes en arrière-plan sont indisponibles. Vérifie les notifications de Mordeviel dans les réglages Android.':'Background alerts are off. Check Mordeviel’s notification settings on Android.',
    'Personnaliser les cartes · Mode Mixte':'Customize individual cards',
    'Le décor est partagé. Les pouvoirs suivent chaque carte : consulte le Codex pour les variantes Intense/Horreur.':'Everyone shares the same setting. Check the Codex for each card’s powers.',
  };
  String text(String source) => english ? (_roomEnglish[source] ?? _words[source] ?? source) : source;
  PackStore? _activeStore;
  String? path(String asset) =>
      english ? _activeStore?.pathFor('$base$asset') : null;
  Future<void> init() async {
    final p = await SharedPreferences.getInstance();
    final code = p.getString(key);
    choose =
        code == null &&
        !p.getKeys().any(
          (key) =>
              key.startsWith('audio.') ||
              key.startsWith('legend.') ||
              key.startsWith('village_guide') ||
              key.startsWith('immersion_'),
        );
    if (code == null && !choose) await p.setString(key, 'fr');
    if (code == 'en') {
      await PackStore.instance.initialize();
      if (PackStore.instance.installed(pack)) await select(true);
    }
  }

  Future<void> select(bool en, {PackStore? installedStore}) async {
    final store = installedStore ?? PackStore.instance;
    Map<String, String> words = {};
    if (en) {
      if (!store.installed(pack)) throw StateError('Incomplete language pack');
      words = Map<String, String>.from(
        jsonDecode(await readLanguage(store.pathFor('${base}ui.json')!)) as Map,
      );
      if (words.isEmpty || store.pathFor('${base}sorcier.mp4') == null)
        throw StateError('Invalid language pack');
    }
    await (await SharedPreferences.getInstance()).setString(
      key,
      en ? 'en' : 'fr',
    );
    _words = words;
    _activeStore = en ? store : null;
    choose = false;
    notifyListeners();
  }
}

String tr(String source) => GameLanguage.instance.text(source);

final _slot = RegExp(r'\{(\d+)\}');
String trf(String template, List<Object?> values) {
  // Format only the template. Never translate or re-parse a player's input.
  final translation = values.isNotEmpty && values.first == 1
      ? {
              '{0} secondes restantes': GameLanguage.instance.english
                  ? '{0} second left'
                  : '{0} seconde restante',
              '{0} secondes': GameLanguage.instance.english
                  ? '{0} second'
                  : '{0} seconde',
            }[template] ??
            tr(template)
      : tr(template);
  final safe = _slot
      .allMatches(translation)
      .every((m) => (int.tryParse(m[1]!) ?? values.length) < values.length);
  return (safe ? translation : template).replaceAllMapped(
    _slot,
    (m) => values[int.parse(m[1]!)].toString(),
  );
}

class LocalText extends StatelessWidget {
  const LocalText(
    this.source, {
    super.key,
    this.style,
    this.textAlign,
    this.overflow,
    this.maxLines,
  });
  final String source;
  final TextStyle? style;
  final TextAlign? textAlign;
  final TextOverflow? overflow;
  final int? maxLines;
  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: GameLanguage.instance,
    builder: (_, child) => Text(
      tr(source),
      style: style,
      textAlign: textAlign,
      overflow: overflow,
      maxLines: maxLines,
    ),
  );
}
