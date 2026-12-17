import 'village_bubble.dart';
import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:local_host/local_host.dart';
import '../services/server_config.dart';
import 'official_content.dart';
import 'admin_dashboard.dart';
import 'profile_screen.dart';
import '../social/social_screens.dart';
import '../social/social_service.dart';
import 'password_reset_screen.dart';
import 'community_session.dart';
import 'community_failure.dart';
import '../stickers/chat_stickers.dart';
import '../design/action_spacing.dart';
import 'community_conversation.dart';

class CommunityScreen extends StatefulWidget {
  const CommunityScreen({super.key});
  @override
  State<CommunityScreen> createState() => _CommunityScreenState();
}

class _CommunityScreenState extends State<CommunityScreen> {
  final _name = TextEditingController(), _password = TextEditingController();
  final _email = TextEditingController();
  final _message = TextEditingController(),
      _subject = TextEditingController(),
      _description = TextEditingController();
  final _http = HttpClient()..connectionTimeout = const Duration(seconds: 10);
  final _base = onlineServerUri(apiBaseUrl);
  late final _sessions = CommunitySessionStore(_base.toString());
  DateTime? _expiresAt;
  Timer? _expiry;
  bool _restoring = true;
  String? _token, _nickname, _error;
  bool _isAdmin = false;
  int? _userId;
  double _mutedUntil = 0;
  bool _register = true, _busy = false, _refreshing = false;
  bool _loadError = false;
  List<Map<String, dynamic>> _messages = [], _tickets = [];
  Timer? _poll;
  Map<String, dynamic>? _reply;

  @override
  void initState() {
    super.initState();
    unawaited(_restoreSession());
  }

  Future<void> _restoreSession() async {
    final session = await _sessions.load();
    if (!mounted) return;
    if (session != null) {
      setState(() {
        _token = session.token;
        _nickname = session.nickname;
        _expiresAt = session.expiresAt;
      });
      _scheduleSession();
      try {
        await _refresh();
      } catch (error) {
        if (mounted && _token != null) {
          setState(() {
            _loadError = true;
            _error = trf("Ta session est conservée. {0}", [_failureMessage(error)]);
          });
        }
      }
      if (mounted && _token != null) _startPolling();
    }
    if (mounted) setState(() => _restoring = false);
  }

  void _scheduleSession() {
    _expiry?.cancel();
    final remaining = _expiresAt?.difference(DateTime.now());
    if (remaining != null) {
      _expiry = Timer(
        remaining.isNegative ? Duration.zero : remaining,
        _backToLogin,
      );
    }
  }

  void _startPolling() {
    _poll?.cancel();
    _poll = Timer.periodic(
      const Duration(seconds: 5),
      (_) => _refresh(quiet: true),
    );
  }

  Future<Map<String, dynamic>> _request(
    String path, {
    String method = 'GET',
    Map<String, dynamic>? body,
  }) async {
    if (_token != null &&
        _expiresAt != null &&
        !DateTime.now().isBefore(_expiresAt!)) {
      _backToLogin();
      throw StateError('Ta session a expiré. Reconnecte-toi.');
    }
    final sentToken = _token;
    try {
      final request = await _http
          .openUrl(method, _base.resolve('community/$path'))
          .timeout(const Duration(seconds: 10));
      request.followRedirects = false;
      request.headers.contentType = ContentType.json;
      if (sentToken != null) {
        request.headers.set('Authorization', 'Bearer $sentToken');
      }
      if (body != null) request.write(jsonEncode(body));
      final response = await request.close().timeout(
        const Duration(seconds: 12),
      );
      final text = await response
          .transform(utf8.decoder)
          .join()
          .timeout(const Duration(seconds: 12));
      return decodeCommunityResponse(response.statusCode, text);
    } on CommunityFailure catch (error) {
      if ((error.status == 401 ||
              error.status == 403 &&
                  (error.message.startsWith('Compte banni') ||
                      error.message.startsWith('Vérifie ton adresse'))) &&
          sentToken != null &&
          sentToken == _token) {
        _backToLogin();
      }
      debugPrint(
        'Communauté $method $path : ${error.code}, HTTP ${error.status}',
      );
      rethrow;
    } on IOException catch (error) {
      final failure = communityTransportFailure(error);
      debugPrint('Communauté $method $path : ${failure.code}');
      throw failure;
    } on TimeoutException catch (error) {
      debugPrint('Communauté $method $path : timeout');
      throw communityTransportFailure(error);
    }
  }

  String _failureMessage(Object error) => error is StateError
      ? error.message
      : communityTransportFailure(error).message;

  Future<void> _run(Future<void> Function() action) async {
    if (_busy) return;
    setState(() {
      _busy = true;
      _error = null;
      _loadError = false;
    });
    try {
      await action();
    } catch (error) {
      if (mounted) {
        setState(() => _error = _failureMessage(error));
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _googleLogin() => _run(() async {
    final config = await _request('google/config');
    final client = config['client_id'];
    if (!mounted) return;
    if (client is! String || client.isEmpty) {
      throw StateError('Google est indisponible. Utilise ton mot de passe.');
    }
    String? token;
    try {
      token = await const MethodChannel('mordeviel/google')
          .invokeMethod<String>('signIn', client);
    } on PlatformException {
      throw StateError('Connexion Google impossible. Vérifie le compte Google du téléphone ou utilise ton mot de passe.');
    }
    if (token == null || !mounted) return;
    var data = await _request('google', method: 'POST', body: {'id_token': token});
    if (!mounted) return;
    if (data['registration_required'] == true) {
      final profile = await showDialog<Map<String, String>>(
        context: context,
        builder: (_) => _GoogleProfileDialog(email: data['email'] as String),
      );
      if (!mounted || profile == null) return;
      data = await _request(
        'google/register',
        method: 'POST',
        body: {'id_token': token, ...profile},
      );
    } else if (data['link_required'] == true) {
      var password = '';
      final confirmed = await showDialog<bool>(
        context: context,
        builder: (dialog) => AlertDialog(
          title: const LocalText('Associer mon compte Google'),
          content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
            Text(trf("Pour associer {0}, confirme une seule fois ton mot de passe Mordeviel.", [data['email']])),
            TextField(
              obscureText: true, autocorrect: false, enableSuggestions: false,
              decoration: InputDecoration(labelText: tr('Mot de passe Mordeviel')),
              onChanged: (value) => password = value,
            ),
          ])),
          actions: [
            TextButton(onPressed: () => Navigator.pop(dialog), child: const LocalText('Annuler')),
            FilledButton(onPressed: () => Navigator.pop(dialog, true), child: const LocalText('Associer')),
          ],
        ),
      );
      if (confirmed != true || !mounted) return;
      data = await _request('google', method: 'POST', body: {'id_token': token, 'password': password});
    }
    await _acceptSession(data);
  });

  Future<void> _authenticate() => _run(() async {
    if (_name.text.trim().length < 2 || _password.text.length < 8) {
      throw StateError(
        _register
            ? 'Choisis un pseudo et un mot de passe de 8 caractères minimum.'
            : 'Saisis ton pseudo ou ton email et ton mot de passe.',
      );
    }
    final data = await _request(
      _register ? 'register' : 'login',
      method: 'POST',
      body: {
        'nickname': _name.text.trim(),
        'password': _password.text,
        if (_register) 'email': _email.text.trim(),
      },
    );
    await _acceptSession(data);
  });

  Future<void> _acceptSession(Map<String, dynamic> data) async {
    if (!mounted) return;
    if (data['user'] is! Map ||
        (data['user'] as Map)['nickname'] is! String ||
        data['token'] is! String) {
      throw CommunityFailure(
        'La connexion a reçu une réponse incomplète. Vérifie que l’application et le serveur sont à jour.',
        code: 'invalid_session',
      );
    }
    _password.clear();
    final maxExpiry = DateTime.now().add(
      (data['user'] as Map)['role'] == 'admin'
          ? communityAdminSessionLifetime
          : communityPlayerSessionLifetime,
    );
    final serverExpiry = data['expires_at'] is num
        ? DateTime.fromMillisecondsSinceEpoch(
            ((data['expires_at'] as num) * 1000).round(),
          )
        : maxExpiry;
    setState(() {
      _token = data['token'] as String;
      _nickname = (data['user'] as Map)['nickname'] as String;
      _expiresAt = serverExpiry.isBefore(maxExpiry) ? serverExpiry : maxExpiry;
      _isAdmin =
          (data['user'] as Map)['role'] == 'admin' &&
          (data['user'] as Map)['email_verified'] == true;
    });
    if (data['verification_required'] == true) {
      final verified = await Navigator.of(context).push<bool>(
        MaterialPageRoute(
          builder: (_) => EmailVerificationScreen(
            request: _request,
            email: (data['user'] as Map)['email'] as String? ?? _email.text,
            challenge: data['challenge_id'] as String?,
          ),
        ),
      );
      if (verified != true) {
        _backToLogin();
        return;
      }
    }
    if (_token == null) return;
    await _sessions.save(
      CommunitySession(
        token: _token!,
        nickname: _nickname!,
        expiresAt: _expiresAt!,
      ),
    );
    if (!mounted) return;
    _scheduleSession();
    if (_token != null) _startPolling();
    try {
      await _refresh();
    } catch (error) {
      if (mounted && _token != null) {
        setState(() {
          _loadError = true;
          _error =
              trf("Connexion réussie, mais le chargement de la communauté a échoué. {0}", [_failureMessage(error)]);
        });
      } else {
        rethrow;
      }
    }
  }

  void _backToLogin() {
    _poll?.cancel();
    _expiry?.cancel();
    unawaited(_sessions.clear());
    if (mounted) {
      setState(() {
        _token = null;
        _loadError = false;
        _expiresAt = null;
        _nickname = null;
        _userId = null;
        _isAdmin = false;
        _register = false;
        _password.clear();
        _messages = [];
        _reply = null;
        _tickets = [];
      });
    }
  }

  Future<void> _recovery() async {
    final changed = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder: (_) => PasswordResetScreen(
          request: _request,
          identifier: _name.text.trim(),
        ),
      ),
    );
    if (changed == true) _backToLogin();
  }

  Future<void> _refresh({bool quiet = false}) async {
    if (_token == null || _refreshing) return;
    final refreshingToken = _token;
    _refreshing = true;
    try {
      final profile = await _request('me');
      final chat = await _request('messages');
      final support = await _request('tickets');
      if (mounted && _token == refreshingToken) {
        setState(() {
          final user = profile['user'] as Map;
          if (_loadError) {
            _error = null;
            _loadError = false;
          }
          _nickname = user['nickname'] as String;
          _userId = user['id'] as int?;
          _isAdmin = user['role'] == 'admin';
          _mutedUntil = (user['muted_until'] as num? ?? 0).toDouble();
          _messages = communityFeed(chat);
          _tickets = (support['tickets'] as List)
              .map((m) => Map<String, dynamic>.from(m as Map))
              .toList();
        });
      }
    } catch (error) {
      if (!quiet) rethrow;
    } finally {
      _refreshing = false;
    }
  }

  Future<void> _send() => _run(() async {
    final submitted = _message.text;
    final reply = _reply;
    if (submitted.trim().isEmpty) return;
    await _request(
      'messages',
      method: 'POST',
      body: {
        'text': submitted.trim(),
        if (reply != null) 'reply_to': reply['id'],
      },
    );
    if (_message.text == submitted) _message.clear();
    if (mounted && identical(_reply, reply)) setState(() => _reply = null);
    await _refresh();
  });
  Future<void> _sendSticker([ChatSticker? suggested]) async {
    final sticker = suggested ?? await showStickerPicker(context);
    if (!mounted ||
        sticker == null ||
        _busy ||
        _token == null ||
        _mutedUntil > DateTime.now().millisecondsSinceEpoch / 1000) {
      return;
    }
    await _run(() async {
      final reply = _reply;
      await _request(
        'messages',
        method: 'POST',
        body: {
          'text': stickerMessage(sticker),
          if (reply != null) 'reply_to': reply['id'],
        },
      );
      if (mounted && identical(_reply, reply)) setState(() => _reply = null);
      await _refresh();
    });
  }

  Future<void> _createTicket() => _run(() async {
    if (_subject.text.trim().isEmpty || _description.text.trim().isEmpty) {
      throw StateError('Indique le sujet et décris ton problème.');
    }
    await _request(
      'tickets',
      method: 'POST',
      body: {'subject': _subject.text.trim(), 'text': _description.text.trim()},
    );
    _subject.clear();
    _description.clear();
    await _refresh();
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: LocalText('Demande envoyée au support. Réponse visée sous 48 h.'),
        ),
      );
    }
  });

  Future<void> _openTicket(int id) => _run(() async {
    final ticket = await _request('tickets/$id');
    if (!mounted) return;
    await Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => _TicketScreen(ticket: ticket, request: _request),
      ),
    );
    await _refresh();
  });

  @override
  void dispose() {
    _email.dispose();
    _poll?.cancel();
    _expiry?.cancel();
    _http.close(force: true);
    for (final field in [_name, _password, _message, _subject, _description]) {
      field.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => DefaultTabController(
    length: 4,
    child: Scaffold(
      appBar: AppBar(
        title: const LocalText('Communauté'),
        actions: [
          if (_token != null)
            IconButton(
              tooltip: tr('Mon profil'),
              icon: ListenableBuilder(
                listenable: SocialService.instance,
                builder: (context, _) => Badge(
                  isLabelVisible: SocialService.instance.friendRequests > 0,
                  label: Text('${SocialService.instance.friendRequests}'),
                  child: const Icon(Icons.account_circle_outlined),
                ),
              ),
              onPressed: () => Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => ProfileScreen(
                    request: _request,
                    onPasswordReset: _backToLogin,
                  ),
                ),
              ),
            ),
          if (_token != null && _isAdmin)
            IconButton(
              tooltip: tr('Dashboard administrateur'),
              icon: const Icon(Icons.admin_panel_settings),
              onPressed: () => Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => AdminDashboard(
                    request: _request,
                    draftScope: '${_base.toString()}:$_userId',
                  ),
                ),
              ),
            ),
          if (_token != null)
            IconButton(
              tooltip: tr('Actualiser'),
              onPressed: _busy ? null : () => _run(_refresh),
              icon: const Icon(Icons.refresh),
            ),
          if (_token != null)
            IconButton(
              tooltip: tr('Se déconnecter'),
              onPressed: _busy
                  ? null
                  : () => _run(() async {
                      try {
                        await SocialService.instance.logout();
                        await _request('logout', method: 'POST');
                      } finally {
                        _backToLogin();
                      }
                    }),
              icon: const Icon(Icons.logout),
            ),
        ],
        bottom: _token == null
            ? null
            : TabBar(
                isScrollable: true,
                tabs: [
                  Tab(text: tr('Discussion'), icon: Icon(Icons.forum_outlined)),
                  Tab(text: tr('Support privé'), icon: Icon(Icons.support_agent)),
                  Tab(text: tr('Annonces'), icon: Icon(Icons.campaign_outlined)),
                  Tab(text: 'FAQ', icon: Icon(Icons.help_outline)),
                ],
              ),
      ),
      body: Column(
        children: [
          if (_error != null)
            Padding(
              padding: const EdgeInsets.all(12),
              child: Text(
                _error!,
                style: TextStyle(color: Theme.of(context).colorScheme.error),
              ),
            ),
          if (_busy || _restoring) const LinearProgressIndicator(),
          Expanded(
            child: _restoring
                ? const Center(child: LocalText('Restauration de ta connexion…'))
                : _token == null
                ? _authForm()
                : TabBarView(
                    children: [
                      _chat(),
                      _support(),
                      const OfficialContentPage(faq: false),
                      const OfficialContentPage(faq: true),
                    ],
                  ),
          ),
        ],
      ),
    ),
  );

  Widget _authForm() => Center(
    child: ConstrainedBox(
      constraints: const BoxConstraints(maxWidth: 480),
      child: ListView(
        shrinkWrap: true,
        padding: const EdgeInsets.all(24),
        children: spaceGameActions([
          const Icon(Icons.groups_outlined, size: 56),
          const SizedBox(height: 16),
          LocalText(
            'Le village se retrouve ici',
            style: Theme.of(context).textTheme.headlineSmall,
          ),
          const SizedBox(height: 12),
          const LocalText(
            'Discute, partage tes idées et pose tes questions. Crée ton compte avec ton pseudo, ton email et un mot de passe.',
          ),
          if (Platform.isAndroid) ...[
            const SizedBox(height: 12),
            OutlinedButton(
              onPressed: _busy ? null : _googleLogin,
              child: const LocalText('Continuer avec Google'),
            ),
            const LocalText('Crée ton profil de jeu ou retrouve ton compte existant.'),
          ],
          const SizedBox(height: 20),
          TextField(
            controller: _name,
            maxLength: _register ? 24 : 254,
            autocorrect: false,
            decoration: InputDecoration(
              labelText: _register
                  ? tr('Pseudo de la communauté')
                  : tr('Pseudo ou email'),
            ),
          ),
          TextField(
            controller: _password,
            obscureText: true,
            enableSuggestions: false,
            autocorrect: false,
            maxLength: 128,
            decoration: InputDecoration(
              labelText: tr('Mot de passe'),
              helperText: tr('8 caractères minimum'),
            ),
          ),
          if (_register)
            TextField(
              controller: _email,
              keyboardType: TextInputType.emailAddress,
              autocorrect: false,
              maxLength: 254,
              decoration: InputDecoration(
                labelText: tr('Adresse email'),
                helperText: tr('Un code de vérification sera envoyé.'),
              ),
            ),
          const SizedBox(height: 16),
          FilledButton(
            onPressed: _busy ? null : _authenticate,
            child: Text(_register ? tr('Créer mon compte') : tr('Me connecter')),
          ),
          TextButton(
            onPressed: _busy
                ? null
                : () => setState(() => _register = !_register),
            child: Text(_register ? tr('J’ai déjà un compte') : tr('Créer un compte')),
          ),
          if (!_register)
            TextButton(
              onPressed: _busy ? null : _recovery,
              child: const LocalText('Mot de passe oublié ?'),
            ),
          const SizedBox(height: 12),
          const LocalText(
            'Les discussions sont publiques. Pour ton problème personnel, utilise le support privé. Ne partage jamais de mot de passe.',
          ),
          TextButton.icon(
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(
                builder: (_) =>
                    const OfficialContentPage(faq: true, standalone: true),
              ),
            ),
            icon: const Icon(Icons.help_outline),
            label: const LocalText('Consulter la FAQ'),
          ),
          TextButton.icon(
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(
                builder: (_) =>
                    const OfficialContentPage(faq: false, standalone: true),
              ),
            ),
            icon: const Icon(Icons.campaign_outlined),
            label: const LocalText('Lire les annonces officielles'),
          ),
        ]),
      ),
    ),
  );

  Widget _chat() => CommunityConversation(
    reply: _reply,
    onReply: (message) => setState(() => _reply = message),
    onCancelReply: () => setState(() => _reply = null),
    messages: _messages,
    controller: _message,
    userId: _userId,
    nickname: _nickname,
    busy: _busy,
    muted: _mutedUntil > DateTime.now().millisecondsSinceEpoch / 1000,
    onSend: _send,
    onSticker: _sendSticker,
    onSuggestedSticker: (sticker) => _sendSticker(sticker),
    onProfile: (id) => Navigator.of(context).push(
      MaterialPageRoute<void>(builder: (_) => SocialProfileScreen(userId: id)),
    ),
    onReport: (id) => _run(() async {
      await _request('messages/$id/report', method: 'POST');
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(const SnackBar(content: LocalText('Signalement transmis.')));
      }
    }),
  );

  Widget _support() => ListView(
    padding: const EdgeInsets.all(20),
    children: [
      LocalText('Nous contacter', style: Theme.of(context).textTheme.headlineSmall),
      const SizedBox(height: 8),
      const LocalText(
        'Échange privé avec le support du jeu. Réponse visée sous 48 h. Tu retrouveras la réponse dans cette rubrique.',
      ),
      const SizedBox(height: 16),
      TextField(
        controller: _subject,
        maxLength: 100,
        decoration: InputDecoration(labelText: tr('Sujet du problème')),
      ),
      TextField(
        controller: _description,
        minLines: 3,
        maxLines: 7,
        maxLength: 4000,
        decoration: InputDecoration(
          labelText: tr('Que s’est-il passé ?'),
          helperText:
              tr('Précise ton appareil et les étapes pour reproduire le problème.'),
        ),
      ),
      FilledButton.icon(
        onPressed: _busy ? null : _createTicket,
        icon: const Icon(Icons.support_agent),
        label: const LocalText('Envoyer au support'),
      ),
      const SizedBox(height: 24),
      LocalText('Mes demandes', style: Theme.of(context).textTheme.titleLarge),
      if (_tickets.isEmpty)
        const Padding(
          padding: EdgeInsets.all(12),
          child: LocalText('Aucune demande pour le moment.'),
        ),
      for (final ticket in _tickets)
        Card(
          child: ListTile(
            title: Text(ticket['subject'] as String),
            subtitle: Text(
              ticket['status'] == 'answered'
                  ? tr('Réponse du support disponible')
                  : tr('En attente de réponse'),
            ),
            trailing: const Icon(Icons.chevron_right),
            onTap: _busy ? null : () => _openTicket(ticket['id'] as int),
          ),
        ),
    ],
  );
}

typedef _Request =
    Future<Map<String, dynamic>> Function(
      String path, {
      String method,
      Map<String, dynamic>? body,
    });

class _TicketScreen extends StatefulWidget {
  const _TicketScreen({required this.ticket, required this.request});
  final Map<String, dynamic> ticket;
  final _Request request;
  @override
  State<_TicketScreen> createState() => _TicketScreenState();
}

class _TicketScreenState extends State<_TicketScreen> {
  late Map<String, dynamic> _ticket = widget.ticket;
  final _text = TextEditingController();
  bool _busy = false;
  String? _error;
  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _load({bool send = false}) async {
    if (_busy) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      if (send) {
        if (_text.text.trim().isEmpty) return;
        await widget.request(
          'tickets/${_ticket['id']}/reply',
          method: 'POST',
          body: {'text': _text.text.trim()},
        );
        _text.clear();
      }
      final ticket = await widget.request('tickets/${_ticket['id']}');
      if (mounted) setState(() => _ticket = ticket);
    } catch (_) {
      if (mounted) {
        setState(() => _error = 'Impossible de charger la demande. Réessaie.');
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: Text(_ticket['subject'] as String),
      actions: [
        IconButton(
          tooltip: tr('Actualiser'),
          onPressed: _busy ? null : () => _load(),
          icon: const Icon(Icons.refresh),
        ),
      ],
    ),
    body: Column(
      children: [
        const Padding(
          padding: EdgeInsets.all(12),
          child: LocalText('Conversation privée · Réponse visée sous 48 h'),
        ),
        if (_error != null) LocalText(_error!),
        Expanded(
          child: ListView(
            padding: const EdgeInsets.all(12),
            children: [
              for (final m in _ticket['messages'] as List)
                Card(
                  child: ListTile(
                    title: Text(
                      m['author'] == 'support' ? tr('Support · Mordeviel') : tr('Toi'),
                    ),
                    subtitle: SelectableText(m['text'] as String),
                  ),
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
                    minLines: 1,
                    maxLines: 4,
                    maxLength: 2000,
                    decoration: InputDecoration(
                      labelText: tr('Compléter ma demande'),
                    ),
                  ),
                ),
                IconButton(
                  onPressed: _busy ? null : () => _load(send: true),
                  icon: const Icon(Icons.send),
                  tooltip: tr('Envoyer au support'),
                ),
              ],
            ),
          ),
        ),
      ],
    ),
  );
}

class _GoogleProfileDialog extends StatefulWidget {
  const _GoogleProfileDialog({required this.email});
  final String email;

  @override
  State<_GoogleProfileDialog> createState() => _GoogleProfileDialogState();
}

class _GoogleProfileDialogState extends State<_GoogleProfileDialog> {
  final _form = GlobalKey<FormState>();
  String _nickname = '', _password = '';

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const LocalText('Crée ton profil de jeu'),
    content: SingleChildScrollView(
      child: Form(
        key: _form,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(widget.email),
            const SizedBox(height: 12),
            const LocalText(
              'Tu pourras te connecter avec Google ou avec ton pseudo et ton mot de passe Mordeviel.',
            ),
            TextFormField(
              maxLength: 24,
              autocorrect: false,
              decoration: InputDecoration(labelText: tr('Pseudo de jeu')),
              onChanged: (value) => _nickname = value.trim(),
              validator: (_) => _nickname.length < 2 ? '2 caractères minimum' : null,
            ),
            TextFormField(
              obscureText: true,
              enableSuggestions: false,
              autocorrect: false,
              maxLength: 128,
              decoration: InputDecoration(
                labelText: tr('Nouveau mot de passe Mordeviel'),
                helperText: tr('8 caractères minimum'),
              ),
              onChanged: (value) => _password = value,
              validator: (_) => _password.length < 8 ? '8 caractères minimum' : null,
            ),
            TextFormField(
              obscureText: true,
              enableSuggestions: false,
              autocorrect: false,
              decoration: InputDecoration(labelText: tr('Confirme le mot de passe')),
              validator: (value) => value == _password ? null : 'Les mots de passe diffèrent.',
            ),
          ],
        ),
      ),
    ),
    actions: [
      TextButton(onPressed: () => Navigator.pop(context), child: const LocalText('Annuler')),
      FilledButton(
        onPressed: () {
          if (_form.currentState!.validate()) {
            Navigator.pop(context, {'nickname': _nickname, 'password': _password});
          }
        },
        child: const LocalText('Créer mon compte'),
      ),
    ],
  );
}
