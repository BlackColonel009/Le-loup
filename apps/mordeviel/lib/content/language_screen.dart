import 'package:flutter/material.dart';
import 'game_language.dart';
import 'downloads_screen.dart';
import 'pack_store.dart';

class LanguageScreen extends StatefulWidget {
  const LanguageScreen({super.key, this.initial = false});
  final bool initial;
  @override
  State<LanguageScreen> createState() => _LanguageScreenState();
}

class _LanguageScreenState extends State<LanguageScreen> {
  bool busy = false;
  Future<void> pick(bool en) async {
    if (busy) return;
    setState(() => busy = true);
    try {
      final store = PackStore.instance;
      if (en) {
        await store.initialize();
        if (!mounted) return;
        if (!store.installed(GameLanguage.pack)) {
          await Navigator.push(
            context,
            MaterialPageRoute<void>(
              builder: (_) =>
                  const DownloadsScreen(requiredPackIds: {GameLanguage.pack}),
            ),
          );
          if (!mounted || !store.installed(GameLanguage.pack)) return;
        }
      }
      if (!mounted) return;
      await GameLanguage.instance.select(en);
      if (mounted && !widget.initial) Navigator.pop(context);
    } catch (_) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text(
              'Pack indisponible · Could not load English. Please retry.',
            ),
          ),
        );
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Langue · Language')),
    body: Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.language, color: Color(0xffebc87a), size: 54),
            const SizedBox(height: 16),
            Text(
              'MORDEVIEL',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
            const SizedBox(height: 24),
            Card(
              child: ListTile(
                title: const Text('Français'),
                subtitle: const Text('Inclus dans Mordeviel'),
                trailing: const Icon(Icons.offline_pin),
                onTap: busy ? null : () => pick(false),
              ),
            ),
            Card(
              child: ListTile(
                title: const Text('English'),
                subtitle: const Text('Langue Anglaise · Download pack'),
                trailing: const Icon(Icons.download_rounded),
                onTap: busy ? null : () => pick(true),
              ),
            ),
            if (busy) const LinearProgressIndicator(),
          ],
        ),
      ),
    ),
  );
}
