const assert=require('assert'),vm=require('vm')
const elements={}
function node(){return {style:{},children:[],value:'',setAttribute(){},focus(){},replaceChildren(...xs){this.children=xs;this.textContent=''},append(...xs){this.children.push(...xs)}}}
function el(id){return elements[id]??=node()}
const url=process.argv[2]||'http://127.0.0.1:8134'
const ctx={document:{createElement:node,getElementById:el},fetch:(path,args)=>fetch(url+path,args)}
async function main(){
 const code=(await (await fetch(url)).text()).split('<script>')[1].split('</script>')[0]
 await vm.runInNewContext(code,ctx)
 const click=async(i)=>el('options').children[i].onclick()
 assert.equal(el('rows').children.length,16)
 assert(el('title').textContent.includes('request'))
 await click(1);assert(el('title').textContent.includes('iced tea'))
 await click(0);assert.equal(el('count').textContent,'4 → 12')
 await click(0);assert.equal(el('qtyB').value,12)
 await click(0);assert.equal(el('qtyB').value,4)
 await ctx.load(1);assert.equal(el('count').textContent,'4 → 6')
 await ctx.load(2);await click(1);assert(el('mode').textContent.includes('Hold'))
 await ctx.load(3);assert.equal(el('count').textContent,'19 → 11')
 assert(el('votes').children[0].textContent.includes('SUB'))
 await ctx.load(4);await click(0);assert.equal(el('count').textContent,'6 → 12')
 await ctx.load(5);assert.equal(el('count').textContent,'9 → 3')
 await ctx.load(6);assert.equal(el('count').textContent,'15 → 8')
 el('requests').value='do not add 2 L of ताक';el('requests').oninput()
 assert.equal(el('options').children.length,0)
 await ctx.refresh();assert(el('mode').textContent.includes('Hold'))
 await el('addCase').onclick()
 assert(el('bridgeResult').textContent.includes('8 → 10'))
 assert(el('bridgeEvidence').textContent.includes('archived 4B'))
 await el('setCase').onclick()
 assert(el('bridgeResult').textContent.includes('8 → 3'))
 assert(el('bridgeEvidence').textContent.includes('SET B'))
 await el('partyCase').onclick()
 assert(el('portionResult').textContent.includes('2 × pizza'))
 assert(el('portionTrace').textContent.includes('three people'))
 await el('sideCase').onclick()
 assert(el('portionResult').textContent.includes('1 × french fries'))
 for(const k of ['eachCase','unsafeCase']){
  await el(k).onclick()
  assert(el('portionResult').textContent.startsWith('Hold'))
 }
 el('portionInput').oninput()
 assert.equal(el('portionResult').textContent,'')
 for(const [id,value] of Object.entries({addOne:'1 × brownie',twoOrders:'2 × fettuccine alfredo',wellCase:'1 × large pizza',pastCase:'1 × brownie',partyOnly:'Hold',speculate:'Hold'})){
  await el(id).onclick()
  assert(el('portionResult').textContent.includes(value),id)
 }
 el('orderMenu').onchange()
 assert.equal(el('portionResult').textContent,'')
 await el('variantCase').onclick()
 assert(el('segResult').textContent.includes('temperature'))
 assert.equal(el('segOptions').children.length,2)
 await el('segAudit').onclick()
 assert(el('segVote').textContent.includes('Model audit only'))
 assert(el('segResult').textContent.includes('temperature'))
 assert.equal(el('segOptions').children.length,2)
 const original=el('segInput').value
 el('segOptions').children[1].onclick()
 assert.equal(el('segInput').value,original)
 assert.equal(el('segName').textContent,'Latte (Iced)')
 assert.equal(el('segDraft').hidden,false)
 assert.equal(el('segResult').textContent,'')
 await el('segRun').onclick()
 assert(el('segResult').textContent.includes('Restate'))
 for(const bad of ['0','-1','2.5','02','1e2','1000']){
  el('segQty').value=bad
  el('segQty').oninput()
  await el('segRun').onclick()
  assert(el('segResult').textContent.includes('Restate'))
 }
 el('segQty').value='2'
 el('segQty').oninput()
 await el('segQty').onkeydown({key:'Enter',preventDefault(){}})
 assert(el('segResult').textContent.includes('2 × Latte (Iced)'),el('segResult').textContent)
 el('segReset').onclick()
 assert.equal(el('segInput').value,original)
 assert.equal(el('segDraft').hidden,true)
 assert.equal(el('segQty').value,'')
 el('segInput').value='two iced lattes'
 el('segInput').oninput()
 await el('segRun').onclick()
 assert(el('segResult').textContent.includes('2 × Latte (Iced)'),el('segResult').textContent)
 await el('accentCase').onclick()
 assert(el('segResult').textContent.includes('2 × Jalapeño Burger'))
 el('segSource').value='unknown'
 el('segSource').onchange()
 await el('segRun').onclick()
 assert(el('segResult').textContent.startsWith('Hold'))
 await el('duplicateCase').onclick()
 assert(el('segResult').textContent.startsWith('Hold'))
 assert(el('segResult').textContent.includes('read the same'))
 assert.equal(el('segOptions').children.length,0)
 await el('spiceCase').onclick()
 assert(el('segResult').textContent.includes('spice level'))
 el('segOptions').children[0].onclick()
 el('segQty').value='4'
 el('segMenu').oninput()
 assert.equal(el('segDraft').hidden,true)
 assert.equal(el('segQty').value,'')
 assert.equal(el('segOptions').children.length,0)
 const savedFetch=ctx.fetch
 let finish
 ctx.fetch=()=>new Promise(resolve=>{finish=resolve})
 const pending=el('variantCase').onclick()
 el('segInput').oninput()
 finish({ok:true,json:async()=>({base:'Old item',count:5})})
 await pending
 assert.equal(el('segResult').textContent,'')
 ctx.fetch=savedFetch
 console.log('Verified explicit quantity, keyboard submission, reset and stale replies')
 console.log('Verified temperature choice, quantity, spelling, duplicate and spice controls')
 console.log('Verified four recovery forms and menu isolation')
 console.log('Verified party, serving, ambiguity and invalidation')
 console.log('Verified Bridge 4B panel')
 console.log('Passed live API, seven presets, branch selections, preview, apply, undo, negative and invalidation checks')
}
main().catch(e=>{console.error(e);process.exitCode=1})
