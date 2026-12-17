import 'package:flutter/material.dart';
import '../community/community_screen.dart';
import '../lobby.dart';
import '../joining/room_nickname_dialog.dart';
import 'social_api.dart';

Future<void> openOnlineLobby(
  BuildContext context, {
  String? code,
  Future<String?> Function()? resolveInvitation,
  bool publicRoom = false,
  String title = 'Le village de la nuit',
  String theme = 'classic',
}) async {
  var session = await SocialApi.instance.session();
  if (!context.mounted) return;
  if (session == null) {
    await Navigator.of(
      context,
    ).push(MaterialPageRoute<void>(builder: (_) => const CommunityScreen()));
    session = await SocialApi.instance.session();
  }
  if (!context.mounted || session == null) return;
  final identity = await chooseRoomIdentity(context, asHost: code == null && resolveInvitation == null);
  if (!context.mounted || identity == null) return;
  if (resolveInvitation != null) {
    code = await resolveInvitation();
    if (!context.mounted || code == null) return;
  }
  await Navigator.of(context).push(
    MaterialPageRoute<void>(
      builder: (_) => LocalLobbyScreen(
        online: true,
        initialCode: code,
        initialNickname: identity.nickname,
        initialAppearance: identity.appearance,
        communityToken: session!.token,
        autoStart: true,
        publicRoom: publicRoom,
        roomTitle: title,
        initialTheme: theme,
      ),
    ),
  );
}

String themeName(dynamic id) => switch (id) {
  'intense' => 'Intense',
  'horror' => 'Horreur',
  'mixed' => 'Mixte',
  _ => 'Classique',
};
