const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
class E {
  constructor(props={}) {Object.assign(this,{dataset:{},value:"",options:[],children:[],attrs:new Map(),listeners:{},textContent:"",hidden:false},props);
    const classes=new Set();this.classList={add:key=>classes.add(key),toggle:(key,on)=>on?classes.add(key):classes.delete(key)};}
  append(...children){this.children.push(...children);return this;}
  contains(target){return target===this||this.children.some(child=>child.contains(target));}
  querySelectorAll(selector){return this.queries?.[selector]||[];}
  querySelector(selector){return this.singles?.[selector]||null;}
  addEventListener(name,fn){(this.listeners[name]||=[]).push(fn);}
  dispatchEvent(event){for(const fn of this.listeners[event.type]||[])fn(event);}
  setAttribute(key,value){this.attrs.set(key,value);}
  getAttribute(key){return this.attrs.get(key);}
  focus(){this.focused=true;}
  click(){this.dispatchEvent({type:"click"});}
}
class Event {constructor(type,props={}){this.type=type;Object.assign(this,props);}preventDefault(){this.prevented=true;}}
const values={type:[["note","Notes"],["essay","Essays"],["reading-note","Reading notes"],["paper-review","Paper reviews"]],
              tag:[["decision-theory","Decision Theory"],["economics-of-crime","Economics of Crime"]],
              year:[["2027","2027"],["2026","2026"]],month:[["01","January"],["12","December"]]};
const states=Object.entries(values).map(([key,options])=>new E({dataset:{filter:key},options:[["","All"],...options].map(([value,textContent])=>({value,textContent}))}));
function facet(keys){
  const trigger=new E(),label=new E(),close=new E(),panel=new E({hidden:true});
  const choices=keys.flatMap(key=>[["","All"],...values[key]].map(([value])=>new E({dataset:{filterChoice:key,value}})));
  panel.append(close,...choices);
  return new E({dataset:{facetFields:keys.join(" ")},queries:{"[data-filter-choice]":choices},
    singles:{"[data-open-facet]":trigger,".facet-panel":panel,"[data-facet-value]":label,"[data-close-facet]":close}}).append(trigger,label,panel);
}
const type=facet(["type"]),topics=facet(["tag"]),date=facet(["year","month"]),facets=[type,topics,date];
const rows=[
  {id:"a",date:"2027-01-01",type:"reading-note",tags:["decision-theory"]},
  {id:"b",date:"2026-12-01",type:"essay",tags:["economics-of-crime"]},
  {id:"c",date:"",type:"note",tags:[]},
  {id:"d",date:"2027-01-02",type:"paper-review",tags:["decision-theory"]}
].map(data=>new E({dataset:{item:JSON.stringify({...data,sections:["writings"],series:[],lang:"en",files:[],search:data.id})},queries:{"[data-file-role]":[]}}));
const search=new E(),reset=new E(),status=new E(),empty=new E(),group=new E({queries:{"[data-item]":rows}});
const container=new E({queries:{"[data-item]":rows,"[data-filter]":states,"select[data-filter]":states,
  "[data-facet-fields]":facets,".record-group":[group]},singles:{"[data-search]":search,"[data-reset]":reset,"[data-status]":status,"[data-empty]":empty}});
const document=new E({documentElement:new E(),queries:{"[data-list]":[container]}});
const location={href:"https://example.test/academic/writings/?year=2027",search:"?year=2027",protocol:"https:"};
const context=vm.createContext({document,location,URL,URLSearchParams,Event,
  history:{replaceState(_s,_t,url){location.href=String(url);location.search=new URL(url).search;}}});
vm.runInContext(fs.readFileSync(process.argv[2],"utf8"),context);
vm.runInContext(fs.readFileSync(process.argv[3],"utf8"),context);
const visible=()=>rows.filter(row=>!row.hidden).map(row=>JSON.parse(row.dataset.item).id);
const trigger=facet=>facet.querySelector("[data-open-facet]");
const isOpen=facet=>!facet.querySelector(".facet-panel").hidden;
function assertOpen(expected){
  for(const facet of facets){
    assert.equal(isOpen(facet),facet===expected,"Exactly the intended panel is visible");
    assert.equal(trigger(facet).getAttribute("aria-expanded"),String(facet===expected));
  }
}
function choose(facet,key,value){
  assert.equal(isOpen(facet),true,"Choice must be reached through an open panel");
  facet.querySelectorAll("[data-filter-choice]").find(b=>b.dataset.filterChoice===key&&b.dataset.value===value).click();
}
assertOpen(null);assert.deepEqual(visible(),["a","d"]);
assert.equal(date.querySelector("[data-facet-value]").textContent,"2027");
trigger(date).click();choose(date,"year","2026");choose(date,"month","12");
assert.deepEqual(visible(),["b"]);assertOpen(date);
assert.equal(date.querySelector("[data-facet-value]").textContent,"2026 · December");
assert.equal(new URLSearchParams(location.search).get("month"),"12");
trigger(topics).click();assertOpen(topics);choose(topics,"tag","decision-theory");
assert.deepEqual(visible(),[]);assertOpen(null);assert.equal(empty.hidden,false);
trigger(topics).click();assertOpen(topics);topics.querySelector("[data-close-facet]").click();assertOpen(null);
reset.click();assert.equal(visible().length,4);assert.equal(location.search,"");
// Repeated selection, reopening and Close must keep working, including All and no-result combinations.
for(let n=0;n<12;n++){
  for(const value of ["reading-note","paper-review",""]){
    trigger(type).click();assertOpen(type);choose(type,"type",value);assertOpen(null);
    assert.equal(new URLSearchParams(location.search).get("type"),value||null);
    trigger(type).click();assertOpen(type);type.querySelector("[data-close-facet]").click();assertOpen(null);
  }
  trigger(topics).click();choose(topics,"tag","economics-of-crime");assertOpen(null);
  trigger(type).click();choose(type,"type","reading-note");assert.deepEqual(visible(),[]);assertOpen(null);
  trigger(type).click();trigger(topics).click();assertOpen(topics);
  choose(topics,"tag","decision-theory");assert.deepEqual(visible(),["a"]);assertOpen(null);
  trigger(date).click();choose(date,"year","2026");assertOpen(date);reset.click();assertOpen(null);
}
trigger(topics).click();const escape=new Event("keydown",{key:"Escape"});topics.dispatchEvent(escape);
assertOpen(null);assert.equal(trigger(topics).focused,true);assert.equal(escape.prevented,true);
trigger(date).click();document.dispatchEvent(new Event("pointerdown",{target:trigger(date)}));assertOpen(date);
trigger(date).click();assertOpen(null); // Toggle the same opener closed.
trigger(type).click();document.dispatchEvent(new Event("pointerdown",{target:search}));assertOpen(null);
trigger(date).click();document.dispatchEvent(new Event("focusin",{target:trigger(type)}));assertOpen(null);
// A repeated script include cannot install two opposing click handlers.
vm.runInContext(fs.readFileSync(process.argv[3],"utf8"),context);
trigger(type).click();assertOpen(type);trigger(type).click();assertOpen(null);
vm.runInNewContext(fs.readFileSync(process.argv[3],"utf8"),{document:{querySelectorAll(){return [];}}});
console.log("PASS: repeated Type/Topics/Date switching, reopen/Close, All, empty results, compound filters, URLs, reset, Escape, outside click, keyboard focus and idempotent initialization.");
