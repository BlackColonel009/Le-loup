"""Original, partial storybook type prototype. No imported font outlines.

Run with Blender's Python and workspace-local fontTools, Pillow, skia-pathops.
The letter recipes below are the editable vector sources (font units, Y up).
"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.tools/typography'))
import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
from PIL import Image, ImageDraw, ImageFont

OUT = ROOT / 'docs/design/soiree-de-mere-grand/police-mere-grand-prototype'
OUT.mkdir(parents=True, exist_ok=True)
FONT = OUT / 'MereGrand-Prototype-Douce.ttf'
recipes = {}


def stroke(d, width=72):
    return (d, width)


def base(x, y=0):
    return (f'M{x-67} {y-8} C{x-30} {y+2} {x-26} {y+19} {x-26} {y+67} '
            f'L{x+26} {y+67} C{x+26} {y+20} {x+38} {y+4} {x+79} {y-8} '
            f'Q{x+13} {y-17} {x-67} {y-8} Z', 0)


def entry(x, y):
    return (f'M{x-65} {y-7} Q{x-14} {y+8} {x+32} {y+32} '
            f'L{x+35} {y-21} Q{x-16} {y-21} {x-65} {y-28} Z', 0)


def define(char, width, *parts):
    recipes[char] = (width, list(parts))


oval = 'M260 480 C385 480 450 380 450 245 C450 110 365 20 245 20 C125 20 65 115 65 245 C65 390 140 480 260 480 Z'
define('o', 525, stroke(oval, 67))
define('e', 515, stroke('M84 253 L425 253 C438 425 295 541 151 414 C30 307 75 33 256 20 C330 13 395 43 435 89', 68))
define('b', 560, stroke('M108 35 L108 690', 83), entry(108, 690),
       stroke('M111 360 C235 567 479 470 478 246 C477 71 285 -50 116 109', 70), base(108))
define('d', 565, stroke(oval, 67), stroke('M450 25 L450 690', 81), entry(450, 690), base(450))
define('a', 565, stroke(oval, 67), stroke('M450 445 L450 25', 79), entry(450, 450), base(450))
define('g', 560, stroke(oval, 67), stroke('M450 453 L450 -62 C450 -230 183 -249 113 -107', 76), entry(450, 453))
define('n', 575, stroke('M107 25 L107 460', 81), entry(107, 460), base(107),
       stroke('M110 316 C180 537 450 540 450 305 L450 25', 73), base(450))
define('m', 770, stroke('M105 25 L105 460', 80), entry(105, 460), base(105),
       stroke('M110 320 C175 548 365 507 365 305 L365 25', 71), base(365),
       stroke('M365 327 C445 550 650 501 650 307 L650 25', 71), base(650))
define('u', 570, stroke('M103 455 L103 179 C103 -41 362 -19 448 177', 74), entry(103, 460),
       stroke('M448 459 L448 25', 80), entry(448, 460), base(448))
define('i', 250, stroke('M107 25 L107 458', 78), entry(107, 458), base(107),
       ('M107 553 C53 591 87 633 129 637 C152 600 145 575 107 553 Z', 0))
define('l', 295, stroke('M110 688 L110 93 C110 12 183 9 230 54', 77), entry(110, 688))
define('r', 420, stroke('M108 25 L108 461', 80), entry(108, 461), base(108),
       stroke('M112 304 C159 466 291 543 362 421', 69))
define('t', 420, stroke('M216 630 L216 119 C216 -5 321 -6 370 77', 75),
       stroke('M65 450 Q225 440 373 464', 53), entry(216, 630))
define('s', 495, stroke('M412 402 C335 526 150 500 110 380 C66 248 216 278 300 222 C461 116 369 -30 211 20 C157 36 119 56 86 91', 66))
define('v', 530, stroke('M89 458 C139 321 181 157 267 21 C354 166 415 319 459 460', 72), entry(89, 460), entry(459, 460))
define('R', 730, stroke('M122 29 L122 692', 87), base(122),
       stroke('M121 680 C299 759 560 700 550 530 C540 372 306 350 127 394', 74),
       stroke('M323 390 C402 286 426 123 538 47 C596 7 643 26 672 68', 76))
define('P', 635, stroke('M123 27 L123 692', 87), base(123),
       stroke('M122 679 C299 759 561 700 550 529 C540 372 306 350 129 396', 74))
define('D', 730, stroke('M123 26 L123 690', 86), base(123),
       stroke('M124 683 C730 820 763 -103 127 24', 75))
define('E', 640, stroke('M123 27 L123 692', 86), base(123),
       stroke('M121 685 Q330 671 545 701', 58),
       stroke('M125 364 Q293 365 459 375', 56),
       stroke('M127 25 Q355 10 552 60', 60), stroke('M541 701 L543 627', 44), stroke('M459 411 L459 337', 40))
define('M', 840, stroke('M112 27 L112 690', 84), base(112),
       stroke('M115 688 Q233 492 400 223 Q574 499 686 687', 67),
       stroke('M687 691 L687 27', 84), base(687))

# Diacritics have their own contours; the source recipes stay reusable.
acute = ('M207 582 C236 633 286 681 326 691 C322 653 277 606 207 582 Z', 0)
grave = ('M334 580 C279 599 221 643 213 688 C259 683 307 636 334 580 Z', 0)
for char, plain, mark in [('é', 'e', acute), ('è', 'e', grave)]:
    width, parts = recipes[plain]
    define(char, width, *parts, mark)
define('É', recipes['E'][0], *recipes['E'][1],
       ('M286 798 C321 850 365 891 408 900 C400 860 357 818 286 798 Z', 0))

define('0', 600, stroke('M300 620 C568 620 568 13 300 13 C32 13 32 620 300 620 Z', 69))
define('1', 600, stroke('M153 490 Q241 543 309 620 L309 27', 77),
       stroke('M154 16 Q310 3 467 16', 51))
define('2', 600, stroke('M100 464 C86 681 390 706 493 533 C604 347 312 179 110 26 Q308 3 501 27', 69))
define('3', 600, stroke('M102 535 C245 707 505 644 490 473 C480 354 373 323 252 328', 68),
       stroke('M254 329 C463 383 569 208 461 79 C365 -35 164 -3 104 67', 69))
define('4', 600, stroke('M425 618 Q285 426 111 208 L507 208', 60), stroke('M423 562 L423 24', 78), base(423))
define('5', 600, stroke('M503 613 Q330 600 150 611 L127 344 C258 437 468 365 473 196 C480 -23 192 -39 102 60', 69))
define('6', 600, stroke('M472 576 C314 750 75 567 88 234 C99 -83 502 -45 500 195 C499 418 233 414 106 252', 70))
define('7', 600, stroke('M100 611 Q299 598 502 617 C411 479 296 248 246 23', 73), stroke('M91 614 L91 552', 44))
define('8', 600, stroke('M299 320 C1 299 57 10 299 13 C554 16 603 293 299 320 C50 347 65 633 299 632 C541 631 557 349 299 320 Z', 64))
define('9', 600, stroke('M126 64 C285 -100 525 82 511 407 C498 725 97 687 98 448 C99 224 367 226 493 391', 70))
define(' ', 250)
define('·', 245, ('M122 282 C162 282 162 212 122 212 C82 212 82 282 122 282 Z', 0))
define('.', 230, ('M111 63 C150 63 150 -4 111 -4 C71 -4 71 63 111 63 Z', 0))
define('-', 405, stroke('M100 267 Q203 257 305 271', 49))
define('/', 435, stroke('M99 -20 L343 664', 54))
define('+', 550, stroke('M96 268 L454 268', 53), stroke('M275 90 L275 451', 53))
define('%', 775, stroke('M156 18 L619 621', 52),
       stroke('M226 621 C369 621 369 367 226 367 C84 367 84 621 226 621 Z', 47),
       stroke('M549 272 C692 272 692 18 549 18 C406 18 406 272 549 272 Z', 47))


def outline(parts):
    combined = pathops.Path()
    for d, width in parts:
        path = pathops.Path()
        parse_path(d, path.getPen())
        if width:
            path.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        path.convertConicsToQuads(.2)
        # Union independently filled parts. Their original contour winding may
        # differ after stroke expansion; concatenation would punch small holes.
        combined = pathops.op(combined, path, pathops.PathOp.UNION, fix_winding=True)
    return pathops.simplify(combined, fix_winding=True, clockwise=True) if parts else combined


def make_font(family='MereGrand Prototype', production=False, samples=None):
    names = {c: f'uni{ord(c):04X}' for c in recipes}
    glyphs = {}
    advances = {}
    vectors = {}
    for char, (width, parts) in recipes.items():
        vector = outline(parts)
        pen = TTGlyphPen(None)
        vector.draw(Cu2QuPen(pen, max_err=.6, reverse_direction=False))
        name = names[char]
        glyphs[name] = pen.glyph()
        advances[name] = (width, round(vector.bounds[0]) if parts else 0)
        vectors[char] = vector
    pen = TTGlyphPen(None)
    parse_path('M70 0 L70 630 L500 630 L500 0 Z M130 70 L440 70 L440 560 L130 560 Z', pen)
    glyphs['.notdef'] = pen.glyph()
    advances['.notdef'] = (570, 70)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(['.notdef'] + list(names.values()))
    fb.setupCharacterMap({ord(c): name for c, name in names.items()})
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(advances)
    fb.setupHorizontalHeader(ascent=960, descent=-260, lineGap=0)
    identifier = family.replace(' ', '') + '-Douce'
    fb.setupNameTable({'familyName': family, 'styleName': 'Douce',
                       'uniqueFontIdentifier': identifier + ('-1.0' if production else '-0.1') + '-20261129',
                       'fullName': family + ' Douce', 'psName': identifier,
                       'version': 'Version 1.000' if production else 'Version 0.100',
                       'copyright': 'Original outline design for La Soiree de Mere-grand, 2026.'})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-260, sTypoLineGap=0,
                usWinAscent=960, usWinDescent=260, sxHeight=490, sCapHeight=730,
                usWeightClass=600, fsSelection=0x40)
    fb.setupPost()
    fb.setupMaxp()
    kern = newTable('kern')
    kern.version = 0
    table = KernTable_format_0()
    table.version, table.coverage = 0, 1
    pairs = {('R', 'u'): -28, ('P', 'è'): -28, ('D', 'é'): -15, ('v', 'o'): -18,
             ('r', 'i'): -8, ('P', 'e'): -25, ('P', 'é'): -25}
    table.kernTable = {(names[a], names[b]): value for (a, b), value in pairs.items()}
    kern.kernTables = [table]
    fb.font['kern'] = kern
    fb.save(FONT)
    font = TTFont(FONT, checkChecksums=2)
    font.save(FONT)  # Round trip before rendering, no installed system font.
    texts = samples or ['Mère-grand', 'Rubine · Pèlerine · Émotes · Dévorer', '0123456789', '0.0 m/s · +25 %']
    cmap = font.getBestCmap()
    missing = {text: [c for c in text if ord(c) not in cmap] for text in texts}
    assert not any(missing.values()), missing
    bounds = {}
    for char, name in names.items():
        glyph = font['glyf'][name]
        if glyph.numberOfContours:
            assert 0 <= glyph.xMin < glyph.xMax <= advances[name][0], (char, glyph.xMin, glyph.xMax)
            assert glyph.yMin >= -260 and glyph.yMax <= 960, char
            bounds[char] = [glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax]
    report = {'status': 'ALPHABET_COMPLET_STYLE_VALIDE' if production else 'PROTOTYPE_PARTIEL_A_VALIDER', 'family': family+' Douce',
              'glyph_count': len(cmap), 'characters': ''.join(recipes), 'sample_texts': texts,
              'missing_sample_characters': missing, 'glyph_bounds': bounds,
              'source': 'Original vector recipes; no third-party font outline used.',
              'production_installed': production, 'android_tested': False}
    (OUT / ('controle-alphabet.json' if production else 'controle-prototype.json')).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    if not production: proof()
    print(f'MEREGRAND_FONT_PROTOTYPE_OK glyphs={len(cmap)} bytes={FONT.stat().st_size}')


def proof():
    # Development proof only. Final shareable preview is rendered in Blender.
    canvas = Image.new('RGB', (1600, 1100), '#171020')
    draw = ImageDraw.Draw(canvas)
    ui = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
    face = lambda s: ImageFont.truetype(str(FONT), s)
    draw.text((80, 35), 'PREMIER TRACÉ · POLICE ORIGINALE · PROTOTYPE PARTIEL', font=ui(22), fill='#b7a9c8')
    draw.text((80, 80), 'Mère-grand', font=face(160), fill='#ffe3a2')
    draw.line((80, 285, 1520, 285), fill='#725a80', width=1)
    draw.text((80, 330), 'Rubine', font=face(120), fill='#ffcf72')
    draw.text((800, 330), 'Pèlerine', font=face(120), fill='#d7b2ff')
    draw.text((80, 515), 'Émotes · Dévorer', font=face(64), fill='#fff1d2')
    draw.text((800, 515), 'Émotes · Dévorer', font=face(64), fill='#edddff')
    draw.line((80, 650, 1520, 650), fill='#725a80', width=1)
    draw.text((80, 710), 'Rubine · Pèlerine · Émotes · Dévorer', font=face(59), fill='#f6ebff')
    draw.text((80, 835), '0123456789', font=face(76), fill='#ffe3a2')
    draw.text((915, 845), '0.0 m/s · +25 %', font=face(48), fill='#d7b2ff')
    draw.text((80, 1020), 'Aperçu de travail du vrai TTF · Alphabet complet après validation · HUD inchangé', font=ui(24), fill='#b7a9c8')
    dest = ROOT / '.tmp/police-mere-grand-epreuve.png'
    dest.parent.mkdir(exist_ok=True)
    canvas.save(dest)


if __name__ == '__main__':
    make_font()
