# Rectos bilingues de Mordeviel

![Trois éditions rendues dans Flutter](apercu.png)

Le prototype de la Voyante est conservé ici. Le rendu de production est dans `apps/mordeviel/lib/cards/card_gallery.dart`. Pour les trois éditions, `RoleCardFront` compose le portrait du pack et le bas d'une carte vierge `assets/cards/blank_<édition>.png`. Les Voyantes utilisent le visuel vierge complet. Les autres images sources conservent leurs anciennes inscriptions hors de la zone affichée. Ne pas les afficher directement dans une offre.

Les noms, camps et variantes proviennent du catalogue et de la langue active. Les résumés courts sont dans `card_captions.dart`. Conserver les règles complètes au verso. Pour un nouveau rôle, prévoir les six textes courts, les visuels et son icône des esprits. Vérifier le cadrage, notamment les hauteurs de coupe pour le Métamorphe et Sulfuron.

Le test `bilingual_cards_test.dart` attend CARDS_PREVIEW (dossier de test avec content-packs/installed.json et les deux packs de cartes installés) et EN_PACK_TEST (catalogue anglais local). Les six planches de 21 cartes ont été rendues sur D:/Mordeviel_Unity/Mordeviel/English/card-review. Les 27 tests ciblés ont réussi. Essai physique Android et distribution à faire.
