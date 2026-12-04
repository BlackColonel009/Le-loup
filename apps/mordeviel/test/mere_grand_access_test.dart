import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/community/community_session.dart';
import 'package:mordeviel/events/mere_grand_access.dart';
import 'package:mordeviel/social/social_api.dart';

class FakeAccountApi extends SocialApi {
  CommunitySession? current;
  bool fail = false;
  @override
  Future<CommunitySession?> session() async => current;
  @override
  Future<Map<String, dynamic>> request(
    String path, {
    String method = 'GET',
    Map<String, dynamic>? body,
    String? deviceToken,
  }) async {
    if (fail) throw StateError('expired');
    expect(path, '/community/me');
    return {
      'user': {'nickname': 'PseudoDansLaBase'},
    };
  }
}

void main() {
  late SocialApi previous;
  late FakeAccountApi api;
  setUp(() {
    previous = SocialApi.instance;
    api = FakeAccountApi();
    SocialApi.instance = api;
    MereGrandAccess.clear();
  });
  tearDown(() {
    SocialApi.instance = previous;
    MereGrandAccess.clear();
  });
  test(
    'free tests stay accessible; protected build requires a session',
    () async {
      if (mereGrandAccountRequired) {
        await expectLater(MereGrandAccess.prepare(), throwsStateError);
      } else {
        final launch = await MereGrandAccess.prepare();
        expect(launch.token, isNull);
        expect(launch.nickname, isEmpty);
      }
    },
  );
  test('database nickname replaces a stale cached account nickname', () async {
    api.current = CommunitySession(
      token: 'test-secret',
      nickname: 'AncienPseudo',
      expiresAt: DateTime.now().add(const Duration(hours: 1)),
    );
    final launch = await MereGrandAccess.prepare();
    expect(launch.nickname, 'PseudoDansLaBase');
    expect(jsonDecode(launch.toUnitySession())['token'], 'test-secret');
    MereGrandAccess.clear();
    expect(MereGrandAccess.pendingLaunch, isNull);
  });
  test('expired account cannot silently become a guest', () async {
    api.current = CommunitySession(
      token: 'expired-test',
      nickname: 'Cache',
      expiresAt: DateTime.now().add(const Duration(hours: 1)),
    );
    api.fail = true;
    await expectLater(MereGrandAccess.prepare(), throwsStateError);
    expect(MereGrandAccess.pendingLaunch, isNull);
  });
}
