// Two connected mazes for the playable 2D scene. Deterministic and checked.
const fs=require('fs'),path=require('path');
const W=15,H=13;
function make(seed,entryY,exitY,portal){
  function random(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;}
  const g=Array.from({length:H},()=>Array(W).fill(1));g[1][1]=0;
  const stack=[[1,1]];
  while(stack.length){
    const [x,y]=stack[stack.length-1];
    const dirs=[[2,0],[-2,0],[0,2],[0,-2]].sort(()=>random()-.5);
    const next=dirs.map(([dx,dy])=>[x+dx,y+dy,dx,dy]).find(([nx,ny])=>nx>0&&nx<W-1&&ny>0&&ny<H-1&&g[ny][nx]);
    if(!next){stack.pop();continue;}
    const [nx,ny,dx,dy]=next;g[y+dy/2][x+dx/2]=0;g[ny][nx]=0;stack.push([nx,ny]);
  }
  g[entryY][0]=0;g[entryY][1]=0;g[exitY][W-1]=0;g[exitY][W-2]=0;
  for(let i=0;i<9;i++){
    const openings=[];
    for(let y=2;y<H-2;y++)for(let x=2;x<W-2;x++)if(g[y][x]&&
      ((!g[y][x-1]&&!g[y][x+1])||(!g[y-1][x]&&!g[y+1][x])))openings.push([x,y]);
    if(openings.length){const [x,y]=openings[Math.floor(random()*openings.length)];g[y][x]=0;}
  }
  const entry=[0,entryY],exit=[W-1,exitY];
  const reachable=(a,b)=>{
    const q=[a],seen=new Set([a.join(',')]);
    for(let i=0;i<q.length;i++)for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){
      const x=q[i][0]+dx,y=q[i][1]+dy,k=`${x},${y}`;
      if(x>=0&&x<W&&y>=0&&y<H&&!g[y][x]&&!seen.has(k)){seen.add(k);q.push([x,y]);}
    }
    return seen.has(b.join(','));
  };
  if(!reachable(entry,exit)||!reachable(entry,portal))throw Error('Labyrinthe inaccessible');
  return {width:W,height:H,entryX:0,entryY,exitX:W-1,exitY,portalX:portal[0],portalY:portal[1],rows:g.map(row=>row.join(''))};
}
const data={north:make(15112026,5,7,[7,5]),east:make(20261115,7,5,[7,7])};
const out=path.resolve(__dirname,'../../unity/SoireeDeMereGrand/Assets/Refonte/ClairiereMap/2D/mazes.json');
fs.writeFileSync(out,JSON.stringify(data,null,2),'utf8');
console.log('MAZES_OK north=15x13 east=15x13 accessible',out);
