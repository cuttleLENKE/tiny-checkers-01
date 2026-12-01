import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh"
M={".":0,"b":-1,"B":-2,"w":1,"W":2}
ST=[[-1]*4 for _ in range(32)]
JM=[[-1]*4 for _ in range(32)]
for s in range(32):
 r=s//4;c=(s%4)*2+(r&1)
 for d,(dr,dc) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  a,b=r+dr,c+dc
  if 0<=a<8 and 0<=b<8:ST[s][d]=a*4+b//2
  a,b=r+2*dr,c+2*dc
  if 0<=a<8 and 0<=b<8:JM[s][d]=a*4+b//2
WM=[];WK=[];BM=[];BK=[]
for s in range(32):
 r=s//4;c=(s%4)*2+(r&1)
 WM.append(100+(7-r)*3);BM.append(-100-r*3)
 k=6 if 2<=r<=5 and 2<=c<=5 else 0
 WK.append(300+k);BK.append(-300-k)
T=[BK,BM,0,WM,WK]
def ev(b):
 t=0
 for i,v in enumerate(b):
  if v:t+=T[v+2][i]
 return t
def chain(b,s,l,m,p,cp,side,k):
 q=b[s];t=b[m]
 b[s]=0;b[m]=0;b[l]=q
 if not k and (l>=28 if side<0 else l<4):
  cp.append(p+(l,));b[s]=q;b[m]=t;b[l]=0;return
 e=False
 ds=(0,1,2,3) if k else ((0,1) if side<0 else (2,3))
 for d in ds:
  m2=ST[l][d];l2=JM[l][d]
  if m2>=0 and l2>=0:
   w=b[m2]
   if w and (w>0)!=(side>0) and b[l2]==0:
    e=True;chain(b,l,l2,m2,p+(l,),cp,side,k)
 if not e:cp.append(p+(l,))
 b[s]=q;b[m]=t;b[l]=0
def gen(b,side):
 cp=[];qu=[]
 for s in range(32):
  v=b[s]
  if v==0 or (v>0)!=(side>0):continue
  k=abs(v)==2
  ds=(0,1,2,3) if k else ((0,1) if side<0 else (2,3))
  for d in ds:
   m=ST[s][d]
   if m<0:continue
   w=b[m]
   if w==0:qu.append((s,m))
   elif (w>0)!=(side>0):
    l=JM[s][d]
    if l>=0 and b[l]==0:chain(b,s,l,m,(s,),cp,side,k)
 return cp,qu
def apply(b,mo):
 n=b[:];p=n[mo[0]];n[mo[0]]=0
 for a,c in zip(mo,mo[1:]):
  if abs(c//4-a//4)==2:
   ra=a//4;ca=(a%4)*2+(ra&1);rc=c//4;cc=(c%4)*2+(rc&1)
   n[((ra+rc)//2)*4+((ca+cc)//2)//2]=0
 l=mo[-1]
 if p==1 and l<4:p=2
 elif p==-1 and l>=28:p=-2
 n[l]=p
 return n
class AB(Exception):pass
NN=[0];CAP=20000;DM=8
def srch(b,side,dep,al,be,ply,ex):
 NN[0]+=1
 if NN[0]>CAP:raise AB
 cp,qu=gen(b,side)
 ms=cp if cp else qu
 if not ms:return -100000+ply
 if dep<=0:
  if not cp or ex<=0:return side*ev(b)
 best=-10**9
 for m in ms:
  s=-srch(apply(b,m),-side,dep-1,-be,-al,ply+1,ex-1 if dep<=0 else ex)
  if s>best:best=s
  if best>al:al=best
  if al>=be:break
 return best
def best(b,side):
 cp,qu=gen(b,side)
 ms=sorted(cp,key=len,reverse=True)+qu if cp else qu
 if len(ms)==1:return ms[0]
 pv=None;bm=ms[0];NN[0]=0
 for d in range(2,DM+1):
  try:
   o=[pv]+[m for m in ms if m!=pv] if pv else ms
   al=-10**9;cur=None
   for m in o:
    s=-srch(apply(b,m),-side,d-1,-10**9,-al,1,16)
    if s>al:al=s;cur=m
   if cur is None:break
   pv=cur;bm=cur
  except AB:
   break
 return bm
def nm(s):
 r=s//4;return F[(s%4)*2+(r&1)]+str(r+1)
def post(p,body):
 q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:
  sys.exit(p+": HTTP "+str(e.code)+" "+e.read().decode(errors="replace"))
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  f=g["position"].split()
  b=[M[c] for c in f[0]];side=1 if f[1]=="w" else -1
  m="".join(nm(s) for s in best(b,side))
  if m not in g["legal_moves"]:
   print("fallback: own",m,"legal",g["legal_moves"],file=sys.stderr)
   m=sorted(g["legal_moves"],key=len,reverse=True)[0]
  g=post("/move",{"game":g["game"],"move":m})
 print("game",g["game"],g.get("outcome"),g.get("reason"),file=sys.stderr)
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
