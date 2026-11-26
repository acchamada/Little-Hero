// Lists every sentence the app can speak, so neural audio can be generated for it.
const fs=require('fs'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'../www/index.html'),'utf8');
const code=html.slice(html.indexOf('/*DATA-START*/'),html.indexOf('/*DATA-END*/'));
const {T,PR,EC,AL,EL,BANK,MB,D,clean,hkey,nameLang}=new Function(code+';return {T,PR,EC,AL,EL,BANK,MB,D,clean,hkey,nameLang}')();
const out=new Map();
const add=(L,t)=>{const c=clean(t,L);if(c)out.set(hkey(L,c),{L,t:c})};
const SPEAK=['count','numHear','letterHear','letterWord','trace','traceNum','spell','math','tf','matchCount','matchLetter','matchCase','pop','fish','memory','timeUp','stageDone','stageMsg','hello','plus','minus','times'];
for(const L of ['ar','en']){
  SPEAK.forEach(k=>add(L,T[L][k]));
  Object.keys(T[L]).filter(k=>/^(g_|c_)/.test(k)||['solved','or'].includes(k)).forEach(k=>add(L,T[L][k]));
  for(let n=0;n<=100;n++)add(L,String(n));
  for(const b of BANK){add(L,L==='ar'?b[4]:b[5]);if(b[3]==='c')(L==='ar'?b[6]:b[7]).split('|').forEach(o=>add(L,D(o,L)))}
  MB.forEach(m=>add(L,L==='ar'?m[3]:m[4]));
  [PR,EC].forEach(P=>{const v=P[L];(Array.isArray(v)?v:[...v.boy,...v.girl]).forEach(x=>add(L,x))});
}
AL.forEach(a=>{add('ar',a[1]);add('ar',a[2])});
EL.forEach(e=>{add('en',e[0]);if(e[1])add('en',e[1])});
const nf=path.join(__dirname,'../names.txt');
if(fs.existsSync(nf))fs.readFileSync(nf,'utf8').split(/\r?\n/).map(x=>x.trim()).filter(x=>x&&!x.startsWith('#')).forEach(n=>add(nameLang(n),n));
const list=[...out].map(([k,v])=>({k,...v}));
fs.writeFileSync(path.join(__dirname,'../phrases.json'),JSON.stringify(list,null,0));
console.log('phrases:',list.length);
