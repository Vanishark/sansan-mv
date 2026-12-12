from pathlib import Path
import cv2
import moderngl as gl, numpy as np, math, os
from PIL import ImageFont, Image, ImageDraw
from .landscape import plates
from .sets import drawings

SKY_VERT="""#version 330
out vec2 uv;
void main(){
  uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
  gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
TYPE_VERT="""#version 330
in vec2 pos;
in vec2 ax;
in vec2 ay;
in vec4 rect;
in vec4 color;
in vec4 special;
out vec4 fx;
out vec2 local;
out vec2 tex;
out vec4 rgba;
void main(){
  vec2 p=vec2(gl_VertexID%2,gl_VertexID/2);
  vec2 v=pos+ax*(p.x-.5)+ay*(p.y-.5);
  gl_Position=vec4(v/vec2(960,540)-1.,0,1);
  tex=rect.xy+rect.zw*p;
  rgba=color;fx=special;local=p;
}"""
TYPE_FRAG=Path('src/ink.glsl').read_text()
def rgb(v):return tuple(x/255 for x in bytes.fromhex(v))
class Stage:
    def __init__(self,W,H):
        ctx=self.ctx=gl.create_standalone_context(require=330)
        print(ctx.info['GL_RENDERER'],flush=True)
        self.fbo=ctx.simple_framebuffer((W,H),components=4)
        self.fbo.use()
        layer=plates()
        self.land=ctx.texture((layer.shape[1],layer.shape[0]),4,layer.tobytes())
        self.land.build_mipmaps()
        self.sets=ctx.texture((2400,1350),4,drawings().tobytes())
        self.sets.build_mipmaps()
        self.grain=ctx.texture((512,512),1,np.random.default_rng(4).integers(0,256,(512,512),dtype='u1').tobytes())
        self.sky=ctx.program(vertex_shader=SKY_VERT,fragment_shader=Path('src/sky.glsl').read_text())
        self.sky['land']=0
        self.sky['dust']=1
        self.sky['sets']=3
        self.bg=ctx.vertex_array(self.sky,[])
        self.fonts={}
        self.cache={}
        self.tex=ctx.texture((8192,8192),2)
        self.tex.filter=gl.LINEAR,gl.LINEAR
        self.tex.write(bytes([255])*128,(0,0,8,8))
        self.ix,self.iy,self.ih=10,0,0
        self.fg=ctx.program(vertex_shader=TYPE_VERT,fragment_shader=TYPE_FRAG)
        self.fg['atlas']=2
        self.fg['paper']=1
        self.buf=ctx.buffer(reserve=18*4*8192,dynamic=True)
        self.batch=ctx.vertex_array(self.fg,[(self.buf,'2f 2f 2f 4f 4f 4f /i','pos','ax','ay','rect','color','special')])
        ctx.blend_func=gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        self.queue=[]
        self.fx=(0,1,0,0)
        self.text_count=0
    def background(self,pal,motion,sun,params):
        self.ctx.disable(gl.BLEND)
        self.land.use(0);self.grain.use(1);self.sets.use(3)
        self.sky['c'].value=pal
        self.sky['motion'].value=motion
        self.sky['sun'].value=sun
        self.sky['params'].value=params
        self.bg.render(gl.TRIANGLES,vertices=3)
    def glyph(self,ch,face):
        key=ch,face
        if key in self.cache:return self.cache[key]
        if face not in self.fonts:
            path,w,size={'s':('NotoSerifJP-VF.ttf',850,288),'b':('NotoSansJP-VF.ttf',900,288),
                        'l':('NotoSerifJP-VF.ttf',340,224),'h':('UDDigiKyokashoN-R.ttc',0,224),'k':('UDDigiKyokashoN-B.ttc',0,256),'n':('BIZ-UDGothicB.ttc',0,256),'z':('NotoSansSC-VF.ttf',570,72),
                        'e':('timesi.ttf',0,144),'a':('arialbd.ttf',0,88)}[face]
            font=ImageFont.truetype(str(Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/path),size)
            if w:font.set_variation_by_axes([w])
            self.fonts[face]=font
        f=self.fonts[face]
        size=f.size
        x0,y0,x1,y1=f.getbbox(ch,anchor='ls')
        w=x1-x0+8;h=y1-y0+8
        im=Image.new('L',(w,h))
        ImageDraw.Draw(im).text((4-x0,4-y0),ch,font=f,anchor='ls',fill=255)
        if self.ix+w>8192:self.ix=0;self.iy+=self.ih+1;self.ih=0
        if self.iy+h>8192:raise ValueError('Glyph atlas full')
        mask=np.asarray(im)
        # A second texture channel follows each connected brush mark.
        yy,xx=np.mgrid[:h,:w]
        field=(.57*yy/h+.43*xx/w)
        if face in 'hlk' and ch!=' ':
            count,labels,stats,_=cv2.connectedComponentsWithStats((mask>70).astype('uint8'))
            for j in range(1,count):
                x,y,b,c,_=stats[j]
                ix=labels==j
                local=(xx[ix]-x+.4*(yy[ix]-y))/max(1,b+.4*c) if b>c else (yy[ix]-y+.3*(xx[ix]-x))/max(1,c+.3*b)
                field[ix]=.45*field[ix]+.28*(x/w+y/h)*.5+.27*local
        texels=np.dstack((mask,np.clip(field*255,0,255).astype('uint8')))
        self.tex.write(texels.tobytes(),(self.ix,self.iy,w,h))
        rect=(self.ix/8192,self.iy/8192,w/8192,h/8192)
        self.ix+=w+1;self.ih=max(self.ih,h)
        advance=f.getlength(ch)/size
        ox=(x0+x1)/2/size-advance*.5
        oy=(y0+y1)/2/size+(.36 if face in 'ea' else .38)
        if ch in '「」、。':
            advance=.53
            ox+=(-.235 if ch=='「' else .235)
        data=(rect,w/size,h/size,ox,oy,advance)
        self.cache[key]=data
        return data
    def shape(self,x,y,w,h,color,alpha=1,angle=0):
        if alpha<=0:return
        ca=math.cos(angle);sa=math.sin(angle)
        self.queue.append((x,y,w*ca,w*sa,-h*sa,h*ca,.0004,.0004,0,0,*color,alpha,0,1,0,0))
    def letter(self,ch,face,x,y,size,color,alpha=1,angle=0,sx=1,skew=0):
        if alpha<=0 or ch==' ':return
        rect,w,h,ox,oy,_=self.glyph(ch,face)
        ca=math.cos(angle);sa=math.sin(angle)
        a=size*sx*ca;b=size*sx*sa;c=size*(-sa+skew*ca);d=size*(ca+skew*sa)
        self.queue.append((x+ox*a+oy*c,y+ox*b+oy*d,a*w,b*w,c*h,d*h,*rect,*color,alpha,*self.fx[:2],rect[2],rect[3]))
        self.text_count+=1
    def width(self,word,face,tracking=.04):
        return sum(self.glyph(ch,face)[5]+tracking for ch in word)-tracking
    def line(self,word,face,x,y,size,color,alpha=1,tracking=.04,angle=0,sx=1):
        dx=-self.width(word,face,tracking)*.5
        for ch in word:
            m=self.glyph(ch,face)[5]
            a=(dx+m*.5)*size*sx
            self.letter(ch,face,x+a*math.cos(angle),y+a*math.sin(angle),size,color,alpha,angle,sx)
            dx+=m+tracking
    def finish(self):
        self.ctx.enable(gl.BLEND)
        self.tex.use(2)
        if self.queue:
            self.buf.write(np.asarray(self.queue,dtype='f').tobytes())
            self.batch.render(gl.TRIANGLE_STRIP,vertices=4,instances=len(self.queue))
        self.queue.clear()
        return self.fbo.read(components=4,alignment=1)
