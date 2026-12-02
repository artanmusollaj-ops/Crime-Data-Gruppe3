/** Tests des echten Dashboard-Linkcodes und des vorhandenen Editor-Einstiegs. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const html=readFileSync(new URL('../../src/crime/platform_admin/static/index.html',import.meta.url),'utf8');
const dashboard=readFileSync(new URL('../../src/crime/serving/dashboard/static/datenqualitaet.js',import.meta.url),'utf8');
new vm.Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]);
const c=vm.createContext({URL,URLSearchParams,location:{href:'https://dashboard.example/datenqualitaet?stadt=alle'},structuredClone});
vm.runInContext(dashboard.slice(dashboard.indexOf('function mappingLink('),dashboard.indexOf('// Die Detailtafel.')),c);
vm.runInContext(html.slice(html.indexOf('function mappingHandoff('),html.indexOf('function initUnifiedConfig(')),c);
for(const [city,code,system] of [['detroit','4800','MICR'],['chicago','0010','IUCR'],['chicago','502R','IUCR'],['detroit','5000','MICR'],['chicago','5000','IUCR']]){
 const link=c.mappingLink('https://console.example/admin/?lang=de',{stadt:city,quellcode:code},'approved-demo');
 const url=new URL(link),context=c.mappingHandoff(url.search);
 assert.equal(url.pathname,'/admin/'); assert.equal(url.searchParams.get('lang'),'de');
 assert.equal(url.searchParams.get('code_system'),system);assert.equal(url.hash,'#changes');
 assert.equal(context.city,city);assert.equal(context.code,code);assert.equal(context.release,'approved-demo');
}
for(const base of [null,'javascript:alert(1)','data:text/html,x'])assert.equal(c.mappingLink(base,{stadt:'detroit',quellcode:'4800'}),null);
for(const code of [null,'','../secret','<script>'])assert.equal(c.mappingLink('https://console.example',{stadt:'detroit',quellcode:code}),null);
assert.equal(c.mappingHandoff('?impact=abc'),null);
for(const search of ['?proposal=mapping&city=other&code=4800&code_system=MICR','?proposal=mapping&city=chicago&code=0010&code_system=MICR','?proposal=mapping&city=detroit&code=&code_system=MICR'])assert.throws(()=>c.mappingHandoff(search));
// Dialog setzt nur einen Link; kein API-Aufruf, keine Navigation beim Öffnen.
const nodes=new Map();const node=()=>({children:[],append(...items){this.children.push(...items)},replaceChildren(){this.children=[]},showModal(){this.open=true}});
c.document={getElementById:id=>{if(!nodes.has(id))nodes.set(id,node());return nodes.get(id)},createElement:node};
c.confirmMapping({name:'Detroit',stadt:'detroit',quellcode:'4800',quelltext:'<b>literal</b>',nibrs_code:'90Z',nibrs_text:'All Other Offenses'},'https://console.example/?proposal=mapping');
assert.equal(nodes.get('mapping-handoff').open,true);
assert.equal(nodes.get('mapping-handoff-facts').children[7].textContent,'<b>literal</b>');
assert.match(nodes.get('mapping-handoff-open').href,/proposal=mapping/);
// Tatsächlicher openMapping-Methodenkörper, mit bestehenden UI-Helfern als Stubs.
const body=html.slice(html.indexOf('openMapping:async context=>{')+'openMapping:async context=>{'.length,html.indexOf('},checkBasis:',html.indexOf('openMapping:async context=>{')));
Object.assign(c,{state:{mapping:{id:'current-basis',payload:{current:true}}},fieldErrors:new Map([['old','error']]),$:id=>c.document.getElementById(id),tr:s=>s,render:()=>{},focusTitle:()=>{},loadError:'',rows:[],notice:'',api:()=>{throw Error('Keine Schreiboperation beim Absprung erlaubt')}});
c.loadRows=async()=>{c.rows=[{code:c.mapping.code,description:'Aktueller Katalog',target:'90Z'}]};
vm.runInContext('globalThis.openEditor=async context=>{'+body+'}',c);
await c.openEditor({city:'chicago',code:'0010',release:'old-release'});
assert.equal(c.mapping.city,'chicago');assert.equal(c.mapping.code,'0010');
assert.equal(c.mapping.target,'');assert.equal(c.mapping.reason,'');assert.equal(c.mappingId,'current-basis');
assert.match(c.mapping.source,/old-release/);assert.equal(c.reviewedPayload,null);assert.equal(c.mode,'mapping');
assert.equal(nodes.get('proposal-tools').open,true);
c.loadRows=async()=>{c.rows=[]};await c.openEditor({city:'detroit',code:'9999',release:''});assert.match(c.notice,/nicht vorhanden/);
let opened=0;c.location.search='?proposal=mapping&city=detroit&code=4800&code_system=MICR';c.showPage=()=>{};
c.openStub=async()=>{opened++};vm.runInContext('proposalEditor={openMapping:openStub}',c);
await c.openMappingHandoff();await c.openMappingHandoff();assert.equal(opened,1);
assert.ok(html.includes("location.pathname+location.search"));
console.log('Mapping-Absprung: Linkvertrag, beide Städte, führende Nullen, Dialog, bestehender Editor, aktuelle Basis, leeres Ziel, fehlender Code und Polling bestanden.');
