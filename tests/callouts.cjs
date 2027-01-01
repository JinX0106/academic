const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const code=fs.readFileSync(process.argv[2],'utf8');
class E {
 constructor(tag='DIV'){this.tagName=tag;this.events={};this.open=false;this.parentElement=null;}
 addEventListener(name,fn){(this.events[name]||=[]).push(fn);}
 fire(name,event={}){for(const fn of this.events[name]||[])fn(event);}
}
(async()=>{
 const outer=new E('DETAILS'),inner=new E('DETAILS'),heading=new E('H1'),block=new E('SPAN');
 inner.parentElement=outer;heading.parentElement=inner;block.parentElement=inner;
 heading.closest=block.closest=()=>outer;
 let jumps=0;heading.scrollIntoView=block.scrollIntoView=()=>jumps++;
 const document=new E();document.readyState='interactive';
 document.querySelector=()=>outer;document.getElementById=id=>({hidden:heading,'块':block})[id];
 const window=new E();window.location=new URL('https://example.test/academic/entries/a/#hidden');
 let finishMath;window.AcademicMath={promise:new Promise(resolve=>{finishMath=resolve;})};
 vm.runInNewContext(code,{document,window,URL,requestAnimationFrame:fn=>fn()});
 assert.equal(inner.open,true);assert.equal(outer.open,true);assert.equal(jumps,1);
 finishMath();await window.AcademicMath.promise;await Promise.resolve();assert.equal(jumps,2);
 inner.open=outer.open=false;window.location.hash='#%E5%9D%97';window.fire('hashchange');
 assert.equal(inner.open,true);assert.equal(outer.open,true);assert.equal(jumps,3);
 function click(href,props={},linkProps={}){
  const link={href,hasAttribute:()=>false,...linkProps};
  document.fire('click',{target:{closest:()=>link},button:0,...props});
 }
 inner.open=outer.open=false;click('https://example.test/academic/entries/a/#hidden');
 assert.equal(inner.open,true);assert.equal(outer.open,true);
 for(const [href,props,linkProps] of [
  ['https://external.test/#hidden',{},{}],
  ['https://example.test/academic/entries/b/#hidden',{},{}],
  ['https://example.test/academic/entries/a/?q=x#hidden',{},{}],
  ['#hidden',{ctrlKey:true},{}],['#hidden',{metaKey:true},{}],['#hidden',{button:1},{}],
  ['#hidden',{}, {target:'_blank'}],['#hidden',{}, {hasAttribute:()=>true}]
 ]){
  inner.open=outer.open=false;click(href,props,linkProps);assert.equal(inner.open,false);
 }
 window.location.hash='#%INVALID';window.fire('hashchange');
 window.location.hash='#missing';window.fire('hashchange');
 vm.runInNewContext(code,{document:{querySelector:()=>null}});
 console.log('PASS: initial/nested callout anchors, heading and block links, post-math positioning, invalid hashes, native links and modified-click preservation.');
})().catch(error=>{console.error(error);process.exitCode=1;});
