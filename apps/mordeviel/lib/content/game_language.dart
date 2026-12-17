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
  String text(String source) => _words[source] ?? source;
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
