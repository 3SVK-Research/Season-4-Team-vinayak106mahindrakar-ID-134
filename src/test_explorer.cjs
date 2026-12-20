const fs=require('fs'),vm=require('vm'),assert=require('assert')
const elements={}
function el(){return {children:[],value:0,style:{},replaceChildren(...c){this.children=c},append(...c){this.children.push(...c)}}}
const ctx={document:{createElement:el,getElementById:id=>elements[id]??=el()},Option:function(t,v){this.text=t;this.value=v}}
const code=fs.readFileSync('../assets/compare.html','utf8').split('<script>')[1].split('</script>')[0]
vm.runInNewContext(code,ctx)
for(let i=0;i<960;i+=2){
 ctx.select(i)
 assert.equal(elements.worlds.children.length,2)
 assert(elements.status.textContent.startsWith('Benchmark lines '+(i+1)+' and '+(i+2)+' '))
}
elements.valid.onclick();assert(elements.status.textContent.includes('lines 1 and 2 '))
elements.fraction.onclick();assert(elements.lab.textContent.includes('100 ml would be left'))
elements.pdim.value='g';ctx.calc();assert(elements.lab.textContent.includes('compatible'))
elements.unknown.onclick();assert(elements.status.textContent.includes('lines 13 and 14 '))
console.log('Passed 480 pair views, shortcuts and calculator checks')
