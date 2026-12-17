import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:mordeviel/content/pack_store_native.dart';
import 'package:mordeviel/content/game_language.dart';
import 'package:mordeviel/content/downloads_screen.dart';

class DelayedStore extends PackStore {
  final started = <String>[];
  final wait = Completer<void>();
  @override
  Future<void> refresh() async {
    for (final id in ['horror-cards', 'voice-ghost', 'language-en']) {
      packs.add({'id': id, 'title': id, 'size': 100});
    }
  }

  @override
  bool installed(String id) => started.contains(id) && wait.isCompleted;
  @override
  Future<void> install(String id) async {
    started.add(id);
    await wait.future;
  }
}

void main() {
  test('Language prompt only on first install', () async {
    SharedPreferences.setMockInitialValues({});
    final lang = GameLanguage.instance;
    await lang.init();
    expect(lang.choose, isTrue);
    await lang.select(false);
    await lang.init();
    expect(lang.choose, isFalse);
    SharedPreferences.setMockInitialValues({'village_guide_seen_v1': true});
    await lang.init();
    expect(lang.choose, isFalse);
  });
  testWidgets('Double tap download all before first progress notification', (
    tester,
  ) async {
    final store = DelayedStore();
    await tester.pumpWidget(MaterialApp(home: DownloadsScreen(store: store)));
    await tester.pumpAndSettle();
    final all = find.text('Télécharger tout');
    await tester.tap(all);
    await tester.tap(all);
    await tester.pump();
    expect(store.started, ['horror-cards']);
    store.wait.complete();
    await tester.pumpAndSettle();
    expect(store.started, ['horror-cards', 'voice-ghost', 'language-en']);
    expect(tester.takeException(), isNull);
  });
}
