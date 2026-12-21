import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:mordeviel/content/game_language.dart';
import 'package:mordeviel/content/pack_store_native.dart';

void main() {
  const path = String.fromEnvironment('EN_PACK_TEST');
  if (path.isNotEmpty)
    test(
      'Complete English download, interruption, resume and offline restart',
      () async {
        final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
        final directory = await Directory.systemTemp.createTemp('en-pack-');
        addTearDown(() async {
          await server.close(force: true);
          await directory.delete(recursive: true);
        });
        final manifest = jsonDecode(
          await File('$path/catalog.json').readAsString(),
        );
        final pack = manifest['packs'][0];
        server.listen((r) async {
          if (r.uri.path == '/content/packs') {
            expect(r.headers.value('X-Mordeviel-Languages'), '1');
            r.response.write(jsonEncode(manifest));
          } else {
            final file = File(
              '$path/language-en/${pack["version"]}/${r.uri.pathSegments.last}',
            );
            await r.response.addStream(file.openRead());
          }
          await r.response.close();
        });
        PackStore open() => PackStore(
          directory: directory,
          base: Uri.parse('http://127.0.0.1:${server.port}'),
        );
        final store = open();
        await store.refresh();
        const id = GameLanguage.pack;
        var stopped = false;
        store.addListener(() {
          if (!stopped && (store.progress[id] ?? 0) > 0) {
            stopped = true;
            store.cancel(id);
          }
        });
        await expectLater(store.install(id), throwsStateError);
        expect(store.installed(id), isFalse);
        await store.install(id);
        final offline = open();
        await offline.initialize();
        expect(offline.installed(id), isTrue);
        for (int i = 0; i < 24; i++) {
          expect(
            offline.pathFor('assets/language/en/whispers/$i.wav'),
            isNotNull,
          );
        }
        for (final cue in ['level', 'title', 'immortal', 'welcome_intro', 'welcome_gold', 'loyalty', 'blessing']) {
          expect(
            offline.pathFor('assets/language/en/sage/$cue.wav'),
            isNotNull,
          );
        }
        expect(offline.pathFor('assets/language/en/sorcier.mp4'), isNotNull);
        expect(offline.pathFor('assets/language/en/opening.mp4'), isNotNull);
        expect(offline.pathFor('assets/language/en/coin_rain.mp4'), isNotNull);
        expect(
          offline.pathFor('assets/language/en/neural/ghost/mdj_wolves.wav'),
          isNotNull,
        );
      },
      timeout: const Timeout(Duration(minutes: 4)),
    );
}
