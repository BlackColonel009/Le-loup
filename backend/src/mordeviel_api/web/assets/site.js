const isEnglishHome = document.documentElement.lang === "en";
const homeTranslations = new Map(Object.entries({
  "Les thèmes changent-ils les pouvoirs ?": "Do themes change my powers?",
  "L’environnement choisit l’ambiance. Les pouvoirs dépendent de l’édition de chaque carte : Classique, Intense ou Horreur. Une partie mixte conserve les pouvoirs propres à chaque carte. Consulte le Codex du salon avant de jouer.": "The theme sets the mood. Each card’s edition determines its powers, even in mixed games. Check the room’s Codex before playing.",
  "Comment rejoindre une partie en ligne ?": "How do I join an online game?",
  "Choisis Jouer en ligne et saisis le code à six chiffres partagé par le maître du jeu. Une connexion Internet est nécessaire.": "Choose Play Online and enter the six-digit code shared by the game master. You need an internet connection.",
  "Comment contacter le support ?": "How do I contact support?",
  "Connecte-toi à la communauté, ouvre Support privé puis décris ton problème et ton appareil. Tu retrouveras la réponse dans Mes demandes. Réponse visée sous 48 h.": "Sign in to Community, open Private Support and describe the issue and your device. Check My Requests for replies. We aim to respond within 48 hours.",
  "Puis-je acheter un thème maintenant ?": "Can I buy a theme now?",
  "Les achats ne sont pas encore disponibles. Profitez de l’application totalement disponible pour le moment.": "Purchases are not yet available. You can explore the game during testing.",
  "Que signifie le thème d’une partie ?": "What does a room’s theme change?",
  "Le thème règle l’ambiance visuelle et sonore. Les cartes peuvent aussi avoir des variantes de pouvoirs selon leur édition. Vérifie les règles de chaque rôle dans le Codex avant la partie.": "The theme sets the visuals and sounds. Card powers can also vary by edition. Read the Codex before you play.",
  "Puis-je jouer quand il manque des joueurs ?": "Can I play without a full group?",
  "Les salons MDJ quotidiens peuvent compléter la partie avec des bots après le délai affiché, même si un seul joueur humain est prêt. Les bots suivent les règles du salon et ne remplacent pas les joueurs humains dans les défis de rôle.": "In daily rooms, bots fill the empty seats when the timer runs out, even if only one human is ready. Bots follow the room rules but do not count as humans for role challenges.",
  "Les parties avec bots font-elles progresser les défis ?": "Do games with bots count towards challenges?",
  "Oui. Une partie en ligne terminée avec des bots compte pour les défis de participation : parties terminées, jours joués et univers. Les défis de rôle, d’action, d’amis, d’événement et de victoire demandent une partie sans bots.": "Completed online games with bots count towards participation, days played and themes. Role, action, friend, event and victory challenges require games without bots.",
  "Le MDJ progresse-t-il dans les défis ?": "Does the game master earn challenge progress?",
  "Oui. Quand le salon est terminé, le compte du MDJ progresse pour les défis de participation et les univers du salon. Le MDJ n’est pas crédité d’un rôle, d’une victoire de camp ou d’une action de rôle.": "Yes. Completing a room counts towards participation and theme challenges. The game master does not earn credit for playing a role, performing a role action or winning with a team.",
  "Comment les récompenses du MDJ sont-elles calculées ?": "How are game master rewards calculated?",
  "Le MDJ reçoit des Lunes d’or selon le thème et le nombre de nuits jouées. Sa récompense ne dépend pas du camp qui gagne ou perd. Les récompenses des joueurs, elles, suivent le résultat de leur camp et les règles de l’édition.": "Game masters earn Golden Moons based on the theme and number of nights played, regardless of who wins. Players earn rewards based on their team’s result and the edition.",
  "Pourquoi un défi ne progresse-t-il pas ?": "Why hasn’t my challenge progressed?",
  "Le résultat est enregistré à la fin d’une partie en ligne avec un compte connecté. Les défis de rôle et de victoire nécessitent une partie sans bots et un rôle réellement joué ; le MDJ ne reçoit pas de rôle. Ouvre le bilan des défis après la partie pour voir la raison.": "Finish an online game while signed in. Role and victory challenges require a game without bots and a role you actually played. Check the challenge summary after the game for details.",
  "Quand les rôles sont-ils révélés ?": "When do I find out my role?",
  "Chaque joueur reçoit son rôle en privé au début de la partie. Garde-le secret : les informations et pouvoirs accessibles dépendent de ta carte et de l’édition indiquée dans le Codex.": "You receive your card privately at the start. Keep it secret. The Codex explains what you can see and do in your edition.",
  "Comment se déroule le conseil du village ?": "How does the village council work?",
  "Le conseil s’ouvre après la nuit pour permettre aux joueurs de discuter et de voter. Le chronomètre et le bouton Continuer indiquent quand la discussion peut se terminer ; une fois le vote clos, le chat reste disponible pour la suite de la partie.": "After each night, discuss your suspicions and vote. The timer and Continue button show when you can end the debate. Chat remains available after voting.",
  "Le Salvateur protège-t-il d’une attaque des loups ?": "Can the Guardian stop a wolf attack?",
  "Sa protection est résolue par le moteur au moment des attaques de la nuit. Les pouvoirs et attaques propres à chaque carte peuvent différer selon l’édition : consulte le Codex du salon pour les limites exactes.": "Protection takes effect when the night’s attacks are resolved. The exact limits depend on the cards and editions in play. Check the room’s Codex.",
  "Le Loup Blanc gagne-t-il avec la meute ?": "Does the White Wolf win with the pack?",
  "Le Loup Blanc a une condition de victoire personnelle et peut éliminer des joueurs selon les règles de son pouvoir. Sa présence et ses conditions exactes sont décrites dans le Codex de la partie.": "No. The White Wolf has a separate objective. In Classic mode, the White Wolf must be the last survivor. Check the Codex for the rules in your game.",
  "Les parties locales comptent-elles dans les défis en ligne ?": "Do local games count towards online challenges?",
  "Les défis sont validés à partir des résultats en ligne enregistrés par le serveur. Termine la partie connecté à ton compte, puis consulte Défis et récompenses pour réclamer les objets débloqués.": "Only results recorded online count. Finish your game while signed in, then open Challenges and Rewards to claim unlocked items.",
  "Le Loup-Garou": "The Werewolf",
  "La Voyante": "The Seer",
  "La Sorcière": "The Witch",
  "La nuit, il rejoint la meute pour choisir une victime.": "At night, the Werewolf joins the pack to choose a victim.",
  "Chaque nuit, elle découvre une information secrète sur un joueur.": "Each night, the Seer uncovers a secret about one player.",
  "Une potion pour sauver, une potion pour éliminer. Chaque potion ne sert qu’une fois.": "One potion saves a life. The other takes one. Each can be used once.",
  "La meute prend un visage terrifiant dans l’édition Horreur.": "The pack takes on a terrifying new face in the Horror edition.",
  "Un regard inquiétant sur les secrets du village.": "An unsettling glimpse into the village’s secrets.",
  "Potions et sombres présages dans l’édition Horreur.": "Potions and dark omens await in the Horror edition."
}));
const localized = text => isEnglishHome ? (homeTranslations.get(text) ?? text) : text;
const $ = (s) => document.querySelector(s);
async function api(path, body, token, method = 'POST') {
  const response = await fetch(path, {method, headers: {'Content-Type':'application/json', ...(token ? {Authorization: 'Bearer ' + token} : {})}, ...(body === undefined ? {} : {body: JSON.stringify(body)}), signal: AbortSignal.timeout(15000)});
  const data = await response.json().catch(() => ({detail: response.status === 413 ? 'Image trop volumineuse pour le serveur. Réduisez-la puis réessayez.' : 'Le serveur est momentanément indisponible.'}));
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Vérifiez les champs puis réessayez.');
  return data;
}
function setMessage(text, error = false, selector = '#form-status') {
  const target = $(selector); if (!target) return;
  target.textContent = text; target.className = error ? 'status-error' : 'status-success';
}
async function busy(form, work, selector) {
  const buttons = [...form.querySelectorAll('button')]; buttons.forEach(b => b.disabled = true);
  try { await work(); } catch(error) { if (isEnglishHome && (error.name==='TimeoutError' || error instanceof TypeError)) return setMessage('Connection failed. Please try again.', true, selector); setMessage(error.name === 'TimeoutError' ? 'Le serveur tarde à répondre. Réessayez.' : (error.message || 'Connexion impossible. Réessayez.'), true, selector); }
  finally {buttons.forEach(b => b.disabled = false);}
}
let challenge = null;
$('#delete-request')?.addEventListener('submit', event => {
  event.preventDefault(); busy(event.target, async () => {
    const data = await api('/community/account-deletion/request', {email: $('#email').value.trim()});
    challenge = data.challenge_id; setMessage(isEnglishHome ? 'If an account matches this address, a deletion code has been sent. It expires in 10 minutes.' : data.message); $('#delete-request').hidden = true; $('#delete-confirm').hidden = false; $('#code').focus();
  });
});
$('#delete-confirm')?.addEventListener('submit', event => {
  event.preventDefault(); if (!challenge || !$('#consent').checked) return;
  busy(event.target, async () => {
    const data = await api('/community/account-deletion/confirm', {challenge_id:challenge, code:$('#code').value.trim(), confirm:true});
    challenge=null; $('#delete-confirm').hidden=true; $('#code').value=''; setMessage(isEnglishHome ? 'Your account and associated data have been deleted from the active database. All account sessions are closed.' : data.message);
  });
});
$('#restart')?.addEventListener('click', () => {challenge=null; $('#delete-request').hidden=false; $('#delete-confirm').hidden=true; $('#code').value=''; $('#consent').checked=false; setMessage(''); $('#email').focus();});
function applyDownload(data) {
  if (!data.download_url) return;
  let url; try { url=new URL(data.download_url); } catch { return; }
  if (url.protocol !== 'https:' || url.username || url.password) return;
  const mega=['mega.nz','mega.io','mega.co.nz'].includes(url.hostname);
  const english=document.documentElement.lang==='en';
  const label=english ? (mega ? 'Download Android APK via MEGA ↗' : 'Download Android APK ↗')
    : (mega ? 'Télécharger l’APK Android sur MEGA ↗' : 'Télécharger l’APK Android ↗');
  document.querySelectorAll('[data-download-link], [data-download-hero]').forEach(link=>{
    link.href=data.download_url; link.target='_blank'; link.rel='noopener noreferrer'; link.textContent=label;
  });
  document.querySelectorAll('[data-download-area]').forEach(area=>area.hidden=false);
  document.querySelectorAll('[data-download-unavailable]').forEach(area=>area.hidden=true);
  document.querySelectorAll('[data-download-info]').forEach(info=>info.textContent=(data.download_version ? 'Version '+data.download_version+' · ' : '')+(english ? 'Open the downloaded APK to install Mordeviel.' : 'Une fois le téléchargement terminé, ouvre l’APK pour installer Mordeviel.'));
}
fetch('/site-config').then(r=>r.json()).then(data=>{ applyDownload(data); if (!data.support_email || !/^[^\s<>@]+@[^\s<>@]+\.[^\s<>@]+$/.test(data.support_email)) return; document.querySelectorAll('[data-email-support]').forEach(a=>a.href='mailto:'+data.support_email); document.querySelectorAll('[data-support-contact]').forEach(target=>{target.textContent=isEnglishHome ? 'You can also email us at ' : 'Vous pouvez aussi nous écrire : '; const a=document.createElement('a');a.href='mailto:'+data.support_email;a.textContent=data.support_email;target.append(a);});}).catch(()=>{});
let gallery=[];
const roleLinks = new Map(Object.entries({
  "villageois": "villageois",
  "loup-garou": "loup-garou",
  "voyante": "voyante",
  "sorciere": "sorciere",
  "chasseur": "chasseur",
  "petite-fille": "petite-fille",
  "voleur-metamorphe": "voleur-metamorphe",
  "cupidon": "cupidon",
  "salvateur": "salvateur",
  "ancien": "ancien",
  "bouc-emissaire": "bouc-emissaire",
  "grand-mechant-loup": "grand-mechant-loup",
  "loup-blanc": "loup-blanc",
  "pere-des-loups": "pere-des-loups",
  "idiot-du-village": "idiot-du-village",
  "joueur-de-flute": "joueur-de-flute",
  "ange": "ange",
  "deux-soeurs": "deux-soeurs",
  "sulfuron-le-fourbe": "sulfuron-le-fourbe",
  "salvateur-gardien": "salvateur",
  "grand-mechant-loup-alpha": "grand-mechant-loup",
  "loup-blanc-solitaire": "loup-blanc",
  "sulfuron": "sulfuron-le-fourbe",
  "metamorphe": "voleur-metamorphe",
  "voleur": "voleur-metamorphe"
}));
function renderGallery(edition='classic'){
  const container=$('#gallery-cards'); if (!container) return; container.replaceChildren();
  const cards=gallery.filter(c=>c.edition===edition);
  if (!cards.length){const p=document.createElement('p');p.textContent=(isEnglishHome ? 'Artwork for this edition is coming soon.' : 'Les visuels de cette édition seront présentés prochainement.');container.append(p);return;}
  for(const card of cards){const article=document.createElement('article');article.className='gallery-card';const img=document.createElement('img');img.src=card.image_url;img.alt=isEnglishHome ? localized(card.title)+" card" : "Carte "+card.title;img.loading='lazy';img.width=230;img.height=345;const h=document.createElement('h3');h.textContent=localized(card.title);const p=document.createElement('p');p.textContent=localized(card.description);const small=document.createElement('small');small.textContent=localized(card.role_name);const key=card.role_name.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/^(le|la|les) /,'').replace(/œ/g,'oe').replace(/[^a-z0-9]+/g,'-');
    const slug=roleLinks.get(key);
    const link=document.createElement('a');
    link.href=(isEnglishHome ? '/en/roles' : '/roles') + (slug ? '/'+slug : '');
    if (slug && ['intense','horror'].includes(edition)) link.hash=edition;
    link.append(img);
    article.append(link,small,h,p);container.append(article);}
}
if($('#gallery-cards')) fetch('/gallery/cards').then(r=>{if(!r.ok)throw Error();return r.json();}).then(data=>{gallery=data.cards;renderGallery();}).catch(()=>{$('#gallery-cards').textContent=(isEnglishHome ? 'The gallery is temporarily unavailable. Please try again later.' : 'La galerie est momentanément indisponible. Réessayez plus tard.');});
document.querySelectorAll('[data-edition]').forEach(button=>button.addEventListener('click',()=>{document.querySelectorAll('[data-edition]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));renderGallery(button.dataset.edition);}));

// Same visible publications as the game. All announcement text stays plain text.
let announcements = [], announcementsLimit = 3, announcementsLoading = false;
function renderAnnouncements() {
  const list = $('#announcements-list'); if (!list) return;
  list.replaceChildren();
  if (!announcements.length) {
    const empty = document.createElement('p'); empty.textContent = (isEnglishHome ? 'No news yet. Check back soon!' : 'Le conseil n’a pas encore publié d’annonce. Revenez bientôt !'); list.append(empty);
  }
  for (const item of announcements.slice(0, announcementsLimit)) {
    const article = document.createElement('article'); article.className = 'announcement-card'; article.id = 'annonce-' + Number(item.id);
    const date = new Date(Number(item.published) * 1000);
    if (Number.isFinite(date.getTime())) {
      const time = document.createElement('time'); time.dateTime = date.toISOString();
      time.textContent = (isEnglishHome ? 'Published on ' : 'Publié le ') + new Intl.DateTimeFormat(isEnglishHome ? 'en-GB' : 'fr-FR', {day:'numeric',month:'long',year:'numeric'}).format(date); article.append(time);
    }
    const title = document.createElement('h3');
    const link = document.createElement('a');
    link.href = '/actualites/' + Number(item.id);
    link.textContent = item.title;
    title.append(link);
    if(Array.isArray(item.images)){const gallery=document.createElement('div');gallery.style.cssText='display:flex;gap:12px;overflow:auto';for(const url of item.images){if(!url.startsWith('/')||url.startsWith('//'))continue;const image=document.createElement('img');image.src=url;image.alt=item.title;image.loading='lazy';image.style.cssText='width:130px;height:185px;object-fit:contain;border-radius:10px';gallery.append(image);}article.append(gallery);}
    const body = item.body; const preview = document.createElement('p');
    preview.textContent = body.length > 280 ? body.slice(0,280) + '…' : body; article.append(title, preview);
    if (body.length > 280) {
      const details = document.createElement('details'); const summary = document.createElement('summary'); summary.textContent = (isEnglishHome ? 'Read full announcement' : 'Lire l’annonce complète');
      const full = document.createElement('p'); full.textContent = body; details.append(summary, full); article.append(details);
    }
    list.append(article);
  }
  $('#announcements-more').hidden = announcements.length <= announcementsLimit;
}
async function loadAnnouncements({quiet=false}={}) {
  const list = $('#announcements-list'); if (!list || announcementsLoading) return;
  announcementsLoading = true; list.setAttribute('aria-busy','true'); $('#announcements-refresh').disabled = true;
  try {
    const response = await fetch('/community/info', {cache:'no-store', signal:AbortSignal.timeout(15000)});
    if (!response.ok) throw Error('Announcements unavailable');
    const data = await response.json(); if (!Array.isArray(data.announcements)) throw Error('Invalid announcements');
    announcements = data.announcements.filter(item => item.kind === 'announcement' && typeof item.title === 'string' && typeof item.body === 'string')
      .sort((a,b) => Number(b.published)-Number(a.published) || Number(b.id)-Number(a.id));
    renderAnnouncements();
  } catch {
    if (!quiet || !list.querySelector('.announcement-card')) {
      list.replaceChildren(); const error = document.createElement('p'); error.textContent = (isEnglishHome ? 'News is temporarily unavailable. Select Refresh news to try again.' : 'Les annonces sont momentanément indisponibles. Utilisez « Actualiser les annonces » pour réessayer.'); list.append(error);
    }
  } finally {
    announcementsLoading = false; list.setAttribute('aria-busy','false'); $('#announcements-refresh').disabled = false;
  }
}
if ($('#announcements-list')) {
  loadAnnouncements();
  $('#announcements-refresh').addEventListener('click', () => loadAnnouncements());
  $('#announcements-more').addEventListener('click', () => {announcementsLimit += 3; renderAnnouncements();});
  setInterval(() => {if (!document.hidden) loadAnnouncements({quiet:true});}, 60000);
}

async function loadFaq() {
  const list = $('#faq-list'); if (!list) return;
  try {
    const response = await fetch('/community/info', {cache:'no-store', signal:AbortSignal.timeout(15000)});
    if (!response.ok) throw Error('FAQ unavailable');
    const data = await response.json();
    const items = Array.isArray(data.faq) ? data.faq.filter(item => item.kind === 'faq' && typeof item.title === 'string' && typeof item.body === 'string') : [];
    list.replaceChildren();
    if (!items.length) { const p=document.createElement('p'); p.textContent=(isEnglishHome ? 'The FAQ will be available soon.' : 'La FAQ sera bientôt disponible.'); list.append(p); }
    for (const item of items) {
      const details=document.createElement('details'); details.className='faq-item';
      const summary=document.createElement('summary'); summary.textContent=localized(item.title);
      const answer=document.createElement('p'); answer.textContent=localized(item.body);
      details.append(summary,answer); list.append(details);
    }
  } catch {
    list.replaceChildren(); const p=document.createElement('p'); p.textContent=(isEnglishHome ? 'The FAQ is temporarily unavailable. Please try again later.' : 'La FAQ est momentanément indisponible. Réessayez dans quelques instants.'); list.append(p);
  } finally { list.setAttribute('aria-busy','false'); }
}
if ($('#faq-list')) loadFaq();
