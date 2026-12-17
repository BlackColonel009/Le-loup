import 'dart:convert';
import '../social/social_api.dart';
import '../services/server_config.dart';

/// Keep free access for the current tests. Enable with the matching backend/Unity policy.
const mereGrandAccountRequired = bool.fromEnvironment(
  'MORDEVIEL_MEREGRAND_REQUIRE_ACCOUNT',
  defaultValue: false,
);

class MereGrandLaunchIdentity {
  const MereGrandLaunchIdentity({required this.nickname, required this.token, this.resumeMatch = ''});
  final String resumeMatch;
  final String nickname;
  final String? token;

  /// In-memory payload for the future Unity package bridge; never persist or log it.
  String toUnitySession() =>
      jsonEncode({'token': token ?? '', 'apiBaseUrl': apiBaseUrl, 'resumeMatch': resumeMatch});
}

class MereGrandAccess {
  static Future<String?> resumableMatch() async {
    if (await SocialApi.instance.session() == null) return null;
    final data = await SocialApi.instance.request('/api/meregrand/rooms/access/resume');
    final id = data['MatchId'];
    return id is String && id.isNotEmpty ? id : null;
  }
  static MereGrandLaunchIdentity? pendingLaunch;

  static Future<MereGrandLaunchIdentity> prepare() async {
    pendingLaunch = null;
    final account = await SocialApi.instance.session();
    if (account == null) {
      if (mereGrandAccountRequired) {
        throw StateError(
          'Connecte-toi à ton compte Mordeviel avant d’ouvrir ce jeu.',
        );
      }
      return pendingLaunch = const MereGrandLaunchIdentity(
        nickname: '',
        token: null,
      );
    }
    final verified = await SocialApi.instance.request(
      '/community/me',
    );
    final user = verified['user'];
    final nickname = user is Map ? user['nickname'] : null;
    if (nickname is! String || nickname.isEmpty) {
      throw StateError('Reconnecte-toi à ton compte Mordeviel.');
    }
    return pendingLaunch = MereGrandLaunchIdentity(
      nickname: nickname,
      token: account.token,
    );
  }

  static void clear() => pendingLaunch = null;
}
