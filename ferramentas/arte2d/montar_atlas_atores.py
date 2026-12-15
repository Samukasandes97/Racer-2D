# Monta o atlas de sprites do mundo aberto: carros NPC (existente) + Honda laranja (8 vistas + estados porta/capo) + personagem a pe.
# Imagens do Samuel NAO sao alteradas: so recorte do fundo branco e reducao de escala.
import json,glob,numpy as np
from PIL import Image
from scipy import ndimage as ndi
A='/mnt/user-data/attachments/3bd38bbe-1729-52b0-82d8-d24319b677a8/'
R='/home/claude/racer-2d/'
OUT=R+'demos/mundo-aberto/img/'
atlas0=Image.open(R+'ferramentas/arte2d/_atlas_base.png').convert('RGBA')   # copia do atlas original (4 carros NPC)
W0,H0=atlas0.size
def bbox(a):
    ys,xs=np.where(a>20);return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def clean(im,tol=30,allw=False):
    """tira o fundo branco ligado a borda (mantem o branco de dentro, ex.: painel da porta)"""
    a=np.array(im.convert('RGB')).astype(int);mn=a.min(2);mx=a.max(2)
    bg=(mn>255-tol)|((mx-mn<22)&(mn>150))
    if allw:
        o=np.dstack([a,np.where(mn>238,0,255)]).astype(np.uint8);return Image.fromarray(o,'RGBA')
    lab,_=ndi.label(bg);edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    m=np.isin(lab,list(edge));m=ndi.binary_dilation(m,iterations=1)&bg|m
    out=np.dstack([a,np.where(m,0,255)]).astype(np.uint8);return Image.fromarray(out,'RGBA')
sheet=[]      # (nome,imagem RGBA recortada, grupo)
meta={}
# ---------------- Honda: 8 vistas ----------------
man=json.load(open(R+'arte/carro-honda-laranja/sprites/manifesto.json'))
views={}
for d in man['direcoes']:
    im=Image.open(R+'arte/carro-honda-laranja/sprites/'+d['arquivo']).convert('RGBA');views[d['azimute']]=im
side=views[90];sx0,sy0,sx1,sy1=bbox(np.array(side)[...,3]);F=236/(sx1-sx0)       # escala: lateral = 236 px
# ---------------- estados (porta aberta / capo aberto) alinhados com a vista de origem ----------------
def align(var_path,ref_path,ref_view,band=None):
    v=clean(Image.open(var_path));ref=np.array(Image.open(ref_path).convert('RGB')).astype(int)
    rm=(np.array(clean(Image.open(ref_path)))[...,3]>20)
    rx0,ry0,rx1,ry1=bbox(rm.astype(int)*255)
    px0,py0,px1,py1=bbox(np.array(ref_view)[...,3])
    s=(px1-px0)/(rx1-rx0);ox=px0-rx0*s;oy=py1-ry1*s
    W,H=ref_view.size;c=Image.new('RGBA',(W,H),(0,0,0,0))
    vv=v.resize((int(v.width*s),int(v.height*s)),Image.LANCZOS)
    # coloca em canvas ampliado (a porta/capo ultrapassam o canvas original)
    PADX,PADY=400,500;big=Image.new('RGBA',(W+2*PADX,H+PADY),(0,0,0,0));big.alpha_composite(vv,(int(ox)+PADX,int(oy)+PADY));return big,(PADX,PADY)
adj=R+'arte/carro-honda-laranja/ajustados/traseira-3-4-esquerda.jpg'
st={}
for nome,f in [('porta','29a08e3c'),('porta_capo','e24fb4b4'),('capo','289f1550')]:
    st[nome]=align(A+f+'-image.jpg',adj,views[315])
# frente com capo aberto: alinha pela largura da parte baixa
fr=clean(Image.open(A+'139e15ab-image.jpg'));fv=views[180];fa=np.array(fv)[...,3]
fb=np.array(fr)[...,3]
def band_w(a,yb):
    ys,xs=np.where(a[yb-40:yb-10]>20);return xs.min(),xs.max()
_,_,_,fy1=bbox(fa);_,_,_,gy1=bbox(fb)
a0,a1=band_w(fa,fy1);b0,b1=band_w(fb,gy1);s=(a1-a0)/(b1-b0)
ox=a0-b0*s;oy=fy1-gy1*s
PADX,PADY=400,900;W,H=fv.size;big=Image.new('RGBA',(W+2*PADX,H+PADY),(0,0,0,0))
vv=fr.resize((int(fr.width*s),int(fr.height*s)),Image.LANCZOS);big.alpha_composite(vv,(int(ox)+PADX,int(oy)+PADY));st['frente_capo']=(big,(PADX,PADY))
# ---------------- empacotar: Honda ----------------
cur=[0,H0+4,0]        # x,y,altura da linha
rects={}
def put(nome,im):
    global atlas0
    w,h=im.size
    if cur[0]+w+4>W0:cur[0]=0;cur[1]+=cur[2]+4;cur[2]=0
    need=cur[1]+h+4
    if need>atlas0.height:
        n=Image.new('RGBA',(W0,need),(0,0,0,0));n.alpha_composite(atlas0);atlas0=n
    atlas0.alpha_composite(im,(cur[0],cur[1]));rects[nome]=[cur[0],cur[1],w,h];cur[0]+=w+4;cur[2]=max(cur[2],h)
def crop_scaled(im,box):
    c=im.crop(box);return c.resize((max(1,round(c.width*F)),max(1,round(c.height*F))),Image.LANCZOS)
# vistas normais: recorte do bbox proprio; a 315 e 180 usam a caixa uniao com os estados
box_of={}
for az,im in views.items():
    box_of[az]=bbox(np.array(im)[...,3])
def union(b1,b2):return (min(b1[0],b2[0]),min(b1[1],b2[1]),max(b1[2],b2[2]),max(b1[3],b2[3]))
meta['F']=F
# 315: uniao das 4 variantes, no canvas ampliado
big315={k:v[0] for k,v in st.items() if k!='frente_capo'}
off315=st['porta'][1]
b=box_of[315];b=(b[0]+off315[0],b[1]+off315[1],b[2]+off315[0],b[3]+off315[1])
for k,im in big315.items():b=union(b,bbox(np.array(im)[...,3]))
n315=Image.new('RGBA',big315['porta'].size,(0,0,0,0));n315.alpha_composite(views[315],off315)
cand={'315':n315,**{('315_'+k):v for k,v in big315.items()}}
for k,im in cand.items():put('h_'+k,crop_scaled(im,b))
bb=box_of[315];meta['bc315']=((bb[0]+bb[2])/2+off315[0]-b[0])*F
offF=st['frente_capo'][1];bf=box_of[180];bf=(bf[0]+offF[0],bf[1]+offF[1],bf[2]+offF[0],bf[3]+offF[1]);bf=union(bf,bbox(np.array(st['frente_capo'][0])[...,3]))
nF=Image.new('RGBA',st['frente_capo'][0].size,(0,0,0,0));nF.alpha_composite(views[180],offF)
meta['bc180']=((box_of[180][0]+box_of[180][2])/2+offF[0]-bf[0])*F;put('h_180',crop_scaled(nF,bf));put('h_180_capo',crop_scaled(st['frente_capo'][0],bf))
for az in (0,45,90,135,225,270):
    b=box_of[az];put('h_%d'%az,crop_scaled(views[az],b))
# ---------------- personagem ----------------
def cells(path,cols,rows,bg_tol=30):
    im=clean(Image.open(path),allw=True);a=np.array(im)[...,3]>20
    m=ndi.binary_dilation(a,iterations=14);lab,n=ndi.label(m);out=[]
    for i in range(1,n+1):
        ys,xs=np.where((lab==i)&a)
        if len(xs)<2500:continue
        out.append((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    out.sort(key=lambda b:(round(((b[1]+b[3])/2)/(im.height/rows)),b[0]));return im,out
def charset(prefix,path,cols,rows,idx=None):
    im,bs=cells(path,cols,rows);res=[]
    for i,b in enumerate(bs):res.append((b,im))
    return res
CH={}
# escala do personagem: altura 1,75 m. todas as folhas tem escala parecida; normaliza pela altura da pose 'parado'
def norm_h(b):return b[3]-b[1]
sheets={'costas':('aadd2d2b',4,2),'esq':('9e98c84f',4,2),'dir':('841d59ad',4,2),'fre':('08a01aa9',4,2)}
PXM=60.0                                   # px/m no atlas (mesma escala do carro: 3,9 m = 236 px)
chmeta={}
for nome,(f,c,r) in sheets.items():
    im,bs=cells(A+f+'-image.jpg',c,r)
    cw,chh=im.width/c,im.height/r
    hs=sorted(norm_h(b) for b in bs);hstd=hs[len(hs)//2]
    sc=1.75*PXM/hstd                      # altura mediana da pose = 1,75 m
    # caixa comum por folha: uniao dos recortes dentro da propria celula (pes alinhados entre quadros)
    cellbox=lambda b:(int(((b[0]+b[2])/2)//cw),int(((b[1]+b[3])/2)//chh))
    ub=None
    for b in bs:
        ci,cj=cellbox(b);rel=(b[0]-ci*cw,b[1]-cj*chh,b[2]-ci*cw,b[3]-cj*chh);ub=rel if ub is None else union(ub,rel)
    chmeta[nome]=[]
    for k,b in enumerate(bs):
        ci,cj=cellbox(b);box=(int(ci*cw+ub[0]),int(cj*chh+ub[1]),int(ci*cw+ub[2]),int(cj*chh+ub[3]))
        # recorta apenas o proprio boneco (apaga vizinhos que entrem na caixa)
        cr=im.crop(box).copy();a=np.array(cr);own=np.zeros(a.shape[:2],bool)
        own[max(0,b[1]-box[1]):b[3]-box[1],max(0,b[0]-box[0]):b[2]-box[0]]=True;a[~own,3]=0
        cr=Image.fromarray(a).resize((max(1,round(cr.width*sc)),max(1,round(cr.height*sc))),Image.LANCZOS)
        put('c_%s_%d'%(nome,k),cr)
    print(nome,len(bs),round(sc,4))
meta['PXM']=PXM
json.dump({'rects':rects,'meta':{k:float(v) if not isinstance(v,list) else [float(x) for x in v] for k,v in meta.items()}},open(OUT+'atores.json','w'))
atlas0.save(OUT+'trafego-carros.png');print(len(rects),atlas0.size)
