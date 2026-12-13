import numpy as np, bpy, glob, os
for j,src in enumerate(sorted(glob.glob('assets/*.hdr'))):
    im=bpy.data.images.load(os.path.abspath(src))
    w,h=im.size
    print(w,h)
    a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a)
    a=a.reshape(h,w,4)[::-1].copy()
    print('L',np.percentile(a[:h//2,:,1],[5,30,50,90,99,100]),'sun',np.unravel_index(a[:,:,1].argmax(),(h,w)))
    a[:,:,:3]/=np.median(a[h//4:h//2,:,1])
    a.clip(0,120,out=a)
    with open('tmp/sky%d.raw'%j,'wb') as f:
        np.int32([w,h]).tofile(f)
        a.astype('e').tofile(f)
