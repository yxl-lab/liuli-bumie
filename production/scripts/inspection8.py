"""Stand-alone material inspection, separate from the 150 s cut. Only the camera varies."""
import sys,os,struct
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1];os.chdir(root);sys.path.insert(0,str(root/'scripts'))
from film8 import cam,axes,spline
def path():
    points=[
      [0,-9.81,12.63,36.15, -6.91,1.38,40.54, 69,7.1],
      [2,-11.96,12.86,37.63, -6.21,1.88,41.54, 66,7.1],
      [4,-15.62,13.26,39.11, -5.29,2.56,42.56, 61,7.1],
      [6,-21.50,13.58,41.03, -4.16,2.99,43.88, 55,7.1],
      [8,-29.86,14.07,43.24, -2.06,2.75,45.28, 51,7.1],
      [10,-40.98,14.72,46.32, -.14,1.68,46.17, 48,7.1],
      [12,-54.35,15.63,49.66, 1.73,.68,46.91, 46,7.1]]
    b=spline(points,np.arange(288)/24)
    return np.stack([cam(p[:3],p[3:6],p[6],p[7]) for p in b])
def stream():
    src=Path('tmp/shot5.bin');dst=Path('tmp/study.bin')
    import subprocess
    dst.unlink(missing_ok=True)
    subprocess.run(['cp','-c',str(src),str(dst)],check=True)
    b=path()
    with open(dst,'r+b') as out:
        n,k,m,start,end=struct.unpack('5i',out.read(20))
        assert (start,end)==(3240,3600)
        r,u,d=axes(b)
        arr=np.c_[b[:,:3],b[:,6],r,b[:,7],u,100+np.arange(288)/24,d,np.full(288,5)].astype('f')
        for j,p in enumerate(arr):
            out.seek(20+(n+m)*32+j*(k+1)*64);out.write(p.tobytes())
        np.r_[b[:,8],np.full(72,7.1)].astype('f').tofile(str(dst)+'.iris')
def secondary():
    import bpy
    sc=next(sc for sc in bpy.data.scenes if sc.name.startswith('05'))
    k='镜头 B · 玻璃幕墙检视'
    ob=sc.objects.get(k)
    if ob:return
    data=bpy.data.cameras.new(k);ob=bpy.data.objects.new(k,data)
    sc.collection.objects.link(ob)
    data.sensor_width=36;data.dof.use_dof=True;data.clip_end=3000
    ob['说明']='独立检视机位。3241 至 3528 帧。保留正片主摄影机。'
    for i,t in enumerate(path(),3241):
        ob.location=t[:3];ob.rotation_euler=t[3:6];data.lens=t[6];data.dof.focus_distance=t[7];data.dof.aperture_fstop=t[8]
        for name in ('location','rotation_euler'):ob.keyframe_insert(data_path=name,frame=i)
        for name in ('lens','dof.focus_distance','dof.aperture_fstop'):data.keyframe_insert(data_path=name,frame=i)
if __name__=='__main__':
    if 'bpy' in sys.modules:
        import bpy
        secondary()
        if '--save' in sys.argv:
            bpy.context.preferences.filepaths.save_version=0
            bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/琉璃不灭.blend'))
    else:stream()
