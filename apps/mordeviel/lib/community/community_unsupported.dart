import 'package:mordeviel/content/game_language.dart';
import 'package:flutter/material.dart';

class CommunityScreen extends StatelessWidget {
  const CommunityScreen({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const LocalText('Communauté')),
    body: const Center(
      child: LocalText(
        'La communauté est disponible dans l’application Android, iOS et Windows.',
      ),
    ),
  );
}
