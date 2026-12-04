"""Publish the read-only Unity geometry inventory; no model edits."""
import csv
import json
import math
import re
import shutil
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path('D:/Mordeviel_Unity/SoireeDeMereGrand/Logs/DimensionsObjets')
OUT = ROOT / 'output/previews/dimensions-objets-20261202'
REPORT = ROOT / 'docs/soiree-de-mere-grand-inventaire-hauteurs-20261202.md'
OUT.mkdir(parents=True, exist_ok=True)
data = json.loads((SOURCE / 'inventaire.json').read_text(encoding='utf-8-sig'))

def f(value):
    return f'{value:.3f}'.replace('.', ',') if math.isfinite(value) else 'non mesurable'

def source_name(row):
    name = row['path'].split('/')[-1]
    name = re.sub(r'^Mobilier -\s*', '', name).strip()
    if name == row['name']:
        return name
    if name.lower().startswith(('tripo', 'mesh', 'object', 'cube')):
        return f"{row['name']} [{name}]"
    return f"{name} (interaction : {row['name']})"

def family(name):
    name = re.sub(r'E01_CH\d+_(?:Pelerine|Rubine)_', 'Chambre/SDB · ', name)
    name = re.sub(r'\.\d+(?=$|\s|\||\])', '', name)
    name = re.sub(r'\|Dupli\|\d+', '', name)
    name = re.sub(r'\s*\(Clone\)', '', name)
    return name.strip()

def esc(text):
    return str(text).replace('|', '\\|').replace('\n', ' ')

# Keep the exact hierarchy/interaction labels in the raw export, and supply a
# second readable catalogue whose first name comes from the actual source node.
for name in ('objets-en-scene.csv', 'maillages-detail.csv', 'ressources-nominales.csv', 'resultat.txt'):
    shutil.copy2(SOURCE / name, OUT / name)
with (OUT / 'toutes-les-hauteurs.csv').open('w', encoding='utf-8-sig', newline='') as stream:
    writer = csv.writer(stream, delimiter=';')
    writer.writerow(['lieu', 'objet_source', 'nom_interaction', 'hauteur_m', 'largeur_m', 'profondeur_m', 'etat_source', 'maillages', 'chemin_unity', 'asset_source'])
    for row in data['instances']:
        writer.writerow([row['location'], source_name(row), row['name'], f(row['height']), f(row['width']), f(row['depth']), row['status'], row['meshes'], row['path'], row['source']])

lines = [
    '# Hauteurs du jeu : références et inventaire — 2 décembre 2026', '',
    '## Les hauteurs de gameplay convenues restent la référence', '',
    '| Personnage | Hauteur de référence |', '|---|---:|',
    '| Rubine | **1,03 m** |', '| Pèlerine | **1,04 m** |',
    '| Louveteau / loup classique | **1,10 m** |', '| Loup Alpha | **1,60 m** |',
    '| Loup maléfique | **3,00 m** |', '',
    'Sources : `REPRISE_REZ_HUD_20261123.md`, section « Tailles de gameplay à conserver », '
    'et `docs/soiree-de-mere-grand-plan-personnages.md`. Pèlerine 1,22 m et Maléfique 2,10 m '
    'sont des valeurs historiques remplacées. Les mesures de pose annoncées précédemment '
    '(0,98 / 0,90 / 1,25 / 1,42 m) ne sont **pas de nouvelles tailles validées** et ne remplacent pas ce tableau. '
    'Leur différence avec les cibles doit être contrôlée en pose de référence ; la hauteur de la capsule ne suffit pas à valider le modèle visible.', '',
    '## Dimensions de décor effectivement documentées', '',
    '| Objet | Référence consignée |', '|---|---|',
    '| Arbres féeriques courants | 7,5 à 10,5 m selon la variante |',
    '| Haies des labyrinthes | 2,05 m |', '| Banc du jardin, hauteur totale | 1,04 m |',
    '| Balançoire | Facteur de scène 4,00 ; ce nombre n’est pas une hauteur en mètres |',
    '| Toboggan | Facteur de scène 4,10 ; ce nombre n’est pas une hauteur en mètres |',
    '| Maison, troncs, lanternes, ponts et majorité des meubles | Pas de hauteur finale générale fixée dans ces documents ; relever chaque modèle placé |', '',
    'Sources : `idée_codex.md`, section « Échelle des éléments de la carte — décisions à préserver », '
    'et le plan des personnages. Les dimensions des objets spécifiques restent celles de leurs placements sauvegardés.', '',
    '## Périmètre du relevé', '',
    f"**{len(data['instances'])} objets/assemblages ou variantes**, **{len(data['meshes'])} maillages** et **{len(data['resources'])} modèles de catalogue** inventoriés.", '',
    'Lecture géométrique sans rendu de la carte source complète `Clairiere_Ile_Essai.unity`, '
    'du prefab `MaisonQuatreNiveaux` avec ses quatre niveaux et de `FacadeOuvrable`. '
    'Les hauteurs ci-dessous sont les extensions verticales mondiales des géométries sauvegardées, '
    'après transformation. Elles ne sont ni les positions Y, ni les facteurs Scale, ni des propositions de redimensionnement. '
    'Les variantes masquées sont conservées et identifiées dans les CSV ; elles ne sont pas toutes visibles simultanément dans le jeu. '
    'La maison originale de la carte est remplacée à l’exécution par la façade ouvrable : les deux sources sont explicitement présentes dans le relevé.', '',
    'Un assemblage peut contenir plusieurs maillages ; son extension totale ne donne pas la hauteur de son assise ou de son plateau. '
    'Pour une rivière ou un sol incliné, la hauteur de l’enveloppe n’est pas la profondeur de l’eau ni l’épaisseur du plancher. '
    'Les déplacements de shaders, les effets de particules, les formes gelées adaptées au personnage et les autres objets créés/redimensionnés par code demandent une mesure de leur état en jeu.', '',
    'La liste utilise le nom réel du nœud source et garde séparément le nom d’interaction. '
    'Deux bibliothèques du rez sont par exemple étiquetées « Table » par leur interaction ; elles sont listées comme bibliothèques, pas comme des tables de 2,52 m.', '',
    '### Fichiers complets', '',
    '- [Toutes les hauteurs, une ligne par objet/variante](../output/previews/dimensions-objets-20261202/toutes-les-hauteurs.csv).',
    '- [Détail de chacun des maillages](../output/previews/dimensions-objets-20261202/maillages-detail.csv).',
    '- [Catalogue de réserve : dimensions nominales, distinctes des tailles effectives en jeu](../output/previews/dimensions-objets-20261202/ressources-nominales.csv).', '',
    '## Inventaire des objets placés, par lieu et famille', '',
    'Les répétitions sont regroupées uniquement pour la lecture. Une plage indique que les instances '
    'ou les variantes ont des dimensions différentes ; le CSV conserve chacune des lignes et son chemin Unity exact.', ''
]
for location in ('Carte', 'Rez', 'Sous-sol', 'Etage', 'Grenier', 'Personnage et accessoires'):
    selected = [r for r in data['instances'] if r['location'] == location]
    if not selected:
        continue
    grouped = defaultdict(list)
    for row in selected:
        grouped[family(source_name(row))].append(row)
    lines.extend([f'### {location} — {len(selected)} lignes détaillées', '', '| Objet / famille | Instances ou variantes | Hauteur mesurée (m) |', '|---|---:|---:|'])
    for name, entries in sorted(grouped.items(), key=lambda item: item[0].casefold()):
        heights = [r['height'] for r in entries if math.isfinite(r['height'])]
        extent = f(min(heights)) if max(heights) - min(heights) < .0005 else f'{f(min(heights))} à {f(max(heights))}'
        lines.append(f'| {esc(name)} | {len(entries)} | {extent} |')
    lines.append('')
lines.extend(['## Ressources hors scène : mesures nominales seulement', '',
              'Ces sources peuvent être normalisées, assemblées ou adaptées par le code. Leur taille de catalogue ne remplace pas celle d’une instance en jeu. Une ressource à variantes peut englober plusieurs états dans sa mesure.', '',
              '| Modèle de catalogue | Hauteur nominale (m) | État |', '|---|---:|---|'])
for row in data['resources']:
    lines.append(f"| {esc(row['name'])} | {f(row['height']) if row['meshes'] else 'variable / sans maillage fixe'} | {esc(row['status'])} |")
lines.extend(['', '## Traçabilité et limites', '',
              'Outil ajouté : `Assets/Editor/MereGrandObjectDimensionsReview.cs`, méthode `ReadPlacedSources`. '
              'Résultat : `INVENTAIRE_DIMENSIONS_OK`. Les fichiers du contrôle sont sous '
              '`D:/Mordeviel_Unity/SoireeDeMereGrand/Logs/DimensionsObjets/`. '
              'Le premier essai en visite complète n’a pas produit d’inventaire exploitable ; il n’est pas présenté comme un contrôle réussi. '
              'Le présent relevé est celui des sources placées, sans rendu, et du catalogue.', '',
              'Aucun modèle, texture, animation, placement, collision ou fichier Blender modifié. '
              'Aucun nouveau build. Ce relevé n’est pas une validation des passages, des contacts, de la conformité des personnages en pose de référence ou d’Android.', ''])
REPORT.write_text('\n'.join(lines), encoding='utf-8')
print(json.dumps({'report': str(REPORT), 'objects': len(data['instances']), 'meshes': len(data['meshes']), 'catalogue': len(data['resources']), 'report_lines': len(lines)}, ensure_ascii=False))
