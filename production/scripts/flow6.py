"""Local phase correlation for the optional eaves camera test."""
import numpy as np
from scipy.fft import rfft2,irfft2
from scipy.ndimage import gaussian_filter
N=96
win=np.outer(np.hanning(N),np.hanning(N)).astype('f')
idx=np.arange(5)
def tile(im):
    return np.stack([im[j:j+N,i:i+N] for i,j in [(18,12),(18,72),(112,42),(206,12),(206,72)]])
def ref(im):
    a=tile(im).astype('f')
    a-=gaussian_filter(a,(0,2,2))
    return rfft2(a*win)
def motion(x,y):
    p=y*x.conj()
    v=irfft2(p/(abs(p)+4.)**.83)
    loc=np.argmax(v.reshape((5,-1)),axis=1)
    j,i=np.divmod(loc,N)
    h=v[idx,j,i]
    def fine(l,r):return np.clip(.5*(r-l)/np.maximum(.0001,2*h-l-r),-.5,.5)
    di=fine(v[idx,j,i-1],v[idx,j,(i+1)%N])
    dj=fine(v[idx,j-1,i],v[idx,(j+1)%N,i])
    score=h/(1.e-5+v.std(axis=(1,2)))
    xy=np.stack([np.where(i>N//2,i-N,i)+di,np.where(j>N//2,j-N,j)+dj],axis=1)
    xy[score<6]=np.nan
    return np.c_[xy,score]
