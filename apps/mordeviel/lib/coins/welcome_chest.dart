import 'blessing.dart';
import '../content/content_image.dart';
import 'package:flutter/material.dart';
import '../audio/classic_audio.dart';
import '../challenges/reward_claim_dialog.dart';
import '../content/game_language.dart';
import '../design/village_guide.dart';
import '../social/social_api.dart';
import '../social/social_service.dart';
import 'coin_widgets.dart';

String _line(String fr, String en) => GameLanguage.instance.english ? en : fr;
String get welcomeBronze =>
    _line('2 500 Lunes de bronze', '2,500 Bronze Moons');
String get welcomeStickers =>
    _line('3 stickers aléatoires', '3 random stickers');

class WelcomeStickers extends StatelessWidget {
  const WelcomeStickers(this.ids, {super.key});
  final List ids;
  @override
  Widget build(BuildContext context) => Wrap(
    alignment: WrapAlignment.center,
    spacing: 6,
    children: [
      for (final id in ids)
        SizedBox.square(
          dimension: 60,
          child: ContentImage(
            'assets/stickers/rewards/$id.png',
            autoDownload: true,
            cacheWidth: 180,
          ),
        ),
    ],
  );
}

String get welcomeChestName => _line('Coffre de bienvenue', 'Welcome chest');
String get welcomeChestAmount =>
    _line('1 800 Lunes d’or', '1,800 Golden Moons');

Future<void> showWelcomeChest(BuildContext context, Map gift) =>
    showDialog<void>(
      context: context,
      barrierDismissible: false,
      barrierColor: const Color(0xec080710),
      builder: (_) => WelcomeChest(gift: gift),
    );

class WelcomeChest extends StatefulWidget {
  const WelcomeChest({super.key, required this.gift});
  final Map gift;
  @override
  State<WelcomeChest> createState() => _WelcomeChestState();
}

class _WelcomeChestState extends State<WelcomeChest>
    with SingleTickerProviderStateMixin {
  late final AnimationController _anim = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 2100),
  );
  bool _busy = false, _opened = false, _error = false, _already = false;
  List _stickers = const [];
  bool get _blessed => widget.gift['months'] == 2;
  bool get _only => widget.gift['access_only'] == true;
  bool get _loyal => widget.gift['loyalty'] == true;
  Map? _receipt;
  int _lineId = 0;
  void _say(bool opened) {
    final ticket = ++_lineId;
    ClassicAudio.instance.stopOwnedStory(this);
    ClassicAudio.instance.welcomeChest(
      this,
      opened,
      () =>
          mounted &&
          ticket == _lineId &&
          ModalRoute.of(context)?.isCurrent == true,
      loyalty: _loyal, blessed: _blessed, accessOnly: _only,
    );
  }

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _say(false);
    });
  }

  @override
  void dispose() {
    _lineId++;
    ClassicAudio.instance.stopOwnedStory(this);
    _anim.dispose();
    super.dispose();
  }

  Future<void> _open() async {
    if (_busy || _opened) return;
    setState(() {
      _busy = true;
      _error = false;
    });
    try {
      final result = await SocialApi.instance
          .request('/coins/gifts/welcome/claim', method: 'POST')
          .timeout(const Duration(seconds: 15));
      if (result['user_id'] != widget.gift['user_id'] ||
          result['amount_credited'] is! int)
        throw StateError('Invalid gift receipt');
      SocialService.instance.updateCoinBalance(
        result['balance'] as int,
        forUser: result['user_id'] as int,
      );
      if (!mounted) return;
      setState(() {
        _stickers = (result['stickers'] as List?) ?? const [];
        _opened = true;
        _receipt = result['blessing'] as Map?;
        _already = result['amount_credited'] == 0 && result['blessing_granted'] != true;
      });
      if (_already) {
        _lineId++;
        ClassicAudio.instance.stopOwnedStory(this);
      } else {
        _say(true);
      }
      if (MediaQuery.disableAnimationsOf(context) || _already) {
        _anim.value = 1;
      } else {
        _anim.forward();
      }
    } catch (_) {
      if (mounted) setState(() => _error = true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final nickname = widget.gift['nickname'] ?? '';
    final reduced = MediaQuery.disableAnimationsOf(context);
    final words = _already
        ? _line(
            'Ce cadeau est déjà dans ta bourse.',
            'This gift is already in your wallet.',
          )
        : _opened && _blessed
        ? _line('Le Créateur te bénit. Pendant deux mois, les éditions Intense et Horreur sont à toi, avec toutes leurs cartes.', 'The Creator blesses you. For two months, enjoy the Intense and Horror editions, with every card.')
        : !_opened && _loyal
        ? _line('Merci pour ta fidélité au village. Le Créateur a laissé ce coffre à ton intention. Ouvre-le.', 'Thank you for standing by our village. The Creator left this chest for you. Open it.')
        : _opened
        ? _line(
            'Mille huit cents lunes d’or, deux mille cinq cents lunes de bronze et trois stickers surprise. Fais-en bon usage !',
            'Eighteen hundred golden moons, twenty-five hundred bronze moons, and three mystery stickers. Spend them wisely.',
          )
        : _line(
            'Bienvenue à Mordeviel. Je suis le Sage du village. Ce coffre est à toi… Ouvre-le.',
            'Welcome to Mordeviel. I am the village elder. This chest is yours. Go on, open it.',
          );
    return PopScope(
      canPop: !_busy,
      child: Dialog(
        backgroundColor: Colors.transparent,
        insetPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 410),
          child: Container(
            decoration: BoxDecoration(
              border: Border.all(color: const Color(0xff967246)),
              borderRadius: BorderRadius.circular(26),
              gradient: const RadialGradient(
                radius: .85,
                colors: [Color(0xff402c25), Color(0xff16131e)],
              ),
            ),
            child: SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(18, 20, 18, 12),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    _loyal ? blessingTitle : welcomeChestName,
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      fontFamily: 'Cormorant',
                      fontSize: 30,
                      fontWeight: FontWeight.bold,
                      color: coinGold,
                    ),
                  ),
                  Text(
                    '$nickname',
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(color: Colors.white70),
                  ),
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      SizedBox(
                        width: 84,
                        height: 116,
                        child: ClipRect(
                          child: OverflowBox(
                            alignment: _opened
                                ? Alignment.bottomRight
                                : Alignment.topRight,
                            minWidth: 168,
                            maxWidth: 168,
                            minHeight: 232,
                            maxHeight: 232,
                            child: Image.asset(
                              currentGuide.sheet,
                              fit: BoxFit.fill,
                              excludeFromSemantics: true,
                            ),
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          words,
                          style: const TextStyle(
                            color: Colors.white,
                            height: 1.32,
                            fontSize: 15,
                            fontStyle: FontStyle.italic,
                          ),
                        ),
                      ),
                    ],
                  ),
                  GestureDetector(
                    onTap: _opened || _busy ? null : _open,
                    excludeFromSemantics: true,
                    child: SizedBox(
                      height: _blessed ? 126 : MediaQuery.sizeOf(context).height < 720
                          ? 142
                          : 180,
                      width: double.infinity,
                      child: AnimatedBuilder(
                        animation: _anim,
                        builder: (_, child) {
                          final v = Curves.easeOut.transform(
                            ((_anim.value - .46) / .54).clamp(0.0, 1.0),
                          );
                          return Stack(
                            alignment: Alignment.center,
                            children: [
                              Positioned.fill(
                                child: RewardChestIllustration(
                                  tier: RewardChestTier.premium,
                                  opening: _anim.value,
                                  motion: _anim.value,
                                  reduced: reduced,
                                ),
                              ),
                              if (v > 0 && !_only)
                                Transform.translate(
                                  offset: Offset(0, -61 * v),
                                  child: Opacity(
                                    opacity: v,
                                    child: const CoinToken(size: 60),
                                  ),
                                ),
                            ],
                          );
                        },
                      ),
                    ),
                  ),
                  if (_opened && !_only) WelcomeStickers(_stickers),
                  if (!_already && !_only)
                    Text(
                      _opened ? '+$welcomeChestAmount' : welcomeChestAmount,
                      style: const TextStyle(
                        fontSize: 21,
                        fontWeight: FontWeight.bold,
                        color: coinGold,
                      ),
                    ),
                  if (!_already && !_only)
                    Text(
                      _opened ? '+$welcomeBronze' : welcomeBronze,
                      textAlign: TextAlign.center,
                      style: const TextStyle(
                        color: Color(0xffffb17b),
                        fontWeight: FontWeight.w700,
                        fontSize: 16,
                      ),
                    ),
                  if (!_opened && !_only)
                    Text(
                      welcomeStickers,
                      style: const TextStyle(color: Colors.white70),
                    ),
                  if (_blessed) BlessingPanel(receipt: _receipt, title: !_loyal),
                  if (_error)
                    Text(
                      _line(
                        'Connexion interrompue. Réessaie ou consulte ta bourse.',
                        'Connection interrupted. Try again or check your wallet.',
                      ),
                      textAlign: TextAlign.center,
                      style: const TextStyle(color: Colors.orangeAccent),
                    ),
                  const SizedBox(height: 14),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(
                      style: FilledButton.styleFrom(
                        backgroundColor: coinGold,
                        foregroundColor: Colors.black,
                      ),
                      onPressed: _busy
                          ? null
                          : _opened
                          ? () => Navigator.pop(context)
                          : _open,
                      child: _busy
                          ? const SizedBox.square(
                              dimension: 20,
                              child: CircularProgressIndicator(),
                            )
                          : Text(
                              _opened
                                  ? _line('Continuer', 'Continue')
                                  : _line('Ouvrir mon coffre', 'Open my chest'),
                            ),
                    ),
                  ),
                  if (!_opened)
                    TextButton(
                      onPressed: _busy ? null : () => Navigator.pop(context),
                      child: Text(
                        _line(
                          'Plus tard · dans ma bourse',
                          'Later · in my wallet',
                        ),
                        style: const TextStyle(color: Colors.white70),
                      ),
                    ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
