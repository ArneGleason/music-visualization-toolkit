"""Editable metre-scale pod blockout; no generative geometry or external dependencies."""
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / 'generated/storyboard/pod-cradle-blockout-v006'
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

for name,angle,person in [('Rear cradle',90,None),('Left cradle',210,None),('Right cradle',330,None)]:
    a=math.radians(angle);r=np.array([math.cos(a),math.sin(a),0]);t=np.array([-math.sin(a),math.cos(a),0])
    def pos(rad,z,side=0):return ((rad+.2)*r+side*t+np.array([0,0,z])).tolist()
    # Repeated reclined shell supports: split pelvis/abdomen relief, back and leg support.
    beam(name+' back',pos(1.04,.49),pos(1.47,1.38),.67,.14,'seat')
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

# Opaque spherical shell, circular front cap removed; no see-through geometry.
AP=.9;SEG=96;RINGS=48;theta0=math.asin(AP/R)
verts=[];faces=[]
for j in range(RINGS+1):
    th=theta0+(math.pi-theta0)*j/RINGS
    for i in range(SEG):
        az=math.tau*i/SEG
        verts.append([R*math.sin(th)*math.cos(az),-R*math.cos(th),CZ+R*math.sin(th)*math.sin(az)])
for j in range(RINGS):
    for i in range(SEG):
        a=j*SEG+i;b=j*SEG+(i+1)%SEG;c=b+SEG;d=a+SEG
        faces.extend([[a,b,c],[a,c,d]])
mesh('opaque pressure sphere',verts,faces,'shell')
# A short cylindrical throat joins the circular hole to a thick front ring.
rear=-math.sqrt(R*R-AP*AP);front=-2.05
verts=[]
for y,rad in [(rear,AP),(front,AP),(front,AP+.12),(rear,AP+.12)]:
    for i in range(SEG):
        az=math.tau*i/SEG;verts.append([rad*math.cos(az),y,CZ+rad*math.sin(az)])
faces=[]
for ring in range(4):
    nxt=(ring+1)%4
    for i in range(SEG):
        a=ring*SEG+i;b=ring*SEG+(i+1)%SEG;c=nxt*SEG+(i+1)%SEG;d=nxt*SEG+i
        faces.extend([[a,b,c],[a,c,d]])
mesh('circular entrance throat',verts,faces,'door')
lines=[];labels=[]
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
    W,H=1672,941
    eye=np.array([-1.3,-8.,2.1]);target=np.array([0,-2.05,.95])
    lamp=np.array([-.65,-3.6,2.55]);lamp_target=np.array([0,0,.5])
    def basis(at,toward):
        f=toward-at;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1])
        if np.linalg.norm(r)<.001:r=np.array([1.,0,0])
        r/=np.linalg.norm(r)
        return r,np.cross(r,f),f
    def project(points,at,b,scale,cx,cy):
        q=np.asarray(points)-at;z=q@b[2]
        return np.stack([cx+(q@b[0])*scale/z,cy-(q@b[1])*scale/z,z],axis=-1)
    cb=basis(eye,target);lb=basis(lamp,lamp_target)
    # Approximate doorway match: observed left/right rim and top; lower arc
    # is partly replaced by the illustrated threshold, so do not warp geometry.
    ring=np.array([[.9*math.cos(t),-2.05,.95+.9*math.sin(t)] for t in np.linspace(0,math.tau,721)])
    trial=project(ring,eye,cb,1,0,0)
    focal=590/(trial[:,0].max()-trial[:,0].min())
    principal_x=1245-focal*(trial[:,0].max()+trial[:,0].min())/2
    principal_y=170-focal*trial[:,1].min()
    projected=project(ring,eye,cb,focal,principal_x,principal_y)
    (HERE/'alignment.json').write_text(json.dumps({'sourceImage':269,'method':'Approximate pinhole camera fit to doorway silhouette; no mesh warping','targetApertureLeftRight':[950,1540],'targetApertureTop':170,'predictedBounds':[projected[:,0].min(),projected[:,1].min(),projected[:,0].max(),projected[:,1].max()],'note':'Illustrated opening has a flattened threshold and cannot determine a unique real camera. Lower circular arc is inferred.','focalPixels':focal,'principalPoint':[principal_x,principal_y]},indent=2))
    palette={'floor':(220,199,153),'seat':(185,146,102),'structure':(70,91,110),'pad':(106,178,179),'door':(120,146,169),'shell':(104,124,145)}
    triangles=[]
    for m in meshes:
        vv=np.array(m['verts'])
        for face in m['faces']:
            pts=vv[face];n=np.cross(pts[1]-pts[0],pts[2]-pts[0]);ln=np.linalg.norm(n)
            if ln<1e-8:continue
            n/=ln
            if np.dot(n,eye-pts.mean(axis=0))<0:n=-n
            triangles.append((pts,n,palette[m['mat']]))
    def raster(at,b,scale,width,height,cx,cy,attributes=False):
        depth=np.full((height,width),np.inf)
        if attributes:
            world=np.zeros((height,width,3));norm=np.zeros_like(world);color=np.zeros_like(world)
        for pts,n,col in triangles:
            pr=project(pts,at,b,scale,cx,cy)
            if np.any(pr[:,2]<=.01):continue
            x0=max(0,int(pr[:,0].min()));x1=min(width-1,int(pr[:,0].max()+1));y0=max(0,int(pr[:,1].min()));y1=min(height-1,int(pr[:,1].max()+1))
            if x1<x0 or y1<y0:continue
            x,y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            a,bp,c=pr;den=(bp[1]-c[1])*(a[0]-c[0])+(c[0]-bp[0])*(a[1]-c[1])
            if abs(den)<1e-8:continue
            u=((bp[1]-c[1])*(x-c[0])+(c[0]-bp[0])*(y-c[1]))/den
            v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
            w=1-u-v;mask=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6)
            inv=u/a[2]+v/bp[2]+w/c[2];z=np.divide(1,inv,out=np.full_like(inv,np.inf),where=inv>0)
            dest=depth[y0:y1+1,x0:x1+1];mask &= z<dest
            dest[mask]=z[mask]
            if attributes and mask.any():
                uvw=np.stack([u[mask]/a[2],v[mask]/bp[2],w[mask]/c[2]],axis=-1)*z[mask,None]
                world[y0:y1+1,x0:x1+1][mask]=uvw@pts
                norm[y0:y1+1,x0:x1+1][mask]=n;color[y0:y1+1,x0:x1+1][mask]=col
        return (depth,world,norm,color) if attributes else depth
    S=2048;LF=1450
    shadow=raster(lamp,lb,LF,S,S,S/2,S/2)
    depth,world,norm,color=raster(eye,cb,focal,W,H,principal_x,principal_y,True)
    valid=np.isfinite(depth);points=world[valid];ns=norm[valid];base=color[valid]
    lp=project(points,lamp,lb,LF,S/2,S/2)
    ix=np.floor(lp[:,0]).astype(int);iy=np.floor(lp[:,1]).astype(int)
    lit=np.zeros(len(points))
    for dx in [-1,0,1]:
        for dy in [-1,0,1]:
            xx=np.clip(ix+dx,0,S-1);yy=np.clip(iy+dy,0,S-1)
            lit+=(lp[:,2]-.012<=shadow[yy,xx])/9
    lightdir=lamp-points;lightdir/=np.linalg.norm(lightdir,axis=1)[:,None]
    lambert=np.maximum(0,np.sum(ns*lightdir,axis=1))
    # Exterior key shines through real aperture; modest interior ambient retains shaded geometry.
    ceiling=np.array([0.,0.,2.65]);ceiling_basis=basis(ceiling,np.array([0.,0.,0.]))
    ceiling_shadow=raster(ceiling,ceiling_basis,700,S,S,S/2,S/2)
    cp=project(points,ceiling,ceiling_basis,700,S/2,S/2)
    cx=np.floor(cp[:,0]).astype(int);cy=np.floor(cp[:,1]).astype(int)
    ceiling_lit=np.zeros(len(points))
    for dx in [-1,0,1]:
        for dy in [-1,0,1]:
            xx=np.clip(cx+dx,0,S-1);yy=np.clip(cy+dy,0,S-1)
            ceiling_lit+=(cp[:,2]-.012<=ceiling_shadow[yy,xx])/9
    ceiling_dir=ceiling-points;ceiling_dir/=np.linalg.norm(ceiling_dir,axis=1)[:,None]
    ceiling_diffuse=np.maximum(0,np.sum(ns*ceiling_dir,axis=1))
    shade=.20+.56*lambert*lit+.56*ceiling_diffuse*ceiling_lit
    tint=np.stack([ns[:,0]*5,ns[:,2]*6,-ns[:,0]*5],axis=-1)
    result=np.clip(base*shade[:,None]+tint,0,255).astype(np.uint8)
    pixels=np.empty((H,W,3),dtype=np.uint8);pixels[:]=[226,231,234];pixels[valid]=result
    im=Image.fromarray(pixels);d=ImageDraw.Draw(im)
    font='/System/Library/Fonts/Supplemental/Arial.ttf';title=ImageFont.truetype(font,29);small=ImageFont.truetype(font,22)
    d.text((36,34),'274 · Camera aligned to Image 269',font=title,fill=(35,48,61))
    d.text((36,80),'Same frame size and opening position',font=small,fill=(56,74,89))
    d.text((36,115),'Solid geometry · two lights · sand floor',font=small,fill=(56,74,89))
    d.text((36,150),'Approximate perspective match',font=small,fill=(56,74,89))
    im.save(OUT/'image-274.png');Image.fromarray(pixels).save(OUT/'camera-reference.png')
    (HERE/'camera.json').write_text(json.dumps({'eye':eye.tolist(),'target':target.tolist(),'focalPixels':focal,'principalPoint':[principal_x,principal_y],'width':W,'height':H,'projection':'perspective','apertureDiameterM':1.8,'lightPosition':lamp.tolist(),'lightTarget':lamp_target.tolist(),'shadowMap':S,'ambient':.20,'ceilingLightPosition':ceiling.tolist(),'lightWeights':[.56,.56]},indent=2))

if __name__=='__main__':render()
