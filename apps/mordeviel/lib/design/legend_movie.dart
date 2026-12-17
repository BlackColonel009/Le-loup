import 'dart:async';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:video_player/video_player.dart';
import '../audio/classic_audio.dart';
import '../social/social_api.dart';
import '../content/game_language.dart';
import '../content/language_io.dart'
    if (dart.library.html) '../content/language_web.dart';

class LegendHistory {
  static Future<bool> show(
    BuildContext context, {
    bool replay = false,
    bool justWatched = false,
    required VoidCallback onGuestFinish,
  }) async {
    final api = SocialApi.instance;
    final session = await api.session();
    final token = session?.token;
    final prefs = await SharedPreferences.getInstance();
    final key =
        'legend.v1.${session == null ? 'guest' : 'account.${session.nickname}'}';
    var seen = prefs.getBool(key) ?? false;
    Future<void> sync() async {
      if (token == null) return;
      try {
        await api
            .request('/community/intro', method: 'POST', deviceToken: token)
            .timeout(const Duration(seconds: 4));
        await prefs.remove('$key.pending');
      } catch (_) {}
    }

    if (!replay && token != null && !seen && !justWatched) {
      try {
        seen =
            (await api
                .request('/community/intro', deviceToken: token)
                .timeout(const Duration(seconds: 3)))['seen'] ==
            true;
        if (seen) await prefs.setBool(key, true);
      } catch (_) {}
    }
    if (!replay && seen) {
      if (prefs.getBool('$key.pending') == true) unawaited(sync());
      return true;
    }
    if ((await api.session())?.token != token) return false;
    if (!replay && justWatched && token == null) return seen;
    if (!justWatched || replay) {
      if (!context.mounted || ModalRoute.of(context)?.isCurrent != true)
        return seen;
      final audio = ClassicAudio.instance;
      audio.silence();
      try {
        final done = await Navigator.of(context).push<bool>(
          MaterialPageRoute(
            fullscreenDialog: true,
            builder: (_) => const LegendMovie(),
          ),
        );
        if (done != true) return seen;
        if (token == null) onGuestFinish();
      } finally {
        if (context.mounted) audio.welcome();
      }
    }
    await prefs.setBool(key, true);
    if (token != null) {
      await prefs.setBool('$key.pending', true);
      unawaited(sync());
    }
    return true;
  }
}

class LegendMovie extends StatefulWidget {
  const LegendMovie({super.key});
  @override
  State<LegendMovie> createState() => _LegendMovieState();
}

class _LegendMovieState extends State<LegendMovie> {
  final player = GameLanguage.instance.english
      ? localIntro(GameLanguage.instance.path('sorcier.mp4')!)
      : VideoPlayerController.asset('assets/branding/opening/sorcier.mp4');
  bool closing = false, ready = false, failed = false;
  bool muted =
      ClassicAudio.instance.muted || ClassicAudio.instance.voiceLevel == 0;
  bool captions = false;
  static const lines = [
    (
      0,
      10,
      'Mordeviel… Un village paisible, niché au cœur d’une forêt oubliée. Mais à la nuit tombée, le cauchemar s’éveille.',
    ),
    (
      11,
      19,
      'Les loups se cachent parmi les villageois et chassent chaque nuit. Certains possèdent des dons pour leur résister.',
    ),
    (
      21,
      31,
      'Au lever du jour, le village pleure ses morts. Débattez, méfiez-vous… puis votez. Mais prenez garde : un innocent peut brûler.',
    ),
    (33, 39, 'Serez-vous le chasseur… ou la proie ? Que la traque commence.'),
  ];
  @override
  void initState() {
    super.initState();
    captions = muted;
    start();
  }

  Future<void> start() async {
    try {
      await player.initialize().timeout(const Duration(seconds: 8));
      if (!mounted || closing) return;
      await player.setVolume(muted ? 0 : ClassicAudio.instance.voiceLevel);
      if (!mounted || closing) return;
      player.addListener(check);
      setState(() => ready = true);
      await player.play();
    } catch (_) {
      if (mounted) setState(() => failed = true);
    }
  }

  void check() {
    if (!mounted || closing) return;
    if (player.value.hasError) {
      setState(() => failed = true);
      return;
    }
    if (player.value.isCompleted) finish();
  }

  void finish() {
    if (closing || ModalRoute.of(context)?.isCurrent != true) return;
    closing = true;
    unawaited(player.pause());
    Navigator.pop(context, true);
  }

  @override
  void dispose() {
    player.removeListener(check);
    player.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    backgroundColor: Colors.black,
    body: Stack(
      fit: StackFit.expand,
      children: [
        if (failed)
          Center(
            child: TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const LocalText('Vidéo indisponible · Continuer'),
            ),
          )
        else if (!ready)
          const Center(child: CircularProgressIndicator())
        else
          Center(
            child: AspectRatio(
              aspectRatio: player.value.aspectRatio,
              child: ValueListenableBuilder(
                valueListenable: player,
                child: VideoPlayer(player),
                builder: (context, v, video) {
                  final s = v.position.inSeconds;
                  return Stack(
                    fit: StackFit.expand,
                    children: [
                      video!,
                      if (captions)
                        for (final line in lines)
                          if (s >= line.$1 && s < line.$2)
                            Align(
                              alignment: const Alignment(0, .12),
                              child: Container(
                                color: Colors.black87,
                                padding: const EdgeInsets.all(10),
                                child: Text(
                                  tr(line.$3),
                                  textAlign: TextAlign.center,
                                  style: const TextStyle(
                                    color: Colors.white,
                                    fontSize: 15,
                                  ),
                                ),
                              ),
                            ),
                      if (s >= 37)
                        Align(
                          alignment: const Alignment(0, .49),
                          child: FractionallySizedBox(
                            widthFactor: .85,
                            heightFactor: .115,
                            child: Semantics(
                              button: true,
                              label: tr('Entrer dans le village'),
                              child: GestureDetector(
                                behavior: HitTestBehavior.opaque,
                                onTap: finish,
                              ),
                            ),
                          ),
                        ),
                    ],
                  );
                },
              ),
            ),
          ),
        if (ready && !failed)
          SafeArea(
            child: Align(
              alignment: Alignment.topCenter,
              child: Row(
                children: [
                  IconButton(
                    tooltip: tr('Son'),
                    onPressed: () {
                      setState(() => muted = !muted);
                      player.setVolume(muted ? 0 : 1);
                    },
                    icon: Icon(
                      muted ? Icons.volume_off : Icons.volume_up,
                      color: Colors.white,
                    ),
                  ),
                  IconButton(
                    tooltip: tr('Sous-titres'),
                    onPressed: () => setState(() => captions = !captions),
                    icon: Icon(
                      Icons.closed_caption,
                      color: captions ? Colors.amber : Colors.white,
                    ),
                  ),
                  const Spacer(),
                  TextButton(
                    onPressed: finish,
                    child: const LocalText(
                      'Passer',
                      style: TextStyle(color: Colors.white),
                    ),
                  ),
                ],
              ),
            ),
          ),
      ],
    ),
  );
}
