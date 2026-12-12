"""Original silhouette plates and cloud density field, generated at render time."""
import numpy as np, cv2, random
from math import sin
def plates():
    W,H=3200,1600
    rng=np.random.default_rng(13)
    rand=random.Random(17)
    r=rand.randint
    y=np.arange(H,dtype='f')[:,None]/H
    x=np.arange(W,dtype='f')[None,:]/W
    cloud=np.zeros((H,W),np.float32)
    for k in range(8):
        a=rng.normal(0,1,(4*2**k,6*2**k)).astype('f')
        cloud+=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)*.58**k
    # Cumulus banks with scattered streaks above
    cloud+=1.65*np.exp(-((y-.62)/.145)**2)+.6*np.sin(x*14+y*4)-.7
    sky=np.clip(cloud*48+105,0,255).astype('uint8')
    hills=np.zeros_like(sky); wires=np.zeros_like(sky); fence=np.zeros_like(sky)
    def line(dst,a,b,w=2,c=255): cv2.line(dst,a,b,c,w,cv2.LINE_AA)
    def box(dst,a,b,c=255): cv2.rectangle(dst,a,b,c,-1)
    def cable(dst,x1,y1,x2,y2,sag,w):
        pts=np.array([(int(x1+(x2-x1)*i/160),int(y1+(y2-y1)*i/160+4*sag*i/160*(1-i/160))) for i in range(161)],np.int32)
        cv2.polylines(dst,[pts],False,255,w,cv2.LINE_AA)
    for j in range(3):
        curve=sum(cv2.resize(rng.normal(size=(1,10*2**k)),(W,1),interpolation=cv2.INTER_CUBIC)[0]*.51**k for k in range(8))
        yy=(H*(.726+j*.038)+curve*33-40*np.cos(x*13+j)).astype('i').ravel()
        cv2.fillPoly(hills,[np.array([(0,H),*zip(range(W),yy),(W,H)],np.int32)],60+j*47)
    for n in range(2):
        i=0
        while i<W:
            w=r(24,122)
            b=r(1175,1325)+80*n
            c=186+n*69
            box(hills,(i,b),(i+w,H),c)
            box(hills,(i-2,b-3),(i+w+2,b+1),c)
            if r(0,3):
                box(hills,(i+8,b-r(5,30)),(i+w//2,b),c)
            if r(0,3)==1:
                h=r(24,56)
                line(hills,(i+20,b-h),(i+20,b),1,c)
                for l in range(3): line(hills,(i+10,b-h+l*5),(i+30,b-h+l*5),1,c)
            for a in range(i+7,i+w-6,15):
                for q in range(b+12,b+100,22):
                    if r(0,5)==0:box(hills,(a,q),(a+7,q+8),70)
            i+=w+r(-3,9)
    poles=[(-630,-350),(558,125),(1650,775),(2210,942),(2590,1010),(3350,1060)]
    for idx,(px,py) in enumerate(poles):
        sc=[1.55,1,.52,.34,.23,.18][idx]
        def pt(u,v):return (round(px+sc*(u+v*.027)),round(py+sc*v))
        def stroke(a,b,w):line(wires,pt(*a),pt(*b),max(1,int(w*sc)))
        stroke((0,10),(0,2200/sc),26)
        for hh,l in [(68,146),(141,114),(306,94),(348,83)]:
            stroke((-l,hh),(l,hh),10)
            for side in (-1,1):
                stroke((side*(l-18),hh),(0,hh+56),4)
                u=side*(l-12)
                stroke((u,hh),(u,hh-30),6)
                for yy in range(12,31,6):stroke((u-8,hh-yy),(u+8,hh-yy),4)
        for u,v in [(-60,177),(24,192)]:
            box(wires,pt(u,v),pt(u+39,v+77))
            for h in [0,9,67]:stroke((u-4,v+h),(u+43,v+h),7)
            cable(wires,*pt(u,135),*pt(u+7,v),25,2)
        for h in range(390,1130,52):stroke((-22,h), (22,h),4)
        if idx+1<len(poles):
            xx,yy=poles[idx+1]; ns=[1.55,1,.52,.34,.23,.18][idx+1]
            for u,v,sag,w in [(-134,39,155,3),(134,39,128,3),(0,5,152,2),(-102,112,126,3),(102,112,116,3),(-80,279,172,6),(-80,293,177,3),(70,320,164,4),(0,400,153,3),(20,452,140,2)]:
                cable(wires,*pt(u,v),round(xx+ns*(u+v*.027)),round(yy+v*ns),sag*sc,max(1,int(w*sc)))
    for h in [1070,1093,1320]:line(fence,(0,h+110),(W,h-70),10 if h==1093 else 19)
    for px in range(0,W,80):
        h=int(1180-px*180/W)
        line(fence,(px,h),(px+3,H),11 if px%400 else 22)
    for h in (90,110,670,690):
        cable(fence,-10,h,W+10,h-220,200,3 if h%100==90 else 5)
    return np.dstack([sky,hills,wires,fence])
