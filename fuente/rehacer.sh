set -e
cp data5_or.json data5_p0.json
for i in 0 1 2 3 4 5; do python3 pitas_gen.py $i > p$i.log 2>&1; python3 merge_p.py $i >> p$i.log 2>&1; grep -E "km2|sin recinto|sitios |Pitas listo" p$i.log; done
cp data5_p6.json data5.json; python3 fix.py | tail -5; python3 estadios.py; cp data5.json data5_pitas_final.json; bash rehacer_mir.sh; python3 t_pi.py
