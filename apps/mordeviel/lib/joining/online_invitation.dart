import 'package:mordeviel/content/game_language.dart';
import '../services/server_config.dart';
import '../services/public_content.dart';

Future<String> loadOnlineInvitation(
  String code, {
  Future<Map<String, dynamic>> Function(String)? load,
}) async {
  String? downloadUrl;
  try {
    final config = await (load ?? loadPublicContent)(
      'site-config',
    ).timeout(const Duration(seconds: 3));
    downloadUrl = config['download_url'] as String?;
  } catch (_) {
    // The site and room code remain shareable during a temporary outage.
  }
  return onlineInvitationText(code, downloadUrl: downloadUrl);
}

String onlineInvitationText(String code, {String? downloadUrl}) {
  if (!RegExp(r'^\d{6}$').hasMatch(code)) {
    throw const FormatException('Code de salon invalide.');
  }
  final download = Uri.tryParse(downloadUrl ?? '');
  final validDownload =
      download != null &&
      download.scheme == 'https' &&
      download.host.isNotEmpty &&
      download.userInfo.isEmpty &&
      !RegExp(r'\s').hasMatch(downloadUrl ?? '');
  return tr('🐺 Rejoins mon village dans Mordeviel !\n\n')
       + trf("Site : {0}\n", [publicSiteUrl])
       + trf("Code du salon : {0}\n\n", [code]) +
      tr('Dans l’application : Jouer en ligne → Rejoindre le village.') +
      '${validDownload ? trf("\n\nTu n’as pas encore l’application ?\nTélécharger l’APK Android : {0}", [downloadUrl]) : ''}';
}
