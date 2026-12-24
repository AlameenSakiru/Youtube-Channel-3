import h5py,io,urllib.request,sys
UA='DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)'
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u; s.p=0; s.c={}; r=urllib.request.urlopen(urllib.request.Request(u,method='HEAD',headers={'User-Agent':UA}),timeout=30); s.n=int(r.headers['Content-Length'])
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def blk(s,k):
        if k not in s.c:
            a=k<<18; s.c[k]=urllib.request.urlopen(urllib.request.Request(s.u,headers={'User-Agent':UA,'Range':f'bytes={a}-{min(a+(1<<18),s.n)-1}'}),timeout=30).read()
        return s.c[k]
    def readinto(s,b):
        n=min(len(b),s.n-s.p); o=0
        while o<n:
            k,q=divmod(s.p+o,1<<18); d=s.blk(k)[q:q+n-o]; b[o:o+len(d)]=d; o+=len(d)
        s.p+=n; return n
if __name__=='__main__':
    for ym,l in (('199801','1998010100_1998013123'),('202401','2024010100_2024013123')):
        r=R(f'https://nsf-ncar-era5.s3.amazonaws.com/e5.oper.an.sfc/{ym}/e5.oper.an.sfc.128_167_2t.ll025sc.{l}.nc'); h=h5py.File(r,'r'); v=h['VAR_2T']
        print(ym,v.shape,v.chunks,v.compression,v.shuffle,v.dtype,v.id.get_num_chunks(),'lat',h['latitude'][:2],'lon',h['longitude'][:2],'blocks read',len(r.c), dict(h.attrs) and list(h.attrs)[:6])
