import 'package:mordeviel/content/game_language.dart';
import 'package:flutter/material.dart';
import '../services/public_content.dart';
import '../services/server_config.dart';

class OfficialContentPage extends StatefulWidget {
  const OfficialContentPage({
    super.key,
    required this.faq,
    this.standalone = false,
  });
  final bool faq, standalone;
  @override
  State<OfficialContentPage> createState() => _OfficialContentPageState();
}

class _OfficialContentPageState extends State<OfficialContentPage> {
  List<Map<String, dynamic>> _items = [];
  String _search = '';
  bool _loading = true;
  String? _error;
  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (mounted) {
      setState(() {
        _loading = true;
        _error = null;
      });
    }
    try {
      final info = await loadPublicContent('community/info');
      if (mounted) {
        setState(
          () => _items = (info[widget.faq ? 'faq' : 'announcements'] as List)
              .map((p) => Map<String, dynamic>.from(p as Map))
              .toList(),
        );
      }
    } catch (_) {
      if (mounted) {
        setState(
          () => _error = 'Impossible de charger le contenu pour le moment.',
        );
      }
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final filtered = _items
        .where(
          (p) => '${p['title']} ${p['body']}'.toLowerCase().contains(
            _search.toLowerCase(),
          ),
        )
        .toList();
    final body = ListView(
      padding: const EdgeInsets.all(20),
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                widget.faq ? tr('Questions fréquentes') : tr('Annonces officielles'),
                style: Theme.of(context).textTheme.titleLarge,
              ),
            ),
            IconButton(
              tooltip: tr('Actualiser'),
              onPressed: _loading ? null : _load,
              icon: const Icon(Icons.refresh),
            ),
          ],
        ),
        if (widget.faq)
          TextField(
            onChanged: (value) => setState(() => _search = value),
            decoration: InputDecoration(
              labelText: tr('Rechercher dans la FAQ'),
              prefixIcon: Icon(Icons.search),
            ),
          ),
        if (_loading)
          const Padding(
            padding: EdgeInsets.all(20),
            child: Center(child: CircularProgressIndicator()),
          ),
        if (_error != null) ...[
          LocalText(_error!),
          TextButton(onPressed: _load, child: const LocalText('Réessayer')),
        ],
        if (!_loading && _error == null && filtered.isEmpty)
          Text(
            _search.isEmpty
                ? tr('Aucune publication pour le moment.')
                : tr('Aucun résultat. Tu peux poser ta question au support.'),
          ),
        for (final item in filtered)
          Card(
            child: widget.faq
                ? ExpansionTile(
                    title: Text(item['title'] as String),
                    children: [
                      Padding(
                        padding: const EdgeInsets.all(16),
                        child: SelectableText(item['body'] as String),
                      ),
                    ],
                  )
                : Padding(
                    padding: const EdgeInsets.all(20),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const LocalText('Équipe Mordeviel · Officiel'),
                        const SizedBox(height: 8),
                        Text(
                          item['title'] as String,
                          style: Theme.of(context).textTheme.titleMedium,
                        ),
                        const SizedBox(height: 12),
                        SelectableText(item['body'] as String),
                        if ((item['images'] as List? ?? []).isNotEmpty)
                          SizedBox(
                            height: 220,
                            child: ListView(
                              scrollDirection: Axis.horizontal,
                              children: [
                                for (final url in item['images'] as List)
                                  Padding(
                                    padding: const EdgeInsets.only(
                                      top: 12,
                                      right: 12,
                                    ),
                                    child: Image.network(
                                      Uri.parse(
                                        apiBaseUrl,
                                      ).resolve(url as String).toString(),
                                      width: 145,
                                      fit: BoxFit.contain,
                                      errorBuilder: (_, _, _) => const Icon(
                                        Icons.image_not_supported_outlined,
                                      ),
                                    ),
                                  ),
                              ],
                            ),
                          ),
                      ],
                    ),
                  ),
          ),
      ],
    );
    return widget.standalone
        ? Scaffold(
            appBar: AppBar(title: Text(widget.faq ? 'FAQ' : tr('Annonces'))),
            body: body,
          )
        : body;
  }
}
