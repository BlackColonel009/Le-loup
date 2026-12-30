// Credentials stay in memory; no localStorage, cookie or URL tokens.
let adminToken=null, verification=null, editing=null, adminCards=[];
let cardsLimit=6, trialsLimit=5;
const adminStatus=(text,error=false)=>setMessage(text,error,'#admin-status');
function setAdminSection(id){
  if(!document.getElementById(id)?.matches('[data-admin-panel]'))return;
  document.querySelectorAll('[data-admin-panel]').forEach(panel=>panel.hidden=panel.id!==id);
  document.querySelectorAll('[data-admin-section]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.adminSection===id)));
}
document.querySelectorAll('[data-admin-section]').forEach(button=>button.addEventListener('click',()=>{
  setAdminSection(button.dataset.adminSection);
  document.getElementById(button.dataset.adminSection).scrollIntoView({block:'start'});
}));
function updateAdminListControls(prefix,total,limit,step,label){
  $('#'+prefix+'-count').textContent=Math.min(total,limit)+' sur '+total+' '+label;
  const more=$('#'+prefix+'-more');more.hidden=limit>=total;
  more.textContent='Afficher plus +';more.setAttribute('aria-label','Afficher '+Math.min(step,Math.max(0,total-limit))+' '+label+' supplémentaires');
  $('#'+prefix+'-less').hidden=limit<=step||total<=step;
}
function logout(){adminToken=null;window.dispatchEvent(new Event("admin-logout"));verification=null;editing=null;adminCards=[];cardsLimit=6;trialsLimit=5;setAdminSection('announcements-admin');$('#admin-cards').replaceChildren();$('#admin-dashboard').hidden=true;$('#admin-login').hidden=false;$('#login-form').hidden=false;$('#verify-form').hidden=true;$('#password').value='';$('#verify-code').value='';$('#card-form').reset();$('#download-form').reset();$('#download-status').textContent='';adminStatus('Session fermée.');}
function showSource(){
  const hosted=$('#download-mode').value==='hosted';
  $('#hosted-fields').hidden=!hosted;
  $('#external-fields').hidden=hosted;
}
$('#download-mode').addEventListener('change',showSource);
async function loadAdmin(){
  await loadAnnouncementsAdmin();
  await loadCollectionAdmin();
  const mail=await api('/community/admin/mail-schedule',undefined,adminToken,'GET');
  fillMail(mail);
  const data=await api('/community/admin/site/cards',undefined,adminToken,'GET');adminCards=data.cards;
  const download=await api('/community/admin/site/download',undefined,adminToken,'GET');
  $('#download-mode').value=download.download_mode||'external';
  const files=$('#download-apk');
  files.replaceChildren(new Option('Choisir un APK',''));
  for(const f of (download.apks||[]).sort((a,b)=>b.date-a.date)){
    files.add(new Option(new Date(f.date*1000).toLocaleString('fr-FR')+' · '+(f.size/1e6).toFixed(1)+' Mo · '+f.hash.slice(0,12),f.hash));
  }
  files.value=download.download_apk||'';
  showSource();
  $('#download-url').value=download.download_url;$('#download-version').value=download.download_version;$('#download-enabled').checked=download.download_enabled;
  $('#admin-login').hidden=true;$('#admin-dashboard').hidden=false;
  renderAdminCards();
}
function renderAdminCards(){
  const list=$('#admin-cards');list.replaceChildren();
  if(!adminCards.length){const empty=document.createElement('p');empty.textContent='Aucune carte dans le catalogue.';list.append(empty);}
  for(const card of adminCards.slice(0,cardsLimit)){const row=document.createElement('article');row.className='admin-entry';
    if(card.published){const img=document.createElement('img');img.src=card.image_url;img.alt=card.title;img.loading='lazy';row.append(img);}
    const details=document.createElement('div');const h=document.createElement('h3');h.textContent=card.title;const p=document.createElement('p');p.textContent=card.edition+' · '+(card.published?'Publiée':'Masquée');
    const edit=document.createElement('button');edit.type='button';edit.className='text-button';edit.textContent='Modifier';edit.addEventListener('click',()=>editCard(card));
    const remove=document.createElement('button');remove.type='button';remove.className='text-button';remove.textContent='Supprimer';remove.addEventListener('click',()=>{if(confirm('Supprimer cette carte de la vitrine ?'))busy($('#card-form'),async()=>{await api('/community/admin/site/cards/'+card.id,undefined,adminToken,'DELETE');if(editing===card.id)resetEditor();await loadAdmin();adminStatus('Carte retirée de la vitrine.');},'#admin-status');});
    details.append(h,p,edit,remove);row.append(details);list.append(row);
  }
  updateAdminListControls('cards',adminCards.length,cardsLimit,6,'cartes');
}
$('#cards-more').addEventListener('click',()=>{cardsLimit+=6;renderAdminCards();});
$('#cards-less').addEventListener('click',()=>{cardsLimit=6;renderAdminCards();$('#cards-count').scrollIntoView({block:'center'});$('#cards-more').focus({preventScroll:true});});
function fillMail(mail){
  $('#mail-enabled').checked=mail.enabled;$('#mail-days').value=mail.interval_days;
  $('#mail-subject').value=mail.subject;$('#mail-phrases').value=mail.phrases.join('\n');
  $('#mail-next').textContent=(mail.enabled?'Prochain envoi : '+new Date(mail.next_due*1000).toLocaleString('fr-FR'):'Envois suspendus')+' · Envoyés : '+(mail.deliveries.sent||0)+' · Échecs : '+(mail.deliveries.failed||0)+' · En attente : '+(mail.deliveries.pending||0);
}
$('#mail-form').addEventListener('submit',event=>{event.preventDefault();busy(event.target,async()=>{
  const mail=await api('/community/admin/mail-schedule',{enabled:$('#mail-enabled').checked,interval_days:Number($('#mail-days').value),subject:$('#mail-subject').value.trim(),phrases:$('#mail-phrases').value.split('\n').map(p=>p.trim()).filter(Boolean)},adminToken,'PUT');fillMail(mail);setMessage('Planning enregistré.',false,'#mail-status');
},'#mail-status');});
$('#login-form').addEventListener('submit',event=>{event.preventDefault();busy(event.target,async()=>{
  const data=await api('/community/login',{nickname:$('#nickname').value.trim(),password:$('#password').value});$('#password').value='';
  if(data.user.role!=='admin')throw Error('Cet espace est réservé aux administrateurs.');
  adminToken=data.token;
  if(data.verification_required){verification=data.challenge_id;$('#login-form').hidden=true;$('#verify-form').hidden=false;adminStatus('Un code a été envoyé à ton adresse email.');$('#verify-code').focus();return;}
  try{await loadAdmin();adminStatus('Connexion administrateur réussie.');}catch(e){logout();throw e;}
},'#admin-status');});
$('#verify-form').addEventListener('submit',event=>{event.preventDefault();busy(event.target,async()=>{await api('/community/email/verify',{challenge_id:verification,code:$('#verify-code').value.trim()},adminToken);$('#verify-code').value='';await loadAdmin();adminStatus('Adresse vérifiée.');},'#admin-status');});
function resetEditor(){editing=null;$('#card-form').reset();$('#editor-title').textContent='Ajouter une carte';}
function editCard(card){editing=card.id;$('#title').value=card.title;$('#role').value=card.role_name;$('#edition').value=card.edition;$('#description').value=card.description;$('#position').value=card.position;$('#published').checked=card.published;$('#image').value='';$('#editor-title').textContent='Modifier la carte';$('#card-form').scrollIntoView({behavior:'smooth',block:'start'});$('#title').focus();}
$('#new-card').addEventListener('click',resetEditor);
$('#logout').addEventListener('click',async()=>{const token=adminToken;logout();try{await api('/community/logout',{},token);}catch{}});
$('#card-form').addEventListener('submit',event=>{event.preventDefault();busy(event.target,async()=>{
  const body={title:$('#title').value.trim(),role_name:$('#role').value.trim(),edition:$('#edition').value,description:$('#description').value.trim(),position:Number($('#position').value),published:$('#published').checked};
  const file=$('#image').files[0];if(!editing&&!file)throw Error('Choisis une image pour cette nouvelle carte.');
  if(file){if(file.size>4*1024*1024)throw Error('Image trop lourde : 4 Mo maximum.');body.image_base64=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=()=>reject(Error('Lecture de l’image impossible.'));reader.readAsDataURL(file);});}
  await api('/community/admin/site/cards'+(editing?'/'+editing:''),body,adminToken,editing?'PUT':'POST');resetEditor();await loadAdmin();adminStatus('Carte enregistrée. La vitrine est à jour.');
},'#admin-status');});
window.addEventListener('pagehide',logout);

$('#download-form').addEventListener('submit',event=>{
  event.preventDefault();busy(event.target,async()=>{
    const data=await api('/community/admin/site/download',{
      download_mode:$('#download-mode').value,
      download_apk:$('#download-apk').value,
      download_url:$('#download-url').value.trim(),
      download_version:$('#download-version').value.trim(),
      download_enabled:$('#download-enabled').checked
    },adminToken,'PUT');
    setMessage(data.download_enabled ? 'Version publiée : la vitrine et l’alerte de mise à jour Android utilisent maintenant ce lien.' : 'Lien enregistré. Les téléchargements et l’alerte de mise à jour sont désactivés.',false,'#download-status');
  },'#download-status');
});

// Account collections: price null means no claim, independent of temporary free access.
let collectionAdmin = null;
const selection = id => [...$(id).selectedOptions].map(o=>o.value);
function collectionOptions(select, products, selected=[]){
  select.replaceChildren();
  for(const p of products){const option=document.createElement('option');option.value=p.id;option.textContent=p.title+' · '+p.theme+' · '+p.kind;option.selected=selected.includes(p.id);select.append(option);}
}
function fillCollectionProduct(){
  const p=collectionAdmin.products.find(p=>p.id===$('#collection-product').value);if(!p)return;
  $('#collection-price').value=p.price_minor??'';$('#collection-currency').value=p.currency;
  $('#collection-coins').value=p.coin_price??'';$('#collection-coins').disabled=p.coin_minimum==null;
  $('#collection-coins').min=p.coin_minimum??0;
  $('#collection-coins-help').textContent=p.coin_minimum==null?'Cet article n’est pas proposé en Lunes d’or.':'Minimum : '+p.coin_minimum+' Lunes d’or. Les offres de la boutique changent à minuit UTC ; les achats sont définitifs.';
  $('#collection-visible').checked=!!p.visible;$('#collection-shop').checked=!!p.shop;$('#collection-collector').checked=!!p.collector;
  collectionOptions($('#collection-bonus'),collectionAdmin.products.filter(v=>v.id!==p.id&&v.theme!=='classic'),p.bonus);
}
async function loadCollectionAdmin(){
  const old=$('#collection-product').value;
  collectionAdmin=await api('/community/admin/collection',undefined,adminToken,'GET');
  $('#collection-days').value=collectionAdmin.free_days_configured;
  $('#collection-duration').textContent='Disponible gratuitement jusqu’au '+collectionAdmin.free_until+' · '+collectionAdmin.free_days_remaining+' jours restants (UTC).';
  $('#collection-restrictions').textContent=collectionAdmin.free_access?'Activer les restrictions — test':'Rétablir l’accès gratuit';
  $('#collection-restrictions').setAttribute('aria-pressed',String(!collectionAdmin.free_access));
  const products=collectionAdmin.products.filter(p=>p.theme!=='classic');
  collectionOptions($('#collection-product'),products);if(products.some(p=>p.id===old))$('#collection-product').value=old;
  fillCollectionProduct();
  $('#collection-day').value=collectionAdmin.day;
  collectionOptions($('#collection-daily'),products.filter(p=>p.visible&&p.collector),collectionAdmin.daily_ids);
  $('#collection-start').value=collectionAdmin.day;$('#collection-end').value=collectionAdmin.day;
  collectionOptions($('#collection-trial-products'),products);
  renderAdminTrials();
}
function renderAdminTrials(){
  const list=$('#collection-trials');list.replaceChildren();
  const trials=collectionAdmin?.trials||[];
  if(!trials.length){const empty=document.createElement('p');empty.textContent='Aucun essai programmé.';list.append(empty);}
  for(const t of trials.slice(0,trialsLimit)){const row=document.createElement('p');row.className='admin-trial';row.textContent=t.title+' · '+t.starts+' → '+t.ends+' · '+(t.products.length?t.products.length+' produits':'Tous les produits');const remove=document.createElement('button');remove.type='button';remove.className='text-button';remove.textContent='Supprimer cet essai';remove.addEventListener('click',()=>busy(row,async()=>{await api('/community/admin/collection/trials/'+t.id,undefined,adminToken,'DELETE');await loadCollectionAdmin();},'#collection-status'));row.append(remove);list.append(row);}
  updateAdminListControls('trials',trials.length,trialsLimit,5,'essais');
}
$('#trials-more').addEventListener('click',()=>{trialsLimit+=5;renderAdminTrials();});
$('#trials-less').addEventListener('click',()=>{trialsLimit=5;renderAdminTrials();$('#trials-count').scrollIntoView({block:'center'});$('#trials-more').focus({preventScroll:true});});
$('#collection-product').addEventListener('change',fillCollectionProduct);
$('#collection-duration-form').addEventListener('submit',event=>{event.preventDefault();busy(event.target,async()=>{await api('/community/admin/collection/settings',{free_access:collectionAdmin.free_access,free_days:Number($('#collection-days').value)},adminToken,'PUT');await loadCollectionAdmin();setMessage('Durée gratuite enregistrée.',false,'#collection-status');},'#collection-status');});
$('#collection-restrictions').addEventListener('click',event=>busy(event.target,async()=>{
  await api('/community/admin/collection/settings',{free_access:!collectionAdmin.free_access},adminToken,'PUT');await loadCollectionAdmin();setMessage(collectionAdmin.free_access?'Accès gratuit rétabli.':'Restrictions de test actives. Actualise la collection dans l’application pour voir les verrous animés.',false,'#collection-status');
},'#collection-status'));
$('#collection-product-form').addEventListener('submit',event=>{event.preventDefault();busy(event.target,async()=>{
  const raw=$('#collection-price').value;
  const coins=$('#collection-coins').value;
  await api('/community/admin/collection/products/'+$('#collection-product').value,{price_minor:raw===''?null:Number(raw),...(!$('#collection-coins').disabled?{coin_price:coins===''?null:Number(coins)}:{}),currency:$('#collection-currency').value,visible:$('#collection-visible').checked,shop:$('#collection-shop').checked,collector:$('#collection-collector').checked,bonus:selection('#collection-bonus')},adminToken,'PUT');await loadCollectionAdmin();setMessage('Produit et bonus enregistrés.',false,'#collection-status');
},'#collection-status');});
$('#collection-daily-form').addEventListener('submit',event=>{event.preventDefault();busy(event.target,async()=>{
  await api('/community/admin/collection/daily',{day:$('#collection-day').value,products:selection('#collection-daily')},adminToken,'PUT');await loadCollectionAdmin();setMessage('Offres du Collectionneur enregistrées.',false,'#collection-status');
},'#collection-status');});
$('#collection-trial-form').addEventListener('submit',event=>{event.preventDefault();busy(event.target,async()=>{
  await api('/community/admin/collection/trials',{title:$('#collection-trial-title').value.trim(),starts:$('#collection-start').value,ends:$('#collection-end').value,products:selection('#collection-trial-products'),enabled:true},adminToken,'POST');await loadCollectionAdmin();setMessage('Essai programmé.',false,'#collection-status');
},'#collection-status');});
