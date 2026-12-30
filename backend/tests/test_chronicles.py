import base64
import io
import time

from PIL import Image

from mordeviel_api import announcement_mail, chronicles
from .test_announcement_mail import account, setup  # noqa: F401


def test_edit_existing_and_withdraw(setup):
    api, admin, outbox = setup
    endpoint = chronicles.ROOT
    db = api.app.state.community
    _, player = account(api, "Reader")
    assert api.get(endpoint).status_code == 403
    assert api.get(endpoint, headers=player).status_code == 403
    items = api.get(endpoint, headers=admin).json()["items"]
    assert len(items) == 5 and all(not i["dirty"] for i in items)
    old = items[2]
    fr, en = old["paths"]
    article = old["article"]
    article["fr"]["title"] = "Une nouvelle histoire"
    article["en"]["title"] = "A different tale"
    article["fr"]["text"] = "## Le retour\n> Un doute\n**Oui** <script>xx</script>"
    edit = endpoint + "/" + str(old["id"])
    change = dict(action="save",version=1,article=article)
    assert api.post(edit, headers=player, json=change).status_code == 403
    draft = api.post(edit, headers=admin, json=change).json()["item"]
    assert api.post(edit, headers=admin, json=change).status_code == 409
    assert "Une nouvelle histoire" not in api.get(fr).text
    preview = api.post(endpoint+"/preview/fr", headers=admin, json=article).json()["html"]
    assert "<strong>Oui</strong>" in preview and "<script>" not in preview
    updated = api.post(edit,headers=admin,json=dict(action="publish",version=draft["version"])).json()["item"]
    assert "Une nouvelle histoire" in api.get(fr).text
    assert "A different tale" in api.get(en).text
    assert "<script>xx" not in api.get(fr).text
    assert updated["paths"] == old["paths"]
    with db.db() as c:
        assert not c.execute("SELECT 1 FROM messages").fetchone()
        assert not c.execute("SELECT 1 FROM announcement_campaigns").fetchone()
    hidden = api.post(edit,headers=admin,json=dict(action="withdraw",version=updated["version"])).json()["item"]
    assert api.get(fr).status_code == api.get(en).status_code == 404
    assert fr not in api.get("/sitemap.xml").text
    assert api.post(edit,headers=admin,json=dict(action="delete",version=hidden["version"])).status_code == 200
    chronicles.initialize(db)
    assert len(api.get(endpoint,headers=admin).json()["items"]) == 4
    assert not outbox


def test_scheduled_distribution_and_private_images(setup):
    api, admin, outbox = setup
    db = api.app.state.community
    root = chronicles.ROOT
    buf = io.BytesIO()
    Image.new("RGB",(32,32),"gold").save(buf,"PNG")
    src = api.post(root+"/images",headers=admin,json={
        "image_base64":base64.b64encode(buf.getvalue()).decode()
    }).json()["url"]
    assert api.get(src).status_code == 404
    assert api.get(root+"/images/"+src.split("/")[-1],headers=admin).status_code == 200
    data = dict(cover=src,category=2,fr=dict(title="Essai",intro="Test",text=f"![Photo]({src})"),en={})
    draft = api.post(root+"/0",headers=admin,json=dict(action="save",article=data)).json()["item"]
    url = root+"/"+str(draft["id"])

    def post(action, **kw):
        response = api.post(url,headers=admin,json=dict(action=action,version=draft["version"],**kw))
        if response.is_success:
            draft.update(response.json()["item"])
        return response.status_code

    assert post("publish")==422
    data["en"] = dict(title="Trial",intro="Test",text="Story")
    assert post("save",article=data)==200
    assert post("schedule",at=time.time()-1)==422
    assert post("schedule",at=time.time()+3600)==200
    assert post("save",article=data)==409
    assert post("cancel")==200
    assert post("schedule",at=time.time()+3600,chat=True,email=True)==200
    chronicles.tick(db)
    fr = draft["paths"][0]
    assert api.get(fr).status_code == 404
    assert src not in api.get("/sitemap-images.xml").text
    with db.db() as c:
        c.execute("UPDATE chronicles SET due=1 WHERE id=?", (draft["id"],))
    for _ in range(2):
        chronicles.tick(db)
        announcement_mail.tick(db)
    assert src in api.get(fr).text and api.get(src).status_code == 200
    assert src in api.get("/sitemap-images.xml").text
    with db.db() as c:
        rows = c.execute("SELECT text FROM messages").fetchall()
        assert len(rows)==1 and fr in rows[0][0]
    assert len(outbox)==1
    html=outbox[0].get_body(preferencelist=("html",)).get_content()
    assert fr in html and "unsubscribe" in html
    assert not any(x["title"]=="Essai" for x in api.get("/community/info").json()["announcements"])
