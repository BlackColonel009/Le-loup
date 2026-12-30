import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import FastAPI
from fastapi.testclient import TestClient

from mordeviel_api.community import Store
from mordeviel_api.website import install


class NewsTests(unittest.TestCase):
    def test_publication(self):
        with TemporaryDirectory() as folder:
            app = FastAPI()
            db = app.state.community = Store(Path(folder) / "news.sqlite")
            install(app)
            with TestClient(app) as client:
                with db.db() as con:
                    con.executemany(
                        "INSERT INTO official_content(kind,title,body,published,visible,images) VALUES(?,?,?,1,?,?)",
                        [("announcement", "</script><b>Défi", "Texte public", 1, '["/site-assets/logo.png"]'),
                         ("announcement", "Brouillon", "Secret", 0, "[]"),
                         ("faq", "Question", "Réponse", 1, "[]")])
                    n = con.execute("SELECT max(id) FROM official_content").fetchone()[0] - 2
                path = f"/actualites/{n}"
                self.assertIn('Village <em>news</em>', client.get('/en/news').text)
                for page in ("/actualites", "/en/news", "/sitemap.xml"):
                    html = client.get(page).text
                    self.assertIn(path, html)
                    for k in (n+1, n+2):
                        self.assertNotIn(f"/actualites/{k}", html)
                        self.assertEqual(client.get(f"/actualites/{k}").status_code, 404)
                html = client.get(path).text
                self.assertIn("Texte public", html)
                self.assertNotIn("</script><b>", html)
                self.assertIn('src="/site-assets/logo.png"', html)
                with db.db() as con:
                    con.execute("UPDATE official_content SET title='Nouveau titre' WHERE id=?", (n,))
                self.assertIn("Nouveau titre", client.get(path).text)
                with db.db() as con:
                    con.execute("UPDATE official_content SET visible=0 WHERE id=?", (n,))
                self.assertEqual(client.get(path).status_code, 404)
                for page in ("/actualites", "/en/news", "/sitemap.xml"):
                    self.assertNotIn(path, client.get(page).text)
