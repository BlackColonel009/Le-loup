import 'package:flutter/services.dart';

import 'mere_grand_access.dart';

/// Opens the separately installed Unity game and passes its session in memory.
class MereGrandAndroidLauncher {
  static const _channel = MethodChannel('mordeviel/mere_grand');

  static Future<bool> launch(MereGrandLaunchIdentity identity) async {
    try {
      return await _channel.invokeMethod<bool>(
            'launch',
            {'session': identity.toUnitySession()},
          ) ??
          false;
    } on MissingPluginException {
      return false;
    } on PlatformException {
      return false;
    }
  }
}
