"""Email-safe table layout with inline styles and escaped content."""
from html import escape


def reminder_html(text, base, unsubscribe, *, announcement_title=None, announcement_images=(), article_path=None):
    body = escape(text).replace('\n', '<br>')
    site, optout = escape(base, quote=True), escape(unsubscribe, quote=True)
    destination = site + '/#annonces' if announcement_title is not None else site
    button_label = 'Lire les annonces du village' if announcement_title is not None else 'Retrouver le village'
    heading = (f'<h2 style="margin:0 0 16px;color:#fff3d9;font-family:Georgia,serif;font-size:25px;">{escape(announcement_title)}</h2>'
               if announcement_title is not None else '')
    followup = ('Cette annonce est également visible dans la partie Annonces de la communauté du jeu.'
                if announcement_title is not None else 'Retrouvez vos compagnons, partagez vos soupçons et préparez votre prochaine partie. Une nouvelle histoire vous attend.')
    if article_path:
        destination = site + escape(article_path, quote=True)
        button_label = 'Lire la chronique'
        followup = 'Retrouvez les Chroniques de Mordeviel sur le site du village.'
    illustrations = ''.join(
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:20px 0 0;">'
        f'<img src="{escape(image["src"], quote=True)}" alt="{escape(image["alt"], quote=True)}" width="360" style="display:block;width:100%;max-width:360px;height:auto;border:1px solid #b38b4d;border-radius:10px;">'
        '</td></tr></table>' for image in announcement_images
    )
    return f'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Le village vous attend</title></head>
<body style="margin:0;padding:0;background-color:#0b111a;color:#f2eadc;font-family:Arial,Helvetica,sans-serif;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">Le conseil se rassemble… Retrouvez la communauté de Mordeviel.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="#0b111a" style="background-color:#0b111a;"><tr><td align="center" style="padding:28px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" bgcolor="#152232" style="width:100%;max-width:600px;background-color:#152232;border:1px solid #b38b4d;border-radius:16px;overflow:hidden;">
<tr><td align="center" bgcolor="#101b29" style="padding:30px 24px 24px;border-bottom:1px solid #675336;background-color:#101b29;">
<img src="{site}/site-assets/logo.png" width="96" alt="Mordeviel" style="display:block;width:96px;height:auto;margin:0 auto 16px;border:0;">
<p style="margin:0 0 10px;color:#e4bd7a;font-size:12px;letter-spacing:3px;">LE CONSEIL DU VILLAGE</p>
<h1 style="margin:0;color:#fff3d9;font-family:Georgia,serif;font-size:30px;line-height:1.25;">Mordeviel</h1>
<p style="margin:8px 0 0;color:#e4bd7a;font-size:12px;letter-spacing:4px;">LEGENDARY</p>
</td></tr>
<tr><td style="padding:32px 28px 16px;color:#f2eadc;font-size:16px;line-height:1.7;">
<p style="margin:0 0 20px;color:#d8e0e9;">Bonsoir, âme du village,</p>
{heading}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="#1c2e40" style="background-color:#1c2e40;border-left:3px solid #d7ae6b;"><tr><td style="padding:20px;color:#fff3d9;font-family:Georgia,serif;font-size:21px;line-height:1.6;">{body}</td></tr></table>
{illustrations}
<p style="margin:24px 0 0;color:#d8e0e9;">{followup}</p>
</td></tr>
<tr><td align="center" style="padding:16px 28px 32px;">
<table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="#e0b978" style="background-color:#e0b978;border-radius:8px;"><a href="{destination}" style="display:inline-block;padding:16px 26px;color:#101b29;font-weight:bold;font-size:16px;text-decoration:none;">{button_label}</a></td></tr></table>
<p style="margin:20px 0 0;color:#bac8d8;font-size:13px;line-height:1.6;">Gardez vos amis près de vous… et vos soupçons encore plus près.</p>
</td></tr>
<tr><td align="center" bgcolor="#101b29" style="padding:24px;border-top:1px solid #675336;background-color:#101b29;color:#bac8d8;font-size:12px;line-height:1.8;">
<p style="margin:0;color:#e4bd7a;font-size:15px;font-weight:bold;">Mordeviel · by Logan R.D</p>
<p style="margin:8px 0 14px;">Vous recevez cet email en tant que membre de la communauté.</p>
<a href="{optout}" style="color:#e4bd7a;text-decoration:underline;">Ne plus recevoir les emails de la communauté</a>
<p style="margin:12px 0 0;">Votre compte restera actif après la désinscription.</p>
</td></tr></table>
<p style="margin:18px 0 0;color:#bac8d8;font-size:12px;"><a href="{site}/confidentialite" style="color:#bac8d8;">Confidentialité</a></p>
</td></tr></table></body></html>'''
