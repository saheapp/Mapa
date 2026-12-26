import re
base=open('base.html').read();head=base[:base.index('<script>')]
old=base[base.index('<script>'):]
rest=old[old.index('const P=new Map()'):old.index('</script>')]
def rep(a,b):
    global rest; assert a in rest,a; rest=rest.replace(a,b)
a=rest.index('const main=(');b=rest.index('function dijkstra')
rest=rest[:a]+'''const main=(()=>{const c=new Int32Array(N.length);let best=[];for(let i=0;i<N.length;i++){if(c[i]||!E[i].some(e=>!e[2]))continue;const q=[i],all=[i];c[i]=1;while(q.length){const u=q.pop();for(const[v,,hw]of E[u])if(!hw&&!c[v]){c[v]=1;q.push(v);all.push(v)}}if(all.length>best.length)best=all}return best})();
const snap=o=>main.reduce((b,i)=>Math.hypot(N[i][0]-o.x,N[i][1]-o.y)<Math.hypot(N[b][0]-o.x,N[b][1]-o.y)?i:b,main[0]);
'''+rest[b:]
rep("function metro(a,b){","function metro(a,b){const far=o=>S.every((_,i)=>walk([o.x,o.y],pos(i))>45);if(far(a)||far(b))return null;")
rep("k=Math.max(.8,Math.min(12,s/base))","k=Math.max(.12,Math.min(12,s/base))")
rep("cx=x;cy=y;k=Math.max(k,6);select(i.p?{...i,x,y}:i)","cx=x;cy=y;k=i.n.startsWith('Palacio')?16:i.type=='Ciudad'?3:i.type.startsWith('Cabecera')||i.type=='Poblado'?5:Math.max(k,6);select(i.p?{...i,x,y}:i)")
head=head.replace('aria-label="Mapa de la C.A. de Or"','aria-label="Mapa de la C.A. de Or y el Distrito de Orma"').replace('.map path.b{','.map path.bl{pointer-events:none}.map path.b{')
head=re.sub(r'(name="claude:search" content=")[^"]*','\\1Mapa interactivo de prueba de la Ciudad Autónoma de Or y el Distrito de Orma, parecido a una app de mapas. Permite tocar edificios, calles y lugares, buscar, ver cómo llegar, medir y ver coordenadas.',head)
html=head+'<script>\nconst D='+open('data.json').read()+';\n'+open('core.js').read()+rest+'</script></body></html>'
open('index.html','w').write(html)
open('check.js','w').write(html.split('<script>')[1].split('</script>')[0])
