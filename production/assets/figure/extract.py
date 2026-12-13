"""Regenerate only the cropped MakeHuman head asset from a local source folder.
Source filenames and the checksums of the inputs are pinned below.
No network connections, user preferences or app state are accessed.
"""
from pathlib import Path
import hashlib, sys, numpy as np
src=Path(sys.argv[1] if len(sys.argv)>1 else 'tmp/figure')
dst=Path(sys.argv[2] if len(sys.argv)>2 else 'tmp/figure/recrop.npz')
files={
 'base.obj':'8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c',
 'asian-male-young.target':'ed2e8c191cb6b87b4a2d97c80486acb2604fa549316c7aa2a738a5d5a14334dc',
 'asian-male-old.target':'36dc5a3a135ded33885e814806b0e3668ca5bf44bddcebdee48ae75ae68bc3d3'}
for name,sha in files.items():
    if hashlib.sha256((src/name).read_bytes()).hexdigest()!=sha:raise ValueError(name)
vertices=[];groups={}
for raw in (src/'base.obj').read_text().splitlines():
    if raw.startswith('v '):vertices.append([float(x) for x in raw.split()[1:]])
    if raw.startswith('g '):group=raw.split()[1];groups[group]=[]
    if raw.startswith('f '):groups[group].append([int(s.split('/')[0])-1 for s in raw.split()[1:]])
def shape(age):
    mesh=np.array(vertices)
    for name,w in zip(list(files)[1:],[1-age,age]):
        target=np.loadtxt(src/name)
        mesh[target[:,0].astype(int)]+=w*target[:,1:]
    return mesh[:,[0,2,1]]*np.array([100,-100,100])
m=shape(.35)
head=(m[:,2]>515)&(abs(m[:,0])<100)
quads=np.array(groups['body']);quads=quads[np.all(head[quads],axis=-1)]
ids,ff=np.unique(quads,return_inverse=True)
eye=np.unique(np.array(groups['helper-l-eye']))
assert len(ids)==4388 and len(ff.reshape(-1,4))==4360
dst.parent.mkdir(parents=True,exist_ok=True)
np.savez_compressed(dst,young=shape(0.)[ids].astype('f'),elder=shape(1.)[ids].astype('f'),quads=ff.reshape(-1,4).astype('i'),cy=shape(0.)[eye].mean(0).astype('f'),ce=shape(1.)[eye].mean(0).astype('f'))
print('Cropped figure',dst,len(ids),len(quads))
