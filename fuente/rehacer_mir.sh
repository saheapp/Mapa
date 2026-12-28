set -e
cp data5_pitas_final.json data5_m0.json
for i in 0 1 2 3 4 5 6 7; do
  python3 mir_gen.py $i > m$i.log 2>&1; python3 mir_merge.py $i >> m$i.log 2>&1
  grep -E "km2|sin recinto|sitios |Miravia listo" m$i.log
done
cp data5_m8.json data5.json; python3 fix.py | tail -4; python3 lazy.py > lazy.log 2>&1; node --check check.js; python3 t_mi.py
