const fs=require('fs'),vm=require('vm'),assert=require('assert')
const elements={}
function node(){return {children:[],value:'',replaceChildren(...c){this.children=c},append(...c){this.children.push(...c)}}}
function el(id){return elements[id]??=node()}
const ctx={document:{createElement:node,getElementById:el}}
el('split').value='transfer'
el('model').value='cascade'
el('filter').value='all'
const code=fs.readFileSync('../assets/route-view.html','utf8').split('<script>')[1].split('</script>')[0]
vm.runInNewContext(code,ctx)
const stats=JSON.parse(fs.readFileSync('../assets/intent.json','utf8'))
let total=0
for(const [split,n] of [['transfer',256],['pack',960],['field',864]]){
 el('split').value=split
 el('filter').value='all'
 for(const model of ['pack2','arithmetic','grammar','lexical-confirmed','intent-calculator','cascade']){
  el('model').value=model
  ctx.refresh()
  const m=stats[split][model].overall
  assert.deepEqual(el('stats').children.map(x=>x.children[1].textContent),[m.correct+' / '+n,m.served_correct,m.unnecessary_holds,m.wrong_previews])
 }
 for(let i=0;i<n;i++){
  assert(el('where').textContent.includes('line '+(i+1)+' ·'))
  assert.equal(el('items').children.length,3)
  assert.equal(el('cards').children.length,6)
  const q=el('query').textContent
  el('pair').onclick()
  assert.equal(q,el('query').textContent)
  assert(el('where').textContent.includes('line '+((i^1)+1)+' ·'))
  el('next').onclick()
  total++
 }
 for(const filter of ['held','rescued','wrong','ask']){
  el('filter').value=filter
  ctx.refresh()
  if(split==='transfer')assert.equal(el('detail').hidden,filter!=='rescued')
 }
}
console.log(total,'cases, world switches, six methods and filters passed')
