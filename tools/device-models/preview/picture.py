"""Pictures of machines as the game builds them (run parts.sh first):
    python picture.py out.png [-c columns] [-r pixels each] [-s samples] [-t turned by] [-p camera pitch] [-x parts to leave out, comma-separated] Name Name@old ...
Name = the new look (.cache/new), Name@old = the old one (parts.sh -old)."""
import sys, os, json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','..','block-models'))
from common import *
S=H+'/.cache/'
def prim(kind):
    if kind=='Cube':
        v=[(x,y,z) for x in (-.5,.5) for y in (-.5,.5) for z in (-.5,.5)]; return v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],False
    if kind in('Quad','Plane'):
        k=.5 if kind=='Quad' else 5; return ([(-k,-k,0),(-k,k,0),(k,k,0),(k,-k,0)] if kind=='Quad' else [(-k,0,-k),(-k,0,k),(k,0,k),(k,0,-k)]),[(0,1,2,3)],False
    n=20; pr=[(0,-1),(.5,-1),(.5,1),(0,1)] if kind=='Cylinder' else [(.5*math.sin(math.pi*i/10),-.5*math.cos(math.pi*i/10)+((-.5 if i<5 else .5) if kind=='Capsule' else 0)) for i in range(11)]
    v=[(r*math.cos(2*math.pi*k/n),y,r*math.sin(2*math.pi*k/n)) for r,y in pr for k in range(n)]; f=[(i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n) for i in range(len(pr)-1) for k in range(n)]; return v,f,kind!='Cylinder'
prims={}
def mat_of(m,cache={}):
    key=json.dumps(m)
    if key in cache: return cache[key]
    n=Nodes("m"); lin=lambda c:[ (x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c[:3]]
    if m is None: r=n.done((1,0,1),0,.5)
    else:
        def tex(f,data):
            t=n.node("ShaderNodeTexImage"); t.image=bpy.data.images.load(f,check_existing=True); t.image.colorspace_settings.name="Non-Color" if data else "sRGB"; return t
        c=tuple(max(0,min(1,x)) for x in lin(m['c'])); a=m['c'][3]; col=c; met=m['m']; ro=1-m['s']; em=tuple(lin([min(1,x) for x in m['e']])) if m['e'] else (0,0,0); nor=None
        if m['base'] and os.path.exists(m['base']):
            t=tex(m['base'],False); col=n.mixmul(t.outputs[0],c) if hasattr(n,'mixmul') else mul(n,t.outputs[0],c); a=n.math("MULTIPLY",t.outputs[1],a) if m['base'].endswith('png') else a
        if m['mask'] and os.path.exists(m['mask']): t=tex(m['mask'],True); s=n.node("ShaderNodeSeparateColor"); n.put(s.inputs[0],t.outputs[0]); met=s.outputs[0]; ro=n.math("SUBTRACT",1.0,n.math("MULTIPLY",t.outputs[1],m['s']))
        if m['nor'] and os.path.exists(m['nor']): nm=n.node("ShaderNodeNormalMap"); n.put(nm.inputs[1],tex(m['nor'],True).outputs[0]); nor=nm.outputs[0]
        if m['glow'] and os.path.exists(m['glow']) and m['e']: em=mul(n,tex(m['glow'],False).outputs[0],em)
        r=n.done(col,met,ro,em,nor,a)
    cache[key]=r; return r
def mul(n,a,c):
    v=n.node("ShaderNodeVectorMath"); v.operation="MULTIPLY"; n.put(v.inputs[0],a); v.inputs[1].default_value=tuple(c); return v.outputs[0]
B=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],float)   # unity -> blender: swap y and z
def load(path,at=(0,0,0),turn=0,skip=()):
    d=json.load(open(path)); obs=[]; lo=np.full(3,9e9); hi=-lo
    for q in d['nodes']:
        if 'mesh' not in q or not q['on'] or any(s in q['path'] for s in skip): continue
        m=np.vstack([np.array(q['m'],float).reshape(3,4),[0,0,0,1]])
        if q['mesh']=='custom': v=np.array(q['v'],float).reshape(-1,3); f=[tuple(t[i:i+3]) for t in q['t'] for i in range(0,len(t),3)]; sm=True; mi=[k for k,t in enumerate(q['t']) for _ in range(0,len(t),3)]
        else: v,f,sm=prims.setdefault(q['mesh'],prim(q['mesh'])); v=np.array(v,float); mi=None
        if len(v)==0 or len(f)==0: continue
        w=(B@m@np.c_[v,np.ones(len(v))].T).T[:,:3]; lo=np.minimum(lo,w.min(0)); hi=np.maximum(hi,w.max(0))
        ob=new_mesh(q['path'] or 'root',[tuple(x) for x in w],[t[::-1] for t in f],None,sm)
        for x in q['mats']: ob.data.materials.append(mat_of(x))
        if mi and len(q['mats'])>1: ob.data.polygons.foreach_set("material_index",mi)
        if q['mesh']=='custom' and q.get('uv') and q['mats'][0] and q['mats'][0]['base']:
            uv=np.array(q['uv'],float).reshape(-1,2); l=ob.data.uv_layers.new(name="UV"); vi=np.zeros(len(ob.data.loops),np.int32); ob.data.loops.foreach_get("vertex_index",vi); l.data.foreach_set("uv",uv[vi].astype(np.float32).ravel())
            nn=np.array(q['n'],float).reshape(-1,3); M=(B[:3,:3]@m[:3,:3]); M=np.linalg.inv(M).T; nn=(M@nn.T).T; nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; ob.data.normals_split_custom_set_from_vertices(nn)
        if q['mesh']=='Cylinder':
            for p in ob.data.polygons: p.use_smooth=True
            ob.data.set_sharp_from_angle(angle=.7)
        obs.append(ob)
    return obs,lo,hi
def grid(names,out,pitch=42,turn=28,cols=6,res=260,spp=8,skip=()):
    rows=math.ceil(len(names)/cols); s=stage(spp,100); s.render.resolution_x,s.render.resolution_y=res*cols,res*rows; ground(0); cam=s.camera; cam.data.type="ORTHO"; cam.data.ortho_scale=2.0*max(cols,rows)*1.0; step=2.0/math.sin(math.radians(pitch))
    for i,n in enumerate(names):
        nm,_,dr=n.partition('@'); p=S+(dr or 'new')+'/'+nm+'.json'
        if not os.path.exists(p): print('missing',p); continue
        obs,lo,hi=load(p,skip=skip); size=np.linalg.norm((hi-lo)*[1,1,.8])*.62+1e-6; k=1.0/size; c=(lo+hi)/2; R=Matrix_z(turn); at=np.array([(i%cols-(cols-1)/2)*2.0,((rows-1)/2-i//cols)*step,0])
        for ob in obs: co=(coords(ob)-[c[0],c[1],0])*k; set_coords(ob,co@R.T+at)
    look_from(0,pitch,30,(0,.0,.45)); shoot(out); print('ok',out)
def Matrix_z(d): a=math.radians(d); return np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
if __name__=="__main__":
    a=sys.argv[1:]; out=a.pop(0); o=dict(p=42,t=28,c=6,r=260,s=8); skip=()
    while a and a[0].startswith('-'):
        k=a.pop(0)[1:]
        if k=='x': skip=tuple(a.pop(0).split(','))
        else: o[k]=float(a.pop(0))
    grid(a,out,o['p'],o['t'],int(o['c']),int(o['r']),int(o['s']),skip)
