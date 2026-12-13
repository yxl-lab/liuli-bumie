"""Read only the matrix of the carried object. Used to reframe the transition to the door."""
import bpy,sys,os
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1];os.chdir(root);sys.path.insert(0,str(root/'scripts'))
import stabilize6 as S
_,s1,s2,s3,s5=sorted(bpy.data.scenes,key=lambda s:s.name)
M=np.concatenate([S._tile(s2,range(769,841)),S._tile(s3,range(841,913))])
np.save('assets/follow8.npy',M)
