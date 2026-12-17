import 'package:mordeviel/content/game_language.dart';
import 'dart:async';
import 'package:flutter/widgets.dart';
import 'social_api.dart';
import 'social_notifications.dart';
import '../services/game_notification_sound.dart';

class SocialService extends ChangeNotifier with WidgetsBindingObserver {
  static final instance = SocialService();
  Timer? _timer;
  bool _active = true;
  Future<void>? _refreshJob;
  int _listeners = 0;
  int _epoch = 0;
  int _rewardRevision = 0;
  int _coinRevision = 0;
  Map? prestige;
  List<Map> villageNews = const [];
  int coinBalance = 0;
  Future<void>? _phoneSync;
  Future<void>? _presenceWrite;
  final _announcements = <String>[];
  final _presenceAlertIds = <int>{};
  String? _deviceId;
  bool signedIn = false;
  String? nickname;
  Map<String, dynamic>? avatar;
  int friendRequests = 0, invitations = 0, challengeRewards = 0;
  int? userId;
  bool get hasNews => friendRequests + invitations + challengeRewards > 0;
  void updateCoinBalance(int balance, {int? forUser}) {
    if (forUser != null && forUser != userId) return;
    _coinRevision++;
    coinBalance = balance;
    notifyListeners();
  }

  void updateChallengeRewards(int value, {int? forUser}) {
    if (forUser != null && forUser != userId) return;
    _rewardRevision++;
    challengeRewards = value;
    notifyListeners();
  }

  String? takePresenceAnnouncement() {
    if (!_active || _announcements.isEmpty) return null;
    final names = _announcements.take(3).toList();
    final more = _announcements.length - names.length;
    _announcements.clear();
    return trf("{0} {1} à Mordeviel.{2}", [names.join(', '), names.length == 1 ? tr('s’est connecté') : tr('se sont connectés'), more > 0 ? trf(" Et {0} autre(s) ami(s).", [more]) : '']);
  }

  Future<void> _presence(String state) {
    final epoch = _epoch;
    late final Future<void> write;
    write = (_presenceWrite ?? Future<void>.value())
        .then((_) async {
          if (epoch != _epoch || (state == 'online' && !_active)) return;
          try {
            _deviceId ??= await socialDeviceId();
            await SocialApi.instance.request(
              '/social/presence',
              method: 'POST',
              body: {'device_id': _deviceId, 'state': state},
            );
          } catch (_) {
            // A lost connection is handled by the server lease expiry.
          }
        })
        .whenComplete(() {
          if (identical(_presenceWrite, write)) _presenceWrite = null;
        });
    _presenceWrite = write;
    return write;
  }

  Future<void> _presenceAlerts(int epoch) async {
    try {
      _deviceId ??= await socialDeviceId();
      final data = await SocialApi.instance.request(
        '/social/presence/alerts?device_id=$_deviceId',
      );
      if (epoch != _epoch || !_active) return;
      for (final alert in (data['alerts'] as List? ?? []).whereType<Map>()) {
        if (_presenceAlertIds.add(alert['id'] as int)) {
          _announcements.add(alert['nickname'] as String);
          if (_presenceAlertIds.length > 300) {
            _presenceAlertIds.remove(_presenceAlertIds.first);
          }
        }
        await SocialApi.instance.request(
          '/social/presence/alerts/${alert['id']}/delivered',
          method: 'POST',
          body: {'device_id': _deviceId},
        );
        if (epoch != _epoch) return;
      }
    } catch (_) {
      // Presence never prevents access to the game or community.
    }
  }

  void start() {
    _listeners++;
    if (_timer != null) return;
    WidgetsBinding.instance.addObserver(this);
    unawaited(refresh());
    _timer = Timer.periodic(const Duration(seconds: 15), (_) {
      if (_active) unawaited(refresh());
    });
  }

  void release() {
    _listeners--;
    if (_listeners <= 0) {
      _listeners = 0;
      _timer?.cancel();
      _timer = null;
      WidgetsBinding.instance.removeObserver(this);
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    _active = state == AppLifecycleState.resumed;
    if (_active) {
      unawaited(refresh());
    } else if (signedIn) {
      unawaited(
        _presence(state == AppLifecycleState.detached ? 'offline' : 'away'),
      );
    }
  }

  Future<void> refresh({bool afterCurrent = false}) {
    final running = _refreshJob;
    if (running != null) {
      return afterCurrent ? running.then((_) => refresh()) : running;
    }
    return _refreshJob = _refresh().whenComplete(() => _refreshJob = null);
  }

  Future<void> _refresh() async {
    final epoch = _epoch;
    final rewardRevision = _rewardRevision;
    final coinRevision = _coinRevision;
    try {
      final session = await SocialApi.instance.session();
      if (epoch != _epoch) return;
      if (nickname == null && session != null) {
        nickname = session.nickname;
        notifyListeners();
      }
      final data = await SocialApi.instance.request('/social/summary');
      if (epoch != _epoch) return;
      if (userId != data['user_id']) {
        _announcements.clear();
        _presenceAlertIds.clear();
      }
      signedIn = true;
      prestige = data['prestige'] as Map?;
      villageNews = (data['village_news'] as List? ?? const []).whereType<Map>().toList();
      userId = data['user_id'] as int;
      nickname = data['nickname'] as String? ?? session?.nickname;
      avatar = data['avatar'] is Map
          ? Map<String, dynamic>.from(data['avatar'] as Map)
          : null;
      friendRequests = data['friend_requests'] as int;
      invitations = data['invitations'] as int;
      if (rewardRevision == _rewardRevision) {
        challengeRewards = data['challenge_rewards'] as int? ?? 0;
      }
      if (coinRevision == _coinRevision) {
        coinBalance = data['coin_balance'] as int? ?? 0;
      }
      final sound = data['game_notification_sound'];
      if (sound is String) {
        try {
          await saveGameNotificationSound(sound);
        } catch (_) {}
      }
      if (_active) {
        await _presence('online');
        await _presenceAlerts(epoch);
        if (epoch != _epoch) return;
      }
      try {
        final sync = () async {
          await syncPhoneAccount(userId!, data['phone_notifications'] == true);
          await fetchPhoneNotifications();
        }();
        _phoneSync = sync;
        try {
          await sync;
        } finally {
          if (identical(_phoneSync, sync)) _phoneSync = null;
        }
      } catch (_) {
        /* Badges remain available without Android permission. */
      }
    } on SocialError catch (error) {
      if (error.status == 401 || error.status == 403) {
        _announcements.clear();
        _presenceAlertIds.clear();
        signedIn = false;
        prestige = null;
        villageNews = const [];
        userId = null;
        nickname = null;
        avatar = null;
        friendRequests = 0;
        invitations = 0;
        challengeRewards = 0;
        coinBalance = 0;
      }
    } finally {
      notifyListeners();
    }
  }

  Future<void> logout() async {
    _epoch++;
    _announcements.clear();
    _presenceAlertIds.clear();
    // Finish pending heartbeats before marking this device offline.
    final offline = _presence('offline');
    signedIn = false;
    prestige = null;
    villageNews = const [];
    userId = null;
    nickname = null;
    avatar = null;
    friendRequests = 0;
    invitations = 0;
    challengeRewards = 0;
    coinBalance = 0;
    notifyListeners();
    try {
      // Presence is advisory: a slow heartbeat must not hold the account open.
      await offline.timeout(const Duration(seconds: 2));
    } catch (_) {
      /* The server's presence lease will expire if the offline write is lost. */
    }
    try {
      await _phoneSync;
    } catch (_) {
      /* Revoke only after an in-flight registration finishes. */
    }
    try {
      await disablePhoneNotifications();
    } catch (_) {
      /* Logging out must not depend on a notification plugin. */
    }
  }
}
