import hashlib
import json

from fastapi.testclient import TestClient
from mordeviel_api.main import app


def test_english_catalog_is_opt_in(tmp_path, monkeypatch):
    monkeypatch.setenv('MORDEVIEL_COMMUNITY_DB', str(tmp_path / 'community.db'))
    monkeypatch.setenv('MORDEVIEL_CONTENT_ROOT', str(tmp_path))
    (tmp_path / 'catalog.json').write_text(json.dumps({'packs':[{'id':'sample'}]}))
    folder = tmp_path / 'language-en'
    folder.mkdir()
    (folder / 'active.json').write_text(json.dumps({'id':'language-en'}))
    with TestClient(app) as client:
        assert client.get('/content/packs').json()['packs'] == [{'id':'sample'}]
        result = client.get('/content/packs', headers={'X-Mordeviel-Languages':'1'})
        assert [p['id'] for p in result.json()['packs']] == ['sample','language-en']


def test_immutable_content_range_and_unknown_path(tmp_path, monkeypatch):
    monkeypatch.setenv('MORDEVIEL_COMMUNITY_DB', str(tmp_path / 'community.db'))
    root = tmp_path / 'packs'
    monkeypatch.setenv('MORDEVIEL_CONTENT_ROOT', str(root))
    data = b'pack-payload-for-resumable-download'
    digest = hashlib.sha256(data).hexdigest()
    directory = root / 'sample' / '1234567890abcdef'
    directory.mkdir(parents=True)
    (directory / digest).write_bytes(data)
    (root / 'catalog.json').write_text(json.dumps({'packs':[{'id':'sample','version':'1234567890abcdef','files':[{'asset':'assets/test.png','sha256':digest,'size':len(data),'url':f'/content/packs/sample/1234567890abcdef/{digest}'}]}]}))
    with TestClient(app) as api:
        catalog = api.get('/content/packs').json()
        url = catalog['packs'][0]['files'][0]['url']
        response = api.get(url)
        assert response.content == data
        assert 'immutable' in response.headers['cache-control']
        response = api.get(url, headers={'Range':'bytes=5-'})
        assert response.status_code == 206
        assert response.content == data[5:]
        assert api.get('/content/packs/sample/1234567890abcdef/not-a-file').status_code == 404


def test_meregrand_unity_bundle_is_served_only_from_its_pack_manifest(tmp_path, monkeypatch):
    root = tmp_path / 'unity-packs'
    monkeypatch.setenv('MORDEVIEL_MEREGRAND_PACK_ROOT', str(root))
    version = 'clairiere-20261209-120000-001'
    directory = root / version
    directory.mkdir(parents=True)
    data = b'unity-assetbundle'
    digest = hashlib.sha256(data).hexdigest()
    (directory / 'house').write_bytes(data)
    (directory / 'pack.json').write_text(json.dumps({
        'version': version,
        'parts': [{'name': 'house', 'bytes': len(data), 'sha256': digest}],
    }), encoding='utf-8')
    with TestClient(app) as api:
        response = api.get(f'/content/meregrand/{version}/house')
        assert response.status_code == 200
        assert response.content == data
        assert response.headers['etag'] == f'"{digest}"'
        assert 'immutable' in response.headers['cache-control']
        assert api.get(f'/content/meregrand/{version}/missing').status_code == 404
        assert api.get('/content/meregrand/../../etc/passwd').status_code == 404
