"""Adjust sleeve length and shoulder pivot on the west side of the gate."""
import bpy
from mathutils import Vector,Euler
from interior import _anim,_track
import numpy as np
def tailor(sc):
    for o in sc.objects:
        if o.name.startswith('握持 · 指甲'):
            d=o.data
            v=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get('co',v);v=v.reshape(-1,3)
            # The upper sleeve merges under the short over-robe at the shoulder.
            x,y,z=v.T
            side=np.sign(x);q=np.clip((-y-.138)/.31,0,1)
            gain=np.clip((-z-.104)/.31,0,1)
            x[:]=x-side*(.037*q+.006*gain)
            y[:]=y-.026*q-.037*gain
            z[:]=z-.042*q+.112*gain+np.maximum(0,-z-.343)*.68
            d.vertices.foreach_set('co',v.ravel());d.update()
            rt=o.parent;side=1 if rt.name.startswith('右') else -1
            rt.animation_data_clear()
            for f in range(24*35,24*47+1,2):
                t=f/24;sec=t-38.4+(.18 if side>0 else -.068)
                shift,retract,dz,theta=_track(sec,[(-6,0,0,0,0),(-.43,0,0,0,0),(-.21,.022,-.002,.003,-.018),(.02,.042,-.051,0,-.091),(.22,.04,-.083,0,-.237),(.57,.018,-.127,0,-.665),(1.,.003,-.171,-.022,-1.21),(1.66,-.005,-.175,-.04,-1.833),(2.37,-.019,-.188,-.052,-1.943),(5.,-.014,-.186,-.043,-1.911)])
                piv=Vector((side*.206,-.595,-.476));rot=Euler((theta,0,0))
                v0=piv-rot.to_matrix()@piv
                _anim(rt,t,(shift*side+v0.x,retract+v0.y,dz+v0.z),(theta,0,0))
        if o.name=='营建 | 工匠与幞巾':
            d=o.data;v=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get('co',v)
            v=v.reshape(-1,3);x,y,z=v.T
            p=(np.abs(x)>.155)&(z>-.045)
            z[p]=-.045+.52*(z[p]+.045)
            x[p]*=1.-.115*np.clip((z[p]+.045)/.106,0.,1.)
            d.vertices.foreach_set('co',v.ravel());d.update()
