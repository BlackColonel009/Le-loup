import 'package:flutter/material.dart';
import 'pack_store.dart';
import 'game_language.dart';
import 'pack_messages.dart';

class DownloadsScreen extends StatefulWidget {
  const DownloadsScreen({
    super.key,
    this.requiredPackIds = const {},
    this.store,
  });
  final Set<String> requiredPackIds;
  final PackStore? store;
  @override
  State<DownloadsScreen> createState() => _DownloadsScreenState();
}

class _DownloadsScreenState extends State<DownloadsScreen> {
  bool _running = false;
  String? _active;
  bool get _busy => _loading || _running || _store.progress.isNotEmpty;
  String _group(Map p) {
    final id = p['id'] as String;
    if (widget.requiredPackIds.contains(id)) return 'Priorité';
    if (id == 'language-en') return 'Langues';
    if (id.startsWith('voice-')) return 'Voix françaises';
    if (id.startsWith('horror-')) return 'Horreur';
    if (id.startsWith('intense-')) return 'Intense';
    if (id.startsWith('stickers-')) return 'Stickers';
    return 'Profils et victoires';
  }

  Future<void> _queue(Iterable<String> ids) async {
    if (_busy) return;
    setState(() => _running = true);
    try {
      for (final id in ids.toList()) {
        if (!mounted) break;
        if (_store.installed(id)) continue;
        setState(() => _active = id);
        if (!await _install(id)) break;
      }
    } finally {
      if (mounted)
        setState(() {
          _running = false;
          _active = null;
        });
    }
  }

  bool _loading = true;
  String? _localError;
  PackStore get _store => widget.store ?? PackStore.instance;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _refresh();
    });
  }

  Future<void> _refresh() async {
    if (_running || _store.progress.isNotEmpty) {
      setState(() => _loading = false);
      return;
    }
    if (mounted) {
      setState(() {
        _loading = true;
        _localError = null;
      });
    }
    try {
      await _store.refresh();
    } catch (_) {
      _localError =
          _store.error ??
          'Impossible d’ouvrir les téléchargements. Vérifie l’espace libre et réessaie.';
    }
    if (mounted) setState(() => _loading = false);
  }

  Future<bool> _install(String id) async {
    try {
      await _store.install(id);
      if (id == GameLanguage.pack && GameLanguage.instance.english) {
        await GameLanguage.instance.select(true, installedStore: _store);
      }
      return true;
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              _store.error ??
                  'Impossible de télécharger ce pack. Actualise la liste puis réessaie.',
            ),
          ),
        );
      }
      return false;
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const LocalText('Mes téléchargements'),
      actions: [
        IconButton(
          onPressed: _refresh,
          icon: const Icon(Icons.refresh),
          tooltip: tr('Actualiser'),
        ),
      ],
    ),
    body: ListenableBuilder(
      listenable: _store,
      builder: (context, _) {
        final store = _store;
        final groups = <String, List<Map<String, dynamic>>>{};
        for (final pack in store.packs) {
          if (widget.requiredPackIds.length == 1 &&
              widget.requiredPackIds.contains(GameLanguage.pack) &&
              pack["id"] != GameLanguage.pack)
            continue;
          groups.putIfAbsent(_group(pack), () => []).add(pack);
        }
        final all = store.packs
            .map((p) => p['id'] as String)
            .where((id) => !store.installed(id))
            .toList();
        return ListView(
          padding: const EdgeInsets.all(20),
          children: [
            const LocalText(
              'Installe tes packs une fois, puis retrouve-les hors connexion. Les voix classiques et les extraits de test sont déjà inclus.',
            ),
            const SizedBox(height: 16),
            if (_loading) const LinearProgressIndicator(),
            if (_active case final String active)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Column(
                    children: [
                      Text(
                        '${tr(packLabel(active))} · ${((store.progress[active] ?? 0) * 100).floor()} %',
                      ),
                      LinearProgressIndicator(value: store.progress[active]),
                      TextButton(
                        onPressed: () => store.cancel(active),
                        child: const LocalText('Suspendre'),
                      ),
                    ],
                  ),
                ),
              ),
            if (store.error != null || _localError != null) ...[
              LocalText(store.error ?? _localError!),
              TextButton.icon(
                onPressed: _loading ? null : _refresh,
                icon: const Icon(Icons.refresh),
                label: const LocalText('Réessayer'),
              ),
            ],
            if (widget.requiredPackIds.isNotEmpty)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      const LocalText(
                        'Packs nécessaires pour continuer',
                        style: TextStyle(fontWeight: FontWeight.bold),
                      ),
                      for (final id in widget.requiredPackIds)
                        Text(
                          '${store.installed(id) ? '✓' : '•'} ${tr(packLabel(id))}',
                        ),
                      const SizedBox(height: 12),
                      if (widget.requiredPackIds.every(store.installed))
                        FilledButton.icon(
                          onPressed: () => Navigator.pop(context),
                          icon: const Icon(Icons.check),
                          label: LocalText(
                            widget.requiredPackIds.contains(GameLanguage.pack)
                                ? 'Continue in English'
                                : 'Revenir au jeu',
                          ),
                        )
                      else
                        FilledButton.icon(
                          onPressed:
                              _loading ||
                                  _busy ||
                                  widget.requiredPackIds.any(
                                    (id) =>
                                        !store.packs.any((p) => p['id'] == id),
                                  )
                              ? null
                              : () => _queue(widget.requiredPackIds),
                          icon: const Icon(Icons.download),
                          label: LocalText(
                            widget.requiredPackIds.contains(GameLanguage.pack)
                                ? 'Download English'
                                : 'Télécharger les packs nécessaires',
                          ),
                        ),
                      if (!_loading &&
                          widget.requiredPackIds.any(
                            (id) => !store.packs.any((p) => p['id'] == id),
                          ))
                        const LocalText(
                          'Un pack demandé n’est pas disponible dans le catalogue. Actualise la liste ; si cela persiste, contacte le support.',
                        ),
                    ],
                  ),
                ),
              ),
            if (widget.requiredPackIds.isEmpty && all.isNotEmpty)
              FilledButton.icon(
                onPressed: _busy ? null : () => _queue(all),
                icon: const Icon(Icons.download),
                label: const LocalText('Télécharger tout'),
              ),
            if (widget.requiredPackIds.contains(GameLanguage.pack) &&
                !store.installed(GameLanguage.pack) &&
                !_loading &&
                !store.packs.any((p) => p['id'] == GameLanguage.pack))
              const LocalText(
                'English pack unavailable. Go back to use French or retry later.',
              ),
            for (final group in [
              'Priorité',
              'Langues',
              'Horreur',
              'Intense',
              'Voix françaises',
              'Stickers',
              'Profils et victoires',
            ])
              if (groups.containsKey(group)) ...[
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  title: LocalText(
                    group,
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  subtitle: Text(
                    '${groups[group]!.where((p) => store.installed(p["id"])).length} / ${groups[group]!.length}',
                  ),
                  trailing: groups[group]!.length < 2
                      ? null
                      : IconButton(
                          tooltip: tr('Télécharger le groupe'),
                          icon: const Icon(Icons.download_outlined),
                          onPressed:
                              _busy ||
                                  groups[group]!.every(
                                    (p) => store.installed(p['id']),
                                  )
                              ? null
                              : () => _queue(
                                  groups[group]!.map((p) => p['id'] as String),
                                ),
                        ),
                ),
                for (final pack in groups[group]!)
                  Card(
                    key: ValueKey('download-${pack['id']}'),
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(
                            tr(pack['title'] as String),
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                          if (widget.requiredPackIds.contains(pack['id']))
                            const LocalText(
                              'Nécessaire pour ton action',
                              style: TextStyle(fontWeight: FontWeight.bold),
                            ),
                          if (pack['id'] == 'victory-poses')
                            const LocalText(
                              'Facultatif · Ajoute les poses illustrées en fin de partie. Sans ce pack, le résultat et les vainqueurs restent affichés.',
                            ),
                          if (pack['id'] == 'horror-devour')
                            const LocalText(
                              'Facultatif · Ajoute les vidéos aux dévorations Horreur.',
                            ),
                          Text(
                            '${((pack['size'] as num) / 1048576).toStringAsFixed(1)} MB · ${tr(store.installed(pack['id'] as String) ? 'Installé' : 'À télécharger / mettre à jour')}',
                          ),
                          if (_active == pack['id'] ||
                              store.progress.containsKey(pack['id'])) ...[
                            LinearProgressIndicator(
                              value: store.progress[pack['id']],
                            ),
                            TextButton(
                              onPressed: () =>
                                  store.cancel(pack['id'] as String),
                              child: const LocalText('Suspendre'),
                            ),
                          ] else
                            Wrap(
                              spacing: 12,
                              children: [
                                FilledButton.icon(
                                  onPressed:
                                      _busy ||
                                          store.installed(pack['id'] as String)
                                      ? null
                                      : () => _queue([pack['id'] as String]),
                                  icon: const Icon(Icons.download),
                                  label: const LocalText(
                                    'Télécharger / reprendre',
                                  ),
                                ),
                                TextButton(
                                  onPressed:
                                      _busy ||
                                          (pack["id"] == GameLanguage.pack &&
                                              GameLanguage.instance.english)
                                      ? null
                                      : () async {
                                          final yes = await showDialog<bool>(
                                            context: context,
                                            builder: (context) => AlertDialog(
                                              title: const LocalText(
                                                'Supprimer ce pack du téléphone ?',
                                              ),
                                              content: const LocalText(
                                                'Tu pourras le télécharger à nouveau.',
                                              ),
                                              actions: [
                                                TextButton(
                                                  onPressed: () =>
                                                      Navigator.pop(
                                                        context,
                                                        false,
                                                      ),
                                                  child: const LocalText(
                                                    'Annuler',
                                                  ),
                                                ),
                                                FilledButton(
                                                  onPressed: () =>
                                                      Navigator.pop(
                                                        context,
                                                        true,
                                                      ),
                                                  child: const LocalText(
                                                    'Supprimer',
                                                  ),
                                                ),
                                              ],
                                            ),
                                          );
                                          if (yes == true &&
                                              mounted &&
                                              !_busy) {
                                            await store.remove(
                                              pack['id'] as String,
                                            );
                                          }
                                        },
                                  child: const LocalText('Supprimer'),
                                ),
                              ],
                            ),
                        ],
                      ),
                    ),
                  ),
              ],
          ],
        );
      },
    ),
  );
}
