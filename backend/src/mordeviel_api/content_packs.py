"""Public, immutable downloadable content. No uploads or client-supplied paths."""
import json
import os
import re
from pathlib import Path, PurePosixPath

from fastapi import APIRouter, HTTPException, Header
from fastapi.responses import FileResponse

router = APIRouter(prefix='/content', tags=['content'])


def root():
    return Path(os.getenv('MORDEVIEL_CONTENT_ROOT', str(Path(__file__).resolve().parents[2] / 'content/packs')))


def catalog():
    path = root() / 'catalog.json'
    data = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {'packs': []}
    extra = root() / 'language-en' / 'active.json'
    if extra.is_file():
        pack = json.loads(extra.read_text(encoding='utf-8'))
        if pack.get('id') == 'language-en':
            data['packs'] = [p for p in data['packs'] if p['id'] != 'language-en'] + [pack]
    return data


def meregrand_root():
    return Path(os.getenv('MORDEVIEL_MEREGRAND_PACK_ROOT', str(Path(__file__).resolve().parents[2] / 'content/meregrand')))


def _safe_meregrand_part(name, media=False):
    if media:
        if not isinstance(name, str) or not name.startswith('media/'):
            return False
        path = PurePosixPath(name)
        return path.as_posix() == name and all(
            segment not in ('', '.', '..') and re.fullmatch(r'[\w .()\-]+', segment, flags=re.UNICODE)
            for segment in path.parts
        )
    return isinstance(name, str) and re.fullmatch(
        r'(?:house|scene-\d{2,3}|assets-\d{3}|resources-\d{3}|characters-shared|character-support|character-[a-z]+)', name
    ) is not None


@router.get('/meregrand/latest')
def meregrand_latest(compatibility: str = ""):
    """Return the newest complete, immutable Mère-grand pack manifest."""
    if compatibility and not re.fullmatch(r'[0-9a-f]{64}', compatibility):
        raise HTTPException(400, 'Compatibilité invalide.')
    root_path = meregrand_root()
    versions = sorted(
        (path for path in root_path.iterdir() if path.is_dir() and re.fullmatch(r'clairiere-\d{8}-\d{6}-\d{3}', path.name)),
        key=lambda path: path.name,
        reverse=True,
    ) if root_path.is_dir() else []
    for directory in versions:
        try:
            pack = json.loads((directory / 'pack.json').read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(pack, dict) or (compatibility and pack.get('compatibility') != compatibility):
            continue
        parts = pack.get('parts')
        if pack.get('version') != directory.name or not isinstance(parts, list) or not parts:
            continue
        if not all(isinstance(p, dict) and isinstance(p.get('name'), str)
                   and isinstance(p.get('sha256'), str) for p in parts):
            continue
        names = {p['name'] for p in parts}
        if len(names) != len(parts):
            continue
        if compatibility:
            def references(values):
                return isinstance(values, list) and all(isinstance(n, str) and n in names for n in values)
            chars = pack.get('characters')
            if (not pack.get('visitParts') or not references(pack.get('visitParts'))
                    or not references(pack.get('baseParts')) or not isinstance(chars, list)
                    or not chars or not all(isinstance(c, dict) and isinstance(c.get('bundle'), str)
                        and c['bundle'] in names and c.get('parts') and references(c['parts'])
                        for c in chars)):
                continue
        valid = True
        for part in parts:
            name = part.get('name', '') if isinstance(part, dict) else ''
            if (not _safe_meregrand_part(name, bool(part.get('media')))
                    or not isinstance(part.get('bytes'), int) or part['bytes'] <= 0
                    or not re.fullmatch(r'[A-Fa-f0-9]{64}', part.get('sha256', ''))):
                valid = False
                break
            try:
                file = directory / name
                if (not file.resolve().is_relative_to(directory.resolve())
                        or not file.is_file() or file.stat().st_size != part['bytes']):
                    valid = False
                    break
            except OSError:
                valid = False
                break
        if valid:
            pack['server'] = '/content/meregrand'
            return pack
    raise HTTPException(404, 'Aucun pack Mère-grand complet n’est publié.')


@router.get('/packs')
def packs(x_mordeviel_languages: str = Header(default="")):
    data = catalog()
    if x_mordeviel_languages != "1":
        data["packs"] = [p for p in data["packs"] if p["id"] != "language-en"]
    return data


@router.get('/packs/{pack_id}/{version}/{file_id}')
def content_file(pack_id: str, version: str, file_id: str):
    if not re.fullmatch(r'[a-z0-9-]{1,60}', pack_id) or not re.fullmatch(r'[a-f0-9]{16}', version) or not re.fullmatch(r'[a-f0-9]{64}', file_id):
        raise HTTPException(404, 'Contenu introuvable.')
    pack = next((p for p in catalog()['packs'] if p['id'] == pack_id and p['version'] == version), None)
    if pack is None:
        previous = root() / pack_id / version / 'manifest.json'
        if previous.is_file():
            pack = json.loads(previous.read_text(encoding='utf-8'))
    entry = next((f for f in pack['files'] if f['sha256'] == file_id), None) if pack else None
    if entry is None:
        raise HTTPException(404, 'Contenu introuvable.')
    path = root() / pack_id / version / file_id
    if not path.is_file():
        raise HTTPException(404, 'Contenu non publié.')
    return FileResponse(path, media_type='application/octet-stream', headers={
        'Cache-Control': 'public,max-age=31536000,immutable', 'ETag': f'"{file_id}"',
    })


@router.get('/meregrand/{version}/{file_path:path}')
def meregrand_file(version: str, file_path: str):
    """Serve only immutable Unity bundles or media listed in the version manifest."""
    if not re.fullmatch(r'clairiere-\d{8}-\d{6}-\d{3}', version):
        raise HTTPException(404, 'Contenu introuvable.')
    directory = meregrand_root() / version
    metadata = directory / 'pack.json'
    try:
        pack = json.loads(metadata.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        raise HTTPException(404, 'Pack non publié.') from None
    if pack.get('version') != version:
        raise HTTPException(404, 'Pack non publié.')
    part = next((entry for entry in pack.get('parts', []) if entry.get('name') == file_path), None)
    if not _safe_meregrand_part(file_path, bool(part and part.get('media'))):
        raise HTTPException(404, 'Contenu introuvable.')
    if not part or not re.fullmatch(r'[A-Fa-f0-9]{64}', part.get('sha256', '')):
        raise HTTPException(404, 'Fichier introuvable dans le pack.')
    path = directory.joinpath(*PurePosixPath(file_path).parts)
    if not path.resolve().is_relative_to(directory.resolve()):
        raise HTTPException(404, 'Contenu introuvable.')
    try:
        if not path.is_file() or path.stat().st_size != int(part['bytes']):
            raise HTTPException(404, 'Fichier du pack incomplet.')
    except (OSError, KeyError, TypeError, ValueError):
        raise HTTPException(404, 'Fichier du pack incomplet.') from None
    digest = part['sha256'].lower()
    return FileResponse(path, media_type='application/octet-stream', headers={
        'Cache-Control': 'public,max-age=31536000,immutable', 'ETag': f'"{digest}"',
    })


def initialize():
    if os.getenv('MORDEVIEL_CONTENT_ROOT') or (root() / 'catalog.json').is_file():
        return
    script = Path(__file__).resolve().parents[3] / 'tools/content/build_packs.py'
    if script.is_file():
        import runpy
        runpy.run_path(str(script), run_name='__main__')
