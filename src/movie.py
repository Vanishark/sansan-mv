from pathlib import Path
from math import pi,sin,cos,exp,atan2,hypot
from bisect import bisect_right
import json,random
import numpy as np
from .stage import Stage,rgb

def read(name):
    return json.loads(Path('timeline',name+'.json').read_text(encoding='utf8'))
def sat(x):return max(0.,min(1.,x))
def out(x):return 1-(1-sat(x))**3
def smooth(x):
    z=sat(x)
    return z*z*(3-2*z)
def interp(a,b,k):return a+(b-a)*k
IV=rgb('fff3d7');NAV=rgb('101327');RED=rgb('ed3525');GOLD=rgb('ffce69')
BLACK=(0,0,0)
MODES={'slit':0,'rain':1,'rings':2,'summer':3,'coast':4,'room':5,'tear':6,
       'glass':7,'crossing':8,'poster':9,'fire':11,'split':12,'rust':13,'heat':14,
       'frame':15,'curtain':16,'train':17,'wind':18,'track':19,'warp':20,
       'eclipse':23,'tunnel':22,'void':0}

class Movie(Stage):
    def __init__(self,w,h):
        super().__init__(w,h)
        self.rows=read('glyphs')
        self.starts=[r['start'] for r in self.rows]
        sc=read('scenes')
        self.shots=sc['shots']
        self.cuts=[v[0] for v in self.shots]+[195.1]
        self.pals={name:[rgb(c) for c in colors.split()] for name,colors in sc['palette'].items()}
        audio=read('beats')
        self.beats=audio['beats']
        on=audio['attacks']
        self.picks=[a for a,v,b in on if v>.65]
        # Only local light accents use the filtered audio envelope.
        power=np.zeros(11706)
        for a,v,b in on: power[round(60*a)]=max(v,power[round(60*a)])
        window=np.hanning(43)
        self.light=np.clip(np.convolve(power,window/window.sum(),'same')*9,0,1)
        rnd=random.Random(159)
        self.specks=[(rnd.random(),rnd.random(),rnd.uniform(.2,1.),rnd.uniform(-1,1)) for _ in range(137)]
    def frame(self,t):
        self.text_count=0
        self.fx=(0,1)
        self.t=t
        q=bisect_right(self.cuts,t)-1
        a,scene,key,cx,cy,rad,direction=self.shots[q]
        self.sc=scene
        dt=t-a;self.dt=dt
        u=dt/(self.cuts[q+1]-a)
        self.u=u
        phase=u*.62+smooth(u)*.38
        self.pale=key in ('pale','cream')
        self.ink=NAV if self.pale else IV
        self.shadow=IV if self.pale else NAV
        self.accent=RED if self.pale else GOLD
        vocal=(13.98<=t<51.29 or 53.086<=t<72.87 or 94.561<=t<132.6 or 134.016<=t<163.49)
        self.background(self.pals[key],(t,phase,self.light[round(t*60)],direction),
                        (cx,cy,rad,0),(MODES[scene],int(self.pale),int(vocal),0))
        if scene=='void':
            self.shape(960,540,1920,1080,BLACK)
            if t>=192.55:
                self.shape(960,680,max(0,1400*(1-out(dt/.6))),3,RED,sat(1-dt/.72))
            return self.finish()
        b=bisect_right(self.beats,t)-1
        self.beat=exp(-13*(t-self.beats[b])) if b>=0 else 0.
        self.air(scene,t)
        if t<13.98:self.opening(t)
        elif vocal:
            row=self.rows[bisect_right(self.starts,t)-1]
            if t<row['end']:self.lyric(row,t)
        else:self.instrument(t,scene,dt,direction)
        if 14<t<195 and not vocal:assert self.text_count==0
        return self.finish()
    def opening(self,t):
        if t<3.84:
            for k in (-1,1):
                self.shape(960,538+k*(646+40+237*out((t-.56)/1.12)),2350,1290,BLACK,1,-.12)
            self.shape(960,510,2130*out((t-.56)/.56),3,IV,.93,-.12)
        elif t<6.29:
            for j,ch in enumerate('燦々'):
                p=out((t-3.84-.27*j)/.41)
                self.fx=(2,p)
                for n in range(11,-1,-1):
                    self.letter(ch,'s',649+j*624+n*4,496+n*4,670,IV if not n else NAV,p,-.09,.99,-.078)
            self.fx=(0,1)
            self.line('A F T E R G L O W','a',960,924,34,IV,out((t-4.56)/.34),.219)
        elif t<9.96:
            self.shape(960,536,1014,218,NAV,.84,-.06)
            self.line('Afterglow','e',960,523,197,IV,out((t-6.29)/.52),.012,-.06)
        else:
            self.shape(960,533,848,198,NAV,.88)
            self.line('作詞・作曲   じん','h',960,489,53,IV)
            self.line('編曲   廣澤優也 (HANO)','l',960,568,38,IV)
    def air(self,scene,t):
        warm=scene in ('fire','rust')
        wide=scene in ('heat','wind','track')
        for j,(x,y,z,s) in enumerate(self.specks):
            if j>(122 if warm else 45 if wide else 24):break
            xx=((x+t*(.023+.074*wide)*z)%1)*2230-135
            yy=((y-t*(.022+.155*warm)*z)%1)*1230-102+sin(j+t*1.16)*24
            if wide and j%5==0:
                self.shape(xx,yy,46*z,31*z*cos(t*3+j),IV,.64,s+t*z)
            else:
                self.shape(xx,yy,(5+12*warm)*z,1+3*z,GOLD if warm else self.ink,.14+z*.46,s+t*z)
        if scene in ('crossing','summer','coast','wind','track'):
            for j in range(7):
                x=256+(self.u*.42+(t%90)*.003)*1920+j*57
                y=139+sin(j*2.32)*56+sin(t*.84+j)*21
                self.bird(x,y,9+(j%4)*3,pi*t*1.12+j*.69)
    def bird(self,x,y,size,flap):
        for k in (-1,1):
            theta=k*(.4*sin(flap)-.25)
            self.shape(x+k*size*.47*cos(theta),y+k*size*.47*sin(theta),size,2.8,NAV,.85,theta)
            self.shape(x+k*size*1.31*cos(theta),y+k*size*1.13*sin(theta)+1.8,size*.81,1.65,NAV,.85,theta+.48*k)
    def instrument(self,t,scene,dt,side):
        if scene=='slit':
            self.shape(960,539,1384*min(1,dt*2.),2.5,self.ink,.62,-.162)
            return
        # Local plucks travel along string paths without touching the camera.
        j=bisect_right(self.picks,t)
        active=[t-x for x in self.picks[max(0,j-4):j] if t-x<.71]
        amount=1 if scene=='tunnel' else .48 if scene=='track' else .23
        if scene in ('coast','room','crossing'):amount*=.48
        for i in range(6):
            last=None
            for k in range(69):
                x=k*30-60
                bend=sin(3.4*x/960+t*2.39+i*.246)
                y=486+(i-2.5)*(26+12*sin(t*.76))+(x-960)*.126*side
                y+=(73+14*i)*amount*bend
                for age in active:
                    dist=(x-(age*3480-90 if side>0 else 2110-age*3480))/240
                    y+=amount*39*(1-age/.71)*sin(4.6*dist+i*.93)*exp(-dist**2)
                if last:
                    dx=x-last[0];dy=y-last[1]
                    self.shape(x-dx/2,y-dy/2,hypot(dx,dy)+1,1.8 if i!=1 else 4.6,
                               IV if i!=1 else GOLD,.18+amount*.62,atan2(dy,dx))
                last=x,y
        if scene=='tunnel':
            for n in range(54):
                theta=2*pi*n/54+t*.062
                dist=110+((t*.4+n*.381)%1)**2*1180
                self.shape(960+dist*cos(theta),515+dist*sin(theta),dist*.16,2.7,IV,.65,theta)
        if t>=190.428:
            self.shape(960,540,1920,1080,NAV,.64*smooth(dt/2.1))
    def lyric(self,row,t):
        G=row['glyphs'];L=row['layout'];cut=row['cut']
        st=row['start'];en=row['end']
        current=max(k for k,g in enumerate(G) if g['at']<=t and g['reading'])
        now=G[current]
        phase=sat((t-st)/(en-st))
        self.current=current
        self.exit=sat((en-t)/.047)
        nexttime=now['until']
        advance=out((t-now['at'])/min(.101,nexttime-now['at']))
        # Design marks use only the glyph already being sung.
        if L in ('scream','stamp','flag','warp'):
            # Hold the first accent as an outline rather than flashing a full-size layer on every sound.
            big=next((g for g in G if g['accent'] and g['at']<=t),None)
            if big:
                self.fx=(7,0)
                self.letter(big['ch'],'b',985,483,1220,self.ink,.143*out((t-big['at'])/.26),-.171,1.43)
            self.fx=(0,1)
        if L in ('dusk','note'):
            l=out((t-st)/(en-st))
            for n in (0,1):
                y=426+n*346 if L=='dusk' else 468+n*241
                self.shape(300+l*693,y,l*1386,1.9,self.ink,.38,-.062 if L=='note' else .071)
        if L=='scream' and current>=cut:
            w=out((t-G[cut]['at'])/.155)*1460
            self.shape(960,723,w,224,self.ink,.97)
        if L=='wheel':
            for j in range(current+1):
                a=(t-G[j]['at'])/.56
                if 0<=a<1:
                    for k in range(32):
                        theta=2*pi*k/32+a*.171
                        radius=154+out(a)*224
                        self.shape(G[j]['x']+radius*cos(theta),G[j]['y']+radius*sin(theta),
                                   38*(1-a),3.7,self.ink,.76*(1-a),theta)
        for i,g in enumerate(G):
            if g['at']>t:continue
            age=t-g['at'];duration=g['until']-g['at']
            fx=g['fx'];face=g['font'];ch=g['ch']
            x=g['x'];y=g['y'];size=g['size'];ang=g['angle'];sx=g['stretch']
            a1=.97 if g['reading'] else .82
            if not g['reading']:fx='fold'
            active=g['at']==now['at']
            stress=g['accent']
            inv=L=='scream' and i>=cut
            fg=self.shadow if inv else self.ink
            bg=self.ink if inv else self.shadow
            if stress and not inv and L not in ('scream','wheel','call','reply','burn','stamp'):
                fg=self.accent
                if self.pale:fg=NAV
            if L=='rush':
                rel=current-i
                if rel>3:continue
                f=rel-1+advance
                x=970-416*f
                y+=53*f
                a1*=sat(1-.29*max(0,f))
                size*=1-.175*max(0,f)
            elif L=='hands' and i<cut:
                sign=-1 if i<cut/2 else 1
                sep=smooth((t-G[cut]['at'])/.78)
                x+=sign*(176 if row['id']==44 else 108)*sep
                y-=sign*sep*39
                ang+=sign*.128*sep
            elif L=='wave':y+=18*sin(3.7*t+i*.61)
            elif L=='wheel':
                ang+=.08*sin(age*3.2)
                x+=15*sin(age*2.3+i)
            elif L=='track':x+=52*(.5-phase)
            elif L=='dusk':x+=14*age
            if L=='scream' and ch in '大嫌' and active:
                # One featured glyph fills the frame then lands at its printed position.
                v=out(age/min(.28,duration*.82))
                self.fx=(7,.12+.88*v)
                self.letter(ch,face,interp(960,x,v),interp(469,y,v),interp(1130,size,v),fg,.89*(1-v),ang,1.24)
            z=sat(age/max(.04,duration))
            p=out((age+.012)/max(.056,min(.212,.77*duration)))
            root=1-p
            alpha=a1*min(1.,(age+.012)/.031)*self.exit
            skew=0
            # Per-character accents stop at the end of the sung note.
            if active and stress:size*=1+.042*(1-z)+.017*self.beat
            if i>=1 and ch in 'ゃゅょィっッぁ':size*=.92
            # Stagger the exit of previously sung letters. The last syllable stays legible.
            leave=0 if active else smooth((t-en+.23-.105*i/len(G))/.24)
            if fx in ('fall','ripple','trace'):
                y+=leave*(43+19*(i%3))
                alpha*=1-.86*leave
            elif fx in ('part','echo','ring'):
                x+=(x-960)*.31*leave
                y+=(y-473)*.38*leave
                alpha*=1-.72*leave
            elif fx in ('slice','glitch','squash'):
                x+=(-1 if i%2 else 1)*leave*59
                sx*=1-.31*leave
            elif fx in ('beam','fold','smear','soar'):
                sx*=1-.74*leave
                alpha*=1-.63*leave
            self.fx=(0,1)
            if fx=='beam':
                self.fx=(2,p)
                if p<.985:self.shape(x+size*(p-.5)*sx,y,3,size*1.22,GOLD,.82,-.22+ang)
                sx*=.67+.33*p
            elif fx=='trace':
                self.fx=(1,out((age+.011)/min(.37,duration*.96)))
                ang-=.077*root
            elif fx=='soar':
                x+=(x-963)*.39*root
                y+=74*root;size*=.34+.66*p
                skew=-.206*root
            elif fx=='fall':
                y-=212*root
                y+=sin(age*29)*exp(-age*10)*29
                ang-=.19*root
            elif fx=='push':
                sx*=.43+.57*p;skew=-.19
                if L!='rush':x+=97*root
            elif fx=='ring':
                radius=root*.83
                dx=x-960;dy=y-496
                x=960+dx*cos(radius)-dy*sin(radius)
                y=496+dy*cos(radius)+dx*sin(radius)
                ang+=radius
            elif fx=='ripple':
                self.fx=(3,min(1,p*.77+.23*z))
                y+=21*sin(age*8)*exp(-age*2.6)
            elif fx=='slice':
                self.fx=(4,p)
                skew=-.144*root-.056
            elif fx=='glitch':
                self.fx=(5,p)
                if active:self.letter(ch,face,x+13*(1-z),y-5,size,RED,alpha*.8,ang,sx)
            elif fx=='zoom':
                size*=1+root*1.67
                ang-=.155*root
            elif fx=='part':
                x+=(1 if i<cut/2 else -1)*124*root
                sx*=.74+.26*p
            elif fx=='echo':
                for j in (3,2,1):
                    self.letter(ch,face,x+j*(24+root*54),y+j*7,size,fg,.115*alpha,ang,sx)
                x-=root*68
            elif fx=='ash':
                k=sat((t-en+.30-.15*i/len(G))/(.30-.15*i/len(G)))
                self.fx=(6,k)
                if active:self.letter(ch,face,x-12,y-10,size,RED,alpha*.82,ang,sx)
                if k>0:
                    for j in range(16):
                        self.shape(x+size*.46*sin(j*2.8)+k*120,y-size*(k*.74+.29*cos(j*3.9)),5+15*k,5,GOLD,3*k*(1-k),k*5+j)
            elif fx=='squash':
                sx*=1+root*.52;size*=1-root*.58
                skew=-.136
            elif fx=='fold':sx*=.12+.88*p;ang-=.17*root
            elif fx=='smear':
                for j in range(1,10):
                    self.letter(ch,face,x+j*(6+3*z),y+4*j,size,bg,alpha*.28,ang,sx)
                sx*=.56+.44*p
            else:raise ValueError(fx)
            if not inv:
                if face in 'bn' and L not in ('plain','tower','wheel','rush'):
                    for j in (5,4,3,2,1):self.letter(ch,face,x+2*j,y+2.7*j,size,bg,alpha*.95,ang,sx,skew)
                elif not self.pale:
                    self.letter(ch,face,x+4,y+6,size,bg,alpha*.79,ang,sx,skew)
                    if face in 'hlk':
                        for xx,yy in ((-1.6,-1.4),(1.5,0),(0,1.6)):
                            self.letter(ch,face,x+xx,y+yy,size,bg,alpha*.65,ang,sx,skew)
            self.letter(ch,face,x,y,size,fg,alpha,ang,sx,skew)
            self.fx=(0,1)
        zh=row['zh']
        alpha=min(out((t-st+.012)/.086),self.exit)
        size=min(48,1500/self.width(zh,'z',.091))
        self.line(zh,'z',962,970,size,self.shadow,alpha*.86,.091)
        self.line(zh,'z',960,967,size,self.ink,alpha,.091)
