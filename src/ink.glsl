#version 330
uniform sampler2D atlas;
uniform sampler2D paper;
in vec2 tex;
in vec2 local;
in vec4 rgba;
in vec4 fx;
out vec4 frag;
void main(){
 vec2 p=local;float k=fx.x,u=clamp(fx.y,0.,1.);
 vec3 c=rgba.rgb;
 if(k==3.)p.x+=sin(21.*p.y+8.*u)*(1.-u)*.18;
 if(k==4.)p.x+=(step(.49,fract(p.y*3.5))-.5)*.53*(1.-u);
 if(k==5.)p.x+=.25*(1.-u)*(texture(paper,vec2(floor(p.y*13.)*.172,.22)).r-.5);
 vec2 coords=tex+(p-local)*fx.zw;
 vec2 fill=texture(atlas,coords).rg;
 float alpha=fill.r;
 if(k==1.)alpha*=1.-smoothstep(u-.045,u+.043,fill.g);
 if(k==2.){
   float edge=.77*p.x+.23*p.y;
   alpha*=1.-smoothstep(u-.015,u+.012,edge);
   c=mix(c,vec3(1.,.63,.19),1.-smoothstep(.0,.11,abs(edge-u)));
 }
 if(k==6.){
   float ash=.64*p.y+.19*texture(paper,p*.026).r+.17*texture(paper,p*.13).r;
   float q=ash-u;
   alpha*=smoothstep(.0,.05,q);
   c=mix(c,vec3(1.,.36,.06),1.-smoothstep(.035,.16,q));
 }
 if(k==7.){
    vec2 d=vec2(.00039,0.);
    float inside=min(min(texture(atlas,coords+d).r,texture(atlas,coords-d).r),
                 min(texture(atlas,coords+d.yx).r,texture(atlas,coords-d.yx).r));
    alpha*=1.-inside*(1.-u);
 }
 if(any(lessThan(p,vec2(0.)))||any(greaterThan(p,vec2(1.))))alpha=0.;
 frag=vec4(c,rgba.a*alpha);
}
