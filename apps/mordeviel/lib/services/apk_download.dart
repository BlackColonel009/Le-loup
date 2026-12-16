import 'dart:io';
import 'package:crypto/crypto.dart';
import 'package:path_provider/path_provider.dart';
import 'app_updates.dart';

Future<void> prepareApk(AppRelease release, void Function(double?) progress) async {
  if (!release.direct) throw const FormatException();
  final expected = release.url.queryParameters['sha256']?.toLowerCase();
  if (expected == null || !RegExp(r'^[0-9a-f]{64}$').hasMatch(expected)) {
    throw const FormatException();
  }
  final dir = Directory('${(await getTemporaryDirectory()).path}/updates');
  await dir.create(recursive: true);
  final apk = File('${dir.path}/mordeviel.apk');
  Future<bool> matches(File file) async =>
      (await sha256.bind(file.openRead()).first).toString() == expected;
  if (await apk.exists() && await matches(apk)) return;
  final partial = File('${apk.path}.part');
  final client = HttpClient()..connectionTimeout = const Duration(seconds: 20);
  const timeout = Duration(seconds: 45);
  try {
    final request = await client.getUrl(release.url).timeout(timeout);
    request.followRedirects = false;
    final response = await request.close().timeout(timeout);
    if (response.statusCode != 200) throw const HttpException('APK indisponible');
    final total = response.contentLength;
    var received = 0;
    var last = -1;
    await response.timeout(timeout).map((chunk) {
      received += chunk.length;
      if (total > 0 && received * 100 ~/ total != last) {
        last = received * 100 ~/ total;
        progress(received / total);
      }
      return chunk;
    }).pipe(partial.openWrite());
    progress(null);
    if (received == 0 || (total >= 0 && received != total) ||
        !await matches(partial)) {
      throw const FormatException();
    }
    await partial.rename(apk.path);
  } finally {
    client.close(force: true);
    if (await partial.exists()) await partial.delete();
  }
}
