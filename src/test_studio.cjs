const assert=require('assert'),vm=require('vm')
const elements={}
function node(){return {style:{},children:[],value:'',setAttribute(){},replaceChildren(...xs){this.children=xs;this.textContent=''},append(...xs){this.children.push(...xs)}}}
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
 console.log('Verified four recovery forms and menu isolation')
 console.log('Verified party, serving, ambiguity and invalidation')
 console.log('Verified Bridge 4B panel')
 console.log('Passed live API, seven presets, branch selections, preview, apply, undo, negative and invalidation checks')
}
main().catch(e=>{console.error(e);process.exitCode=1})
