import math,json
exec(open('georef/q4.py').read().split('import json as J')[0])
ids=lab[pos['amarillo'][1]-14:pos['amarillo'][1]+15,pos['amarillo'][0]-14:pos['amarillo'][0]+15];i=np.bincount(ids[ids>0]).argmax()
pol,mk=dist(ndimage.binary_fill_holes(lab==i));regs=regiones(mk)
json.dump({'nostra':{'terr':pol,'regs':regs}},open('georef/contornos_n.json','w'))
print('regiones',len(regs),[[round(float(v),2) for v in np.mean(q,axis=0)] for q in regs])
p=np.array(pol);print(p.min(0),p.max(0))
