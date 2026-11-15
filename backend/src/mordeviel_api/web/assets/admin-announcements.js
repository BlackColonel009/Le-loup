// Shared publication and email endpoints with the native application.
// Only draft text is persisted; credentials remain in memory in admin.js.
let announcementEditing = null, announcementDraftLoaded = false;
let announcementWorking = false;
let announcementImages = [];
let adminAnnouncements = [], announcementLimit = 3;
const announcementImagePreviews = new Map();
function renderAnnouncementImages() {
  const root=$('#announcement-images'); root.replaceChildren();
  for(const url of announcementImages) {
    const button=document.createElement('button');button.type='button';button.title='Retirer cette carte';
    const image=document.createElement('img');image.src=announcementImagePreviews.get(url)||url;image.alt='Carte jointe · cliquer pour retirer';image.style.cssText='width:90px;height:130px;object-fit:contain';
    button.append(image);button.onclick=()=>{announcementImages=announcementImages.filter(x=>x!==url);renderAnnouncementImages();saveAnnouncementDraft();};root.append(button);
  }
}
let announcementAccountId = null, announcementAccountRequest = null;
async function ensureAnnouncementAccount() {
  if (announcementAccountId !== null) return;
  if (!announcementAccountRequest) {
    const token = adminToken;
    announcementAccountRequest = api('/community/profile', undefined, token, 'GET').then(user => {
      if (token !== adminToken) throw Error('Session modifiée. Reconnectez-vous.');
      if (user.role !== 'admin' || !Number.isInteger(user.id)) throw Error('Compte administrateur indisponible.');
      announcementAccountId = user.id;
    }).finally(() => { announcementAccountRequest = null; });
  }
  await announcementAccountRequest;
}
const announcementMessage = (text, error=false) => setMessage(text, error, '#announcement-status');
const draftPrefix = () => 'mordeviel.announcement.' + announcementAccountId + '.';
const draftKey = () => draftPrefix() + (announcementEditing ?? 'new');
function saveAnnouncementDraft() {
  if (!adminToken || announcementWorking) return;
  if (announcementAccountId === null) {
    ensureAnnouncementAccount().then(saveAnnouncementDraft).catch(() => {
      $('#announcement-draft-status').textContent = 'Brouillon non sauvegardé : actualisez la session. Le texte reste dans ce formulaire.';
    });
    return;
  }
  try {
    if (!$('#announcement-title').value && !$('#announcement-body').value) {
      localStorage.removeItem(draftKey());
      return;
    }
    localStorage.setItem(draftKey(), JSON.stringify({
      id: announcementEditing, title: $('#announcement-title').value,
      body: $('#announcement-body').value,
      images: announcementImages,
    }));
    localStorage.setItem(draftPrefix() + 'last', String(announcementEditing ?? 'new'));
    $('#announcement-draft-status').textContent = 'Brouillon enregistré dans ce navigateur, sans publication.';
  } catch (_) {
    $('#announcement-draft-status').textContent = 'Stockage local indisponible : gardez cette page ouverte pour conserver le texte.';
  }
}
function openAnnouncementEditor(item=null) {
  announcementEditing = item?.id ?? null;
  let draft;
  try { draft = JSON.parse(localStorage.getItem(draftKey()) || 'null'); } catch (_) {}
  $('#announcement-title').value = draft?.title ?? item?.title ?? '';
  $('#announcement-body').value = draft?.body ?? item?.body ?? '';
  announcementImages = [...(draft?.images ?? item?.images ?? [])];renderAnnouncementImages();
  $('#announcement-editor-title').textContent = item ? 'Modifier une annonce publiée' : 'Nouvelle annonce';
  $('#announcement-form button[type=submit]').textContent = item ? 'Enregistrer sur le site et dans le jeu' : 'Publier sur le site et dans le jeu';
  $('#announcement-draft-status').textContent = draft ? 'Brouillon restauré. Aucun changement publié.' : 'Les brouillons restent dans ce navigateur, sans être publiés.';
}
async function announcementAction(work) {
  if (announcementWorking || !adminToken) return;
  announcementWorking = true;
  const buttons = [...$('#announcements-admin').querySelectorAll('button,input,textarea')];
  buttons.forEach(b => b.disabled = true);
  try { await work(); }
  catch (error) { announcementMessage(error.message || 'Connexion indisponible. Votre brouillon est conservé.', true); }
  finally { announcementWorking = false; buttons.forEach(b => b.disabled = false); }
}
async function loadAnnouncementsAdmin() {
  await ensureAnnouncementAccount();
  const data = await api('/community/info', undefined, adminToken, 'GET');
  const items = [...(data.announcements || [])].sort((a,b)=>b.published-a.published||b.id-a.id);
  adminAnnouncements = items;
  if (!announcementDraftLoaded) {
    announcementDraftLoaded = true;
    let last;
    try { last = localStorage.getItem(draftPrefix() + 'last'); } catch (_) {}
    openAnnouncementEditor(items.find(item => String(item.id) === last) || null);
  }
  renderAdminAnnouncements();
}
function renderAdminAnnouncements() {
  const query=$('#announcement-search').value.trim().toLocaleLowerCase('fr');
  const items=adminAnnouncements.filter(item=>!query||(item.title+' '+item.body).toLocaleLowerCase('fr').includes(query));
  const list = $('#admin-announcements'); list.replaceChildren();
  if (!items.length) { const p=document.createElement('p'); p.textContent=query?'Aucune annonce ne correspond à cette recherche.':'Aucune annonce publiée.'; list.append(p); }
  for (const item of items.slice(0,announcementLimit)) {
    const article=document.createElement('article'); article.className='admin-entry announcement-admin-entry';
    const content=document.createElement('div');
    const title=document.createElement('h3'); title.textContent=item.title;
    const text=document.createElement('p'); text.className='announcement-admin-body';
    text.textContent=item.body.length>220?item.body.slice(0,220).trimEnd()+'…':item.body;
    let full;
    if(item.body.length>220){
      full=document.createElement('details');full.className='announcement-admin-full';
      const summary=document.createElement('summary');summary.textContent='Lire l’annonce complète';
      const body=document.createElement('p');body.className='announcement-admin-body';body.textContent=item.body;
      full.append(summary,body);
    }
    const date=document.createElement('p'); date.textContent='Publiée le '+new Date(item.published*1000).toLocaleString('fr-FR');
    const edit=document.createElement('button'); edit.type='button'; edit.className='text-button'; edit.textContent='Modifier';
    edit.onclick=()=>{if(announcementWorking)return;saveAnnouncementDraft();openAnnouncementEditor(item);$('#announcement-form').scrollIntoView({block:'start'});$('#announcement-title').focus({preventScroll:true});};
    const email=document.createElement('button'); email.type='button'; email.className='text-button'; email.textContent='Envoyer / suivre les emails';
    email.onclick=()=>announcementAction(async()=>{
      const state=await api('/community/admin/content/'+item.id+'/email',undefined,adminToken,'GET');
      const d=state.deliveries;
      if (!confirm('Annonce publiée : « '+item.title+' »\nEnvoyés : '+(d.sent||0)+' · En attente : '+(d.pending||0)+' · Échecs : '+(d.failed||0)+' · Annulés : '+(d.cancelled||0)+'\n\nEnvoyer cette version aux comptes vérifiés et abonnés ? Le thème des rappels sera utilisé. Aucun doublon ni nouvelle tentative automatique des échecs.')) return;
      const result=await api('/community/admin/content/'+item.id+'/email',{},adminToken,'POST');
      announcementMessage(result.already_queued ? 'Cette version est déjà programmée : aucun nouvel envoi créé.' : result.queued+' email(s) mis en attente. La publication reste visible sur le site et dans le jeu.');
    });
    const hide=document.createElement('button'); hide.type='button'; hide.className='text-button'; hide.textContent='Masquer du site et du jeu';
    hide.onclick=()=>announcementAction(async()=>{
      if(!confirm('Masquer « '+item.title+' » sur le site et dans le jeu ? Les emails déjà envoyés ne peuvent pas être rappelés.'))return;
      await api('/community/admin/content/'+item.id,undefined,adminToken,'DELETE');
      if(announcementEditing===item.id)openAnnouncementEditor();
      await loadAnnouncementsAdmin(); announcementMessage('Annonce masquée sur le site et dans le jeu.');
    });
    const actions=document.createElement('div');actions.className='admin-entry-actions';actions.append(edit,email,hide);
    content.append(title,date,text);if(full)content.append(full);content.append(actions);article.append(content);list.append(article);
  }
  updateAdminListControls('announcement',items.length,announcementLimit,3,'annonces');
  if(query)$('#announcement-count').textContent+=' · '+adminAnnouncements.length+' au total';
}
$('#announcement-search').addEventListener('input',()=>{announcementLimit=3;renderAdminAnnouncements();});
$('#announcement-more').addEventListener('click',()=>{announcementLimit+=3;renderAdminAnnouncements();});
$('#announcement-less').addEventListener('click',()=>{announcementLimit=3;renderAdminAnnouncements();$('#announcement-count').scrollIntoView({block:'center'});$('#announcement-more').focus({preventScroll:true});});
$('#announcement-form').addEventListener('submit',event=>{
  event.preventDefault();saveAnnouncementDraft();
  announcementAction(async()=>{
    const title=$('#announcement-title').value.trim(),body=$('#announcement-body').value.trim();
    if(!title||!body)throw Error('Titre et texte requis.');
    const oldKey=draftKey(),id=announcementEditing;
    await api('/community/admin/content'+(id===null?'':'/'+id),{kind:'announcement',title,body,images:announcementImages},adminToken,id===null?'POST':'PUT');
    // Reset only after confirmed publication; email remains a separate action.
    try { localStorage.removeItem(oldKey); localStorage.removeItem(draftPrefix()+'last'); } catch (_) {}
    openAnnouncementEditor();
    if(id===null){announcementLimit=3;$('#announcement-search').value='';}
    announcementMessage('Annonce publiée sur le site et dans le jeu. Utilisez « Envoyer / suivre les emails » pour sa diffusion par mail.');
    try { await loadAnnouncementsAdmin(); }
    catch (_) { announcementMessage('Annonce enregistrée. Impossible d’actualiser la liste : utilisez Actualiser les annonces.',true); }
  });
});
for(const id of ['#announcement-title','#announcement-body'])$(id).addEventListener('input',saveAnnouncementDraft);
$('#announcement-new').onclick=()=>{saveAnnouncementDraft();openAnnouncementEditor();$('#announcement-title').focus();};
$('#announcement-discard').onclick=()=>{
  if(!confirm('Effacer ce brouillon ? Une annonce déjà publiée restera inchangée.'))return;
  try{localStorage.removeItem(draftKey());localStorage.removeItem(draftPrefix()+'last');}catch(_){}
  announcementEditing=null;$('#announcement-form').reset();openAnnouncementEditor();
};
$('#announcement-refresh').onclick=()=>announcementAction(loadAnnouncementsAdmin);
$('#announcement-files').onchange=()=>announcementAction(async()=>{
  const files=[...$('#announcement-files').files];
  if(files.length+announcementImages.length>8)throw Error('8 images maximum par annonce.');
  for(const file of files){
    if(file.size>4*1024*1024)throw Error('Chaque carte doit peser moins de 4 Mo.');
    const encoded=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=reject;reader.readAsDataURL(file);});
    const result=await api('/community/admin/content-images',{image_base64:encoded},adminToken,'POST');
    announcementImages.push(result.url);
    announcementImagePreviews.set(result.url,URL.createObjectURL(file));
  }
  $('#announcement-files').value=''; renderAnnouncementImages();
  announcementMessage('Cartes ajoutées au brouillon. Publiez pour les rendre visibles.');
});
$('#announcement-gallery').onclick=()=>announcementAction(async()=>{
  const data=await api('/gallery/cards',undefined,adminToken,'GET');
  const dialog=document.createElement('dialog');dialog.style.cssText='max-width:90vw;max-height:80vh;overflow:auto;background:#171e27;color:#f4dfb5';
  const close=document.createElement('button');close.textContent='Terminer';close.onclick=()=>{dialog.close();dialog.remove();renderAnnouncementImages();saveAnnouncementDraft();};dialog.append(close);
  for(const card of data.cards){const button=document.createElement('button');button.type='button';button.style.margin='8px';const img=document.createElement('img');img.src=card.image_url;img.alt=card.title;img.style.cssText='width:90px;height:130px;object-fit:contain';button.append(img);button.title=card.title+' · '+card.edition;button.onclick=()=>{if(announcementImages.includes(card.image_url)){announcementImages=announcementImages.filter(x=>x!==card.image_url);button.style.opacity='1';}else if(announcementImages.length<8){announcementImages.push(card.image_url);button.style.opacity='.4';}};dialog.append(button);}
  document.body.append(dialog);dialog.showModal();
});
$('#logout').addEventListener('click',()=>{
  announcementDraftLoaded=false;announcementEditing=null;announcementAccountId=null;
  adminAnnouncements=[];announcementLimit=3;$('#announcement-search').value='';
  $('#announcement-form').reset();$('#admin-announcements').replaceChildren();
  announcementMessage('');$('#announcement-draft-status').textContent='Les brouillons restent dans ce navigateur, sans être publiés.';
});
