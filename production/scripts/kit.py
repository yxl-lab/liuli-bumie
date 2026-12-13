"""Reusable editable mesh and material primitives. All lengths in metres."""
from math import *
import bpy,random
from mathutils import Vector, Matrix, Euler
def mat(name,hexstr,kind=0,rough=.5,metal=0,emit=0):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name)
    h=hexstr.lstrip('#')
    rgb=tuple((int(h[i:i+2],16)/255.)**2.2 for i in [0,2,4])
    m.diffuse_color=(*rgb,1);m.roughness=rough;m.metallic=metal
    m['family']=kind;m['radiance']=float(emit)
    m.use_nodes=True; nt=m.node_tree; bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if emit:bs.inputs['Emission Color'].default_value=m.diffuse_color;bs.inputs['Emission Strength'].default_value=emit
    if kind in (1,13):bs.inputs['Coat Weight'].default_value=.48;bs.inputs['Coat Roughness'].default_value=.15
    if kind==7:bs.inputs['Transmission Weight'].default_value=.88
    if kind not in (6,7,11,12):
        def new(key,x,y):
            n=nt.nodes.new('ShaderNode'+key);n.location=(x,y);return n
        tc=new('TexCoord',-1050,0);noise=new('TexNoise',-820,0);bump=new('Bump',-500,0)
        noise.inputs['Scale'].default_value={1:105,2:12,13:45,4:340,5:410}.get(kind,6)
        noise.inputs['Detail'].default_value=3.5
        bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.00027 if kind in (1,4,5,13) else .008
        nt.links.new(tc.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m
def link(obj,parent=None):
    bpy.context.scene.collection.objects.link(obj)
    obj.parent=parent
    return obj
def empty(name,parent=None):
    ob=link(bpy.data.objects.new(name,None),parent);ob.empty_display_size=.09;return ob
def point(name,loc,color,power,radius=.1):
    d=bpy.data.lights.new(name,'POINT');d.energy=power;d.color=color;d.shadow_soft_size=radius
    o=link(bpy.data.objects.new(name,d));o.location=loc;return o
def rotmat(r):
    if isinstance(r,Matrix):return r
    return Euler(r).to_matrix() if isinstance(r,(tuple,list,Euler,Vector)) else Matrix.Rotation(r,3,'Z')
def moved(pts,c,rot):
    if not rot:return [(x+c[0],y+c[1],z+c[2]) for x,y,z in pts]
    M=rotmat(rot);v=Vector(c)
    return [tuple(M@Vector(p)+v) for p in pts]
class Geo:
    def __init__(self):
        self.v=[];self.f=[];self.mats={};self.ind=[];self.sm=[]
    def poly(self,verts,faces,m,smooth=False):
        i=len(self.v);self.v.extend(verts);faces=list(faces)
        self.f.extend(tuple(i+j for j in f) for f in faces)
        self.ind.extend([self.mats.setdefault(m,len(self.mats))]*len(faces)); self.sm.extend([smooth]*len(faces))
    def box(self,center,fullsize,m,rot=0):
        x,y,z=[v*.5 for v in fullsize]
        self.poly(moved([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],center,rot),[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def ball(self,center,radii,m,n=16,k=10,rot=0):
        x,y,z=(radii,)*3 if isinstance(radii,(int,float)) else radii
        p=[(0,0,-z)];f=[]
        for j in range(1,k):
            a=pi*(j/k-.5)
            for i in range(n):
                b=tau*i/n;p.append((x*cos(b)*cos(a),y*sin(b)*cos(a),z*sin(a)))
                u=1+(j-1)*n+i;v=1+(j-1)*n+(i+1)%n
                f.append((0,v,u) if j==1 else (u-n,v-n,v,u))
                if j==k-1:f.append((u,v,1+n*(k-1)))
        p.append((0,0,z));self.poly(moved(p,center,rot),f,m,True)
    def rod(self,a,b,r,m,n=10,r2=None):
        a=Vector(a);b=Vector(b);w=(b-a).normalized()
        if w.length<.1:return
        u=w.orthogonal().normalized();v=w.cross(u)
        ring=[u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)]
        p=[tuple(a+r*x) for x in ring]+[tuple(b+(r if r2 is None else r2)*x) for x in ring]
        f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.poly(p,f+[tuple(reversed(range(n))),tuple(range(n,2*n))],m)
    def tube(self,points,r,m,n=8):
        pts=[Vector(p) for p in points];ring=[];f=[]
        for j,p in enumerate(pts):
            w=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
            u=w.orthogonal().normalized() if not j else v.cross(w).normalized()
            v=w.cross(u);rr=r[j] if isinstance(r,(list,tuple)) else r
            for i in range(n):
                ring.append(tuple(p+rr*(u*cos(tau*i/n)+v*sin(tau*i/n))))
                if j:
                    a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                    f.append((a,b,b+n,a+n))
        self.poly(ring,f,m,True)
    def build(self,name,parent=None):
        d=bpy.data.meshes.new(name);d.from_pydata(self.v,[],self.f)
        for m in self.mats:d.materials.append(m)
        d.polygons.foreach_set('material_index',self.ind);d.polygons.foreach_set('use_smooth',self.sm);d.update()
        return link(bpy.data.objects.new(name,d),parent)
