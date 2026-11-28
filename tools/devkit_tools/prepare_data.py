from pathlib import Path
import json, shutil, csv
R=Path(__file__).resolve().parents[1]; D=R/'03_DATA'; G=R/'04_GODOT_STARTER'/'data'
def save(name,data):
    p=D/name;p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8');shutil.copy(p,G/name)
p=json.loads((D/'products.json').read_text()); shutil.copy(D/'products.json',G/'products.json'); dims={i['id']:i['dimensions'] for i in p['products']}
items=[];y=.8
# A complete geometrical draft, no random layout. Slight vertical separation for initial solver.
for row in [[('shipping_box',-.55),('cracker_box',0),('shipping_box',.55)],[('ice_beam',0)],[('soda_blue',-.40),('soda_lime',0),('soda_blue',.40)],[('ice_beam',0)],[('jam_red',-.40),('jam_orange',0),('jam_red',.40)],[('cookie_pack',0)]]:
    h=dims[row[0][0]][1]
    for product,x in row:
        assert abs(dims[product][1]-h)<1e-7
        items.append(dict(id=f'p{len(items)+1:02d}',product_id=product,position=[x,round(y+h/2+.001,4),0.0],rotation_degrees=[0,0,0],counts_for_goal=True))
    y+=h+.002
level=dict(schema_version=1,id=1,world='boardwalk',title='First Stack',platform={'radius':1.08,'top_y':.8},goal={'type':'remove_count','required':8},base_shots=6,stars={'three_star_max_shots':2,'two_star_max_shots':4},products=items,layout_status='geometrically checked; not physically playtested')
save('level_01.json',level)
rows=[(1,'First Stack',12,'remove_count',8,6,2,4,'Single tower with a wide beam and cans'),(2,'Double Trouble',14,'remove_count',11,7,3,5,'Two legs, vulnerable bridge'),(3,'Rolling Cans',16,'remove_count',12,7,3,5,'Cylinders and lateral roll'),(4,'Heavy Center',18,'remove_count',14,8,4,6,'Heavy center and light outer supports'),(5,'Snack Bridge',20,'remove_count',16,8,4,6,'Long support beams and separate columns'),(6,'Cold Snap',20,'remove_count',16,9,4,6,'Breakable ice supports'),(7,'Lean Machine',22,'remove_count',18,9,5,7,'Offset load; stable until hit'),(8,'Twin Towers',24,'remove_count',20,10,5,8,'Linked towers'),(9,'Berry Target',25,'remove_tagged',5,10,5,8,'Five targeted red jars'),(10,'Big Finale',28,'remove_count',23,12,6,9,'Tall stack with heavy base')]
save('level_plan.json',{'schema_version':1,'world':'boardwalk','levels':[dict(id=a,title=b,planned_products=c,goal={'type':d,'required':e},base_shots=f,three_star_max_shots=g,two_star_max_shots=h,design=i,layout_status='draft in level_01.json' if a==1 else 'design only; hand-author layout') for a,b,c,d,e,f,g,h,i in rows]})
eco={'schema_version':1,'currency':'coins','initial_coins':250,'level_reward':{'base':100,'increment_per_10_levels':10,'maximum_base':200,'per_new_star':25,'milestone_interval':10,'milestone_reward':150,'repeat_base':0},'entry_cost':0,'lives':None,'upgrades':{'power':[{'level':i,'cost':c,'energy_multiplier':m} for i,c,m in [(1,300,1.06),(2,600,1.12),(3,1000,1.18),(4,1600,1.24)]],'ammo':[{'level':1,'cost':450,'bonus_shots':1},{'level':2,'cost':1000,'bonus_shots':2}]},'future_optional_boosters':[{'id':'heavy','cost':100},{'id':'burst','cost':150},{'id':'bounce','cost':120}], 'future_cosmetics':[{'id':'sunset','cost':400},{'id':'mint','cost':650},{'id':'ocean','cost':900},{'id':'festival','cost':1200},{'id':'midnight','cost':1800}], 'premium_currency_enabled':False,'iap_enabled':False,'ads_enabled':False}
save('economy.json',eco)
save('save_example.json',{'schema_version':1,'coins':250,'highest_unlocked_level':1,'levels':{},'upgrades':{'power':0,'ammo':0},'inventory':{},'equipped_skin':'default','settings':{'music':True,'sfx':True,'haptics':True,'language':'pl'}})
save('worlds.json',{'schema_version':1,'worlds':[{'id':'boardwalk','levels':[1,20],'name':'Sunny Boardwalk','mechanic':'Basic stacks, cans and crates','art':'01_boardwalk_gameplay.png'},{'id':'harbor','levels':[21,40],'name':'Harbor Festival','mechanic':'Heavy crates, rolling tins, split platforms','art':'02_harbor_impact.png'},{'id':'alpine','levels':[41,60],'name':'Alpine Station','mechanic':'Ice blocks, wooden boxes, slippery supports','art':'03_alpine_station.png'},{'id':'candy_works','levels':[61,80],'name':'Candy Works','mechanic':'Conveyor supports and light packaging','art':None},{'id':'rooftop','levels':[81,100],'name':'Rooftop Fair','mechanic':'Moving platform, wind purely cosmetic initially','art':None}]})
with (D/'economy_simulation.csv').open('w',newline='',encoding='utf8') as f:
    wr=csv.writer(f);wr.writerow(['level','stars','first_clear','new_stars','milestone','income','balance_before_purchases']); bal=250
    for l in range(1,101):
        s=2 if l%2 else 3;b=min(200,100+10*((l-1)//10));m=150 if l%10==0 else 0;inc=b+s*25+m;bal+=inc;wr.writerow([l,s,b,s*25,m,inc,bal])
print('Prepared data; level 1 has',len(items),'products, height',round(y-.8,3),'m')
