import unittest
import json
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
from mordeviel_api.gallery import initialize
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
        initialize(app.state.community)
        install(app)
        with TestClient(app) as client:
            self.assertEqual(len(ROLES), 19)
            self.assertEqual(set(ROLES), set(TIPS))
            self.assertIn('href="/roles"', client.get('/').text)
            index = client.get('/roles').text
            sitemap = ElementTree.fromstring(client.get('/sitemap.xml').content)
            urls = [e.text for e in sitemap.findall('.//{*}loc')]
            self.assertEqual(len(urls), len(set(urls)))
            for lang, base in (("fr", "/chroniques"), ("en", "/en/chronicles")):
                home = "/" if lang == "fr" else "/en"
                self.assertIn(f'href="{base}"', client.get(home).text)
                listing = client.get(base).text
                articles = [u for u in urls if u.startswith(PUBLIC_ORIGIN + base + "/")]
                self.assertEqual(len(articles), 5)
                self.assertEqual(client.get(base + "/unknown").status_code, 404)
                for u in articles:
                    self.assertIn(f'href="{u.removeprefix(PUBLIC_ORIGIN)}"', listing)
                    page = client.get(u).text
                    self.assertIn(f'rel="canonical" href="{u}"', page)
                    data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page).group(1))
                    self.assertEqual(data["@type"], "Article")
                    self.assertEqual(data["inLanguage"], lang)
                    self.assertIn(data["image"], client.get("/sitemap-images.xml").text)
                    for href in re.findall(r'<a [^>]*href="([^"]+)"', page):
                        self.assertIn(PUBLIC_ORIGIN + href.split("#")[0], urls)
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
            self.assertIn('/sitemap-images.xml', client.get('/robots.txt').text)
            xml = client.get('/sitemap-images.xml').text
            root = ElementTree.fromstring(xml)
            for entry in root:
                for img in entry.findall('{*}image'):
                    self.assertEqual(client.get(img[0].text).status_code, 200, img[0].text)
            for slug in ROLES:
                count = 3 if slug in ('loup-garou','voyante','sorciere') else 1
                for prefix in ('', '/en'):
                    html = client.get(f'{prefix}/roles/{slug}').text
                    self.assertEqual(html.count('class="zoom-card"'), count)
                    metadata = json.loads(re.search(
                        r'<script type="application/ld\+json">(.*?)</script>', html
                    ).group(1))
                    self.assertEqual(metadata["inLanguage"], "en" if prefix else "fr")
                    self.assertEqual(len(metadata["image"]), count)
                    self.assertEqual(metadata["primaryImageOfPage"]["contentUrl"],
                                     PUBLIC_ORIGIN + illustration(slug))
                    for item in metadata["image"]:
                        self.assertIn(item["contentUrl"], xml)
                        self.assertIn("Mordeviel", item["name"])
                        self.assertIn("card from" if prefix else "Carte ", item["name"])
                for edition in ('horror', 'intense'):
                    private = f'/site-assets/role-{slug}-{edition}.webp'
                    self.assertNotIn(private, xml)
                    self.assertEqual(client.get(private).status_code, 404)
            with app.state.community.db() as con:
                con.execute("UPDATE site_cards SET published=0 WHERE edition='horror'")
            self.assertEqual(client.get('/site-assets/seer-horror.png').status_code, 404)
            self.assertNotIn('seer-horror.png', client.get('/sitemap-images.xml').text)
            self.assertNotIn('seer-horror.png', client.get('/roles/voyante').text)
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
