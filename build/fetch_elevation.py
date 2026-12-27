"""Downloads open elevation data (Terrain Tiles on AWS). Usage: python fetch_elevation.py <dem.npz>"""
import sys, math, io, urllib.request, concurrent.futures as cf
import numpy as np
from PIL import Image
Z=12; lat0,lat1,lon0,lon1=27.42,28.22,86.35,87.35
def t(lat,lon):
    n=2**Z; return (lon+180)/360*n, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,y1=t(lat0,lon0); x1,y0=t(lat1,lon1); xs=range(int(x0),int(x1)+1); ys=range(int(y0),int(y1)+1)
def get(xy):
    u=f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{xy[0]}/{xy[1]}.png"
    for k in range(3):
        try: return xy,np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=15).read())).convert("RGB")).astype(np.float32)
        except Exception as e: err=e
    raise err
H=np.zeros((len(ys)*256,len(xs)*256),np.float32)
with cf.ThreadPoolExecutor(12) as ex:
    for (x,y),a in ex.map(get,[(x,y) for x in xs for y in ys]):
        i,j=(y-ys[0])*256,(x-xs[0])*256; H[i:i+256,j:j+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
np.savez(sys.argv[1],H=H,x0=xs[0],y0=ys[0],Z=Z)
print(H.shape,H.min(),H.max())
