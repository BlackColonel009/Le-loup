import unittest
import re
from tempfile import TemporaryDirectory
from pathlib import Path
from io import BytesIO
from xml.etree import ElementTree

from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image

from mordeviel_api.grimoire import ROLES, TIPS, illustration
from mordeviel_api.community import Store
from mordeviel_api.website import PUBLIC_ORIGIN, install


class GrimoireTests(unittest.TestCase):
    def test_home_pages_share_sections_and_controls(self):
        app = FastAPI()
        install(app)
        with TestClient(app) as client:
            fr, en = (client.get(path).text for path in ("/", "/en"))
            for pattern in (r'<section [^>]*>', r'<main [^>]*>', r'<img src="([^"]+)"',
                            r'data-edition="([^"]+)"', r' id="([^"]+)"'):
                self.assertEqual(re.findall(pattern, fr), re.findall(pattern, en))
            self.assertIn('id="gallery-cards"', en)
            self.assertIn('id="announcements-list"', en)
            for fr_path, en_path in [
                ('regles', 'rules'), ('soiree-de-mere-grand', 'grandmothers-night'),
                ('support', 'support'), ('confidentialite', 'privacy'),
                ('suppression-compte', 'delete-account'),
            ]:
                french = client.get('/' + fr_path).text
                english = client.get('/en/' + en_path).text
                self.assertIn('<html lang="en"', english)
                for html in [french, english]:
                    self.assertIn(f'hreflang="fr" href="{PUBLIC_ORIGIN}/{fr_path}"', html)
                    self.assertIn(f'hreflang="en" href="{PUBLIC_ORIGIN}/en/{en_path}"', html)
                for pattern in [r'<img [^>]*src="([^"]+)"', r' id="([^"]+)"', r'<summary>']:
                    self.assertEqual(re.findall(pattern, french), re.findall(pattern, english))

    def test_role_pages(self):
        app = FastAPI()
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        app.state.community = Store(Path(folder.name) / "test.sqlite")
        install(app)
        with TestClient(app) as client:
            self.assertEqual(len(ROLES), 19)
            self.assertEqual(set(ROLES), set(TIPS))
            self.assertIn('href="/roles"', client.get('/').text)
            index = client.get('/roles').text
            sitemap = ElementTree.fromstring(client.get('/sitemap.xml').content)
            urls = [e.text for e in sitemap.findall('.//{*}loc')]
            self.assertEqual(len(urls), len(set(urls)))
            self.assertIn(PUBLIC_ORIGIN + '/roles', urls)
            for url in urls:
                self.assertEqual(client.get(url, follow_redirects=False).status_code, 200, url)
            for slug in ROLES:
                path = '/roles/' + slug
                self.assertIn(f'href="{path}"', index)
                self.assertIn(PUBLIC_ORIGIN + path, urls)
                page = client.get(path).text
                self.assertIn(f'rel="canonical" href="{PUBLIC_ORIGIN}{path}"', page)
                self.assertIn(illustration(slug), page)
                for other in (-1, 1):
                    target = list(ROLES)[(list(ROLES).index(slug) + other) % len(ROLES)]
                    self.assertIn(f'href="/roles/{target}"', page)
                with Image.open(BytesIO(client.get(illustration(slug)).content)) as image:
                    image.load()
            self.assertEqual(client.get('/roles/inconnu').status_code, 404)
            for prefix in ("", "/en"):
                home = client.get(prefix or "/").text
                base = prefix + "/roles"
                self.assertIn(f'class="cards-nav" href="{base}"', home)
                self.assertIn(f'class="cards-button" href="{base}"', home)
                for key in ("voyante", "loup-garou", "sorciere"):
                    self.assertIn(f'href="{base}/{key}"', home)
            english = client.get("/en/roles").text
            for slug in ROLES:
                path = "/en/roles/" + slug
                self.assertIn(f'href="{path}"', english)
                self.assertIn(PUBLIC_ORIGIN + path, urls)
                page = client.get(path).text
                self.assertIn('<html lang="en">', page)
                self.assertIn(f'href="/roles/{slug}"', page)
                self.assertIn('Classic rules', page)
