"""Inventory the new delivery; preserve and prepare Rubine sources without conversion."""
import hashlib
import io
import json
import shutil
import struct
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DELIVERY = Path('C:/Users/hp/Downloads/new perso')
OUT = ROOT / 'unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine'
REPORT = ROOT / 'docs/design/soiree-de-mere-grand/personnages-meshy/livraison-3d-inventaire.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def glb_info(path):
    data = path.read_bytes()
    length, kind = struct.unpack_from('<II', data, 12)
    assert kind == 0x4E4F534A
    doc = json.loads(data[20:20 + length])
    binary_start = 28 + length
    images = []
    for index, image in enumerate(doc.get('images', [])):
        view = doc['bufferViews'][image['bufferView']]
        start = binary_start + view.get('byteOffset', 0)
        raw = data[start:start + view['byteLength']]
        with Image.open(io.BytesIO(raw)) as decoded:
            size = list(decoded.size)
        images.append(dict(index=index, mime=image['mimeType'], size=size, sha256=digest(raw)))
        if 'Little_Red' in path.name:
            extension = '.png' if image['mimeType'] == 'image/png' else '.jpg'
            destination = OUT / 'TexturesGLB' / f'image-{index}{extension}'
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)
    return dict(path=str(path), bytes=len(data), sha256=digest(data),
                skins=len(doc.get('skins', [])), animations=[a.get('name', '') for a in doc.get('animations', [])],
                triangles=sum(doc['accessors'][p['indices']]['count'] // 3
                              for m in doc.get('meshes', []) for p in m['primitives'] if 'indices' in p),
                materials=doc.get('materials', []), textures=doc.get('textures', []), images=images)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = dict(delivery=str(DELIVERY), characters=[], archives=[], environment=[])
    for path in sorted((DELIVERY / 'perso/GLB').glob('*.glb')):
        report['characters'].append(glb_info(path))
        if 'Little_Red' in path.name:
            shutil.copy2(path, OUT / path.name)
    for path in sorted((DELIVERY / 'perso/fbs').glob('*.zip')):
        archive = dict(path=str(path), sha256=digest(path.read_bytes()), entries=[])
        with zipfile.ZipFile(path) as zipped:
            for entry in zipped.infolist():
                if entry.is_dir():
                    continue
                item = dict(name=entry.filename, bytes=entry.file_size)
                if entry.filename.lower().endswith('.png'):
                    with zipped.open(entry) as stream, Image.open(stream) as image:
                        item['size'] = list(image.size)
                archive['entries'].append(item)
                if 'Little_Red' in path.name:
                    # Flat trusted asset directory; never use an archive-controlled destination path.
                    name = Path(entry.filename).name
                    destination = OUT / 'FBX' / name
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    raw = zipped.read(entry)
                    destination.write_bytes(raw)
                    item['sha256'] = digest(raw)
                    item['prepared_path'] = str(destination.relative_to(ROOT))
        report['archives'].append(archive)
    for path in sorted((DELIVERY / 'forets_callioux_lanterne').rglob('*')):
        if path.is_file():
            report['environment'].append(dict(path=str(path), bytes=path.stat().st_size))
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    for item in report['characters']:
        print(Path(item['path']).name, item['triangles'], 'triangles', [m['size'] for m in item['images']])
    print('CHARACTER_DELIVERY_INVENTORY_OK', REPORT)


if __name__ == '__main__':
    main()
