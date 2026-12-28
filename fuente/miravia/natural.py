import osmium,pickle
BB=(-95.85,35.9,-88.9,40.75)
def inbb(cs):
    xs=[c[0] for c in cs];ys=[c[1] for c in cs]
    return not(max(xs)<BB[0] or min(xs)>BB[2] or max(ys)<BB[1] or min(ys)>BB[3])
out={'river':[],'stream':[],'water':[],'wood':[],'cliff':[],'wetland':[]}
fp=osmium.FileProcessor('/home/claude/dl/osm/miravia.osm.pbf').with_areas(osmium.filter.KeyFilter('natural','landuse','waterway')).with_filter(osmium.filter.KeyFilter('waterway','natural','landuse'))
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
pickle.dump(out,open('/tmp/osm/nat_mi.pkl','wb'));print({k:len(v) for k,v in out.items()})
