"""Original procedural blockout meshes. Requires numpy, trimesh, Pillow.
These are editable starting models, not the finished art in concept screenshots.
Coordinates: Y up, meters, centered origin, base at -height/2.
"""
from pathlib import Path
import json, math
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_GODOT_STARTER'/'assets'
DATA=ROOT/'03_DATA'
OUT.mkdir(exist_ok=True)

def color(c):
    return tuple(int(c[i:i+2],16) for i in (0,2,4))+(255,)
def mat(c,metal=0.,rough=.42,name='material',img=None):
    return PBRMaterial(name=name,baseColorFactor=color(c),metallicFactor=metal,roughnessFactor=rough,baseColorTexture=img)
def apply(mesh,m):
    mesh.visual=TextureVisuals(uv=np.zeros((len(mesh.vertices),2)),material=m)
    return mesh

def box(dim,c,metal=0,rough=.5):
    return apply(trimesh.creation.box(extents=dim),mat(c,metal,rough))
def lathe(profile,m,n=48):
    # Closed ring profile, positive height along Y. Use consistent outward winding.
    clean=[]
    for pair in profile:
        if not clean or max(abs(pair[k]-clean[-1][k]) for k in (0,1))>1e-9:
            clean.append(pair)
    profile=clean
    verts=[];uv=[]; faces=[]
    for y,r in profile:
        for i in range(n+1):
            a=2*math.pi*i/n
            verts.append((r*math.cos(a),y,r*math.sin(a)))
            uv.append((i/n,(y-profile[0][0])/(profile[-1][0]-profile[0][0])))
    for j in range(len(profile)-1):
        for i in range(n):
            a=j*(n+1)+i; b=a+1;c=a+n+1;d=c+1
            if profile[j][1] > 0: faces.append((a,c,b))
            if profile[j+1][1] > 0: faces.append((b,c,d))
    mesh=trimesh.Trimesh(vertices=verts,faces=faces,process=False)
    mesh.visual=TextureVisuals(uv=np.array(uv),material=m)
    return mesh

def cylinder(r,h,c,metal=0.,rough=.4):
    return lathe([(-h/2,0),(-h/2,r*.97),(-h/2+.007,r),(h/2-.007,r),(h/2,r*.97),(h/2,0)],mat(c,metal,rough))
def move(m,x=0,y=0,z=0):
    m.apply_translation([x,y,z]);return m

def label(kind,base):
    im=Image.new('RGB',(512,256),'#'+base); d=ImageDraw.Draw(im)
    # original geometry, intentionally no names, real logos, or copied color ribbons
    d.rounded_rectangle((10,10,502,246),radius=22,outline='#f5e5c5',width=7)
    if kind=='cola':
        for x,y,r in [(110,65,12),(144,104,20),(115,155,10),(390,185,16),(423,140,10),(450,70,18)]:
            d.ellipse((x-r,y-r,x+r,y+r),fill='#ffcc76')
        d.polygon([(230,42),(294,90),(276,196),(205,196),(187,90)],fill='#f1ce8d')
        d.polygon([(239,67),(269,91),(253,168),(226,168),(214,91)],fill='#713d29')
    elif kind=='soda':
        for x in (95,185,280,375):
            d.line((x,225,x+45,135,x+10,135,x+70,40),fill='#72e9ef',width=17,joint='curve')
        for x,y in [(72,63),(166,193),(350,54),(444,205)]:d.ellipse((x-10,y-10,x+10,y+10),outline='#e4fcff',width=4)
    elif kind=='cookies':
        for x,y in [(184,115),(323,145)]:
            d.ellipse((x-65,y-42,x+65,y+67),fill='#442919');d.ellipse((x-63,y-31,x+63,y+53),fill='#fff1ce');d.ellipse((x-65,y-52,x+65,y+28),fill='#392318',outline='#845337',width=4)
            for a in range(0,360,60):
                xx=x+36*math.cos(math.radians(a));yy=y-13+20*math.sin(math.radians(a));d.ellipse((xx-5,yy-5,xx+5,yy+5),fill='#b38b64')
    elif kind in ('berry','orange'):
        for x,y in [(205,115),(270,108),(245,157),(305,145)]:
            d.ellipse((x-36,y-36,x+36,y+36),fill='#f7474d' if kind=='berry' else '#ffc042',outline='#f7e4aa',width=3)
        d.polygon([(250,80),(265,42),(310,64)],fill='#6ab55e')
    elif kind in ('chips','cereal'):
        for x,y in [(180,110),(250,145),(320,110)]:
            d.ellipse((x-51,y-28,x+51,y+28),fill='#ffdc70',outline='#c17f28',width=4)
            if kind=='cereal': d.ellipse((x-18,y-11,x+18,y+11),fill='#925d24')
    elif kind=='milk':
        d.polygon([(0,140),(70,95),(155,160),(250,105),(345,160),(435,90),(512,130),(512,256),(0,256)],fill='#f7f3db')
        d.ellipse((210,54,302,146),fill='#f7f3db')
    else:
        d.line((60,180,452,180),fill='#e8bf80',width=10)
    return im

def panel(w,h,z,kind,base,side=1):
    # Front (+Z), back not needed: add second panel if desired.
    v=np.array([[-w/2,-h/2,z],[w/2,-h/2,z],[w/2,h/2,z],[-w/2,h/2,z]])
    f=[[0,1,2],[0,2,3]]
    if side==-1:f=[[0,2,1],[0,3,2]]
    m=trimesh.Trimesh(vertices=v,faces=f,process=False)
    m.visual=TextureVisuals(uv=np.array([[0,0],[1,0],[1,1],[0,1]]),material=mat('ffffff',0,.6,kind,label(kind,base)))
    return m

def ringlabel(r,h,kind,c,y=0):
    return move(lathe([(-h/2,r),(h/2,r)],mat('ffffff',0,.42,kind,label(kind,c))),y=y)

catalog=[]
def product(pid,dim,category,mass,friction,bounce,meshes,collider='box',damage=None):
    sc=trimesh.Scene()
    for i,m in enumerate(meshes):sc.add_geometry(m,node_name=f'{pid}_{i}')
    path=OUT/'products'/f'{pid}.glb'; path.write_bytes(sc.export(file_type='glb'))
    catalog.append(dict(id=pid,asset=f'res://assets/products/{pid}.glb',dimensions=list(dim),collider=collider,material=category,mass=mass,friction=friction,bounce=bounce,damage_profile=damage or 'none',triangles=sum(len(m.faces) for m in meshes)))

# bottles: generic straight body, tapered shoulder, red cap; no contour replica
for pid,c,kind in [('cola_glass','ad3d31','cola'),('orange_bottle','ee9329','orange')]:
    h=.62;r=.145
    pr=[(-h/2,0),(-h/2,.115),(-h/2+.023,r),(-.08,r),(.075,r*.98),(.15,r*.63),(.20,.052),(.28,.052),(.29,0)]
    body=lathe(pr,mat('422016' if kind=='cola' else 'e9a235',.04,.22))
    lab=ringlabel(r+.0015,.21,kind,c,y=-.09)
    cap=move(cylinder(.060,.04,'d74337' if kind=='cola' else '6a9d43',.25,.33),y=.29)
    product(pid,(.29,.62,.29),'glass' if kind=='cola' else 'plastic',.65 if kind=='cola' else .35,.45,.12 if kind=='cola' else .25,[body,lab,cap],'cylinder','glass' if kind=='cola' else 'dent')
for pid,c in [('soda_blue','174bc6'),('soda_lime','398949')]:
    h=.46;r=.15
    body=cylinder(r,h,c,.4,.25)
    lab=ringlabel(r+.001,.395,'soda',c)
    top=move(cylinder(.139,.014,'c1c8cb',.8,.25),y=h/2-.007)
    tab=move(box((.075,.009,.041),'aebbc1',.85,.25),y=h/2+.004)
    product(pid,(.30,.469,.30),'metal',.6,.28,.35,[body,lab,top,tab],'cylinder','dent')
for pid,kind,base,fruit in [('jam_red','berry','ae2539','a32d38'),('jam_orange','orange','ef992c','ed9c28')]:
    h=.34;r=.17
    jar=cylinder(r,h-.04,fruit,.03,.2)
    lab=ringlabel(r+.002,.19,kind,base)
    lid=move(cylinder(r+.005,.04,'efe0a8',.45,.3),y=.15)
    product(pid,(.35,.34,.35),'glass',.7,.45,.1,[move(jar,y=-.02),lab,lid],'cylinder','glass')
product('chips_tube',(.30,.54,.30),'cardboard',.32,.48,.16,[cylinder(.15,.54,'e27b29'),ringlabel(.151,.47,'chips','e27b29'),move(cylinder(.151,.018,'e8c582',.15),y=.261)],'cylinder','spill')
for pid,dim,c,kind in [('cookie_pack',(.52,.20,.34),'15418e','cookies'),('cereal_box',(.50,.55,.32),'e8a328','cereal'),('milk_carton',(.32,.55,.32),'247fa7','milk'),('cracker_box',(.52,.42,.40),'c69453','chips'),('shipping_box',(.52,.42,.40),'b77a45','generic')]:
    w,h,d=dim
    meshes=[box(dim,c),panel(w*.96,h*.93,d/2+.001,kind,c),panel(w*.96,h*.93,-d/2-.001,kind,c,-1)]
    if pid=='shipping_box': meshes.append(move(box((.075,.002,d*.97),'e9c58e'),y=h/2+.001))
    product(pid,dim,'cardboard',.25,.55,.05,meshes,'box','spill')
product('ice_beam',(1.44,.20,.40),'ice',1.2,.24,.05,[box((1.44,.20,.40),'40b6d9',.08,.26)],'box','ice')
product('wood_crate',(.52,.42,.40),'wood',2.2,.65,.05,[box((.52,.42,.40),'ae713d')]+[move(box((.045,.39,.009),'d99c53'),x=x,z=.204) for x in (-.22,.22)]+[move(box((.48,.045,.009),'e0a562'),y=y,z=.204) for y in (-.18,.18)]+[move(box((.45,.018,.009),'cf9250'),y=y,z=.204) for y in (-.09,0,.09)],'box','wood')
# Original cannon blockout: no lightning emblem, turquoise/coral/cream.
sc=trimesh.Scene()
for i,m in enumerate([move(cylinder(.42,.12,'df6c53',.05,.34),y=-.20),move(cylinder(.27,.19,'f7d69d',.05,.35),y=-.055)]):sc.add_geometry(m,node_name=f'base_{i}')
# barrel local forward is -Z; pivot at y=0.18; main cylinder Y transformed to Z
for i,(r,h,c,z) in enumerate([(.22,.74,'14a4af',0),(.248,.10,'f3d5a1',-.21),(.251,.10,'e76a51',-.36),(.198,.14,'e76a51',.33)]):
    m=cylinder(r,h,c,.13,.3);m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0]));move(m,y=.18,z=z);sc.add_geometry(m,node_name=f'barrel_{i}')
(OUT/'props'/'cannon_blockout.glb').write_bytes(sc.export(file_type='glb'))
# Projectile mesh with two hemispheres distinct colors, simplified single material.
s=trimesh.creation.icosphere(subdivisions=3,radius=.115);apply(s,mat('df644d',.04,.33));(OUT/'props'/'ball.glb').write_bytes(trimesh.Scene(s).export(file_type='glb'))
(DATA/'products.json').write_text(json.dumps({'schema_version':1,'units':'meters; centered pivots','models_status':'procedural blockout, replace/refine for release','products':catalog},indent=2),encoding='utf8')
print('Created',len(catalog),'product GLBs and 2 prop GLBs')
