const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const root=__dirname;
const html=fs.readFileSync(root+'/Demo.html','utf8'),script=html.match(/<script>([\s\S]*)<\/script>/)[1];
class Element{
 constructor(){this.children=[];this.dataset={};this.value='';this.attrs={};}
 add(v){this.children.push(v);if(!this.value)this.value=v.value}
 append(...parts){this.children.push(...parts)}
 setAttribute(k,v){this.attrs[k]=v}
 replaceChildren(){this.children=[]}
}
const elements={},document={getElementById:id=>elements[id]??=new Element(),createElement:()=>new Element()};
const ctx={document,Option:class{constructor(label,value){this.value=value}}};
vm.runInNewContext(script,ctx);
const items=elements.items.children;
const rows=fs.readFileSync(root+'/results/predictions.csv','utf8').trim().split(/\r?\n/).slice(1);
for(const row of rows){
 const [id,market,visible,hidden,method,first,rank,top3]=row.split(',');
 elements.market.value=market;elements.method.value=method;
 const selected=visible.split('|');
 for(const b of items)if((b.attrs['aria-pressed']===true)!==selected.includes(b.dataset.item))b.onclick();
 elements.method.onchange();
 assert.deepEqual(elements.ranking.children.map(li=>li.children[0]),top3.split('|').map(s=>s.replaceAll('_',' ')),id)
}
for(const b of items)if(b.attrs['aria-pressed']!==true)b.onclick();
assert.equal(elements.ranking.children.length,0);
console.log('All top-three suggestions verified for',rows.length,'masked basket/method pairs and a full basket.');
