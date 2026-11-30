"""Editable metre-scale pod blockout; no generative geometry or external dependencies."""
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / 'generated/storyboard/pod-cradle-blockout-v001'
OUT.mkdir(parents=True, exist_ok=True)
meshes, lines, labels = [], [], []

def mesh(name, verts, faces, mat):
    meshes.append(dict(name=name, verts=verts, faces=faces, mat=mat))

def ellipsoid(name, at, scale, mat, rings=8, seg=12):
    v=[]
    for j in range(rings+1):
        a=math.pi*j/rings
        for i in range(seg):
            b=math.tau*i/seg
            v.append([at[0]+scale[0]*math.sin(a)*math.cos(b),at[1]+scale[1]*math.sin(a)*math.sin(b),at[2]+scale[2]*math.cos(a)])
    f=[]
    for j in range(rings):
        for i in range(seg):
            a=j*seg+i;b=j*seg+(i+1)%seg;c=b+seg;d=a+seg
            f.extend([[a,b,c],[a,c,d]])
    mesh(name,v,f,mat)

def beam(name, a, b, width, depth, mat):
    a=np.array(a);b=np.array(b);d=b-a;d=d/np.linalg.norm(d)
    u=np.cross(d,[0,0,1])
    if np.linalg.norm(u)<.01:u=np.array([1.,0,0])
    u=u/np.linalg.norm(u)*width/2;v=np.cross(d,u);v=v/np.linalg.norm(v)*depth/2
    pts=[(p+su*u+sv*v).tolist() for p in [a,b] for su,sv in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    quads=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
    mesh(name,pts,[[q[0],q[1],q[2]] for q in quads]+[[q[0],q[2],q[3]] for q in quads],mat)

R=1.85;CZ=.95;FR=math.sqrt(R*R-CZ*CZ)
v=[[0,0,0]]+[[FR*math.cos(i*math.tau/72),FR*math.sin(i*math.tau/72),0] for i in range(72)]
mesh('flat deck',v,[[0,i+1,(i+1)%72+1] for i in range(72)],'floor')
for z in [0,.95,1.8,2.45]:
    rr=math.sqrt(R*R-(z-CZ)**2)
    lines.append(dict(points=[[rr*math.cos(i*math.tau/96),rr*math.sin(i*math.tau/96),z] for i in range(97)],mat='shell'))
for angle in range(0,360,45):
    a=math.radians(angle)
    lines.append(dict(points=[[R*math.sin(t)*math.cos(a),R*math.sin(t)*math.sin(a),CZ+R*math.cos(t)] for t in np.linspace(0,math.acos(-CZ/R),45)],mat='shell'))
lines.append(dict(points=[[.45*math.cos(i*math.tau/64),.45*math.sin(i*math.tau/64),.012] for i in range(65)],mat='clearance'))

for name,angle,person in [('Harper',90,'harper'),('Taffy',210,'taffy'),('Empty cradle',330,None)]:
    a=math.radians(angle);r=np.array([math.cos(a),math.sin(a),0]);t=np.array([-math.sin(a),math.cos(a),0])
    def pos(rad,z,side=0):return ((rad+.2)*r+side*t+np.array([0,0,z])).tolist()
    # Repeated reclined shell supports: split pelvis/abdomen relief, back and leg support.
    beam(name+' back',pos(1.04,.49),pos(1.52,1.38),.67,.14,'seat')
    beam(name+' pelvis',pos(1.12,.48),pos(.72,.55),.62,.16,'seat')
    beam(name+' shins',pos(.72,.55),pos(.51,.15),.58,.12,'seat')
    beam(name+' foot support',pos(.51,.14),pos(.35,.14),.58,.09,'seat')
    beam(name+' wall mounting',pos(1.17,.05),pos(1.3,.72),.29,.26,'structure')
    for side in [-1,1]:
        for rad,z in [(1.16,.94),(.89,.71)]:
            beam(name+' arm support',pos(rad+.09,z,side*.41),pos(rad-.16,z-.05,side*.41),.13,.09,'pad')
    labels.append(dict(text=name,at=pos(1.55,1.97) if person else pos(1.8,.35)))
    if person:
        stout=1.13 if person=='taffy' else 1
        beam(name+' torso',pos(1.02,.66),pos(1.35,1.2),.36*stout,.22*stout,person)
        ellipsoid(name+' head',pos(1.43,1.42),[.13*stout,.13*stout,.17],person)
        for side in [-1,1]:
            beam(name+' thigh',pos(1.01,.61,side*.13),pos(.68,.65,side*.15),.16*stout,.15*stout,person)
            beam(name+' calf',pos(.68,.65,side*.15),pos(.47,.26,side*.15),.12*stout,.12*stout,person)
            ellipsoid(name+' foot',pos(.4,.2,side*.15),[.12,.13,.08],person)
            beam(name+' upper arm',pos(1.3,1.15,side*.22),pos(1.04,.87,side*.32),.09,.09,person)
            beam(name+' forearm',pos(1.04,.87,side*.32),pos(.84,.8,side*.33),.08,.08,person)
            ellipsoid(name+' hand',pos(.84,.8,side*.33),[.06,.06,.06],person)

# Entry occupies the gap between the two near cradles, not a seat location.
for x in [-.43,.43]:beam('entry jamb',[x,-1.48,.02],[x,-1.48,1.75],.055,.065,'door')
beam('entry lintel',[-.43,-1.48,1.75],[.43,-1.48,1.75],.06,.06,'door')
lines.append(dict(points=[[-.43,-1.48,.02],[.43,-1.48,.02]],mat='door'))
labels.append(dict(text='Entry between cradles',at=[0,-1.84,.12]))
scene=dict(radius=R,centerHeight=CZ,standingCircleDiameter=.9,meshes=meshes,lines=lines,labels=labels)
(HERE/'geometry.json').write_text(json.dumps(scene,separators=(',',':')))
with (HERE/'pod-cradles.obj').open('w') as f:
    offset=1
    for m in meshes:
        f.write('o '+m['name'].replace(' ','_')+'\n')
        for v in m['verts']:f.write('v '+' '.join(f'{n:.5f}' for n in v)+'\n')
        for face in m['faces']:f.write('f '+' '.join(str(i+offset) for i in face)+'\n')
        offset+=len(m['verts'])
    for k,line in enumerate(lines):
        f.write('o reference_curve_'+str(k)+'\n')
        for v in line['points']:f.write('v '+' '.join(f'{n:.5f}' for n in v)+'\n')
        f.write('l '+' '.join(str(i+offset) for i in range(len(line['points'])))+'\n')
        offset+=len(line['points'])

def render():
    W,H=1500,1100;im=Image.new('RGB',(W,H),(238,239,236));d=ImageDraw.Draw(im)
    eye=np.array([0,-7,4.6]);target=np.array([0,0,1.1]);forward=(target-eye);forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,forward)
    def project(p):
        p=np.array(p)-eye;z=np.dot(p,forward)
        return (W/2+np.dot(p,right)*1700/z,H*.52-np.dot(p,up)*1700/z,z)
    palette={'floor':(184,190,187),'seat':(108,123,126),'structure':(77,90,94),'pad':(157,170,169),'harper':(188,107,66),'taffy':(74,126,158),'door':(94,142,131)}
    tris=[]
    light=np.array([-.4,-.5,1]);light/=np.linalg.norm(light)
    for m in meshes:
        vv=np.array(m['verts'])
        for face in m['faces']:
            points=vv[face];pr=[project(p) for p in points];n=np.cross(points[1]-points[0],points[2]-points[0]);ln=np.linalg.norm(n)
            if ln<1e-8:continue
            shade=.67+.3*abs(np.dot(n/ln,light));col=tuple(int(x*shade) for x in palette[m['mat']])
            tris.append((sum(x[2] for x in pr)/3,[(x[0],x[1]) for x in pr],col))
    for _,pts,col in sorted(tris,reverse=True,key=lambda x:x[0]):d.polygon(pts,fill=col)
    for line in lines:
        pts=[project(p)[:2] for p in line['points']]
        d.line(pts,fill=(163,176,180) if line['mat']=='shell' else (85,136,125),width=2)
    font='/System/Library/Fonts/Supplemental/Arial.ttf'
    f=ImageFont.truetype(font,25);small=ImageFont.truetype(font,22);title=ImageFont.truetype(font,34)
    d.text((50,40),'268 · Three wall cradles — spatial study',font=title,fill=(40,50,55))
    d.text((50,87),'One spherical shell · 120° spacing · reclined supports · clear center',font=small,fill=(76,89,93))
    for l in labels:
        x,y,_=project(l['at']);box=d.textbbox((x,y),l['text'],font=f,anchor='mm');d.rectangle((box[0]-7,box[1]-4,box[2]+7,box[3]+4),fill=(238,239,236));d.text((x,y),l['text'],font=f,fill=(40,50,55),anchor='mm')
    d.text((50,H-75),'3.7 m internal diameter • 2.8 m central headroom • 0.9 m standing circle',font=small,fill=(56,70,74))
    d.text((50,H-43),'Shell shown as a wireframe. Figures and supports are layout placeholders.',font=small,fill=(76,89,93))
    im.save(OUT/'image-268.png')

if __name__=='__main__':
    render()
    template=HERE/'viewer-template.html'
    if template.exists():
        (HERE/'cradle-layout.html').write_text(template.read_text().replace('__POD_GEOMETRY__',json.dumps(scene,separators=(',',':'))))
