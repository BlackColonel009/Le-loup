import 'dart:io';
import 'package:video_player/video_player.dart';

Future<String> readLanguage(String path) => File(path).readAsString();
VideoPlayerController localIntro(String path, {bool mixWithOthers = false}) =>
    VideoPlayerController.file(
      File(path),
      videoPlayerOptions: VideoPlayerOptions(mixWithOthers: mixWithOthers),
    );
