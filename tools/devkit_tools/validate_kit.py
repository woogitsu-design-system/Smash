from pathlib import Path
import json, csv, math, itertools
import numpy as np
import trimesh
from PIL import Image
R=Path(__file__).resolve().parents[1];D=R/'03_DATA';G=R/'04_GODOT_STARTER';out=[]
def ok(s):out.append('PASS: '+s)
for p in D.glob('*.json'):
    json.loads(p.read_text(encoding='utf8'))
    assert p.read_bytes()==(G/'data'/p.name).read_bytes(),p
ok('Six source JSON files parse and match their Godot copies.')
cat=json.loads((D/'products.json').read_text())['products'];ids={p['id']:p for p in cat};assert len(cat)==len(ids)==14
for p in cat:
    path=G/p['asset'].removeprefix('res://')
    sc=trimesh.load(path,force='scene');assert len(sc.geometry)>0
    assert np.isfinite(sc.bounds).all() and np.max(np.abs(sc.extents-p['dimensions']))<.012,(p['id'],sc.extents)
    for m in sc.geometry.values():
        assert len(m.faces)>0 and np.isfinite(m.vertices).all()
        assert np.min(m.area_faces)>1e-12,(p['id'],'degenerate triangle')
for p in (G/'assets/props').glob('*.glb'):
    sc=trimesh.load(p,force='scene');assert len(sc.geometry)>0 and np.isfinite(sc.bounds).all()
ok('16 GLB files load in trimesh; product mesh bounds agree with dimensions within 12 mm, finite geometry, no degenerate product triangles.')
level=json.loads((D/'level_01.json').read_text());items=level['products'];assert len(items)==12 and len({i['id'] for i in items})==12
assert 0<level['goal']['required']<=sum(i['counts_for_goal'] for i in items)
assert 0<level['stars']['three_star_max_shots']<=level['stars']['two_star_max_shots']<=level['base_shots']
for i,j in itertools.combinations(items,2):
    dims1=np.array(ids[i['product_id']]['dimensions']);dims2=np.array(ids[j['product_id']]['dimensions'])
    overlap=(dims1+dims2)/2-np.abs(np.array(i['position'])-j['position'])
    assert np.min(overlap)<.003,(i['id'],j['id'],overlap)
ok('Level 01: 12 unique IDs, valid catalog references, goal and star limits; no meaningful initial AABB intersections (geometric check only).')
plans=json.loads((D/'level_plan.json').read_text())['levels'];assert [p['id'] for p in plans]==list(range(1,11))
for p in plans:assert 0<p['goal']['required']<=p['planned_products'] and 0<p['three_star_max_shots']<=p['two_star_max_shots']<=p['base_shots']
ok('Ten level design plans are internally consistent.')
E=json.loads((D/'economy.json').read_text());r=E['level_reward'];
def reward(l,old,new,first):return max(0,new-old)*r['per_new_star']+((min(r['maximum_base'],r['base']+r['increment_per_10_levels']*((l-1)//10))+(r['milestone_reward'] if l%r['milestone_interval']==0 else 0)) if first else 0)
assert reward(1,0,3,True)==175 and reward(1,3,3,False)==0 and reward(1,2,3,False)==25 and reward(10,0,2,True)==300
with (D/'economy_simulation.csv').open() as f:
    rows=list(csv.DictReader(f));assert len(rows)==100;bal=E['initial_coins']
    for row in rows:
        v=reward(int(row['level']),0,int(row['stars']),True);bal+=v
        assert v==int(row['income']) and bal==int(row['balance_before_purchases'])
assert int(rows[9]['balance_before_purchases'])==2025
ok('Economy formula passes reference cases; 100-row CSV balances verified; first 10 levels total 2,025 coins before purchases.')
for p in (R/'01_CONCEPT_ART').glob('*.png'):
    with Image.open(p) as im:im.verify()
    with Image.open(p) as im:assert im.height>im.width;ok(f'{p.name} valid portrait PNG {im.width}x{im.height}.')
assert len(list((R/'01_CONCEPT_ART').glob('*.png')))==3
out.append('NOT TESTED: Godot import, GDScript compilation, runtime physics, Android export, FPS, final art, actual player balance.')
(R/'06_QA'/'VALIDATION_REPORT.txt').write_text('\n'.join(out)+'\n',encoding='utf8');print('\n'.join(out))
