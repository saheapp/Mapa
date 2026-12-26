import osmium,json,sys,pickle
BB=(-90.9,37.7,-88.8,39.4)
wkb=None
def inbb(cs): 
    xs=[c[0] for c in cs];ys=[c[1] for c in cs]
    return not(max(xs)<BB[0] or min(xs)>BB[2] or max(ys)<BB[1] or min(ys)>BB[3])
out={'river':[],'stream':[],'water':[],'wood':[],'cliff':[],'wetland':[]}
keys=osmium.filter.KeyFilter('waterway','natural','landuse')
fp=osmium.FileProcessor('/tmp/osm/orma.osm.pbf').with_areas(osmium.filter.KeyFilter('natural','landuse','waterway')).with_filter(keys)
for o in fp:
    t=o.tags
    if o.is_way():
        k=t.get('waterway') if t.get('waterway') in('river','stream') else ('cliff' if t.get('natural')=='cliff' else None)
        if not k: continue
        cs=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
        if len(cs)>1 and inbb(cs): out[k].append((t.get('name',''),cs))
    elif o.is_area():
        n=t.get('natural');l=t.get('landuse')
        k='water' if (n=='water' or l=='reservoir' or t.get('waterway')=='riverbank') else 'wood' if (n=='wood' or l=='forest') else 'wetland' if n=='wetland' else None
        if not k: continue
        polys=[]
        for r in o.outer_rings():
            cs=[(p.lon,p.lat) for p in r]
            if inbb(cs): polys.append((cs,[[(p.lon,p.lat) for p in i] for i in o.inner_rings(r)]))
        if polys: out[k].append((t.get('name',''),t.get('water',''),polys))
pickle.dump(out,open('/tmp/osm/nat.pkl','wb'))
print({k:len(v) for k,v in out.items()})
