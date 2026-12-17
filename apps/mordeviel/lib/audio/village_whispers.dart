import 'dart:async';
import 'dart:math';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../content/game_language.dart';
import 'classic_audio.dart';

/// Keep the last 14 lines out of the draw, including across app restarts.
/// 16 shared lines and four time-specific ones are available at any hour.
int chooseWhisper(int hour, List<int> history, Random random) {
  final offset = hour >= 6 && hour < 18 ? 16 : 20;
  final pool = [
    ...List.generate(16, (i) => i),
    for (int i = 0; i < 4; i++) offset + i,
  ];
  final recent = history.reversed.take(14).toSet();
  final fresh = pool
      .where(
        (id) =>
            !recent.contains(id) &&
            (history.isEmpty || id % 4 != history.last % 4),
      )
      .toList();
  return fresh[random.nextInt(fresh.length)];
}

class VillageWhispers extends StatefulWidget {
  const VillageWhispers({
    super.key,
    required this.child,
    required this.available,
    this.clock,
    this.audio,
    this.random,
  });
  final Widget child;
  final bool Function() available;
  final DateTime Function()? clock;
  final ClassicAudio? audio;
  final Random? random;
  @override
  State<VillageWhispers> createState() => _VillageWhispersState();
}

class _VillageWhispersState extends State<VillageWhispers>
    with WidgetsBindingObserver {
  static const _historyKey = 'village.whispers.history';
  static const _untilKey = 'village.whispers.next';
  late final _audio = widget.audio ?? ClassicAudio.instance;
  late final _random = widget.random ?? Random();
  Timer? _timer;
  bool _front = false, _resumed = true;
  int _generation = 0, _count = 0;
  final _pointers = <int>{};
  DateTime get _now => widget.clock?.call() ?? DateTime.now();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    GameLanguage.instance.addListener(_reset);
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final front = ModalRoute.isCurrentOf(context) ?? true;
    if (front != _front) {
      _front = front;
      _pointers.clear();
      _reset();
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    _resumed = state == AppLifecycleState.resumed;
    _pointers.clear();
    _reset();
  }

  void _reset() {
    _generation++;
    _timer?.cancel();
    _audio.stopOwnedStory(this);
    _arm();
  }

  void _arm([Duration? delay]) {
    if (!_front || !_resumed || _pointers.isNotEmpty || _count >= 3) return;
    final token = _generation;
    _timer = Timer(
      delay ?? Duration(seconds: 45 + _random.nextInt(46)),
      () => _fire(token),
    );
  }

  bool _current(int token) =>
      mounted &&
      token == _generation &&
      _front &&
      _resumed &&
      widget.available();
  Future<void> _fire(int token) async {
    if (!_current(token) || !_audio.canWhisper) {
      if (mounted && token == _generation) _arm();
      return;
    }
    final prefs = await SharedPreferences.getInstance();
    if (!mounted || token != _generation) return;
    final now = _now;
    final wait = (prefs.getInt(_untilKey) ?? 0) - now.millisecondsSinceEpoch;
    if (wait > 0 && wait <= 300000) {
      _arm(Duration(milliseconds: wait));
      return;
    }
    final history = (prefs.getStringList(_historyKey) ?? [])
        .map(int.tryParse)
        .whereType<int>()
        .where((id) => id >= 0 && id < 24)
        .toList();
    final id = chooseWhisper(now.hour, history, _random);
    if (!_audio.whisper(this, id, () => _current(token))) {
      _arm();
      return;
    }
    _count++;
    final pause = Duration(seconds: 180 + _random.nextInt(121));
    _arm(pause);
    history.add(id);
    await Future.wait([
      prefs.setStringList(
        _historyKey,
        history
            .skip(max(0, history.length - 14))
            .map((e) => e.toString())
            .toList(),
      ),
      prefs.setInt(_untilKey, now.add(pause).millisecondsSinceEpoch),
    ]);
  }

  @override
  void dispose() {
    _generation++;
    _timer?.cancel();
    _audio.stopOwnedStory(this);
    GameLanguage.instance.removeListener(_reset);
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Listener(
    behavior: HitTestBehavior.translucent,
    onPointerDown: (e) {
      _pointers.add(e.pointer);
      _reset();
    },
    onPointerUp: (e) {
      _pointers.remove(e.pointer);
      _reset();
    },
    onPointerCancel: (e) {
      _pointers.remove(e.pointer);
      _reset();
    },
    onPointerSignal: (_) => _reset(),
    child: widget.child,
  );
}
