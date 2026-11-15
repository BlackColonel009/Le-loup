import 'dart:async';
import '../lib/local_host.dart';

Future<void> until(bool Function() condition) async {
  final end = DateTime.now().add(const Duration(seconds: 8));
  while (!condition()) {
    if (DateTime.now().isAfter(end)) throw StateError('Network timeout');
    await Future<void>.delayed(const Duration(milliseconds: 10));
  }
}

void check(bool condition, String label) {
  if (!condition) throw StateError(label);
}

Future<void> run(String edition, String protection) async {
  final host = LocalHost();
  final clients = <LobbyClient>[];
  final subscriptions = <StreamSubscription>[];
  final own = <int, Map<String, dynamic>>{};
  final ids = <int, String>{};
  final errors = <String>[];
  Map game() => host.snapshot['game'] as Map;
  try {
    await host.start(port: 0);
    host.configure(
      {
        for (final role in roleIds)
          role: role == 'villager'
              ? 3
              : ['guardian', 'werewolf'].contains(role)
              ? 1
              : 0,
      },
      campOnly: false,
      pack: edition,
    );
    for (var index = 0; index < 5; index++) {
      final i = index, client = LobbyClient();
      clients.add(client);
      subscriptions.add(
        client.events.listen((event) {
          if (event['type'] == 'room.joined') ids[i] = event['id'] as String;
          if (event['type'] == 'game.private') own[i] = event;
          if (event['type'] == 'error') errors.add('${event['message']}');
        }),
      );
      await client.connect('127.0.0.1:${host.port}', host.code, 'Joueur $i');
      await until(() => ids.containsKey(i));
      client.setReady(true);
    }
    await until(() => host.launchError == null);
    host.startGame();
    await until(() => own.length == 5);
    int actor(String role) =>
        own.keys.firstWhere((i) => own[i]!['role'] == role);
    final guard = actor('guardian'),
        wolf = actor('werewolf'),
        target = actor('villager');
    check(own[guard]!['edition'] == edition, 'Wrong guardian edition');
    host.startNight();
    host.callNight('guardian');
    await until(() => own[guard]?['can_act'] == true);
    clients[guard].gameAction(
      protection,
      game()['phase_revision'] as int,
      targets: [ids[target]!],
    );
    await until(
      () => (host.snapshot['game_host'] as Map)['protected'] == ids[target],
    );
    check(
      !own[wolf]!.containsKey('guardian_protected_id'),
      'Protection leaked to wolves',
    );
    host.advanceNight();
    host.callNight('wolves');
    await until(() => own[wolf]?['phase_revision'] == game()['phase_revision']);
    clients[wolf].gameAction(
      'wolves.chat',
      game()['phase_revision'] as int,
      text: 'Secret de meute',
    );
    await until(() => (own[wolf]?['messages'] as List? ?? []).isNotEmpty);
    final privateId = (own[wolf]!['messages'] as List).first['id'];
    clients[target].gameAction(
      'day.chat',
      game()['phase_revision'] as int,
      text: 'Bonjour au village',
    );
    await until(() => (game()['day_messages'] as List).length == 1);
    check(
      (game()['day_messages'] as List).first['context'] == 'free',
      'Wrong free-chat context',
    );
    check(
      !(game()['day_messages'] as List).any((m) => m['id'] == privateId),
      'Private chat leaked',
    );
    clients[wolf].gameAction(
      'wolves.choose',
      game()['phase_revision'] as int,
      target: ids[target],
    );
    await until(
      () => (own[wolf]?['choices'] as Map?)?[ids[wolf]] == ids[target],
    );
    host.advanceNight();
    host.finishNight();
    check(
      (game()['alive_ids'] as List).contains(ids[target]),
      '$edition / $protection failed',
    );
    check(
      (game()['alive_ids'] as List).contains(ids[guard]) ==
          (protection != 'guardian.sacrifice'),
      'Wrong sacrifice outcome',
    );
    host.advanceNight();
    check((game()['day_messages'] as List).length == 1, 'Chat cleared at dawn');
    host.startVote();
    check((game()['day_messages'] as List).isEmpty, 'Council chat not reset');
    check(game()['chat_context'] == 'council', 'Wrong council context');
    check(errors.isEmpty, errors.join('; '));
    print(
      'OK $edition / $protection: protected target survived, private channels isolated, public chat reset at vote.',
    );
  } finally {
    for (final sub in subscriptions) {
      await sub.cancel();
    }
    for (final client in clients) {
      await client.dispose();
    }
    await host.dispose();
  }
}

Future<void> main() async {
  for (final edition in ['classic', 'intense', 'horror']) {
    await run(edition, 'guardian.protect');
  }
  await run('intense', 'guardian.ward');
  await run('horror', 'guardian.sacrifice');
}
