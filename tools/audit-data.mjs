#!/usr/bin/env node
// Decode the generated Lean literals and compare them to the compact certificate.
// This does not invoke or replace the Lean kernel.
// Usage: node tools/audit-data.mjs [package-directory]
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const dir = path.resolve(process.argv[2] || '.');
const read = f => fs.readFileSync(path.join(dir, f), 'utf8');
const file = read('strategy.txt').trim().split(/\r?\n/);
const [magic, ...headerStrings] = file.shift().trim().split(/\s+/);
assert.equal(magic, 'snaky-cards-txt-v1');
const header = headerStrings.map(Number);
assert.equal(header.length, 6);
const genDirs = fs.readdirSync(path.join(dir, 'Submission'), {withFileTypes:true})
  .filter(e=>e.isDirectory() && /^Gen\w+$/.test(e.name)).map(e=>e.name);
assert.equal(genDirs.length, 1, 'Expected one generated table in Submission/');
const gen = 'Submission/' + genDirs[0] + '/';
const orients = ['1,0,0,1','-1,0,0,1','0,-1,1,0','0,1,1,0',
                 '-1,0,0,-1','1,0,0,-1','0,1,-1,0','0,-1,-1,0'];
function parser(s) {
  const tok = s.match(/:=|\.\w+|-?\d+|[A-Za-z_]\w*|[^\s]/gu) || [];
  let k=0;
  const take = t => {assert.equal(tok[k],t,`Expected ${t} at token ${k} (${tok[k]})`); ++k;};
  const grab = () => {assert.ok(k<tok.length);return tok[k++];};
  const is=t=>tok[k]===t;
  const num=()=>{const t=grab();assert.match(t,/^-?\d+$/);return Number(t);};
  const integer = () => {if(!is('('))return num();take('(');const z=num();take(')');return z;};
  const pt=()=>{take('(');const x=integer();take(',');const y=integer();take(')');return [x,y];};
  const xf=()=>{take('⟨');const a=[integer()];for(let j=1;j<6;j++){take(',');a.push(integer());}take('⟩');
    const g=orients.indexOf(a.slice(0,4).join(','));assert.ok(g>=0,'Unknown orientation matrix');return [g,a[4],a[5]];};
  const hint=()=>{take('(');const id=num();take(',');const h=[id,...xf()];take(')');return h;};
  const list=f=>{take('[');const out=[];if(!is(']')){out.push(f());while(is(',')){take(',');out.push(f());}}
    take(']');return [out.length,...out.flat()];};
  const field=s=>{take(s);take(':=');};
  const card=()=>{take('{');field('A');const a=list(pt);take(',');field('S');const s=list(pt);
    take(',');field('p');const p=pt();take(',');field('h');const h=num();take(',');field('pass');
    let pass;if(is('none')){take('none');pass=[-1];}else{take('some');pass=hint();}
    take(',');field('replies');const reps=list(()=>{take('(');const w=pt();take(',');const v=hint();take(')');return [...w,...v];});
    take('}');return [h,...p,...a,...s,...pass,...reps];};
  const eof=()=>assert.equal(k,tok.length,'Unread tokens');
  return {is,grab,take,num,card,xf,eof};
}
let n=0,checkedInts=0;
for(const name of fs.readdirSync(path.join(dir,gen)).filter(f=>/^Data\d+\.lean$/.test(f))
    .sort((a,b)=>parseInt(a.slice(4))-parseInt(b.slice(4)))){
  for(const line of read(gen+name).split(/\r?\n/)){
    if(!/^def /.test(line))continue;
    const m=/^def c(\d+) : Card := (.+)$/.exec(line);assert.ok(m,`Unexpected declaration in ${name}`);
    assert.equal(+m[1],n);
    const p=parser(m[2]),got=p.card();p.eof();
    const raw=file[n].trim().split(/\s+/).map(t=>{assert.match(t,/^-?\d+$/);return Number(t);});
    assert.equal(got.length,raw.length,`Card ${n} has different lengths`);
    for(let i=0;i<raw.length;i++)if(got[i]!==raw[i])assert.fail(`Card ${n} token ${i} in ${name}: got ${got[i]}, expected ${raw[i]}`);
    checkedInts+=raw.length;n++;
  }
}
assert.equal(n,file.length,'Generated card count differs from the text table');
// Evaluate the index ranges of the balanced tree in postorder. Every split must agree
// with CTree.get, referring to the correct cI leaf once on each index in 0..n-1.
const refs = new Map(), subUsed = new Set();
function range(p) {
  if(!p.is('(')){const t=p.grab();assert.ok(refs.has(t),'Undefined subtree '+t);assert.ok(!subUsed.has(t),'Reused '+t);subUsed.add(t);return refs.get(t);}
  p.take('(');const sym=p.grab();let out;
  if(sym==='.leaf'){const i=p.num();p.take('c'+i);out=[i,i+1];}
  else{assert.equal(sym,'.node');const m=p.num(),l=range(p),r=range(p);
    assert.equal(l[1],m);assert.equal(r[0],m);out=[l[0],r[1]];}
  p.take(')');return out;
}
for(const line of read(gen+'Tree.lean').split(/\r?\n/)){
  const m=/^def (t\d+|tree) : CTree := (.+)$/.exec(line);if(!m)continue;
  const p=parser(m[2]);assert.ok(!refs.has(m[1]));refs.set(m[1],range(p));p.eof();
}
assert.deepEqual(refs.get('tree'),[0,n]);
assert.equal(subUsed.size,refs.size-1);
const root=read(gen+'All.lean').match(/^theorem root_ok : rootOK getK (.+?) = true :=/m);
assert.ok(root,'Missing root theorem');
const p=parser(root[1]);const hh=[p.num(),p.num(),p.num(),...p.xf()];p.eof();assert.deepEqual(hh,header,'Root header mismatch');
console.log(`Matched ${n} card literals, ${checkedInts} integers, ${refs.size-1} subtrees and the root header (card ${hh[2]}).`);
