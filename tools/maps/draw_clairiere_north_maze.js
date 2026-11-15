// Carte de conception 2D du labyrinthe nord. Aucun asset de jeu n'est modifié.
const fs = require('fs');
const path = require('path');
const W=15,H=13,S=58,X=76,Y=216;
let seed=15112026;
function rand(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;}
const grid=Array.from({length:H},()=>Array(W).fill(1));
const stack=[[1,1]];grid[1][1]=0;
while(stack.length){
  const [x,y]=stack[stack.length-1];
  const dirs=[[2,0],[-2,0],[0,2],[0,-2]].sort(()=>rand()-.5);
  const next=dirs.map(([dx,dy])=>[x+dx,y+dy,dx,dy]).find(([nx,ny])=>nx>0&&nx<W-1&&ny>0&&ny<H-1&&grid[ny][nx]);
  if(next){const [nx,ny,dx,dy]=next;grid[y+dy/2][x+dx/2]=0;grid[ny][nx]=0;stack.push([nx,ny]);}
  else stack.pop();
}
// Deux entrées et quelques boucles évitent les impasses systématiques en poursuite.
grid[5][0]=0;grid[5][1]=0;grid[7][W-1]=0;grid[7][W-2]=0;
for(let n=0;n<9;n++){
  let candidates=[];
  for(let y=2;y<H-2;y++)for(let x=2;x<W-2;x++)if(grid[y][x]&&
    ((grid[y][x-1]===0&&grid[y][x+1]===0)||(grid[y-1][x]===0&&grid[y+1][x]===0)))candidates.push([x,y]);
  if(candidates.length){let [x,y]=candidates[Math.floor(rand()*candidates.length)];grid[y][x]=0;}
}
const start=[0,5],end=[W-1,7],portal=[7,5];
function route(a,b){
  const q=[a],seen=new Set([a.join(',')]),prev=new Map();
  for(let i=0;i<q.length;i++){
    const p=q[i];if(p[0]===b[0]&&p[1]===b[1])break;
    for(const [dx,dy] of [[1,0],[0,1],[-1,0],[0,-1]]){
      const nx=p[0]+dx,ny=p[1]+dy,k=`${nx},${ny}`;
      if(nx>=0&&nx<W&&ny>=0&&ny<H&&!grid[ny][nx]&&!seen.has(k)){seen.add(k);prev.set(k,p);q.push([nx,ny]);}
    }
  }
  if(!seen.has(b.join(',')))throw Error('Passage inaccessible: '+b);
  let out=[b];while(out[0].join(',')!==a.join(','))out.unshift(prev.get(out[0].join(',')));
  return out;
}
const main=[...route(start,portal),...route(portal,end).slice(1)];
const c=(x,y)=>[X+(x+.5)*S,Y+(y+.5)*S];
const svg=[];const add=s=>svg.push(s);
add(`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1100" viewBox="0 0 1600 1100">`);
add(`<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#101522"/><stop offset="1" stop-color="#222337"/></linearGradient><linearGradient id="walk" x2="0" y2="1"><stop stop-color="#8c8064"/><stop offset="1" stop-color="#6f664f"/></linearGradient><pattern id="grain" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="3" cy="5" r=".8" fill="#d5be82" opacity=".15"/><circle cx="14" cy="13" r=".7" fill="#283629" opacity=".25"/></pattern><filter id="shadow"><feDropShadow dx="0" dy="7" stdDeviation="8" flood-color="#04070c" flood-opacity=".55"/></filter></defs>`);
add(`<rect width="1600" height="1100" fill="url(#bg)"/><path d="M40 176H1560M40 1031H1560" stroke="#b99a5b" opacity=".65"/>`);
add(`<text x="76" y="81" fill="#d7bb7a" font-family="Georgia,serif" font-size="43">LA CLAIRIÈRE DE MÈRE-GRAND</text>`);
add(`<text x="78" y="132" fill="#ede4d4" font-family="Arial,sans-serif" font-size="27">Labyrinthe nord · cartographie de conception</text>`);
add(`<text x="1007" y="106" fill="#a1aaad" font-family="Arial,sans-serif" font-size="18">PLAN 01 / VUE DE DESSUS</text>`);
add(`<rect x="${X-11}" y="${Y-11}" width="${W*S+22}" height="${H*S+22}" rx="10" fill="#0b1118" stroke="#af935a" stroke-width="2" filter="url(#shadow)"/>`);
for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  let px=X+x*S,py=Y+y*S;
  if(!grid[y][x]){
    add(`<rect x="${px}" y="${py}" width="${S}" height="${S}" fill="url(#walk)" stroke="#5c5c4b" stroke-width=".5"/>`);
  }else{
    add(`<rect x="${px}" y="${py}" width="${S}" height="${S}" fill="#23372d"/>`);
    const tone=(x+y)%4,leaf=['#38583d','#426448','#30503b','#4b6847'][tone];
    add(`<circle cx="${px+29}" cy="${py+32}" r="23" fill="#172a22"/><circle cx="${px+22}" cy="${py+22}" r="17" fill="${leaf}"/><circle cx="${px+38}" cy="${py+23}" r="16" fill="${leaf}"/><circle cx="${px+29}" cy="${py+38}" r="17" fill="${leaf}"/><circle cx="${px+27}" cy="${py+28}" r="3" fill="#a1a370" opacity=".7"/>`);
  }
}
add(`<rect x="${X}" y="${Y}" width="${W*S}" height="${H*S}" fill="url(#grain)" pointer-events="none"/>`);
// Quelques pierres ferment des murs; les fleurs restent hors de l'axe principal.
for(const [x,y] of [[2,0],[8,0],[13,2],[4,6],[10,10],[2,12],[13,12]])if(grid[y][x]){
  let [cx,cy]=c(x,y);add(`<path d="M${cx-15} ${cy+12}l-5-14 10-12 19 2 10 17-7 11z" fill="#7c8580" stroke="#bdc2ad" stroke-width="2"/>`);
}
for(const [x,y] of [[1,3],[3,5],[5,11],[9,3],[11,9],[13,5]])if(!grid[y][x]){
  let [cx,cy]=c(x,y);add(`<circle cx="${cx+15}" cy="${cy+15}" r="4" fill="#a16487"/><circle cx="${cx+22}" cy="${cy+19}" r="3" fill="#d6b96b"/><circle cx="${cx+19}" cy="${cy+10}" r="3" fill="#d8c5ad"/>`);
}
add(`<polyline points="${main.map(([x,y])=>c(x,y).join(',')).join(' ')}" fill="none" stroke="#eccb79" stroke-opacity=".36" stroke-width="9" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="2 14"/>`);
function marker(p,label,color){let [cx,cy]=c(...p);add(`<circle cx="${cx}" cy="${cy}" r="20" fill="#191827" stroke="${color}" stroke-width="3"/><text x="${cx}" y="${cy+7}" text-anchor="middle" font-family="Arial,sans-serif" font-size="20" font-weight="bold" fill="${color}">${label}</text>`);}
marker(start,'E','#eccb79');marker(portal,'T','#a5d5cf');marker(end,'S','#eccb79');
add(`<rect x="1012" y="216" width="508" height="754" rx="14" fill="#161828" stroke="#9a8254" stroke-width="2"/>`);
add(`<text x="1050" y="279" fill="#e0c581" font-family="Georgia,serif" font-size="30">Lecture du plan</text>`);
const lines=[
  ['E','Entrée depuis la forêt','Ouest · sentier principal'],
  ['T','Tronc de transport','Place accessible, à raccorder à sa paire'],
  ['S','Sortie vers la rivière','Est · retour vers les autres zones']
];
lines.forEach(([letter,a,b],i)=>{let yy=341+i*102;add(`<circle cx="1069" cy="${yy}" r="20" fill="#26283a" stroke="${letter==='T'?'#a5d5cf':'#e2c178'}" stroke-width="2"/><text x="1069" y="${yy+7}" text-anchor="middle" fill="#f2d88c" font-family="Arial" font-size="20">${letter}</text><text x="1107" y="${yy-2}" fill="#f3ebdc" font-family="Arial" font-size="20">${a}</text><text x="1107" y="${yy+25}" fill="#acb8b4" font-family="Arial" font-size="16">${b}</text>`);});
add(`<path d="M1045 635H1487" stroke="#6b684f"/><text x="1050" y="683" fill="#e0c581" font-family="Georgia,serif" font-size="28">Construction proposée</text>`);
const notes=[
  'Arbres fournis = murs du labyrinthe',
  'Pierres = obstacles et repères',
  'Fleurs = décor, sans collision',
  'Couloirs de 2,5 m pour la poursuite',
  'Feuillage devant le joueur : transparent',
  'Chemin doré pointillé = traversée testée'
];
notes.forEach((n,i)=>add(`<text x="1051" y="${727+i*35}" fill="#d2d8ce" font-family="Arial" font-size="18">• ${n}</text>`));
add(`<text x="1051" y="951" fill="#a2b0ad" font-family="Arial" font-size="15">Concept 2D · aucun modèle ni texture converti</text>`);
add(`<text x="77" y="1020" fill="#c8bea8" font-family="Arial" font-size="17">37,5 × 32,5 m  ·  1 case = 2,5 m  ·  Entrée et sortie reliées  ·  Deuxième labyrinthe à dessiner après validation</text>`);
add(`<path d="M1460 35v52m0-52-15 21m15-21 15 21" fill="none" stroke="#d5bd78" stroke-width="3"/><text x="1453" y="105" fill="#d5bd78" font-family="Arial" font-size="18">N</text>`);
add(`</svg>`);
const out=path.resolve(__dirname,'../../docs/design/soiree-de-mere-grand/labyrinthe-nord-cartographie-proposition.svg');
fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,svg.join('\n'),'utf8');
console.log(`Carte écrite: ${out}; chemin principal ${main.length} cases; passages vérifiés`);
