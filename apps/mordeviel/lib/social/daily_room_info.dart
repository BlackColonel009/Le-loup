import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'package:flutter/material.dart';

class DailyRoomInfo extends StatefulWidget {
  const DailyRoomInfo({super.key, required this.data, this.playing = false});
  final Map data;
  final bool playing;
  @override
  State<DailyRoomInfo> createState() => _DailyRoomInfoState();
}

class _DailyRoomInfoState extends State<DailyRoomInfo> {
  Timer? _timer;
  @override
  void initState() {
    super.initState();
    _timer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (mounted && widget.data['starts_at'] != null && !widget.playing) {
        setState(() {});
      }
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final starts = widget.data['starts_at'] as num?;
    final seconds = starts == null
        ? null
        : (starts - DateTime.now().millisecondsSinceEpoch / 1000).ceil().clamp(
            0,
            120,
          );
    final available = widget.data['available_today'] != false;
    return Container(
      key: const ValueKey('daily-room-info'),
      padding: const EdgeInsets.all(12),
      margin: const EdgeInsets.symmetric(vertical: 10),
      decoration: BoxDecoration(
        color: const Color(0xFF29342F),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            trf("MDJ automatique · {0} places prévues", [widget.data['target']]),
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
          if (!widget.playing)
            Text(
              trf("{0} humains présents · ", [widget.data['humans'] ?? 0]) +
              trf("{0} prêts", [widget.data['ready_humans'] ?? 0]),
            ),
          Text(
            widget.playing
                ? tr('Partie en cours · prochaine session après le résultat')
                : seconds == null
                ? tr('Délai de 2 min dès qu’un humain est prêt')
                : seconds == 0
                ? tr('Préparation de la partie…')
                : trf("Ajout des bots dans {0}:{1}", [seconds ~/ 60, (seconds % 60).toString().padLeft(2, '0')]),
          ),
          Text(
            available
                ? tr('1 partie par jour et par thème · Lunes d’or selon le résultat')
                : tr('Participation utilisée · retour à minuit, heure de Lomé'),
          ),
        ],
      ),
    );
  }
}
