import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'package:flutter/material.dart';
import 'admin_drafts.dart';
import 'publication_dialog.dart';
import '../stickers/chat_stickers.dart';
import 'community_mail_settings.dart';
import '../store/collection_admin.dart';
import '../challenges/challenge_events_admin.dart';

typedef AdminRequest =
    Future<Map<String, dynamic>> Function(
      String path, {
      String method,
      Map<String, dynamic>? body,
    });

class AdminDashboard extends StatefulWidget {
  const AdminDashboard({
    super.key,
    required this.request,
    this.draftScope = 'local-admin',
  });
  final AdminRequest request;
  final String draftScope;
  @override
  State<AdminDashboard> createState() => _AdminDashboardState();
}

class _AdminDashboardState extends State<AdminDashboard> {
  Map<String, dynamic>? _data;
  List _tickets = [], _reports = [], _content = [];
  bool _busy = false, _local = true, _online = true;
  String? _error;
  String _search = '';
  final _maintenance = TextEditingController();
  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _maintenance.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() => _busy = true);
    try {
      final data = await widget.request('admin/dashboard');
      final tickets = await widget.request('admin/tickets');
      final reports = await widget.request('admin/reports');
      final info = await widget.request('info');
      if (!mounted) return;
      setState(() {
        _data = data;
        _tickets = tickets['tickets'] as List;
        _reports = reports['reports'] as List;
        _content = [
          ...(info['announcements'] as List),
          ...(info['faq'] as List),
        ];
        final status = data['maintenance'] as Map;
        _local = status['local_enabled'] == true;
        _online = status['online_enabled'] == true;
        _maintenance.text = status['message'] as String;
        _error = null;
      });
    } catch (_) {
      if (mounted) {
        setState(
          () => _error =
              'Accès au dashboard impossible. Vérifie ta connexion et tes droits administrateur.',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _run(Future<void> Function() action) async {
    if (_busy) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await action();
      if (mounted) await _load();
    } catch (error) {
      if (mounted) {
        setState(
          () => _error = error is StateError
              ? error.message
              : 'Action impossible. Réessaie.',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<bool> _confirm(String text) async =>
      await showDialog<bool>(
        context: context,
        builder: (context) => AlertDialog(
          title: const LocalText('Confirmer'),
          content: Text(text),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const LocalText('Annuler'),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(context, true),
              child: const LocalText('Confirmer'),
            ),
          ],
        ),
      ) ??
      false;

  AdminDrafts get _drafts => AdminDrafts(widget.draftScope);

  Future<void> _offer([Map? offer]) async {
    final drafts = _drafts;
    final slot = 'offer-${offer?['id'] ?? 'new'}';
    final draft = await drafts.read(slot);
    if (!mounted) return;
    final source = draft ?? offer;
    final id = TextEditingController(text: source?['id'] as String? ?? '');
    final title = TextEditingController(
      text: source?['title'] as String? ?? '',
    );
    final category = TextEditingController(
      text: source?['category'] as String? ?? 'Thèmes complets',
    );
    final description = TextEditingController(
      text: source?['description'] as String? ?? '',
    );
    var currency = source?['currency'] as String? ?? 'EUR';
    final price = TextEditingController(
      text:
          draft?['price'] as String? ??
          ((source?['price_minor'] as num? ?? 0) /
                  (currency == 'XOF' ? 1 : 100))
              .toStringAsFixed(currency == 'XOF' ? 0 : 2),
    );
    var visible = source?['visible'] != 0, onSale = source?['on_sale'] == 1;
    void saveDraft() {
      unawaited(
        drafts.save(slot, {
          'id': id.text,
          'title': title.text,
          'category': category.text,
          'description': description.text,
          'price': price.text,
          'currency': currency,
          'visible': visible ? 1 : 0,
          'on_sale': onSale ? 1 : 0,
        }),
      );
    }

    for (final controller in [id, title, category, description, price]) {
      controller.addListener(saveDraft);
    }
    String? error;
    final value = await showDialog<Map<String, dynamic>>(
      context: context,
      builder: (context) => StatefulBuilder(
        builder: (context, update) => AlertDialog(
          title: Text(offer == null ? tr('Nouvelle offre') : tr('Modifier l’offre')),
          content: SizedBox(
            width: 460,
            child: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  TextField(
                    controller: id,
                    enabled: offer == null,
                    decoration: InputDecoration(
                      labelText: tr('Identifiant (lettres minuscules)'),
                    ),
                  ),
                  TextField(
                    controller: title,
                    decoration: InputDecoration(labelText: tr('Nom')),
                  ),
                  TextField(
                    controller: category,
                    decoration: InputDecoration(labelText: tr('Rubrique')),
                  ),
                  TextField(
                    controller: description,
                    maxLines: 3,
                    decoration: InputDecoration(labelText: tr('Description')),
                  ),
                  DropdownButtonFormField<String>(
                    initialValue: currency,
                    decoration: InputDecoration(labelText: tr('Devise')),
                    items: [
                      for (final c in ['EUR', 'USD', 'XOF'])
                        DropdownMenuItem(value: c, child: Text(c)),
                    ],
                    onChanged: (v) {
                      update(() => currency = v ?? 'EUR');
                      saveDraft();
                    },
                  ),
                  TextField(
                    controller: price,
                    keyboardType: const TextInputType.numberWithOptions(
                      decimal: true,
                    ),
                    decoration: InputDecoration(labelText: tr('Prix prévu')),
                  ),
                  SwitchListTile(
                    title: const LocalText('Visible dans la boutique'),
                    value: visible,
                    onChanged: (v) {
                      update(() => visible = v);
                      saveDraft();
                    },
                  ),
                  SwitchListTile(
                    title: const LocalText('Afficher l’offre et son prix'),
                    subtitle: const LocalText('Les paiements restent désactivés.'),
                    value: onSale,
                    onChanged: (v) {
                      update(() => onSale = v);
                      saveDraft();
                    },
                  ),
                  if (error != null) LocalText(error!),
                ],
              ),
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: const LocalText('Fermer · garder le brouillon'),
            ),
            FilledButton(
              onPressed: () {
                final parsed = double.tryParse(price.text.replaceAll(',', '.'));
                if (!RegExp(r'^[a-z0-9_-]{1,40}$').hasMatch(id.text.trim()) ||
                    title.text.trim().isEmpty ||
                    category.text.trim().isEmpty ||
                    description.text.trim().isEmpty ||
                    parsed == null ||
                    !parsed.isFinite ||
                    parsed < 0) {
                  update(() => error = 'Vérifie les champs et le prix.');
                  return;
                }
                Navigator.pop(context, {
                  'id': id.text.trim(),
                  'title': title.text.trim(),
                  'category': category.text.trim(),
                  'description': description.text.trim(),
                  'price_minor': (parsed * (currency == 'XOF' ? 1 : 100))
                      .round(),
                  'currency': currency,
                  'visible': visible,
                  'on_sale': onSale,
                });
              },
              child: const LocalText('Enregistrer'),
            ),
          ],
        ),
      ),
    );
    await Future<void>.delayed(const Duration(milliseconds: 250));
    for (final c in [id, title, category, description, price]) {
      c.dispose();
    }
    if (value != null && mounted) {
      await _run(
        () => widget
            .request('admin/offers/${value['id']}', method: 'PUT', body: value)
            .then((_) async {
              await drafts.clear(slot);
            }),
      );
    }
  }

  Future<void> _publication([Map? item]) async {
    final published = await showDialog<bool>(
      context: context,
      builder: (_) => PublicationDialog(
        request: widget.request,
        drafts: _drafts,
        item: item,
      ),
    );
    if (published == true && mounted) await _load();
  }

  Future<void> _emailPublication(Map item) async {
    await _run(() async {
      final state = await widget.request('admin/content/${item['id']}/email');
      if (!mounted) return;
      final counts = state['deliveries'] as Map? ?? {};
      final confirmed = await _confirm(
        trf("Envoyer par email l’annonce publiée « {0} » aux membres abonnés dont l’adresse est vérifiée ?\n\n", [item['title']]) +
        trf("Envoyés : {0} · En attente : {1} · Échecs : {2}.\n", [counts['sent'] ?? 0, counts['pending'] ?? 0, counts['failed'] ?? 0]) +
        'Une même version ne sera pas envoyée deux fois. Les échecs ne sont pas relancés automatiquement.',
      );
      if (!confirmed || !mounted) return;
      final result = await widget.request(
        'admin/content/${item['id']}/email',
        method: 'POST',
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            result['already_queued'] == true
                ? tr('Cette version a déjà été programmée. Aucun nouvel envoi ajouté.')
                : trf("{0} email(s) mis en file. Envoi en arrière-plan.", [result['queued'] ?? 0]),
          ),
        ),
      );
    });
  }

  @override
  Widget build(BuildContext context) => DefaultTabController(
    length: 5,
    child: Scaffold(
      appBar: AppBar(
        title: const LocalText('Administration certifiée'),
        actions: [
          IconButton(
            onPressed: _busy ? null : _load,
            icon: const Icon(Icons.refresh),
            tooltip: tr('Actualiser'),
          ),
        ],
        bottom: TabBar(
          isScrollable: true,
          tabs: [
            Tab(text: tr('Contrôler')),
            Tab(text: tr('Boutique')),
            Tab(text: tr('Comptes')),
            Tab(text: tr('Support')),
            Tab(text: tr('Publications')),
          ],
        ),
      ),
      body: Column(
        children: [
          if (_busy) const LinearProgressIndicator(),
          if (_error != null)
            Padding(padding: const EdgeInsets.all(12), child: LocalText(_error!)),
          Expanded(
            child: _data == null
                ? const Center(
                    child: LocalText('Vérification des droits administrateur…'),
                  )
                : AbsorbPointer(
                    absorbing: _busy,
                    child: TabBarView(
                      children: [
                        ListView(
                          padding: const EdgeInsets.all(20),
                          children: [
                            const LocalText(
                              'Contrôler l’accès au jeu',
                              style: TextStyle(fontSize: 22),
                            ),
                            SwitchListTile(
                              title: const LocalText('Jeu en ligne disponible'),
                              value: _online,
                              onChanged: (v) => setState(() => _online = v),
                            ),
                            SwitchListTile(
                              title: const LocalText('Jeu local disponible'),
                              value: _local,
                              onChanged: (v) => setState(() => _local = v),
                            ),
                            const LocalText(
                              'Décoche un mode pour sa maintenance. Les parties déjà lancées ne sont pas interrompues. Hors connexion, le mode local utilise le dernier état reçu.',
                            ),
                            ListTile(
                              leading: const Icon(
                                Icons.mark_email_unread_outlined,
                              ),
                              title: const LocalText('Rappels par email'),
                              subtitle: const LocalText(
                                'Fréquence, messages et activation',
                              ),
                              trailing: const Icon(Icons.chevron_right),
                              onTap: () => Navigator.of(context).push(
                                MaterialPageRoute<void>(
                                  builder: (_) => CommunityMailSettings(
                                    request: widget.request,
                                  ),
                                ),
                              ),
                            ),
                            ListTile(
                              leading: const Icon(Icons.emoji_events_outlined),
                              title: const LocalText(
                                'Défis et événements officiels',
                              ),
                              subtitle: const LocalText(
                                'Programmer les périodes des défis événementiels',
                              ),
                              trailing: const Icon(Icons.chevron_right),
                              onTap: () => Navigator.of(context).push(
                                MaterialPageRoute<void>(
                                  builder: (_) => const ChallengeEventsAdmin(),
                                ),
                              ),
                            ),
                            TextField(
                              controller: _maintenance,
                              maxLength: 240,
                              decoration: InputDecoration(
                                labelText: tr('Message de maintenance'),
                              ),
                            ),
                            FilledButton(
                              onPressed: () async {
                                if (await _confirm(
                                      'Appliquer ces contrôles à tous les joueurs ?',
                                    ) &&
                                    mounted) {
                                  await _run(
                                    () => widget
                                        .request(
                                          'admin/maintenance',
                                          method: 'PUT',
                                          body: {
                                            'local_enabled': _local,
                                            'online_enabled': _online,
                                            'message': _maintenance.text.trim(),
                                          },
                                        )
                                        .then((_) {}),
                                  );
                                }
                              },
                              child: const LocalText('Appliquer les contrôles'),
                            ),
                          ],
                        ),
                        ListView(
                          padding: const EdgeInsets.all(16),
                          children: [
                            const LocalText(
                              'Offres et prix préparatoires · Paiements indisponibles',
                            ),
                            FilledButton.icon(
                              onPressed: () => Navigator.push(
                                context,
                                MaterialPageRoute<void>(
                                  builder: (_) => CollectionAdminScreen(
                                    request: widget.request,
                                  ),
                                ),
                              ),
                              icon: const Icon(
                                Icons.collections_bookmark_outlined,
                              ),
                              label: const LocalText(
                                'Collections, restrictions et Collectionneur',
                              ),
                            ),
                            FilledButton.icon(
                              onPressed: () => _offer(),
                              icon: const Icon(Icons.add),
                              label: const LocalText('Créer une offre'),
                            ),
                            for (final p in _data!['offers'] as List)
                              Card(
                                child: ListTile(
                                  title: Text(p['title'] as String),
                                  subtitle: Text(
                                    '${((p['price_minor'] as num) / (p['currency'] == 'XOF' ? 1 : 100)).toStringAsFixed(p['currency'] == 'XOF' ? 0 : 2)} ${p['currency']} · ${p['visible'] == 1 ? tr('Visible') : tr('Masquée')}',
                                  ),
                                  trailing: const Icon(Icons.edit),
                                  onTap: () => _offer(p as Map),
                                ),
                              ),
                          ],
                        ),
                        ListView(
                          padding: const EdgeInsets.all(16),
                          children: [
                            TextField(
                              onChanged: (v) => setState(() => _search = v),
                              decoration: InputDecoration(
                                labelText: tr('Rechercher un compte'),
                              ),
                            ),
                            for (final u in (_data!['users'] as List).where(
                              (u) => (u['nickname'] as String)
                                  .toLowerCase()
                                  .contains(_search.toLowerCase()),
                            ))
                              Card(
                                child: Padding(
                                  padding: const EdgeInsets.all(12),
                                  child: Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        u['nickname'] as String,
                                        style: const TextStyle(
                                          fontWeight: FontWeight.bold,
                                        ),
                                      ),
                                      Text(
                                        u['role'] == 'admin'
                                            ? tr('Administrateur certifié')
                                            : u['banned'] == 1
                                            ? tr('Compte banni')
                                            : (u['muted_until'] as num) >
                                                  DateTime.now()
                                                          .millisecondsSinceEpoch /
                                                      1000
                                            ? tr('Chat restreint')
                                            : tr('Compte actif'),
                                      ),
                                      if (u['role'] != 'admin')
                                        Wrap(
                                          spacing: 8,
                                          children: [
                                            TextButton(
                                              onPressed: () async {
                                                final action = u['banned'] == 1
                                                    ? 'unban'
                                                    : 'ban';
                                                if (await _confirm(
                                                      trf("{0} {1} de la communauté ?", [action == 'ban' ? tr('Bannir') : tr('Débannir'), u['nickname']]),
                                                    ) &&
                                                    mounted) {
                                                  await _run(
                                                    () => widget
                                                        .request(
                                                          'admin/users/${u['id']}',
                                                          method: 'POST',
                                                          body: {
                                                            'action': action,
                                                          },
                                                        )
                                                        .then((_) {}),
                                                  );
                                                }
                                              },
                                              child: Text(
                                                u['banned'] == 1
                                                    ? tr('Débannir')
                                                    : tr('Bannir'),
                                              ),
                                            ),
                                            TextButton(
                                              onPressed: () => _run(
                                                () => widget
                                                    .request(
                                                      'admin/users/${u['id']}',
                                                      method: 'POST',
                                                      body: {
                                                        'action': 'unmute',
                                                      },
                                                    )
                                                    .then((_) {}),
                                              ),
                                              child: const LocalText(
                                                'Lever la restriction du chat',
                                              ),
                                            ),
                                          ],
                                        ),
                                    ],
                                  ),
                                ),
                              ),
                          ],
                        ),
                        ListView(
                          padding: const EdgeInsets.all(16),
                          children: [
                            const LocalText('Demandes privées et signalements'),
                            for (final t in _tickets)
                              Card(
                                child: ListTile(
                                  title: Text(t['subject'] as String),
                                  subtitle: Text(
                                    '${t['nickname']} · ${t['status']}',
                                  ),
                                  trailing: const Icon(Icons.reply),
                                  onTap: () async {
                                    await Navigator.of(context).push(
                                      MaterialPageRoute<void>(
                                        builder: (_) => _AdminTicket(
                                          ticket: Map<String, dynamic>.from(
                                            t as Map,
                                          ),
                                          request: widget.request,
                                        ),
                                      ),
                                    );
                                    if (mounted) await _load();
                                  },
                                ),
                              ),
                            const Divider(),
                            for (final r in _reports)
                              Card(
                                child: ListTile(
                                  title: ChatMessageBody(
                                    text: r['text'] as String,
                                  ),
                                  subtitle: Text(
                                    trf("{0} signalement(s)", [r['reports']]),
                                  ),
                                  trailing: IconButton(
                                    tooltip: tr('Masquer ce message'),
                                    icon: const Icon(Icons.delete_outline),
                                    onPressed: () => _run(
                                      () => widget
                                          .request(
                                            'admin/messages/${r['message_id']}',
                                            method: 'DELETE',
                                          )
                                          .then((_) {}),
                                    ),
                                  ),
                                ),
                              ),
                          ],
                        ),
                        ListView(
                          padding: const EdgeInsets.all(16),
                          children: [
                            FilledButton.icon(
                              onPressed: () => _publication(),
                              icon: const Icon(Icons.add),
                              label: const LocalText('Publier une annonce ou FAQ'),
                            ),
                            for (final item in _content)
                              Card(
                                child: ListTile(
                                  title: Text(item['title'] as String),
                                  subtitle: Text(
                                    item['kind'] == 'faq' ? 'FAQ' : tr('Annonce'),
                                  ),
                                  onTap: () => _publication(item as Map),
                                  trailing: Row(
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      if (item['kind'] == 'announcement')
                                        IconButton(
                                          icon: const Icon(
                                            Icons.forward_to_inbox_outlined,
                                          ),
                                          tooltip:
                                              tr('Envoyer ou suivre les emails de cette annonce'),
                                          onPressed: _busy
                                              ? null
                                              : () => _emailPublication(
                                                  item as Map,
                                                ),
                                        ),
                                      IconButton(
                                        icon: const Icon(Icons.delete_outline),
                                        tooltip: tr('Masquer la publication'),
                                        onPressed: () async {
                                          if (await _confirm(
                                                'Masquer cette publication ?',
                                              ) &&
                                              mounted) {
                                            await _run(
                                              () => widget
                                                  .request(
                                                    'admin/content/${item['id']}',
                                                    method: 'DELETE',
                                                  )
                                                  .then((_) {}),
                                            );
                                          }
                                        },
                                      ),
                                    ],
                                  ),
                                ),
                              ),
                          ],
                        ),
                      ],
                    ),
                  ),
          ),
        ],
      ),
    ),
  );
}

class _AdminTicket extends StatefulWidget {
  const _AdminTicket({required this.ticket, required this.request});
  final Map<String, dynamic> ticket;
  final AdminRequest request;
  @override
  State<_AdminTicket> createState() => _AdminTicketState();
}

class _AdminTicketState extends State<_AdminTicket> {
  final _text = TextEditingController();
  List _messages = [];
  bool _busy = false;
  String? _error;
  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _load({bool send = false}) async {
    if (_busy) return;
    setState(() => _busy = true);
    try {
      if (send) {
        if (_text.text.trim().isEmpty) return;
        await widget.request(
          'admin/tickets/${widget.ticket['id']}/reply',
          method: 'POST',
          body: {'text': _text.text.trim()},
        );
        _text.clear();
      }
      final data = await widget.request('admin/tickets/${widget.ticket['id']}');
      if (mounted) {
        setState(() {
          _messages = data['messages'] as List;
          _error = null;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _error = 'Chargement ou envoi impossible.');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: Text(widget.ticket['subject'] as String)),
    body: Column(
      children: [
        if (_error != null) LocalText(_error!),
        Expanded(
          child: ListView(
            children: [
              for (final m in _messages)
                ListTile(
                  title: Text(
                    m['author'] == 'support'
                        ? tr('Support')
                        : widget.ticket['nickname'] as String,
                  ),
                  subtitle: SelectableText(m['text'] as String),
                ),
            ],
          ),
        ),
        SafeArea(
          top: false,
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _text,
                    maxLength: 2000,
                    minLines: 1,
                    maxLines: 5,
                    decoration: InputDecoration(
                      labelText: tr('Réponse officielle du support'),
                    ),
                  ),
                ),
                IconButton(
                  onPressed: _busy ? null : () => _load(send: true),
                  icon: const Icon(Icons.send),
                ),
              ],
            ),
          ),
        ),
      ],
    ),
  );
}
