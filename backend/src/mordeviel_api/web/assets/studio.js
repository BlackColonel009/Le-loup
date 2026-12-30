(() => {
  const root = '/community/admin/chronicles';
  const el = id => document.getElementById('journal-' + id);
  let items=[], current=null, lang='fr', limit=6, dirty=false, timer, pending, busy=false;
  const urls = new Map();
  const status = (msg, error=false) => setMessage(msg,error,'#journal-result');
  const call = async (path, data) => {
    const token=adminToken;
    if (!token) throw Error('Reconnecte-toi.');
    const out=await api(root+path,data,token,data===undefined?'GET':'POST');
    if (token!==adminToken) throw Error('Session terminée.');
    return out;
  };
  const node = (tag,text) => {
    const n=document.createElement(tag); n.textContent=text; return n;
  };
  const date = t => new Date(t*1000).toLocaleString('fr-FR');
  const state = r => r.due?'Programmée':r.published?'En ligne':'Brouillon';
  async function picture(img,src) {
    img.hidden=!src;
    img.removeAttribute('src');
    img.dataset.path=src;
    if(!src)return;
    if(src.startsWith('/chronicle-images/')){
      const token=adminToken;
      if(!urls.has(src)){
        const res=await fetch(root+'/images/'+src.split('/').pop(),{headers:{Authorization:'Bearer '+token}});
        if(!res.ok) throw Error('Illustration indisponible.');
        const blob=await res.blob();
        if(token!==adminToken)return;
        urls.set(src,URL.createObjectURL(blob));
      }
      if(img.dataset.path===src)img.src=urls.get(src);
    } else if(/^\/site-assets\/(?:role-[a-z-]+\.webp|logo\.png)$/.test(src))img.src=src;
  }
  function render(){
    el('stats').replaceChildren(...['En ligne','Brouillon','Programmée'].map(label=>{
      const div=node('div',label);
      div.prepend(node('strong',items.filter(r=>state(r)===label).length));
      return div;
    }));
    const list=el('list'), q=el('search').value.toLowerCase(), f=el('filter').value;
    const matches=items.filter(r=>(!f||state(r)===f)&&
      [r.article.fr.title,r.article.en.title].some(t=>t.toLowerCase().includes(q)));
    list.replaceChildren();
    if(!matches.length)list.append(node('p','Aucune chronique trouvée.'));
    for(const r of matches.slice(0,limit)){
      const row=node('div','');row.className='journal-row';
      const img=node('img','');img.alt='';
      picture(img,r.article.cover||'/site-assets/logo.png').catch(()=>img.hidden=true);
      const title=node('div','');
      title.append(node('small',el('category').options[r.article.category].text),
        node('h3',r.article.fr.title||r.article.en.title||'Sans titre'));
      if(r.error)title.append(node('p',r.error));
      const badge=node('span',r.error?'À vérifier':state(r)+(r.due?' · '+date(r.due):r.dirty&&r.published?' · révision':''));
      badge.className='badge';
      const edit=node('button','Ouvrir');edit.onclick=()=>run(()=>openItem(r));
      row.append(img,title,badge,edit);list.append(row);
    }
    el('more').hidden=limit>=matches.length;
  }
  async function load(){
    const result=await call('');
    items=result.items;
    el('category').replaceChildren(...result.categories.map((s,i)=>new Option(s,i)));
    render();
  }
  function showLang(code){
    lang=code;
    for(const key of ['title','intro','text'])el(key).value=current.article[lang][key];
    document.querySelectorAll('[data-lang]').forEach(b=>b.setAttribute('aria-pressed',String(code===b.dataset.lang)));
  }
  function openItem(r){
    status('');clearTimeout(timer);dirty=false;
    const empty=()=>({title:'',intro:'',text:''});
    current=r?structuredClone(r):{id:0,version:0,article:{category:0,cover:'',fr:empty(),en:empty()}};
    el('library').hidden=true;el('editor').hidden=false;
    el('category').value=current.article.category;
    el('chat').checked=!!current.chat;el('email').checked=!!current.email;
    el('date').value='';
    el('state').textContent=current.due?'Prévue le '+date(current.due):current.published?'Version en ligne conservée pendant la rédaction':'Brouillon privé';
    el('cancel').hidden=!current.due;
    el('withdraw').hidden=!current.published;
    el('delete').hidden=!current.id;
    el('clear').hidden=!current.article.cover;
    el('fields').disabled=!!current.due;
    showLang('fr');
    if(current.error)status(current.error,true);
    $('#chronicle-admin').scrollIntoView({block:'start'});
    return picture(el('thumb'),current.article.cover);
  }
  function scheduleSave(){
    dirty=true;clearTimeout(timer);el('state').textContent='Modifications en attente…';
    timer=setTimeout(()=>save().catch(report),850);
  }
  async function save(){
    clearTimeout(timer);
    if(pending)await pending;
    if(!dirty||!current)return;
    const target=current;
    const job=async()=>{
      while(current===target&&dirty){
        dirty=false;el('state').textContent='Enregistrement…';
        try{
          const {item}=await call('/'+target.id,{action:'save',article:target.article,version:target.version});
          if(current!==target)return;
          target.version=item.version;target.id=item.id;
          el('delete').hidden=false;
          el('state').textContent='Brouillon enregistré · '+new Date().toLocaleTimeString('fr-FR');
        }catch(e){if(current===target)dirty=true;throw e;}
      }
    };
    pending=job().finally(()=>pending=null);
    return pending;
  }
  function report(e){
    if(!adminToken)return;
    status(e.message,true);
    if(current)el('state').textContent=e.message;
    el('result').scrollIntoView({block:'nearest'});
  }
  async function run(fn){
    if(busy)return;
    busy=true;
    try{await fn();}catch(e){report(e);}finally{busy=false;}
  }
  async function library(){
    await save();await load();
    current=null;el('editor').hidden=true;el('library').hidden=false;
    $('#chronicle-admin').scrollIntoView({block:'start'});
  }
  $('[data-admin-section="chronicle-admin"]').addEventListener('click',()=>{if(!current)run(load);});
  el('back').onclick=()=>run(library);
  el('new').onclick=()=>run(()=>openItem(null));
  el('more').onclick=()=>{limit+=6;render();};
  for(const k of ['search','filter'])el(k).oninput=()=>{limit=6;render();};
  for(const key of ['title','intro','text'])el(key).oninput=()=>{
    current.article[lang][key]=el(key).value;scheduleSave();
  };
  el('category').onchange=()=>{current.article.category=Number(el('category').value);scheduleSave();};
  document.querySelectorAll('[data-lang]').forEach(b=>b.onclick=()=>showLang(b.dataset.lang));
  function insert(mark,image){
    const t=el('text'), a=t.selectionStart,b=t.selectionEnd;
    const selected=t.value.slice(a,b)||'Texte';
    const segment=image|| (mark==='**'?mark+selected+mark:mark+selected);
    const newline=mark!=='**';
    t.setRangeText((newline&&a&&t.value[a-1]!=='\n'?'\n':'')+segment+
      (newline&&t.value[b]!=='\n'?'\n':''),a,b,'end');
    t.focus();t.oninput();
  }
  document.querySelectorAll('[data-mark]').forEach(b=>b.onclick=()=>insert(b.dataset.mark));
  el('insert').onclick=()=>el('inline').click();
  el('clear').onclick=()=>{current.article.cover='';el('clear').hidden=true;picture(el('thumb'),'');scheduleSave();};
  for(const key of ['inline','cover'])el(key).onchange=()=>run(async()=>{
    const f=el(key).files[0];el(key).value='';
    if(!f)return;
    if(f.size>4194304)throw Error('Image de plus de 4 Mo.');
    const caption=key==='inline'?prompt('Légende de l’image'):'';
    if(caption===null)return;
    const before=lang;
    const data=await new Promise((ok,no)=>{
      const reader=new FileReader();reader.onload=()=>ok(reader.result.split(',')[1]);
      reader.onerror=()=>no(Error('Lecture impossible.'));reader.readAsDataURL(f);
    });
    const res=await call('/images',{image_base64:data});
    if(key==='inline'){
      showLangIfNeeded(before);
      insert('', '!['+caption.replace(/[\]\r\n]/g,'').slice(0,160)+']('+res.url+')');
    }else{
      current.article.cover=res.url;el('clear').hidden=false;scheduleSave();
      await picture(el('thumb'),res.url);
    }
  });
  function showLangIfNeeded(code){if(code!==lang)showLang(code);}
  el('close').onclick=()=>el('dialog').close();
  el('preview').onclick=()=>run(async()=>{
    const {html}=await call('/preview/'+lang,current.article);
    const proof=el('proof');
    const doc=new DOMParser().parseFromString(html,'text/html');
    for(const img of doc.images)await picture(img,img.getAttribute('src'));
    proof.replaceChildren(...doc.body.childNodes);
    if(current.article.cover){
      const cover=node('img','');cover.className='art';
      await picture(cover,current.article.cover);proof.querySelector('h1').after(cover);
    }
    el('dialog').showModal();el('dialog').scrollTop=0;
  });
  el('save').onclick=()=>run(async()=>{if(!current.id)scheduleSave();await save();status('Brouillon enregistré.');});
  const labels={publish:'Publier maintenant',schedule:'Programmer',withdraw:'Retirer du site',delete:'Supprimer définitivement les deux versions',cancel:'Annuler la programmation'};
  for(const [action,label] of Object.entries(labels))el(action).onclick=()=>run(async()=>{
    const push=['schedule','publish'].includes(action);
    const chat=push&&el('chat').checked,email=push&&el('email').checked;
    const at=action==='schedule'?new Date(el('date').value).getTime()/1000:null;
    if(action==='schedule'&&!(at>Date.now()/1000))throw Error('Choisis une date future.');
    if(push&&!['fr','en'].every(code=>Object.values(current.article[code]).every(v=>v.trim())))throw Error('Complète le titre, le résumé et le texte dans les deux langues.');
    if(action==='publish'&&el('date').value)throw Error('Pour publier maintenant, efface la date ou choisis Programmer.');
    if(!confirm(label+(at?' le '+date(at):'')+(chat?' + chat communautaire':'')+(email?' + email aux abonnés':'')+' ?'))return;
    el('fields').disabled=true;
    try{
      if(action!=='delete')await save();
      clearTimeout(timer);
      const result=await call('/'+current.id,{action,version:current.version,chat,email,at});
      dirty=false;current=null;
      el('editor').hidden=true;el('library').hidden=false;
      await library();
      status(({publish:'Chronique publiée.',schedule:'Publication programmée.',cancel:'Programmation annulée.',withdraw:'Chronique retirée.',delete:'Chronique supprimée.'})[action]+
        (result.mail?(result.mail.already_queued?' Email déjà traité.':' Emails en attente · '+result.mail.queued):''));
    }finally{el('fields').disabled=!!current?.due;}
  });
  $('#logout').addEventListener('click',async e=>{
    if(!current||(!dirty&&!pending))return;
    e.stopImmediatePropagation();
    if(busy){status('Attends la fin de l’opération avant de te déconnecter.',true);return;}
    try{
      await save();
      if(adminToken)$('#logout').click();
    }catch(err){
      report(err);
      if(confirm('Le brouillon n’a pas pu être enregistré. Quitter et perdre les dernières modifications ?')){
        dirty=false;$('#logout').click();
      }
    }
  },true);
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden&&dirty&&current&&adminToken)save().catch(report);
  });
  window.addEventListener('beforeunload',e=>{if(dirty||pending){e.preventDefault();e.returnValue='';}});
  window.addEventListener('admin-logout',()=>{
    current=null;items=[];clearTimeout(timer);dirty=false;
    el('dialog').close();el('library').hidden=false;el('editor').hidden=true;
    for(const key of ['list','stats','proof'])el(key).replaceChildren();
    for(const key of ['title','intro','text','search'])el(key).value='';
    el('thumb').removeAttribute('src');el('state').textContent='';
    for(const url of urls.values())URL.revokeObjectURL(url);
    urls.clear();status('');
  });
})();
