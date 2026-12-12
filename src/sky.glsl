#version 330
uniform sampler2D land,dust,sets;
uniform vec3 c[7];
uniform vec4 motion,sun,params;
in vec2 uv;
out vec4 outcol;
float sat(float a){return clamp(a,0.,1.);}
float line(float d,float w){return 1.-smoothstep(w,w+.0015,abs(d));}
float noise(vec2 p){return texture(dust,p/512.).r;}
float ripple(vec2 p){return .56*noise(p*6.)+.28*noise(p*18.)+.16*noise(p*45.);}
float box(vec2 p,vec2 radius){vec2 v=abs(p)-radius;return max(v.x,v.y);}
mat2 rot(float a){return mat2(cos(a),-sin(a),sin(a),cos(a));}
void main(){
 // Camera parameters depend only on shot time. The music envelope reaches light, never position.
 float t=motion.x,u=motion.y,light=motion.z,s=motion.w;
 int m=int(params.x);
 bool pale=params.y>.5, vocal=params.z>.5;
 vec2 aspect=vec2(1.777778,1.);
 vec2 p=uv,center=(p-.5)*aspect;
 vec3 ink=c[5],cream=vec3(1.,.937,.79),red=c[6];
 float k=s*(u-.5);
 float grain=texture(dust,p*vec2(3.75,2.11)).r-.5;
 float paper=texture(dust,p*vec2(1.23,.69)).r-.5;
 float v=dot(center,center);
 float roll=.025*k;
 vec2 a=rot(roll)*center*(1.-.054*u)/aspect+.5;
 if(m==14)a.y+=.004*sin(p.y*62.+t*2.7+2.*p.x)*smoothstep(.0,.72,p.y);
 if(m==15)a=rot(-.067)*center/aspect*1.36+vec2(.54,.51);
 vec2 sunPos=sun.xy+vec2(.038*k,.016*u);
 vec2 g=(a-sunPos)*aspect;
 float d=length(g),r=sun.z;
 float disk=1.-smoothstep(r-.001,r+.001,d);
 float glow=pow(max(0.,1.-d/(r+.54)),2.);
 vec2 mid=(a-.5)*vec2(.74,.83)+.5;
 mid.x+=k*.072;
 if(s<0.)mid.x=1.-mid.x;
 vec2 cloudUV=mid+vec2(.028*sin(t*.12)+.05*k,.028*cos(.103*t));
 cloudUV.y+=.023*sin(5.*cloudUV.x+t*.063);
 float cloud=texture(land,cloudUV).r;
 float h=cloud+.012*grain+.082*(a.y-.44);
 vec3 col=mix(c[0],c[1],smoothstep(.0,.56,a.y));
 col=mix(col,c[2],smoothstep(.39,.73,a.y));
 col=mix(col,c[3],smoothstep(.65,.96,a.y));
 col+=c[3]*glow*.51;
 col=mix(col,c[4],disk);
 vec3 cloudCol=mix(c[3],c[2],smoothstep(.415,.48,h));
 cloudCol=mix(cloudCol,c[1],smoothstep(.495,.54,h));
 cloudCol=mix(cloudCol,c[0],smoothstep(.59,.75,h)*.89);
 cloudCol+=c[3]*glow*.68;
 col=mix(col,cloudCol,smoothstep(.417,.432,h)*(.58+.32*smoothstep(.23,.6,a.y)));
 col+=c[3]*(.23+.095*light)*line(g.y+g.x*.055,.003)*glow;
 float haze=fract((a.x-sun.x)/(1.46-a.y)*6.+t*.036);
 col+=c[3]*glow*.14*smoothstep(.54,.97,haze);
 vec4 city=texture(land,mid);
 vec4 fg=texture(sets,(a-.5)*.815+.5+vec2(.119*k,.0));
 if(m!=10&&m!=16&&m!=18&&m!=19){
    col=mix(col,mix(c[1],ink,sat(city.g*1.25)),sat(city.g*1.74));
 }
 if(m==1||m==3||m==8||m==14||m==17||m==18||m==21){
    float wire=texture(land,mid+vec2(.15*k,.0)).b;
    col=mix(col,ink*.6,wire);
    if(m==8||m==14){
        col=mix(col,ink*.53,fg.b);
        if(abs(fg.b-.322)<.006)col=mix(col,vec3(1.,.153,.066),.74);
    }
    if(m==17||m==21){
        vec2 z=vec2(fract(p.x+.86*k+.024),p.y*.72+.08);
        float rail=texture(sets,z).a;
        col=mix(col,mix(c[3]*.93,ink,rail),smoothstep(0.,.08,rail));
        col=mix(col,ink,step(.835,p.y));
        float bar=fract(p.x*5.2+k*2.8);
        col=mix(col,ink,step(.981,bar)*smoothstep(.21,.28,p.y));
        col=mix(col,ink,step(.64,p.y)*line(p.y-.77,.009));
    }
 }
 if(m==1){
    // Slanted drizzle, beads and rims on a pane.
    vec2 glass=vec2(a.x*1.77+a.y*.183,a.y);
    for(int i=0;i<2;i++){
       float F=12.+float(i)*14.;
       vec2 cell=glass*F;
       float ran=noise(vec2(floor(cell.x),72.));
       cell.y-=t*(.26+ran*ran*.92);
       cell.y+=ran*18.;
       vec2 q=fract(cell)-.5;
       q.x+=.28*sin(floor(cell.y)*13.+ran);
       float radius=(.034+.075*ran);
       float drop=length(q*vec2(1.34,.83));
       col=mix(col,c[0],.31*(1.-smoothstep(.0,radius,drop)));
       col+=cream*.49*line(drop-radius,.014)*smoothstep(-.02,.05,q.y);
       col+=cream*.078*line(q.x,.011)*step(q.y,0.);
    }
    col+=c[3]*.14*smoothstep(.74,.8,fract(.88*p.x+.62*p.y+.1*u));
 }
 if(m==4||m==19||m==16){
    float sea=.652+sin(10.*a.x+t*.24)*.002;
    if(a.y>sea){
       float b=(a.y-sea)*2.75;
       float refl=noise(vec2(a.x*59.+t*.41,a.y*458.-t*3.))*.62+noise(vec2(a.x*24.,a.y*132.+t*1.75))*.38;
       float l=sat(1.-abs(a.x-sunPos.x+.075*(refl-.5))/(.075+.27*b));
       col=mix(c[1]*.74,ink,sat(.32+b*.98));
       col+=c[3]*(smoothstep(.56,.74,refl)*(.16+l*.86)+l*.22);
       col+=c[3]*line(a.y-sea,.001)*.48;
    }
    if(m==19)col=mix(col,ink,texture(land,mid+vec2(.124*k,.0)).a);
 }
 if(m==5||m==16){
    if(m==5){
        col=mix(col,ink*.65,fg.r);
        col+=c[3]*glow*.34;
        col+=cream*.09*smoothstep(.24,.99,fract((a.y*.32+a.x)*5.));
    }else col=mix(col,cream,.5);
    float edge=min(a.x,1.-a.x);
    float wind=.046*sin(t*1.3+3.*a.y)+.017*sin(t*2.1+9.*a.y);
    float extent=.14+.24*pow(a.y,2.)+wind*a.y;
    float folds=sin((edge-wind*a.y)*88.+5.*a.y);
    float mask=1.-smoothstep(extent,extent+.004,edge+.013*folds);
    col=mix(col,mix(c[1],cream,.68+.2*folds),mask*(.74+.13*folds));
    if(m==5)col=mix(col,ink*.53,texture(sets,(a-.5)*.83+.5+vec2(.164*k,0.)).g);
 }
 if(m==7||m==15){
    vec2 q=(a-.5);
    float pane=abs(fract((q.x+.12*k)*2.57+.5)-.5);
    if(m==7){
       col=mix(col,ink*.58,.94*max(line(pane-.481,.016),line(q.y+.296,.009)));
       col+=cream*.13*line(pane-.451,.001);
    }else{
       float bd=box(q,vec2(.569,.425));
       vec2 f=rot(.091)*center;
       float book=box(f,vec2(.797,.411));
       vec3 back=mix(ink,c[1]*.48,smoothstep(-.17,.02,book));
       back=mix(back,vec3(.66,.55,.47),1.-smoothstep(0.,.004,book));
       col=mix(col,back,smoothstep(-.003,.0,bd));
    }
 }
 if(m==0||m==2||m==6||m==9||m==12||m==20){
    col=mix(c[0],c[1],.78-.41*center.y);
    vec2 q=g;
    float stripe=a.y+a.x*.22+.09*k;
    if(m==6||m==12){
        float split=abs(p.x-.5)-.045*u*u-.04*(ripple(vec2(1.,p.y*3.))-.5);
        float field=smoothstep(.0,.003,split);
        if(m==12){
           col=mix(ink,c[1],.73+.24*step(.5,p.x));
           disk=1.-smoothstep(r,r+.002,length(vec2(abs(g.x)-u*u*.225,g.y)));
           col=mix(col,c[4],disk);
           col=mix(cream,col,field);
        }else{
           float rip=ripple(vec2(a.x*4.,.34+floor(stripe*2.)))*.127;
           float x=fract(stripe*1.86+rip);
           col=mix(col,ink,(pale?.26:.89)*step(.786,x));
           col=mix(col,cream,step(.773,x)*step(x,.786));
           col=mix(col,red,.55*step(d,r)*step(x,.693));
        }
    }else if(m==2||m==20){
        vec2 pt=rot(t*.12*s)*g;
        float D=m==2?length(pt):length(pt+.041*sin(pt.yx*22.+t*1.31));
    float z=fract(D*9.2-t*.29*s);
        col=mix(col,c[4],.92*step(D,r*.6));
        col=mix(col,pale?ink:c[3],.69*line(z-.5,.015));
        col+=red*.18*line(D-r,.023);
        col=mix(col,pale?ink:c[4],.13*step(0.,pt.y)*step(.51,z));
    }else{
        col=mix(col,c[4],disk);
        col=mix(col,pale?ink:cream,.78*line(d-r-.032,.0008));
        col=mix(col,ink,.88*line(stripe-.892,.014));
        if(m==9){
           col=mix(col,ink,.45*line(stripe-.368,.002));
           col=mix(col,pale?red:ink,.42*smoothstep(.78,.81,fract(stripe*2.1)));
        }
    }
    float halftone=step(.72,length(fract(gl_FragCoord.xy/6.)*2.-1.));
    col=mix(col,ink,halftone*.105*smoothstep(.32,.84,uv.x));
    if(m==0)col=mix(ink,col,1.-smoothstep(.03,.035,abs(stripe-.61)));
 }
 if(m==11||m==13){
    vec2 pos=vec2(a.x*2.75,a.y+t*.17);
    float y=a.y+.94*(ripple(pos)-.5)+.45*(ripple(pos*2.3)-.5);
    if(m==11){
       col=mix(col,c[6],.74*smoothstep(.44,.48,y));
       col=mix(col,vec3(1.,.53,.12),smoothstep(.62,.67,y));
       col=mix(col,cream,smoothstep(.845,.88,y));
    }else{
       col=mix(col,red,.81*smoothstep(.462,.51,y));
       col=mix(col,ink,smoothstep(.52,.53,y));
    }
 }
 if(m==22){
    vec2 q=(p-sunPos.xy)*aspect;
    float D=max(.001,length(q));
    float l=atan(q.y,q.x)*1.59155;
    float lines=fract(l+.096*sin(D*7.+t*1.42)+.1*s*t);
    col=mix(c[0],c[1],sat(D*1.35));
    col=mix(col,c[2],.72*line(lines-.42,.005/D));
    col=mix(col,cream,.84*line(fract(3.1*D-s*t*.74)-.5,.003));
    col=mix(col,red,1.-smoothstep(.064,.066,D));
 }
 if(vocal&&!pale){
    float factor=.2+.12*(1.-smoothstep(.25,.51,abs(uv.y-.49)));
    if(m==9||m==6||m==2||m==12)factor*=.48;
    col=mix(min(col,vec3(1.)),ink,factor);
 }
 if(vocal)col=mix(col,pale?cream:ink,.94*smoothstep(.733,.966,p.y));
 col*=1.03-.202*v;
 col+=.048*grain+.029*paper;
 outcol=vec4(col,1.);
}
