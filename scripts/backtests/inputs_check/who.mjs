// Is every priced player joined to his own points? The page's own name code against the season files by id. Usage: node who.mjs REPO db_playerids.csv
import fs from 'fs'; import vm from 'vm';
const [R,IDS]=process.argv.slice(2), H=fs.readFileSync(R+'/index.html','utf8');
const J=f=>JSON.parse(fs.readFileSync(R+'/'+f,'utf8'));
const cut=(a,b)=>{const i=H.indexOf(a); if(i<0) throw a; const j=H.indexOf(b,i); return H.slice(i,j+b.length)};
const src=cut('function normName(s) {','\n    }')+cut('const NAME_ALIASES = {','};').replace('const','var')+cut('function aliasKey(n)','}')+'\n'+cut('function aliasIndex(obj) {','\n    }');
const C={}; vm.createContext(C); vm.runInContext(src,C);
const csv=fs.readFileSync(IDS,'utf8').split('\n'); const h=csv[0].split(',').map(x=>x.replace(/"/g,'')); const si=h.indexOf('sleeper_id'), gi=h.indexOf('gsis_id');
const ids={}; csv.slice(1).forEach(l=>{const c=l.split(',').map(x=>x.replace(/"/g,'')); if(c[si]&&c[si]!=='NA'&&c[gi]&&c[gi]!=='NA') ids[c[si]]=c[gi];});
const dc=J('data/depth-chart.json'); for(const t of [dc.teams,dc.off]) for(const k in t) for(const r of t[k]) if(r[5]) ids[r[0]]=r[5];
const st={}; for(const s of [2025,2026]) st[s]=J(`data/stats/${s}.json`);
const ppg=C.aliasIndex(J('ppg.json').players), bf=C.aliasIndex(J('bf.json').players);
const D=st[2026].cols, ix=n=>D.indexOf(n);
function calc(g,s,pos,end){ const p=st[s].players[g]; if(!p) return null; const c=st[s].cols, i=n=>c.indexOf(n);
 let rows=0,snap=0,pts=0; for(const r of p.rows){ if(r[0]>18) continue; const v=n=>Number(r[i(n)])||0;
  const x=v('py')*.04+v('ptd')*4-2*v('int')+2*(v('p2')+v('r2')+v('c2'))+v('ry')*.1+v('rtd')*6+v('rec')*(pos==='TE'?1.5:1)+v('cy')*.1+v('ctd')*6-2*v('fl')+6*v('sttd'); pts+=x; rows++; if(v('snp')>0) snap++; }
 return {n:p.n,pos:p.pos,rows,snap,pts}; }
const ktc=J('ktc.json').players.filter(p=>!['RDP','PICK'].includes(p.position));
const names={}; for(const s of [2026,2025]) for(const g in st[s].players){const p=st[s].players[g]; const k=C.normName(p.n); (names[k]??=new Set()).add(g);}
let miss=[],wrong=[],diffrule=[],noid=[],norow=[],ok=0;
for(const p of ktc){ const g=ids[p.sleeperId]; const r=ppg[C.normName(p.playerName)]||ppg[C.aliasKey(p.playerName)]; const v=p.superflexValues.value;
 if(!g){noid.push([p.playerName,p.position,v,!!r]);continue;}
 const a=calc(g,2026,p.position), b=calc(g,2025,p.position);
 const use=a&&a.rows>=8?[a,2026]:b&&b.rows>=8?[b,2025]:null;
 if(!r){ if(use) miss.push([p.playerName,p.position,v,use[1],use[0].rows,use[0].snap]); else norow.push(1); continue;}
 if(!use){wrong.push([p.playerName,p.position,v,'file has',r,'stats say',a,b]);continue;}
 const m=use[0].pts/use[0].rows; if(r.s!==use[1]||r.pos!==p.position||Math.abs(m-r.ppg)>0.35) wrong.push([p.playerName,p.position,v,JSON.stringify(r),use[1],m.toFixed(1),use[0].rows]); else ok++;
 if(r.gp!==use[0].snap&&use[0].snap) diffrule.push([p.playerName,p.position,v,r.s,r.ppg,(use[0].pts/use[0].snap).toFixed(1),r.gp,use[0].snap]);
}
console.log('valued',ktc.length,'agree',ok,'no number and none due',norow.length);
console.log('no nflverse id',noid.length,noid.slice(0,30)); console.log('should have a number, has none',miss.length,miss.slice(0,40)); console.log('disagree',wrong.length); wrong.forEach(x=>console.log('  ',JSON.stringify(x)));
diffrule.sort((a,b)=>Math.abs(b[4]-b[5])-Math.abs(a[4]-a[5])); console.log('games count differs',diffrule.length); diffrule.slice(0,45).forEach(x=>console.log('  ',x.join(' | ')));
console.log('same name, two men in 2025-26:'); for(const k in names) if(names[k].size>1){ console.log('  ',k,[...names[k]].map(g=>[g,(st[2026].players[g]||st[2025].players[g]).pos])); }
console.log('--- 12+ players: by the file and by the snap rule');
for(const p of ktc){ const g=ids[p.sleeperId]; const r=ppg[C.normName(p.playerName)]||ppg[C.aliasKey(p.playerName)]; if(!g||!r) continue; const u=calc(g,2026,p.position); if(!u||u.snap<1) continue; const m=u.pts/u.snap; if(Math.max(r.ppg,m)>=12&&Math.abs(r.ppg-m)>=0.15) console.log(p.playerName,p.position,r.ppg,r.gp,r.s,'|',m.toFixed(1),u.snap); }
let n12=0; for(const p of ktc){const r=ppg[C.normName(p.playerName)]; if(r&&r.ppg>=12&&r.s==2026) n12++;} console.log('12+ this season',n12);
