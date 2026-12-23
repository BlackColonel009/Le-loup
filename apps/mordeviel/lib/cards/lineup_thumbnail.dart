import 'package:flutter/material.dart';
import 'package:local_host/card_variants.dart' show cardEdition;
import 'card_gallery.dart';
import '../content/content_image.dart';
import 'classic_role.dart';

List<String> lineupEditions(Map<String, dynamic> room, String id, int count) {
  final styles = Map<String, String>.from(room['card_styles'] as Map? ?? {});
  final base = room['visual_pack'] as String? ?? 'classic';
  return {
    for (var i = 0; i < (count > 0 ? count : 1); i++)
      cardEdition(styles, id, i, base),
  }.toList();
}

class LineupThumbnail extends StatelessWidget {
  const LineupThumbnail({
    super.key,
    required this.room,
    required this.role,
    required this.count,
  });
  final Map<String, dynamic> room;
  final ClassicRole role;
  final int count;
  Widget _portrait(String edition) {
    final horror = edition == 'horror';
    final art = edition == 'classic' ? role.asset : editionArt(role, horror);
    final icon = edition == 'classic'
        ? const Icon(Icons.style_outlined)
        : EditionIcon(horror: horror);
    // Keep only the illustration. Legacy packs have printed French captions.
    return ClipRRect(
      borderRadius: BorderRadius.circular(4),
      child: Stack(
        fit: StackFit.expand,
        children: [
          ColoredBox(color: const Color(0xff19212b), child: icon),
          OverflowBox(
            alignment: Alignment.topCenter,
            minWidth: 60,
            maxWidth: 60,
            minHeight: 94,
            maxHeight: 94,
            child: edition == 'classic'
                ? Image.asset(art, cacheWidth: 144, fit: BoxFit.fill)
                : ContentImage(
                    art,
                    key: ValueKey(art),
                    cacheWidth: 144,
                    fit: BoxFit.fill,
                    placeholder: const SizedBox.shrink(),
                  ),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final editions = lineupEditions(room, role.id, count);
    return SizedBox(
      width: 36 + 9.0 * (editions.length - 1),
      height: 52,
      child: Stack(
        children: [
          for (var i = 0; i < editions.length; i++)
            Positioned(
              left: 9.0 * i,
              width: 36,
              height: 52,
              child: _portrait(editions[i]),
            ),
        ],
      ),
    );
  }
}
