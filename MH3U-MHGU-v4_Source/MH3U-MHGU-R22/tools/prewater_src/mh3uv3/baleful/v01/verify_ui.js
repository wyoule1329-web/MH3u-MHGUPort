const fs=require('fs'), assert=require('assert');
const html=fs.readFileSync('release/Field-Guide.html','utf8')
const items=[...html.matchAll(/type="checkbox" value="(\d+)"/g)].map(z=>({value:z[1],checked:false}))
const buttons=[...html.matchAll(/<button data-idx=(-?\d+)>/g)].map(z=>({dataset:{idx:z[1]}}))
const tot={}, list={replaceChildren(...e){this.e=e.map(z=>z.textContent)}};
const document={querySelectorAll:k=>k=='input'?items:buttons,querySelector:k=>k=='#total'?tot:list,createElement:k=>({})}
assert.deepEqual(items.map(z=>+z.value).sort((a,b)=>a-b),Array.from({length:14},(_,i)=>i))
assert.equal((html.match(/data:image\/png/g)||[]).length,11)
eval(html.split('<script>')[1].split('</script>')[0])
for(let [j,n,amt]of [[0,5,'45,000z'],[1,10,'90,000z'],[2,14,'402,000z']]){
 buttons[j].onclick()
 assert(tot.textContent.startsWith(n+' selected · '+amt))
 console.log(tot.textContent,list.e.join(', '))
 if(!j)assert(list.e.includes("16 × B.Giggi Piel"))
}
buttons[3].onclick();assert(!list.e.length)
const ingredients=fs.readFileSync('release/Recipes.csv','utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(','))
for(let mask=0;mask<16384;mask++){
 let price=0,needs={}
 for(const b of items){
  b.checked=!!(mask & (1<<b.value))
  if(b.checked){
   const row=ingredients[b.value];price+=+row[2]
   for(const entry of row.slice(3,7)){
    const [n,k]=entry.split(' × ');needs[k]=(needs[k]||0)+Number(n)
   }
  }
 }
 items[0].onchange()
 if(mask)assert(tot.textContent.includes(price.toLocaleString('en-US')+'z'))
 assert.deepEqual(list.e,Object.keys(needs).sort().map(k=>needs[k]+' × '+k))
}
console.log('PASS Equipment calculator quantities and costs for all 16,384 selections against Recipes.csv using an offline JS test.')
