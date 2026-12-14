# separa cada sprite de braco em ARMA (braco, estica) e MAO (luva, gira rigida com o volante)
import json,numpy as np
from PIL import Image
D='demos/mundo-aberto/img/cockpit2/';J=json.load(open(D+'cockpit2.json'))
def info(n):
    if n.startswith('palm'):
        g=J['grip'][n];return g['gx'],g['gy'],g['tx'],g['ty']
    g=J['limb'][n] if 'limb' in J else J[n];return g['gx'],g['gy'],g['tx'],g['ty']
cuts={}
for n in ['palmL','palmR','paL','paR','pbL','pbR']:
    im=np.array(Image.open(D+n+'.png').convert('RGBA'));gx,gy,tx,ty=info(n)
    h,w=im.shape[:2];yy,xx=np.mgrid[0:h,0:w];ux,uy=gx-tx,gy-ty;L=np.hypot(ux,uy);ux/=L;uy/=L
    s=(xx-tx)*ux+(yy-ty)*uy;a=im[...,3]>128
    rgb=im[...,:3].astype(int);skin=(rgb[...,0]>195)&(rgb[...,1]>150)&(rgb[...,2]>125)&(rgb[...,0]-rgb[...,1]<75)
    non=a&~skin;cut=L
    for c in np.arange(0,L,1.0):
        sl=a&(np.abs(s-c)<1.5)
        if sl.sum()>3 and (non&sl).sum()/sl.sum()>.55:cut=c;break
    cuts[n]=float(cut);print(n,'L',round(L,1),'cut',round(cut,1))
    hand=im.copy();hand[~(s>=cut)]=0
    arm=im.copy();arm[~(s<cut+3)]=0
    Image.fromarray(hand).save(D+n+'_h.png');Image.fromarray(arm).save(D+n+'_a.png')
