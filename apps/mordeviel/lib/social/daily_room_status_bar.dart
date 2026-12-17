import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'package:flutter/material.dart';
import '../design/game_theme.dart';

/// Fixed server-synchronized clock; device timezone/clock does not drive it.
class DailyRoomStatusBar extends StatefulWidget {
  const DailyRoomStatusBar({
    super.key,
    required this.room,
    required this.connected,
    this.selfId,
    this.alive = false,
    this.compact = false,
    this.onContinue,
  });
  final Map room;
  final bool connected, alive, compact;
  final String? selfId;
  final VoidCallback? onContinue;
  @override
  State<DailyRoomStatusBar> createState() => _DailyRoomStatusBarState();
}

class _DailyRoomStatusBarState extends State<DailyRoomStatusBar> {
  final _clock = Stopwatch();
  Timer? _ticker;
  double _serverTime = 0;
  int? _pendingRevision;
  double _pendingUntil = 0;
  Map get _data => widget.room['auto_mdj'] as Map? ?? {};
  Map get _game => widget.room['game'] as Map? ?? {};
  void _sync() {
    _serverTime =
        (_data['server_time'] as num?)?.toDouble() ??
        DateTime.now().millisecondsSinceEpoch / 1000;
    _clock
      ..reset()
      ..start();
  }

  @override
  void initState() {
    super.initState();
    _sync();
    _ticker = Timer.periodic(const Duration(seconds: 1), (_) {
      if (mounted) setState(() {});
    });
  }

  @override
  void didUpdateWidget(DailyRoomStatusBar old) {
    super.didUpdateWidget(old);
    if ((old.room['auto_mdj'] as Map?)?['server_time'] !=
            _data['server_time'] ||
        (old.room['game'] as Map?)?['phase_revision'] !=
            _game['phase_revision']) {
      _sync();
    }
  }

  @override
  void dispose() {
    _ticker?.cancel();
    _clock.stop();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final phase = widget.room['phase'];
    final now = _serverTime + _clock.elapsedMilliseconds / 1000;
    final paused = _game['paused'] == true;
    final end =
        (phase == 'lobby' ? _data['starts_at'] : _data['phase_ends_at'])
            as num?;
    final seconds = end == null ? null : (end - now).ceil().clamp(0, 600);
    final value = !widget.connected || paused || seconds == null
        ? '—'
        : '${seconds ~/ 60}:${(seconds % 60).toString().padLeft(2, '0')}';
    final title = !widget.connected
        ? tr('Reconnexion au MDJ…')
        : paused
        ? tr('Partie en pause')
        : phase == 'lobby'
        ? end == null
              ? tr('En attente d’un humain prêt')
              : tr('Démarrage dans')
        : switch (phase) {
            'day' => tr('Conseil · temps de discussion'),
            'voting' => tr('Vote du village'),
            'mayor_election' => tr('Élection du Maire'),
            'role_reveal' => tr('Découverte des cartes'),
            'dawn' => tr('Réveil du village'),
            'vote_result' => tr('Résultat du vote'),
            'ended' => tr('Partie terminée'),
            'sleep' => tr('Préparation du prochain appel'),
            _ => tr('Appel en cours · temps maximum'),
          };
    final confirmed = (_data['continued_player_ids'] as List? ?? []).contains(
      widget.selfId,
    );
    final pending =
        _pendingRevision == _game['phase_revision'] && now < _pendingUntil;
    final canContinue =
        phase == 'day' && widget.alive && widget.onContinue != null;
    return Container(
      key: const ValueKey('daily-room-status-bar'),
      margin: const EdgeInsets.fromLTRB(12, 2, 12, 6),
      padding: EdgeInsets.symmetric(
        horizontal: 12,
        vertical: widget.compact ? 5 : 10,
      ),
      decoration: BoxDecoration(
        color: const Color(0xFF253B30),
        border: Border.all(color: GameTheme.gold),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              const Icon(
                Icons.hourglass_top_rounded,
                color: GameTheme.gold,
                size: 21,
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  title,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    fontSize: widget.compact ? 12 : 14,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
              const SizedBox(width: 8),
              Text(
                value,
                key: const ValueKey('daily-countdown'),
                style: TextStyle(
                  fontSize: widget.compact ? 24 : 32,
                  color: GameTheme.gold,
                  fontWeight: FontWeight.w800,
                ),
              ),
            ],
          ),
          if (!widget.compact && !canContinue)
            Text(
              phase == 'lobby'
                  ? end == null
                        ? tr('Confirme « Je suis prêt » pour activer le délai de 2 minutes.')
                        : seconds == 0
                        ? tr('Le MDJ complète les places et lance la partie…')
                        : trf("{0} humain(s) prêt(s) · {1} places · bots automatiques", [_data['ready_humans'] ?? 0, _data['target']])
                  : seconds == 0
                  ? tr('Le MDJ prépare la suite…')
                  : tr('Le MDJ dirige automatiquement la partie.'),
              style: const TextStyle(fontSize: 12),
            ),
          if (canContinue)
            Row(
              children: [
                Expanded(
                  child: Text(
                    confirmed
                        ? trf("Prêt à voter · {0}/{1} humains", [_data['continue_ready'] ?? 0, _data['continue_total'] ?? 1])
                        : tr('Passer le débat si tous les humains sont prêts.'),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 12),
                  ),
                ),
                const SizedBox(width: 8),
                FilledButton(
                  key: const ValueKey('daily-council-continue'),
                  onPressed: !widget.connected || paused || confirmed || pending
                      ? null
                      : () {
                          setState(() {
                            _pendingRevision = _game['phase_revision'] as int?;
                            _pendingUntil = now + 4;
                          });
                          widget.onContinue!();
                        },
                  child: Text(
                    confirmed
                        ? tr('Confirmé')
                        : pending
                        ? tr('Envoi…')
                        : tr('Continuer'),
                  ),
                ),
              ],
            ),
        ],
      ),
    );
  }
}
