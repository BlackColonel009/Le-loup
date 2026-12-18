import 'dart:async' show Timer;
import 'dart:math' show sin, pi;
import 'design/home_village.dart';
import 'audio/village_whispers.dart';
import 'package:flutter/material.dart';
import 'lobby.dart';
import 'content/game_language.dart';
import 'content/language_screen.dart';
import 'audio/classic_audio.dart';
import 'design/game_theme.dart';
import 'design/village_guide.dart';
import 'design/opening_screen.dart';
import 'design/legend_movie.dart';
import 'cards/card_gallery.dart';
import 'services/maintenance.dart';
import 'services/app_update_gate.dart';
import 'voice/voice_tip.dart';
import 'village/horror_ambience.dart';
import 'social/online_hub.dart';
import 'social/admin_bot_launcher.dart';
import 'store/collector_welcome.dart';
import 'store/store_screen.dart';
import 'social/social_service.dart';
import 'events/mere_grand_access.dart';
import 'events/mere_grand_android_launcher.dart';
import 'events/mere_grand_teaser_button.dart';
import 'coins/creator_gift.dart';
import 'services/immersion_preferences.dart';
import 'challenges/challenge_discovery.dart';
import 'challenges/challenges_screen.dart';
import 'design/home_top_bar.dart';
import 'design/app_version_label.dart';
import 'social/friend_messages_overlay.dart';
import 'community/community_screen.dart';

final _appNavigatorKey = GlobalKey<NavigatorState>();

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await GameLanguage.instance.init().catchError((Object _) {});
  await ImmersionPreferences.instance.initialize().catchError((Object _) {});
  await HorrorPreferences.instance.initialize().catchError((Object _) {});
  final ready = ClassicAudio.instance.initialize().catchError((Object _) {
    ClassicAudio.instance.error = 'Le son est indisponible sur cet appareil.';
  });
  runApp(MordevielApp(ready: ready));
}

class MordevielApp extends StatelessWidget {
  const MordevielApp({super.key, this.ready, this.checkMaintenance});
  final Future<Map<String, dynamic>> Function()? checkMaintenance;
  final Future<void>? ready;

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'Mordeviel',
    debugShowCheckedModeBanner: false,
    theme: GameTheme.classic,
    navigatorKey: _appNavigatorKey,
    builder: (context, child) => ListenableBuilder(
      listenable: ImmersionPreferences.instance,
      builder: (context, _) => MediaQuery(
        data: MediaQuery.of(context).copyWith(
          disableAnimations:
              MediaQuery.disableAnimationsOf(context) ||
              ImmersionPreferences.instance.lightEffects,
        ),
        child: FriendMessagesOverlay(
          navigatorKey: _appNavigatorKey,
          child: child!,
        ),
      ),
    ),
    home: ListenableBuilder(listenable:GameLanguage.instance,builder:(_,child)=>
      GameLanguage.instance.choose ? const LanguageScreen(initial:true) : _Entrance(ready: ready, checkMaintenance: checkMaintenance)),
  );
}

class _Entrance extends StatefulWidget {
  const _Entrance({this.ready, this.checkMaintenance});
  final Future<Map<String, dynamic>> Function()? checkMaintenance;
  final Future<void>? ready;
  @override
  State<_Entrance> createState() => _EntranceState();
}

class _EntranceState extends State<_Entrance> {
  bool _opened = false;
  @override
  Widget build(BuildContext context) => AnimatedSwitcher(
    duration: MediaQuery.disableAnimationsOf(context)
        ? Duration.zero
        : const Duration(milliseconds: 400),
    child: _opened
        ? AppUpdateGate(
            child: WelcomeScreen(
              key: const ValueKey('welcome'),
              checkMaintenance: widget.checkMaintenance,
              showCollectorOnLaunch: true,
            ),
          )
        : ListenableBuilder(
            key: const ValueKey('opening'),
            listenable: ClassicAudio.instance,
            builder: (context, _) => OpeningScreen(
              ready: widget.ready,
              volume: ClassicAudio.instance.muted
                  ? 0
                  : ClassicAudio.instance.effectLevel,
              onStart: ClassicAudio.instance.silence,
              onComplete: () {
                if (mounted) setState(() => _opened = true);
              },
            ),
          ),
  );
}

class WelcomeScreen extends StatefulWidget {
  const WelcomeScreen({
    super.key,
    this.checkMaintenance,
    this.homeClock,
    this.showCollectorOnLaunch = false,
  });
  final bool showCollectorOnLaunch;
  final DateTime Function()? homeClock;
  final Future<Map<String, dynamic>> Function()? checkMaintenance;
  @override
  State<WelcomeScreen> createState() => _WelcomeScreenState();
}

class _WelcomeScreenState extends State<WelcomeScreen>
    with WidgetsBindingObserver {
  int _accountRevision = 0;
  String? _eventAccount;
  bool _eventAdmin = false;
  bool _checkingGame = false;
  bool _resumeWelcomeAfterMereGrand = false;
  bool _guiding = false;
  bool _showLegend = false, _playingLegend = false, _started = false;
  bool _guestWatched = false;

  Future<void> _legend({bool replay=false}) async {
    if (_playingLegend || !mounted) return;
    _playingLegend=true;
    try {
      final seen=await LegendHistory.show(context,replay:replay,
        justWatched:_guestWatched && _eventAccount?.startsWith('id.')==true,
        onGuestFinish:()=>_guestWatched=true);
      if (_eventAccount?.startsWith('id.')==true) _guestWatched=false;
      if(mounted)setState(()=>_showLegend=seen);
    } catch(e) {
      debugPrint('Introduction indisponible: $e');
    } finally {
      _playingLegend=false;
    }
  }
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) {
        ClassicAudio.instance.welcome();
        _checkInterruptedMatch();
      }
    });
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed && _resumeWelcomeAfterMereGrand) {
      _resumeWelcomeAfterMereGrand = false;
      ClassicAudio.instance.welcome();
      if (mounted) setState(() => _accountRevision++);
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  Future<void> _checkInterruptedMatch() async {
    bool launched = false;
    bool ownsCheck = false;
    try {
      final match = await MereGrandAccess.resumableMatch().timeout(const Duration(seconds: 4));
      if (match == null || !mounted || _checkingGame || ModalRoute.of(context)?.isCurrent != true) return;
      _checkingGame = ownsCheck = true;
      final accepted = await showDialog<bool>(
        context: context,
        builder: (ctx) => AlertDialog(
          title: const LocalText('La Soirée de Mère-grand'),
          content: const LocalText('Reprendre la partie en cours ?'),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const LocalText('Plus tard')),
            FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const LocalText('Reprendre')),
          ],
        ),
      );
      if (accepted != true || !mounted) return;
      final identity = await MereGrandAccess.prepare();
      if (!mounted || identity.token == null) return;
      ClassicAudio.instance.silence();
      launched = await MereGrandAndroidLauncher.launch(MereGrandLaunchIdentity(
        nickname: identity.nickname, token: identity.token, resumeMatch: match,
      ));
      if (launched) {
        _resumeWelcomeAfterMereGrand = true;
        if (mounted) setState(() => _started = true);
      } else {
        ClassicAudio.instance.welcome();
      }
    } catch (_) {
      // No network or older server. The Unity home can check again.
    } finally {
      if (ownsCheck) {
        MereGrandAccess.clear();
        _checkingGame = false;
      }
      if (mounted && !launched && widget.showCollectorOnLaunch) _collectorAfterHowl();
    }
  }

  Future<void> _collectorAfterHowl() async {
    await ClassicAudio.instance.welcomeHowlFinished;
    await _legend();
    _started=true;
    if (!mounted) return;
    final visited = await _visitVillage(automatic: true);
    if (!mounted) return;
    if (visited) {
      await showCreatorGift(context, welcomeOnly: true);
      return;
    }
    if (mounted) await showCreatorGift(context);
    if (mounted) await showChallengeDiscovery(context);
    if (mounted) await showDailyCollector(context);
  }

  Future<bool> _visitVillage({bool automatic = false}) async {
    if (_guiding || _checkingGame) return true;
    _guiding = true;
    try {
      final result = await openVillageGuide(context, automatic: automatic);
      if (!mounted || result == null) return false;
      switch (result) {
        case GuideDestination.cards:
          await Navigator.of(context).push<void>(
            MaterialPageRoute(builder: (_) => const CardGalleryScreen()),
          );
        case GuideDestination.online:
          await _play(context, online: true);
        case GuideDestination.community:
          await Navigator.of(context).push<void>(
            MaterialPageRoute(builder: (_) => const CommunityScreen()),
          );
          if (mounted) setState(() => _accountRevision++);
        case GuideDestination.home:
          break;
      }
      return true;
    } finally {
      _guiding = false;
    }
  }

  Future<void> _openChallenges() async {
    await Navigator.of(
      context,
    ).push<void>(MaterialPageRoute(builder: (_) => const ChallengesScreen()));
    if (mounted) setState(() => _accountRevision++);
  }

  Future<void> _play(
    BuildContext context, {
    bool online = false,
    String? testNickname,
  }) async {
    if (_checkingGame) return;
    _checkingGame = true;
    final availability =
        await (widget.checkMaintenance?.call() ?? readMaintenance());
    if (!context.mounted) {
      _checkingGame = false;
      return;
    }
    if (availability[online ? 'online_enabled' : 'local_enabled'] == false) {
      await showDialog<void>(
        context: context,
        builder: (context) => AlertDialog(
          title: const LocalText('Petite maintenance'),
          content: Text(
            availability['message'] as String? ?? maintenanceMessage,
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: const LocalText('Compris'),
            ),
          ],
        ),
      );
      _checkingGame = false;
      return;
    }
    ClassicAudio.instance.silence();
    await Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => online
            ? const OnlineHubScreen()
            : LocalLobbyScreen(
                initialNickname: testNickname,
                autoStart: testNickname != null,
              ),
      ),
    );
    if (mounted) {
      ClassicAudio.instance.welcome();
      setState(() => _accountRevision++);
    }
    _checkingGame = false;
  }

  @override
  Widget build(BuildContext context) => VillageWhispers(
    clock: widget.homeClock,
    available: () => !_guiding && !_checkingGame && !_playingLegend &&
        (!_resumeWelcomeAfterMereGrand) && (!widget.showCollectorOnLaunch || _started),
    child: Scaffold(
    appBar: HomeTopBar(
      onReplay: _showLegend ? () => _legend(replay:true) : null,
      onAccountChanged: () {
        if (mounted) setState(() => _accountRevision++);
      },
    ),
    body: TavernBackground(
      clock: widget.homeClock,
      dim: .35,
      animate: true,
      child: SafeArea(
        child: LayoutBuilder(
          builder: (context, size) {
            final wide = size.maxWidth >= 850;
            final short = size.maxHeight < 620;
            final split = wide || (size.maxWidth >= 620 && size.maxWidth > size.maxHeight);
            final identity = Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                SizedBox(
                  height: wide ? 12 : 2,
                ),
                Image.asset(
                  'assets/branding/logo.png',
                  height: split ? (size.maxHeight*.27).clamp(64,220) : (size.maxHeight * .13).clamp(64, 130),
                  fit: BoxFit.contain,
                  semanticLabel: tr('Logo de Mordeviel Legendary'),
                ),
                SizedBox(height: short?2:4),
                LocalText(
                  'Mordeviel',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.displayMedium?.copyWith(
                    color: GameTheme.ivory,
                    fontSize: short ? 23 : 36,
                  ),
                ),
                if (!short || split) ...[
                const LocalText(
                  'LEGENDARY',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    color: GameTheme.gold,
                    fontSize: 16,
                    letterSpacing: 4,
                  ),
                ),
                ],
              ],
            );
            final actions = Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Container(
                  padding: const EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: GameTheme.ink.withValues(alpha: .78),
                    borderRadius: BorderRadius.circular(24),
                    border: Border.all(
                      color: GameTheme.gold.withValues(alpha: .35),
                    ),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      HomeVillage(
                        cards: () => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => const CardGalleryScreen())),
                        online: () => _play(context, online: true),
                        local: () => _play(context),
                      ),
                      const VoiceTip(
                        'Envie de parler au village ? En ligne, touche le casque pour rejoindre le vocal quand le MDJ l’active.',
                      ),
                      AdminBotLauncher(
                        revision: _accountRevision,
                        onIdentity: (account, admin) {
                          if (!mounted || (_eventAccount == account && _eventAdmin == admin)) return;
                          setState(() {
                            _eventAccount = account;
                            _eventAdmin = admin;
                          });
                          if (_started && account.startsWith('id.')) _legend();
                        },
                        onStart: (nickname) =>
                            _play(context, testNickname: nickname),
                      ),
                      const SizedBox(height: 12),
                      MereGrandTeaserButton(
                        key: ValueKey((_eventAccount, _eventAdmin)),
                        account: _eventAccount,
                        admin: _eventAdmin,
                        onPressed: () async {
                          if (_checkingGame) return;
                          _checkingGame = true;
                          late MereGrandLaunchIdentity identity;
                          try {
                            identity = await MereGrandAccess.prepare();
                            if (!context.mounted) {
                              _checkingGame = false;
                              MereGrandAccess.clear();
                              return;
                            }
                            if (identity.token == null) {
                              final choice = await showDialog<String>(
                                context: context,
                                builder: (dialogContext) => AlertDialog(
                                  title: const LocalText('Sauvegarde de ta partie'),
                                  content: const LocalText(
                                    'Sans connexion, cette partie ne sera pas liée à ton compte Mordeviel. Le rattachement du compte au salon est prêt ; l’enregistrement des lunes gagnées dans la bourse Mordeviel reste à raccorder.',
                                  ),
                                  actions: [
                                    TextButton(
                                      onPressed: () => Navigator.pop(dialogContext, 'cancel'),
                                      child: const LocalText('Annuler'),
                                    ),
                                    TextButton(
                                      onPressed: () => Navigator.pop(dialogContext, 'guest'),
                                      child: const LocalText('Continuer sans sauvegarde'),
                                    ),
                                    FilledButton(
                                      onPressed: () => Navigator.pop(dialogContext, 'login'),
                                      child: const LocalText('Se connecter'),
                                    ),
                                  ],
                                ),
                              );
                              if (!context.mounted || choice == null || choice == 'cancel') {
                                _checkingGame = false;
                                MereGrandAccess.clear();
                                return;
                              }
                              if (choice == 'login') {
                                await Navigator.of(context).push(
                                  MaterialPageRoute<void>(builder: (_) => const CommunityScreen()),
                                );
                                if (!context.mounted) {
                                  _checkingGame = false;
                                  MereGrandAccess.clear();
                                  return;
                                }
                                identity = await MereGrandAccess.prepare();
                                if (!context.mounted) {
                                  _checkingGame = false;
                                  MereGrandAccess.clear();
                                  return;
                                }
                                if (identity.token == null) {
                                  _checkingGame = false;
                                  MereGrandAccess.clear();
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    const SnackBar(content: LocalText('Connecte-toi à ton compte Mordeviel avant de lancer la partie.')),
                                  );
                                  return;
                                }
                              }
                            }
                          } catch (_) {
                            _checkingGame = false;
                            if (!context.mounted) return;
                            ScaffoldMessenger.of(context).showSnackBar(
                              const SnackBar(
                                content: LocalText(
                                  'Connecte-toi à ton compte dans Mordeviel pour ouvrir ce jeu.',
                                ),
                              ),
                            );
                            return;
                          }
                          if (!context.mounted) {
                            _checkingGame = false;
                            MereGrandAccess.clear();
                            return;
                          }
                          ClassicAudio.instance.silence();
                          final launched = await MereGrandAndroidLauncher.launch(identity);
                          MereGrandAccess.clear();
                          _checkingGame = false;
                          if (!context.mounted) return;
                          if (launched) {
                            _resumeWelcomeAfterMereGrand = true;
                          } else {
                            ClassicAudio.instance.welcome();
                            ScaffoldMessenger.of(context).showSnackBar(
                              const SnackBar(
                                content: LocalText(
                                  'Le jeu n’est pas encore intégré à Mordeviel. Réessaie après la mise à jour du moteur.',
                                ),
                              ),
                            );
                          }
                        },
                      ),
                      const SizedBox(height: 12),
                      TextButton.icon(
                        onPressed: () => _visitVillage(),
                        icon: const Icon(Icons.auto_stories_outlined),
                        label: const LocalText('Revoir la visite du village'),
                      ),
                      const SizedBox(height: 8),
                      const Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(Icons.wifi, color: GameTheme.gold, size: 16),
                          SizedBox(width: 8),
                          Flexible(
                            child: LocalText(
                              'Même Wi-Fi · 4 à 20 joueurs + MDJ',
                              textAlign: TextAlign.center,
                              style: TextStyle(
                                color: GameTheme.muted,
                                fontSize: 12,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),
                const LocalText(
                  'ÉDITION CLASSIQUE',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    color: GameTheme.gold,
                    fontSize: 11,
                    letterSpacing: 2,
                  ),
                ),
                const SizedBox(height: 8),
                const LocalText('by Logan R.D',style:TextStyle(color:GameTheme.gold)),
                const AppVersionLabel(),
              ],
            );
            return Column(
              children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(24, 12, 24, 4),
                  child: ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 480),
                    child: Row(
                      children: [
                        Expanded(child: ChallengesHomeShortcut(onTap: _openChallenges)),
                        const SizedBox(width: 10),
                        FloatingActionButton(
                          key: const ValueKey('home-store'),
                          heroTag: 'home-store',
                          backgroundColor: GameTheme.gold,
                          foregroundColor: GameTheme.ink,
                          tooltip: GameLanguage.instance.english ? 'Shop' : 'Boutique',
                          onPressed: () async {
                            await Navigator.of(context).push<void>(
                              MaterialPageRoute(builder: (_) => const StoreScreen()),
                            );
                            if (!mounted) return;
                            setState(() => _accountRevision++);
                            await SocialService.instance.refresh(afterCurrent: true);
                          },
                          child: const _HomeStoreIcon(),
                        ),
                      ],
                    ),
                  ),
                ),
                Expanded(
                  child: Center(
                    child: SingleChildScrollView(
                      padding: EdgeInsets.symmetric(horizontal:wide?36:14,vertical:10),
                      child: ConstrainedBox(
                        constraints: BoxConstraints(
                          maxWidth: split ? 1080 : 480,
                        ),
                        child: split
                            ? Row(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Expanded(child: identity),
                                  SizedBox(width: wide?48:16),
                                  Expanded(flex:wide?1:2,child: actions),
                                ],
                              )
                            : Column(
                                children: [
                                  identity,
                                  const SizedBox(height: 6),
                                  actions,
                                ],
                              ),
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
  ));
}

class _HomeStoreIcon extends StatefulWidget {
  const _HomeStoreIcon();

  @override
  State<_HomeStoreIcon> createState() => _HomeStoreIconState();
}

class _HomeStoreIconState extends State<_HomeStoreIcon>
    with SingleTickerProviderStateMixin {
  late final _shake = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 620),
  );
  Timer? _timer;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context) || !TickerMode.of(context)) {
      _timer?.cancel();
      _timer = null;
      _shake.reset();
      return;
    }
    _timer ??= Timer.periodic(const Duration(seconds: 12), (_) {
      if (WidgetsBinding.instance.lifecycleState == AppLifecycleState.resumed &&
          ModalRoute.of(context)?.isCurrent == true) {
        _shake.forward(from: 0);
      }
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    _shake.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Stack(
    alignment: Alignment.center,
    clipBehavior: Clip.none,
    children: [
      AnimatedBuilder(
        animation: _shake,
        child: const Icon(Icons.shopping_bag_rounded, size: 30),
        builder: (_, child) {
          final t = _shake.value;
          return Transform.rotate(
            angle: .23 * sin(6 * pi * t) * sin(pi * t),
            alignment: Alignment.bottomCenter,
            child: child,
          );
        },
      ),
      Positioned(
        top: -18,
        right: -17,
        child: DecoratedBox(
          decoration: BoxDecoration(
            color: const Color(0xffc61730),
            borderRadius: BorderRadius.circular(10),
            border: Border.all(color: const Color(0xffffe4a6)),
          ),
          child: const Padding(
            padding: EdgeInsets.symmetric(horizontal: 5, vertical: 2),
            child: Text(
              'NEW',
              textScaler: TextScaler.noScaling,
              style: TextStyle(
                fontSize: 10,
                height: 1.1,
                fontWeight: FontWeight.w900,
                color: Colors.white,
              ),
            ),
          ),
        ),
      ),
    ],
  );
}
