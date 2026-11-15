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
            'MDJ automatique · ${widget.data['target']} places prévues',
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
          if (!widget.playing)
            Text(
              '${widget.data['humans'] ?? 0} humains présents · '
              '${widget.data['ready_humans'] ?? 0} prêts',
            ),
          Text(
            widget.playing
                ? 'Partie en cours · prochaine session après le résultat'
                : seconds == null
                ? 'Délai de 2 min dès qu’un humain est prêt'
                : seconds == 0
                ? 'Préparation de la partie…'
                : 'Ajout des bots dans ${seconds ~/ 60}:${(seconds % 60).toString().padLeft(2, '0')}',
          ),
          Text(
            available
                ? '1 partie par jour et par thème · Lunes d’or selon le résultat'
                : 'Participation utilisée · retour à minuit, heure de Lomé',
          ),
        ],
      ),
    );
  }
}
