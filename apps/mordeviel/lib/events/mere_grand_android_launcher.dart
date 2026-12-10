import 'package:flutter/services.dart';

import 'mere_grand_access.dart';

/// Opens Unity embedded in the Mordeviel Android package and passes its session.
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
