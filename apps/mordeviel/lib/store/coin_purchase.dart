import 'package:mordeviel/content/game_language.dart';
import 'package:flutter/material.dart';
import '../coins/coin_widgets.dart';
import 'card_offer.dart';
import '../social/social_api.dart';
import '../social/social_service.dart';

Future<bool> buyWithCoins(
  BuildContext context,
  Map product, {
  required String day,
  required int balance,
  String source = 'shop',
}) async {
  final price = product['coin_price'] as int;
  if (balance < price) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          trf("Il te manque {0} Lunes d’or. Joue des parties pour en gagner !", [price - balance]),
        ),
      ),
    );
    return false;
  }
  final confirmed = await showDialog<bool>(
    context: context,
    builder: (context) => AlertDialog(
      title: const LocalText('Ajouter à ma collection'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const CoinToken(size: 60),
          const SizedBox(height: 16),
          Text(offerTitle(product), textAlign: TextAlign.center),
          const SizedBox(height: 12),
          Text(
            trf("{0} Lunes d’or", [price]),
            style: const TextStyle(
              color: coinGold,
              fontWeight: FontWeight.bold,
              fontSize: 22,
            ),
          ),
          const SizedBox(height: 12),
          Text(
            GameLanguage.instance.english
                ? '$permanentPurchase.\nYou will have ${balance - price} Gold Moons left.'
                : '$permanentPurchase.\nIl te restera ${balance - price} Lunes d’or.',
            textAlign: TextAlign.center,
          ),
          if ((product['bonus'] as List? ?? []).isNotEmpty)
            const Padding(
              padding: EdgeInsets.only(top: 12),
              child: LocalText('Les bonus de cette offre sont inclus.'),
            ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context, false),
          child: const LocalText('Annuler'),
        ),
        FilledButton(
          onPressed: () => Navigator.pop(context, true),
          child: const LocalText('Confirmer l’achat'),
        ),
      ],
    ),
  );
  if (confirmed != true || !context.mounted) return false;
  try {
    final result = await SocialApi.instance.request(
      '/shop/purchase',
      method: 'POST',
      body: {
        'product_id': product['id'],
        'day': day,
        'expected_price': price,
        'source': source,
      },
    );
    SocialService.instance.updateCoinBalance(
      result['balance'] as int,
      forUser: result['user_id'] as int,
    );
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            result['already_owned'] == true
                ? tr('Tu possèdes déjà cet article. Aucune lune débitée.')
                : tr('Ajouté à ta collection !'),
          ),
        ),
      );
    }
    return true;
  } catch (error) {
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            error is SocialError
                ? error.message
                : tr('Achat interrompu. Actualise la boutique avant de réessayer.'),
          ),
        ),
      );
    }
    return false;
  }
}
