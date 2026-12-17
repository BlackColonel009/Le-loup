import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'package:flutter/material.dart';
import '../design/game_theme.dart';

class VoiceTip extends StatefulWidget {
  const VoiceTip(this.message, {super.key, this.onDismiss});

  final String message;
  final VoidCallback? onDismiss;

  @override
  State<VoiceTip> createState() => _VoiceTipState();
}

class _VoiceTipState extends State<VoiceTip> {
  Timer? _timer;
  bool _visible = true;

  @override
  void initState() {
    super.initState();
    // The home tip may be below the fold. Leave it until dismissed.
    if (widget.onDismiss != null) {
      _timer = Timer(const Duration(seconds: 12), _dismiss);
    }
  }

  void _dismiss() {
    _timer?.cancel();
    setState(() => _visible = false);
    widget.onDismiss?.call();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AnimatedSize(
    duration: const Duration(milliseconds: 200),
    child: !_visible ? const SizedBox.shrink() : Container(
      margin: const EdgeInsets.fromLTRB(8, 4, 8, 6),
      padding: const EdgeInsets.only(left: 12),
      decoration: BoxDecoration(
        color: GameTheme.panel,
        border: Border.all(color: GameTheme.gold),
        borderRadius: const BorderRadius.all(Radius.circular(16))
            .copyWith(bottomLeft: Radius.zero),
      ),
      child: Row(
        children: [
          const Icon(Icons.headset_mic_outlined, color: GameTheme.gold, size: 22),
          const SizedBox(width: 10),
          Expanded(
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 9),
              child: Semantics(
                liveRegion: true,
                child: LocalText(widget.message,
                    style: const TextStyle(color: Colors.white, fontSize: 13, height: 1.3)),
              ),
            ),
          ),
          IconButton(
            tooltip: tr('Fermer l’aide du vocal'),
            onPressed: _dismiss,
            icon: const Icon(Icons.close, size: 18, color: GameTheme.gold),
          ),
        ],
      ),
    ),
  );
}
