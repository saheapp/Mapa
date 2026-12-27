import osmium,pickle
BB=(-91.8,37.6,-87.9,42.1)
def inbb(cs):
    xs=[c[0] for c in cs];ys=[c[1] for c in cs]
    return not(max(xs)<BB[0] or min(xs)>BB[2] or max(ys)<BB[1] or min(ys)>BB[3])
out={'river':[],'stream':[],'water':[],'wood':[],'cliff':[],'wetland':[]}
fp=osmium.FileProcessor('/tmp/osm/illinois.osm.pbf').with_areas(osmium.filter.KeyFilter('natural','landuse','waterway')).with_filter(osmium.filter.KeyFilter('waterway','natural','landuse'))
for o in fp:
    t=o.tags
    if o.is_way():
        w=t.get('waterway')
        if w=='river' or (w=='stream' and t.get('name')):
            cs=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
            if len(cs)>1 and inbb(cs): out[w].append((t.get('name',''),cs))
    elif o.is_area():
        n=t.get('natural');l=t.get('landuse')
        k='water' if (n=='water' or l=='reservoir' or t.get('waterway')=='riverbank') else 'wood' if (n=='wood' or l=='forest') else None
        if not k: continue
        polys=[]
        for r in o.outer_rings():
            cs=[(p.lon,p.lat) for p in r]
            if inbb(cs): polys.append((cs,[[(p.lon,p.lat) for p in i] for i in o.inner_rings(r)]))
        if polys: out[k].append((t.get('name',''),t.get('water',''),polys))
# orilla oeste (fuera de Illinois): datos anteriores
old=pickle.load(open('nat.old.pkl','rb'))
def west(pts):
    x=sum(p[0] for p in pts)/len(pts);y=sum(p[1] for p in pts)/len(pts);return x<-90.25 and y<39.3 and (y>38.0 or x<-90.4)
seen={k:{(round(c[0][0],5),round(c[0][1],5)) for n,c in out[k]} for k in('river','stream')}
for k in('river','stream'):
    out[k]+=[(n,c) for n,c in old[k] if (round(c[0][0],5),round(c[0][1],5)) not in seen[k]]
for k in('water','wood'):
    have={(round(p[0][0][0][0],5),round(p[0][0][0][1],5)) for n,t,p in out[k]}
    out[k]+=[(n,t,p) for n,t,p in old[k] if (round(p[0][0][0][0],5),round(p[0][0][0][1],5)) not in have]
pickle.dump(out,open('/tmp/osm/nat.pkl','wb'))
print({k:len(v) for k,v in out.items()})
