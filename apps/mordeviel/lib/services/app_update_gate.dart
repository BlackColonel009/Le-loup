import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';
import '../cards/card_gallery.dart';
import 'app_updates.dart';
import 'apk_download_stub.dart' if (dart.library.io) 'apk_download.dart';

class AppUpdateGate extends StatefulWidget {
  const AppUpdateGate({
    super.key,
    required this.child,
    this.check,
    this.launch,
  });
  final Widget child;
  final Future<AppRelease?> Function()? check;
  final Future<bool> Function(Uri)? launch;
  @override
  State<AppUpdateGate> createState() => _AppUpdateGateState();
}

class _AppUpdateGateState extends State<AppUpdateGate>
    with WidgetsBindingObserver {
  AppRelease? _release;
  bool _checking = false, _opening = false, _checked = false;
  Timer? _poll;
  String? _error;
  static const _installer = MethodChannel('mordeviel/updates');
  double? _progress;
  bool _permission = false, _ready = false;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _check();
    _poll = Timer.periodic(const Duration(minutes: 1), (_) {
      final state = WidgetsBinding.instance.lifecycleState;
      if (state == null || state == AppLifecycleState.resumed) _check();
    });
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _poll?.cancel();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state != AppLifecycleState.resumed) return;
    if (_permission && !_opening) {
      _permission = false;
      _download(returning: true);
    } else {
      _check();
    }
  }

  Future<void> _check() async {
    if (_checking || _opening || _permission) return;
    setState(() {
      _checking = true;
      _error = null;
    });
    try {
      final result = await (widget.check?.call() ?? checkAppUpdate());
      if (mounted) setState(() {
        if (_release?.id != result?.id) _ready = false;
        _release = result;
      });
    } catch (_) {
      // A first check failing offline must not break local play. A known update
      // stays mandatory until a successful check confirms an installed release.
      if (mounted && _release != null) {
        setState(
          () => _error =
              'Vérification indisponible. Réessaie avec une connexion Internet.',
        );
      }
    } finally {
      if (mounted) {
        setState(() {
          _checking = false;
          _checked = true;
        });
      }
    }
  }

  Future<void> _download({bool returning = false}) async {
    if (_opening || _checking || _release == null) return;
    _permission = false;
    setState(() {
      _opening = true;
      _error = null;
    });
    try {
      final url = _release!.url;
      if (_release!.direct) {
        if (!_ready) {
          await prepareApk(_release!, (value) {
            if (mounted) setState(() => _progress = value);
          });
          if (!mounted) return;
          setState(() => _ready = true);
        }
        if (WidgetsBinding.instance.lifecycleState != AppLifecycleState.resumed) return;
        final opened = await _installer.invokeMethod<bool>(
          'install', {'version': _release!.version},
        );
        if (!mounted || opened == true) return;
        setState(() => _error = 'Autorise Mordeviel à installer des applications, puis reviens ici.');
        if (!returning) {
          _permission = true;
          await _installer.invokeMethod<void>('settings');
        }
        return;
      }
      final opened =
          await (widget.launch?.call(url) ??
              launchUrl(url, mode: LaunchMode.externalApplication));
      if (!opened) throw StateError('unavailable');
    } on PlatformException catch (error) {
      _permission = false;
      _ready = false;
      if (mounted) setState(() => _error = switch (error.code) {
        'version' => 'La version du fichier ne correspond pas à la mise à jour annoncée.',
        'invalid' => 'APK invalide ou incompatible avec Mordeviel.',
        _ => 'Impossible d’ouvrir l’installateur Android. Réessaie.',
      });
    } on FormatException {
      if (mounted) setState(() => _error = 'Fichier incomplet ou empreinte incorrecte. Réessaie.');
    } catch (_) {
      _permission = false;
      if (mounted) {
        setState(
          () => _error = _release!.direct
              ? 'Téléchargement impossible. Vérifie ta connexion et l’espace disponible.'
              : 'Impossible d’ouvrir le téléchargement. Réessaie ou copie le lien ci-dessous.',
        );
      }
    } finally {
      if (mounted) setState(() {
        _opening = false;
        _progress = null;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_release == null && (_checked || !_checking)) return widget.child;
    return PopScope(
      canPop: false,
      child: Scaffold(
        body: TavernBackground(
          dim: .93,
          child: SafeArea(
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 490),
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(24),
                  child: Card(
                    child: Padding(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(
                            Icons.system_update_alt_rounded,
                            color: Color(0xFFE5C385),
                            size: 52,
                          ),
                          const SizedBox(height: 22),
                          Text(
                            _release == null
                                ? tr('Préparation du village…')
                                : tr('Mise à jour disponible'),
                            textAlign: TextAlign.center,
                            style: Theme.of(context).textTheme.headlineSmall,
                          ),
                          const SizedBox(height: 16),
                          if (_release != null) ...[
                            Text(
                              'Version ${_release!.version}',
                              style: const TextStyle(
                                color: Color(0xFFE5C385),
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            const SizedBox(height: 12),
                            Text(
                              trf("Version installée : {0}", [_release!.installed]),
                              textAlign: TextAlign.center,
                            ),
                            const SizedBox(height: 12),
                            const LocalText(
                              'Une nouvelle version de Mordeviel vous attend. Installez la mise à jour avant de continuer votre aventure.',
                              textAlign: TextAlign.center,
                              style: TextStyle(height: 1.5),
                            ),
                            const SizedBox(height: 22),
                            if (_opening && _release!.direct)
                              LinearProgressIndicator(value: _progress),
                            SizedBox(
                              width: double.infinity,
                              child: FilledButton.icon(
                                onPressed: _opening || _checking
                                    ? null
                                    : () => _download(),
                                icon: const Icon(Icons.download_rounded),
                                label: Text(
                                  _opening
                                      ? _progress == null
                                          ? tr('Préparation…')
                                          : trf("Téléchargement · {0} %", [(_progress! * 100).floor()])
                                      : _ready ? tr('Installer la mise à jour')
                                      : tr('Télécharger la mise à jour'),
                                ),
                              ),
                            ),
                            const SizedBox(height: 8),
                            TextButton.icon(
                              onPressed: _checking || _opening ? null : _check,
                              icon: const Icon(Icons.refresh),
                              label: const LocalText('Vérifier à nouveau'),
                            ),
                          ],
                          if (_checking)
                            const Padding(
                              padding: EdgeInsets.all(12),
                              child: LinearProgressIndicator(),
                            ),
                          if (_error != null) ...[
                            const SizedBox(height: 12),
                            LocalText(_error!, textAlign: TextAlign.center),
                            if (_release != null)
                              TextButton.icon(
                                onPressed: () async {
                                  await Clipboard.setData(
                                    ClipboardData(
                                      text: _release!.url.toString(),
                                    ),
                                  );
                                  if (context.mounted) {
                                    ScaffoldMessenger.of(context).showSnackBar(
                                      const SnackBar(
                                        content: LocalText(
                                          'Lien de téléchargement copié.',
                                        ),
                                      ),
                                    );
                                  }
                                },
                                icon: const Icon(Icons.copy),
                                label: const LocalText(
                                  'Copier le lien de téléchargement',
                                ),
                              ),
                          ],
                        ],
                      ),
                    ),
                  ),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
