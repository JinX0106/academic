const fs = require("node:fs"), vm = require("node:vm"), assert = require("node:assert/strict");
const source = fs.readFileSync(process.argv[2], "utf8");
function node(props={}) {return Object.assign({value:"",hidden:false,dataset:{},options:[],events:{},
  addEventListener(name, fn) {this.events[name]=fn;}},props);}
function start(query="") {
  const data = [
    ["a","reading-note","2027-01-01","decision-theory"],
    ["b","reading-note","2026-01-05","decision-theory"],
    ["c","essay","2027-02-01","information-economics"],
    ["d","note","","decision-theory"],
    ["e","note","2027","decision-theory"]
  ].map(([id,type,date,tag])=>({id,type,date,tags:[tag],sections:["writings","notebook"],series:[],lang:"en",files:[],search:id}));
  const options={type:["note","reading-note","essay"],tag:["decision-theory","information-economics"],
                 year:["2027","2026","undated"],month:["01","02"]};
  const pickers=Object.entries(options).map(([key,values])=>node({dataset:{filter:key},options:["",...values].map(value=>({value}))}));
  const records=data.map(item=>node({dataset:{item:JSON.stringify(item)},querySelectorAll(){return [];}}));
  const groups=[node({querySelectorAll(){return records.slice(0,3);}}),node({querySelectorAll(){return records.slice(3);}})];
  const search=node(),reset=node(),status=node(),empty=node();
  const container={querySelectorAll(s){return {"[data-item]":records,"[data-filter]":pickers,".record-group":groups}[s]||[];},
    querySelector(s){return {"[data-search]":search,"[data-reset]":reset,"[data-status]":status,"[data-empty]":empty}[s];}};
  const location={search:query,href:"https://example.test/academic/writings/"+query,protocol:"https:"};
  vm.runInNewContext(source,{document:{documentElement:{classList:{add(){}}},querySelectorAll(){return [container];}},
    URL,URLSearchParams,location,history:{replaceState(_s,_t,url){location.href=String(url);location.search=new URL(url).search;}}});
  return {reset,search,status,empty,groups,location,visible(){return records.filter(n=>!n.hidden).map(n=>JSON.parse(n.dataset.item).id);},
    choose(key,value){const p=pickers.find(n=>n.dataset.filter===key);p.value=value;p.events.change();}};
}
let app=start("?year=2027&month=01");
assert.deepEqual(app.visible(),["a"]);
assert.equal(app.groups[1].hidden,true);
app.choose("year","2026");assert.deepEqual(app.visible(),["b"]);
app.choose("tag","information-economics");assert.deepEqual(app.visible(),[]);assert.equal(app.empty.hidden,false);
app.reset.events.click();assert.equal(app.visible().length,5);assert.equal(app.location.search,"");
app.choose("year","undated");assert.deepEqual(app.visible(),["d"]);
app.reset.events.click();app.choose("month","01");assert.deepEqual(app.visible(),["a","b"]);
app.choose("year","2027");app.choose("month","");assert.deepEqual(app.visible(),["a","c","e"]);
app.choose("month","02");app.choose("type","essay");assert.deepEqual(app.visible(),["c"]);
assert.equal(new URLSearchParams(app.location.search).get("month"),"02");
assert.deepEqual(start(app.location.search).visible(),["c"]);
assert.equal(start("?year=2040").visible().length,5);
console.log("PASS: year, month, undated/year-only dates, combined filters, groups, reset and shared URLs.");
